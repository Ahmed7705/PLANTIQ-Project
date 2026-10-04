import hmac
import hashlib
import json
import base64
import time
from functools import wraps
from flask import request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from backend.config import Config
from backend.db import query_db, execute_db

def create_token(user_id, role, username):
    """Creates a signed token containing user_id, role, username, and expiry."""
    payload = {
        'user_id': user_id,
        'role': role,
        'username': username,
        'exp': int(time.time()) + (Config.JWT_EXPIRATION_HOURS * 3600)
    }
    payload_json = json.dumps(payload, separators=(',', ':'))
    payload_b64 = base64.urlsafe_b64encode(payload_json.encode()).decode().rstrip('=')
    
    signature = hmac.new(
        Config.SECRET_KEY.encode(),
        payload_b64.encode(),
        hashlib.sha256
    ).hexdigest()
    
    return f"{payload_b64}.{signature}"

def verify_token(token_str):
    """Verifies and decodes token string. Returns payload or None."""
    try:
        parts = token_str.split('.')
        if len(parts) != 2:
            return None
        payload_b64, signature = parts
        
        expected_sig = hmac.new(
            Config.SECRET_KEY.encode(),
            payload_b64.encode(),
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(signature, expected_sig):
            return None
        
        # Add padding back if necessary
        padding = '=' * (4 - len(payload_b64) % 4) if len(payload_b64) % 4 != 0 else ''
        payload_json = base64.urlsafe_b64decode(payload_b64 + padding).decode()
        payload = json.loads(payload_json)
        
        if payload.get('exp', 0) < time.time():
            return None
        
        return payload
    except Exception:
        return None

def token_required(f):
    """Middleware decorator: ensures valid token in header or cookie."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        elif 'plantiq_token' in request.cookies:
            token = request.cookies.get('plantiq_token')

        if not token:
            return jsonify({'success': False, 'error': 'Authentication token is missing. Please log in.'}), 401

        payload = verify_token(token)
        if not payload:
            return jsonify({'success': False, 'error': 'Invalid or expired session. Please log in again.'}), 401

        user = query_db(
            "SELECT user_id, username, name, email, role, status, preferred_language, preferred_theme, avatar_url FROM users WHERE user_id = %s",
            (payload['user_id'],),
            one=True
        )
        if not user or user['status'] != 'ACTIVE':
            return jsonify({'success': False, 'error': 'Account inactive or not found.'}), 401

        g.current_user = user
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    """Middleware decorator: ensures authenticated user has ADMIN role."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        elif 'plantiq_token' in request.cookies:
            token = request.cookies.get('plantiq_token')

        if not token:
            return jsonify({'success': False, 'error': 'Authentication required.'}), 401

        payload = verify_token(token)
        if not payload:
            return jsonify({'success': False, 'error': 'Invalid or expired token.'}), 401

        if payload.get('role') != 'ADMIN':
            return jsonify({
                'success': False,
                'error': 'Access Denied: 403 Forbidden. Administrator privileges are required.'
            }), 403

        user = query_db(
            "SELECT user_id, username, name, email, role, status, preferred_language, preferred_theme, avatar_url FROM users WHERE user_id = %s",
            (payload['user_id'],),
            one=True
        )
        if not user or user['role'] != 'ADMIN' or user['status'] != 'ACTIVE':
            return jsonify({
                'success': False,
                'error': 'Access Denied: 403 Forbidden. Administrator privileges required.'
            }), 403

        g.current_user = user
        return f(*args, **kwargs)
    return decorated

def log_audit_event(action, entity_type, entity_id=None, details=None):
    """Records administrative or critical operation into audit_logs table."""
    try:
        user_id = g.current_user['user_id'] if hasattr(g, 'current_user') else None
        username = g.current_user['username'] if hasattr(g, 'current_user') else 'system'
        role = g.current_user['role'] if hasattr(g, 'current_user') else 'SYSTEM'
        ip_addr = request.remote_addr if request else '127.0.0.1'
        user_agent = request.headers.get('User-Agent', '')[:250] if request else ''
        details_json = json.dumps(details) if details else None

        execute_db("""
            INSERT INTO audit_logs (user_id, username, role, action, entity_type, entity_id, details, ip_address, user_agent)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (user_id, username, role, action, entity_type, str(entity_id) if entity_id else None, details_json, ip_addr, user_agent))
    except Exception as e:
        print(f"Failed to record audit log: {e}")
