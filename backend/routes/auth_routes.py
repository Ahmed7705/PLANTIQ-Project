import json
import random
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, g, make_response
from werkzeug.security import generate_password_hash, check_password_hash
from backend.db import query_db, execute_db, ensure_extended_user_columns
from backend.auth_utils import create_token, token_required, log_audit_event, get_user_paired_devices, resolve_user_persona
from backend.services.email_service import EmailService

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    identifier = data.get('username') or data.get('email')
    password = data.get('password')

    if not identifier or not password:
        return jsonify({'success': False, 'error': 'Username/Email and password are required.'}), 400

    ensure_extended_user_columns()
    user = query_db("""
        SELECT user_id, username, university_id, name, email, password_hash, role, job_title, phone, status, preferred_language, preferred_theme, avatar_url, is_verified
        FROM users 
        WHERE username = %s OR email = %s OR university_id = %s
        ORDER BY (username = %s OR email = %s) DESC, CASE WHEN role = 'USER' THEN 0 ELSE 1 END
        LIMIT 1
    """, (identifier, identifier, identifier, identifier, identifier), one=True)

    if not user:
        return jsonify({'success': False, 'error': 'Invalid credentials. User not found.'}), 401

    if user['status'] != 'ACTIVE':
        return jsonify({'success': False, 'error': f'Account is {user["status"].lower()}. Contact administrator.'}), 403

    if not check_password_hash(user['password_hash'], password):
        return jsonify({'success': False, 'error': 'Invalid credentials. Incorrect password.'}), 401

    # Check email verification
    if user.get('is_verified') == 0:
        return jsonify({
            'success': False,
            'requires_verification': True,
            'email': user['email'],
            'error': 'Please verify your email address before logging in.'
        }), 403

    # Update last login
    execute_db("UPDATE users SET last_login_at = NOW() WHERE user_id = %s", (user['user_id'],))

    token = create_token(user['user_id'], user['role'], user['username'])
    paired_ids = get_user_paired_devices(user['user_id'])

    # Strip password hash before returning
    safe_user = {
        'user_id': user['user_id'],
        'username': user['username'],
        'university_id': user.get('university_id') or '',
        'name': user['name'],
        'email': user['email'],
        'phone': user.get('phone') or '',
        'role': user['role'],
        'job_title': user.get('job_title') or '',
        'persona': resolve_user_persona(user['role'], user.get('job_title')),
        'preferred_language': user['preferred_language'],
        'preferred_theme': user['preferred_theme'],
        'avatar_url': user['avatar_url'],
        'paired_devices': paired_ids,
        'has_paired_device': len(paired_ids) > 0
    }

    resp = make_response(jsonify({
        'success': True,
        'message': 'Login successful.',
        'token': token,
        'user': safe_user
    }))
    resp.set_cookie('plantiq_token', token, max_age=86400, httponly=False, samesite='Lax')
    return resp

import re

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    raw_title = (data.get('job_title') or '').strip()
    pref_lang = (data.get('preferred_language') or 'en').strip().lower()
    if pref_lang not in ('ar', 'en'):
        pref_lang = 'en'
    role = 'USER'

    allowed_self_titles = {
        'مزارع الحقل': 'مزارع الحقل',
        'field farmer': 'مزارع الحقل',
        'استشاري وقاية النبات': 'استشاري وقاية النبات',
        'استشارية وقاية النبات': 'استشارية وقاية النبات',
        'استشاري / استشارية وقاية النبات': 'استشاري وقاية النبات',
        'plant protection specialist': 'استشاري وقاية النبات',
        'plant protection consultant': 'استشاري وقاية النبات',
        'خبير زراعي': 'استشاري وقاية النبات',
        'agronomist': 'استشاري وقاية النبات',
    }
    job_title = allowed_self_titles.get(raw_title.lower(), allowed_self_titles.get(raw_title, 'مزارع الحقل'))

    if not username or not name or not email or not password:
        return jsonify({'success': False, 'error': 'All fields are required.'}), 400

    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        return jsonify({'success': False, 'error': 'Please enter a valid email address (e.g. name@example.com).'}), 400

    # Check if username or email exists
    existing = query_db("SELECT user_id FROM users WHERE username = %s OR email = %s", (username, email), one=True)
    if existing:
        return jsonify({
            'success': False,
            'error': 'Username or Email is already registered.',
            'error_ar': 'اسم المستخدم أو البريد الإلكتروني مسجل مسبقاً.'
        }), 409

    pwd_hash = generate_password_hash(password)

    last_id, _ = execute_db("""
        INSERT INTO users (username, name, email, password_hash, role, job_title, status, preferred_language, preferred_theme, is_verified, verification_code, verification_expires_at, last_login_at)
        VALUES (%s, %s, %s, %s, %s, %s, 'ACTIVE', %s, 'light', 1, NULL, NULL, NOW())
    """, (username, name, email, pwd_hash, role, job_title, pref_lang))

    log_audit_event('USER_REGISTERED', 'USER', last_id, {'email': email, 'auto_verified': True})

    token = create_token(last_id, role, username)
    paired_ids = get_user_paired_devices(last_id)
    safe_user = {
        'user_id': last_id,
        'username': username,
        'university_id': '',
        'name': name,
        'email': email,
        'phone': '',
        'role': role,
        'job_title': job_title,
        'persona': resolve_user_persona(role, job_title),
        'preferred_language': pref_lang,
        'preferred_theme': 'light',
        'avatar_url': None,
        'paired_devices': paired_ids,
        'has_paired_device': len(paired_ids) > 0
    }

    resp = make_response(jsonify({
        'success': True,
        'requires_verification': False,
        'email': email,
        'message': 'Account created successfully! Please pair your PlantIQ device to get started.',
        'message_ar': 'تم إنشاء الحساب بنجاح! يرجى ربط جهاز PlantIQ للمتابعة.',
        'token': token,
        'user': safe_user
    }), 201)
    resp.set_cookie('plantiq_token', token, max_age=86400, httponly=False, samesite='Lax')
    return resp

