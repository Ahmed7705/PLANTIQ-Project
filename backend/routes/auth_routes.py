from flask import Blueprint, request, jsonify, g, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from backend.db import query_db, execute_db
from backend.auth_utils import create_token, token_required, log_audit_event

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    identifier = data.get('username') or data.get('email')
    password = data.get('password')

    if not identifier or not password:
        return jsonify({'success': False, 'error': 'Username/Email and password are required.'}), 400

    user = query_db("""
        SELECT user_id, username, name, email, password_hash, role, status, preferred_language, preferred_theme, avatar_url
        FROM users 
        WHERE username = %s OR email = %s
    """, (identifier, identifier), one=True)

    if not user:
        return jsonify({'success': False, 'error': 'Invalid credentials. User not found.'}), 401

    if user['status'] != 'ACTIVE':
        return jsonify({'success': False, 'error': f'Account is {user["status"].lower()}. Contact administrator.'}), 403

    if not check_password_hash(user['password_hash'], password):
        return jsonify({'success': False, 'error': 'Invalid credentials. Incorrect password.'}), 401

    # Update last login
    execute_db("UPDATE users SET last_login_at = NOW() WHERE user_id = %s", (user['user_id'],))

    token = create_token(user['user_id'], user['role'], user['username'])

    # Strip password hash before returning
    safe_user = {
        'user_id': user['user_id'],
        'username': user['username'],
        'name': user['name'],
        'email': user['email'],
        'role': user['role'],
        'preferred_language': user['preferred_language'],
        'preferred_theme': user['preferred_theme'],
        'avatar_url': user['avatar_url']
    }

    resp = make_response(jsonify({
        'success': True,
        'message': 'Login successful.',
        'token': token,
        'user': safe_user
    }))
    resp.set_cookie('plantiq_token', token, max_age=86400, httponly=False, samesite='Lax')
    return resp

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    role = data.get('role', 'USER').upper()

    if not username or not name or not email or not password:
        return jsonify({'success': False, 'error': 'All fields are required.'}), 400

    if role not in ('USER', 'ADMIN'):
        role = 'USER'

    # Check if username or email exists
    existing = query_db("SELECT user_id FROM users WHERE username = %s OR email = %s", (username, email), one=True)
    if existing:
        return jsonify({'success': False, 'error': 'Username or Email is already registered.'}), 409

    pwd_hash = generate_password_hash(password)
    last_id, _ = execute_db("""
        INSERT INTO users (username, name, email, password_hash, role, status, preferred_language, preferred_theme)
        VALUES (%s, %s, %s, %s, %s, 'ACTIVE', 'en', 'dark')
    """, (username, name, email, pwd_hash, role))

    token = create_token(last_id, role, username)
    safe_user = {
        'user_id': last_id,
        'username': username,
        'name': name,
        'email': email,
        'role': role,
        'preferred_language': 'en',
        'preferred_theme': 'dark'
    }

    resp = make_response(jsonify({
        'success': True,
        'message': 'Account created successfully.',
        'token': token,
        'user': safe_user
    }), 201)
    resp.set_cookie('plantiq_token', token, max_age=86400, httponly=False, samesite='Lax')
    return resp

@auth_bp.route('/logout', methods=['POST'])
def logout():
    resp = make_response(jsonify({'success': True, 'message': 'Logged out successfully.'}))
    resp.delete_cookie('plantiq_token')
    return resp

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user():
    user = query_db("""
        SELECT user_id, username, name, email, role, phone, status, preferred_language, preferred_theme, avatar_url, last_login_at, created_at
        FROM users WHERE user_id = %s
    """, (g.current_user['user_id'],), one=True)
    return jsonify({'success': True, 'user': user})

@auth_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    lang = data.get('preferred_language', 'en')
    theme = data.get('preferred_theme', 'dark')

    if not name or not email:
        return jsonify({'success': False, 'error': 'Name and Email are required.'}), 400

    execute_db("""
        UPDATE users 
        SET name = %s, email = %s, phone = %s, preferred_language = %s, preferred_theme = %s
        WHERE user_id = %s
    """, (name, email, phone, lang, theme, g.current_user['user_id']))

    return jsonify({'success': True, 'message': 'Profile updated successfully.'})

@auth_bp.route('/password', methods=['PUT'])
@token_required
def change_password():
    data = request.get_json() or {}
    current_pwd = data.get('current_password', '')
    new_pwd = data.get('new_password', '')

    if not current_pwd or not new_pwd:
        return jsonify({'success': False, 'error': 'Current and new password are required.'}), 400

    user = query_db("SELECT password_hash FROM users WHERE user_id = %s", (g.current_user['user_id'],), one=True)
    if not user or not check_password_hash(user['password_hash'], current_pwd):
        return jsonify({'success': False, 'error': 'Current password is incorrect.'}), 400

    new_hash = generate_password_hash(new_pwd)
    execute_db("UPDATE users SET password_hash = %s WHERE user_id = %s", (new_hash, g.current_user['user_id']))

    log_audit_event('PASSWORD_CHANGED', 'USER', g.current_user['user_id'], {'note': 'User updated password'})
    return jsonify({'success': True, 'message': 'Password changed successfully.'})
