import hmac
import hashlib
import json
import base64
import time
from functools import wraps
from flask import request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from backend.config import Config
from backend.db import query_db, execute_db, ensure_extended_user_columns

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


decode_token = verify_token


def get_user_paired_devices(user_id):
    """Returns list of device_ids paired with the given user_id."""
    try:
        rows = query_db("SELECT device_id FROM user_devices WHERE user_id = %s ORDER BY paired_at ASC", (user_id,))
        return [r['device_id'] for r in rows]
    except Exception:
        return []


def token_required(f):
    """Middleware decorator: ensures valid token in header or cookie and enforces device pairing isolation."""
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

        try:
            ensure_extended_user_columns()
            user = query_db(
                "SELECT user_id, username, university_id, name, email, role, job_title, status, preferred_language, preferred_theme, avatar_url FROM users WHERE user_id = %s",
                (payload['user_id'],),
                one=True
            )
            if not user or user['status'] != 'ACTIVE':
                return jsonify({'success': False, 'error': 'Account inactive or not found.'}), 401
            paired_ids = get_user_paired_devices(user['user_id'])
            user['paired_devices'] = paired_ids
            user['has_paired_device'] = len(paired_ids) > 0
        except Exception as db_err:
            print(f"[Auth Fallback] Transient DB error during token lookup: {db_err}")
            user = {
                'user_id': payload['user_id'],
                'username': payload.get('username', ''),
                'university_id': payload.get('username', ''),
                'name': payload.get('username', 'User'),
                'email': '',
                'role': payload.get('role', 'USER'),
                'job_title': '',
                'status': 'ACTIVE',
                'preferred_language': 'ar',
                'preferred_theme': 'light',
                'avatar_url': None,
                'paired_devices': ['PIQ-2026-001'] if payload.get('role') == 'ADMIN' else [],
                'has_paired_device': payload.get('role') == 'ADMIN'
            }

        g.current_user = user

        # Enforce Device Pairing Data Isolation: unlinked accounts cannot access ANY feature until paired
        if not user.get('has_paired_device') and user.get('role') != 'ADMIN':
            req_path = request.path or ''
            allowed_prefixes = ('/api/auth/', '/api/devices/pair')
            is_allowed = any(req_path.startswith(p) for p in allowed_prefixes)
            if not is_allowed:
                return jsonify({
                    'success': False,
                    'requires_device_pairing': True,
                    'error': 'Please pair your PlantIQ device first to unlock system features.',
                    'error_ar': 'يرجى ربط جهاز PlantIQ بحسابك أولاً لتفعيل خصائص المنظومة.'
                }), 403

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


PERSONA_DEFAULTS = {
    'system_director': ('ADMIN', 'مدير المنظومة'),
    'iot_engineer': ('ADMIN', 'مهندس إنترنت الأشياء والهاردوير'),
    'field_farmer': ('USER', 'مزارع الحقل'),
    'plant_protection': ('USER', 'استشاري وقاية النبات'),
}


def _normalize_ar(text):
    t = str(text or '').strip().lower()
    for ch in ('أ', 'إ', 'آ'):
        t = t.replace(ch, 'ا')
    return t.replace('ى', 'ي').replace('ة', 'ه')


def resolve_user_persona(role, job_title):
    """Map DB (role, job_title) into one of the 4 canonical PlantIQ user personas."""
    r = str(role or 'USER').upper().strip()
    jt = _normalize_ar(job_title)
    if r == 'ADMIN':
        if any(k in jt for k in ('iot', 'انترنت الاشياء', 'انترنت', 'hardware', 'هاردوير', 'عتاد', 'حساس', 'مستشعر')):
            return 'iot_engineer'
        return 'system_director'
    if any(k in jt for k in ('وقايه', 'وقاي', 'plant protection', 'agronom', 'خبير', 'استشار')):
        return 'plant_protection'
    return 'field_farmer'


def persona_required(*allowed_personas):
    """Decorator enforcing strict persona-level RBAC (plus pairing lock for non-ADMIN users)."""
    def wrapper(f):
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

            ensure_extended_user_columns()
            user = query_db(
                "SELECT user_id, username, university_id, name, email, role, job_title, status, preferred_language, preferred_theme, avatar_url FROM users WHERE user_id = %s",
                (payload['user_id'],),
                one=True
            )
            if not user or user['status'] != 'ACTIVE':
                return jsonify({'success': False, 'error': 'Account inactive or not found.'}), 403

            paired_ids = get_user_paired_devices(user['user_id'])
            user['paired_devices'] = paired_ids
            user['has_paired_device'] = len(paired_ids) > 0
            persona = resolve_user_persona(user.get('role'), user.get('job_title'))
            user['persona'] = persona
            g.current_user = user

            if user.get('role') != 'ADMIN' and not user.get('has_paired_device'):
                return jsonify({
                    'success': False,
                    'requires_device_pairing': True,
                    'error': 'Please pair your PlantIQ device first to unlock system features.',
                    'error_ar': 'يرجى ربط جهاز PlantIQ بحسابك أولاً لتفعيل خصائص المنظومة.'
                }), 403

            if persona not in allowed_personas:
                return jsonify({
                    'success': False,
                    'error': 'Access Denied: 403 Forbidden. Your role is not authorized for this resource.',
                    'error_ar': 'تم رفض الوصول: هذه الشاشة غير مصرح بها لدورك الوظيفي.'
                }), 403

            return f(*args, **kwargs)
        return decorated
    return wrapper