@auth_bp.route('/verify-email', methods=['POST'])
def verify_email():
    """Verifies user's 6-digit email OTP and activates their account."""
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    code = data.get('code', '').strip()

    if not email or not code:
        return jsonify({'success': False, 'error': 'Email and verification code are required.'}), 400

    user = query_db("""
        SELECT user_id, username, university_id, name, email, role, job_title, preferred_language, preferred_theme, avatar_url, verification_code, verification_expires_at
        FROM users
        WHERE email = %s
    """, (email,), one=True)

    if not user:
        return jsonify({'success': False, 'error': 'Account not found.'}), 404

    if user.get('verification_code') != code:
        return jsonify({'success': False, 'error': 'Invalid verification code.'}), 400

    if user.get('verification_expires_at') and user['verification_expires_at'] < datetime.now():
        return jsonify({'success': False, 'error': 'Verification code has expired. Please request a new one.'}), 400

    # Mark user as verified
    execute_db("""
        UPDATE users 
        SET is_verified = 1, verification_code = NULL, verification_expires_at = NULL, last_login_at = NOW()
        WHERE user_id = %s
    """, (user['user_id'],))

    log_audit_event('EMAIL_VERIFIED', 'USER', user['user_id'], {'email': email})

    # Send arranged, beautiful, concise Welcome Email upon successful verification
    try:
        EmailService.send_welcome_email(user['email'], user.get('name') or user.get('username'))
    except Exception as em_err:
        print(f"[Auth] Welcome email dispatch error: {em_err}")

    token = create_token(user['user_id'], user['role'], user['username'])
    paired_ids = get_user_paired_devices(user['user_id'])
    safe_user = {
        'user_id': user['user_id'],
        'username': user['username'],
        'university_id': user.get('university_id') or '',
        'name': user['name'],
        'email': user['email'],
        'phone': user.get('phone') or '',
        'role': user['role'],
        'job_title': user.get('job_title') or '',
        'persona': resolve_user_persona(user['role'], user.get('job_title')),
        'preferred_language': user['preferred_language'],
        'preferred_theme': user['preferred_theme'],
        'avatar_url': user['avatar_url'],
        'paired_devices': paired_ids,
        'has_paired_device': len(paired_ids) > 0
    }

    resp = make_response(jsonify({
        'success': True,
        'message': 'Email verified successfully! Welcome to PlantIQ.',
        'token': token,
        'user': safe_user
    }))
    resp.set_cookie('plantiq_token', token, max_age=86400, httponly=False, samesite='Lax')
    return resp

@auth_bp.route('/resend-verification', methods=['POST'])
def resend_verification():
    """Generates a fresh 6-digit verification code and emails it."""
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    if not email:
        return jsonify({'success': False, 'error': 'Email is required.'}), 400

    user = query_db("SELECT user_id, username, name, is_verified FROM users WHERE email = %s", (email,), one=True)
    if not user:
        return jsonify({'success': False, 'error': 'User not found.'}), 404

    if user.get('is_verified') == 1:
        return jsonify({'success': False, 'error': 'Account is already verified. Please log in.'}), 400

    otp_code = f"{random.randint(100000, 999999)}"
    execute_db("""
        UPDATE users 
        SET verification_code = %s, verification_expires_at = NOW() + INTERVAL 15 MINUTE
        WHERE user_id = %s
    """, (otp_code, user['user_id']))

    email_res = EmailService.send_verification_email(email, user.get('name') or user['username'], otp_code)
    if not email_res.get('success'):
        return jsonify({'success': False, 'error': 'Failed to send verification email. Please try again later.'}), 502
    return jsonify({'success': True, 'message': 'New verification code sent to your email.'})

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Generates password reset OTP code and sends it via email."""
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    if not email:
        return jsonify({'success': False, 'error': 'Email is required.'}), 400

    user = query_db("SELECT user_id, username FROM users WHERE email = %s", (email,), one=True)
    if not user:
        # Security best practice: don't reveal email non-existence, but confirm request
        return jsonify({'success': True, 'message': 'If this email is registered, a password reset code has been sent.'})

    reset_code = f"{random.randint(100000, 999999)}"
    execute_db("""
        UPDATE users 
        SET reset_code = %s, reset_expires_at = NOW() + INTERVAL 15 MINUTE
        WHERE user_id = %s
    """, (reset_code, user['user_id']))

    EmailService.send_password_reset_email(email, user['username'], reset_code)
    log_audit_event('PASSWORD_RESET_REQUESTED', 'USER', user['user_id'], {'email': email})

    return jsonify({'success': True, 'message': 'Password reset code has been sent to your email.'})

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Verifies reset OTP code and updates user password."""
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    code = data.get('code', '').strip()
    new_password = data.get('new_password', '')

    if not email or not code or not new_password:
        return jsonify({'success': False, 'error': 'Email, code, and new password are required.'}), 400

    if len(new_password) < 6:
        return jsonify({'success': False, 'error': 'Password must be at least 6 characters long.'}), 400

    user = query_db("""
        SELECT user_id, reset_code, reset_expires_at 
        FROM users 
        WHERE email = %s
    """, (email,), one=True)

    if not user or user.get('reset_code') != code:
        return jsonify({'success': False, 'error': 'Invalid reset code or email.'}), 400

    if user.get('reset_expires_at') and user['reset_expires_at'] < datetime.now():
        return jsonify({'success': False, 'error': 'Reset code has expired. Please request a new one.'}), 400

    new_hash = generate_password_hash(new_password)
    execute_db("""
        UPDATE users 
        SET password_hash = %s, reset_code = NULL, reset_expires_at = NULL
        WHERE user_id = %s
    """, (new_hash, user['user_id']))

    log_audit_event('PASSWORD_RESET_COMPLETED', 'USER', user['user_id'])
    return jsonify({'success': True, 'message': 'Password has been reset successfully. You can now log in.'})

@auth_bp.route('/logout', methods=['POST'])
def logout():
    resp = make_response(jsonify({'success': True, 'message': 'Logged out successfully.'}))
    resp.delete_cookie('plantiq_token')
    return resp

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user():
    user = query_db("""
        SELECT user_id, username, university_id, name, email, role, job_title, phone, status, preferred_language, preferred_theme, avatar_url, last_login_at, created_at
        FROM users WHERE user_id = %s
    """, (g.current_user['user_id'],), one=True)
    if user:
        paired_ids = get_user_paired_devices(user['user_id'])
        user['paired_devices'] = paired_ids
        user['has_paired_device'] = len(paired_ids) > 0
        user['persona'] = resolve_user_persona(user.get('role'), user.get('job_title'))
    return jsonify({'success': True, 'user': user})

@auth_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile():
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    lang = data.get('preferred_language', 'en')
    theme = data.get('preferred_theme', 'light')

    if not name:
        return jsonify({'success': False, 'error': 'Name is required.'}), 400

    # Email and username are permanent account identifiers and cannot be altered by users
    execute_db("""
        UPDATE users 
        SET name = %s, phone = %s, preferred_language = %s, preferred_theme = %s
        WHERE user_id = %s
    """, (name, phone if phone else None, lang, theme, g.current_user['user_id']))

    updated_user = query_db("""
        SELECT user_id, username, university_id, name, email, role, job_title, phone, preferred_language, preferred_theme, avatar_url
        FROM users WHERE user_id = %s
    """, (g.current_user['user_id'],), one=True)
    if updated_user:
        updated_user['persona'] = resolve_user_persona(updated_user.get('role'), updated_user.get('job_title'))

    log_audit_event('PROFILE_UPDATED', 'USER', g.current_user['user_id'], details=json.dumps({'name': name, 'phone': phone}))

    return jsonify({
        'success': True,
        'message': 'Profile updated successfully.',
        'user': updated_user
    })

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
