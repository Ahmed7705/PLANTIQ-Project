import json
from flask import Blueprint, request, jsonify, g
from werkzeug.security import generate_password_hash
from backend.db import query_db, execute_db, ensure_extended_user_columns
from backend.auth_utils import admin_required, persona_required, log_audit_event, PERSONA_DEFAULTS, resolve_user_persona

admin_bp = Blueprint('admin_bp', __name__)

@admin_bp.route('/stats', methods=['GET'])
@persona_required('system_director')
def get_admin_stats():
    """Returns high-level enterprise system overview for Admin Dashboard."""
    # User counts
    users_stat = query_db("""
        SELECT COUNT(*) as total_users,
               SUM(CASE WHEN status = 'ACTIVE' THEN 1 ELSE 0 END) as active_users
        FROM users
    """, one=True)

    # Device counts
    devices_stat = query_db("""
        SELECT COUNT(*) as total_devices,
               SUM(CASE WHEN status = 'ONLINE' THEN 1 ELSE 0 END) as online_devices,
               SUM(CASE WHEN status = 'OFFLINE' THEN 1 ELSE 0 END) as offline_devices,
               SUM(CASE WHEN status = 'WARNING' THEN 1 ELSE 0 END) as warning_devices
        FROM devices
    """, one=True)

    # Sensors count
    sensors_count = query_db("SELECT COUNT(*) as total_sensors FROM sensors", one=True)

    # Alerts count
    alerts_stat = query_db("""
        SELECT COUNT(*) as active_alerts,
               SUM(CASE WHEN severity = 'CRITICAL' THEN 1 ELSE 0 END) as critical_alerts
        FROM alerts WHERE status = 'ACTIVE'
    """, one=True)

    # Detections counts
    pest_count = query_db("SELECT COUNT(*) as count FROM pest_detections", one=True)
    health_count = query_db("SELECT COUNT(*) as count FROM plant_health", one=True)

    # Recent Audit Log Entries
    recent_activity = query_db("""
        SELECT log_id, username, role, action, entity_type, entity_id, created_at
        FROM audit_logs
        ORDER BY created_at DESC
        LIMIT 6
    """)

    return jsonify({
        'success': True,
        'stats': {
            'total_users': users_stat['total_users'],
            'active_users': users_stat['active_users'],
            'total_devices': devices_stat['total_devices'],
            'online_devices': devices_stat['online_devices'],
            'offline_devices': devices_stat['offline_devices'],
            'warning_devices': devices_stat['warning_devices'],
            'total_sensors': sensors_count['total_sensors'],
            'active_alerts': alerts_stat['active_alerts'],
            'critical_alerts': alerts_stat['critical_alerts'],
            'pest_detections_count': pest_count['count'],
            'plant_health_count': health_count['count'],
            'recent_activity': recent_activity
        }
    })

# ----------------- USERS CRUD -----------------

@admin_bp.route('/users', methods=['GET'])
@persona_required('system_director')
def list_users():
    """Lists all users with role/status filters, search, and pagination."""
    ensure_extended_user_columns()
    role = request.args.get('role', 'ALL').upper()
    status = request.args.get('status', 'ALL').upper()
    search = request.args.get('search', '').strip()
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 15))
    offset = (page - 1) * limit

    query = "SELECT user_id, username, university_id, name, email, role, job_title, phone, status, preferred_language, last_login_at, created_at FROM users WHERE 1=1"
    args = []

    if role != 'ALL':
        query += " AND role = %s"
        args.append(role)
    if status != 'ALL':
        query += " AND status = %s"
        args.append(status)
    if search:
        query += " AND (name LIKE %s OR username LIKE %s OR email LIKE %s OR university_id LIKE %s)"
        args.extend([f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%"])

    query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
    args.extend([limit, offset])

    users = query_db(query, tuple(args))
    for u in users:
        u['persona'] = resolve_user_persona(u.get('role'), u.get('job_title'))
    total_row = query_db("SELECT COUNT(*) as total FROM users", one=True)

    return jsonify({
        'success': True,
        'users': users,
        'total': total_row['total'],
        'page': page,
        'limit': limit
    })

@admin_bp.route('/users', methods=['POST'])
@persona_required('system_director')
def create_user():
    """Admin creates a new user."""
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    university_id = data.get('university_id', '').strip() or None
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    persona = (data.get('persona') or '').strip()
    if persona in PERSONA_DEFAULTS:
        role, default_title = PERSONA_DEFAULTS[persona]
        job_title = (data.get('job_title') or default_title).strip()
    else:
        role = data.get('role', 'USER').upper()
        job_title = data.get('job_title', '').strip() or PERSONA_DEFAULTS['system_director' if role == 'ADMIN' else 'field_farmer'][1]
    status = data.get('status', 'ACTIVE').upper()
    phone = data.get('phone', '').strip()

    if not username or not name or not email or not password:
        return jsonify({'success': False, 'error': 'Username, name, email, and password are required.'}), 400

    existing = query_db("SELECT user_id FROM users WHERE username = %s OR email = %s", (username, email), one=True)
    if existing:
        return jsonify({'success': False, 'error': 'Username or Email is already in use.'}), 409

    pwd_hash = generate_password_hash(password)
    last_id, _ = execute_db("""
        INSERT INTO users (username, university_id, name, email, password_hash, role, job_title, status, phone)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (username, university_id, name, email, pwd_hash, role, job_title, status, phone))

    log_audit_event('USER_CREATED', 'USER', last_id, {'username': username, 'role': role})
    return jsonify({'success': True, 'message': 'User created successfully.', 'user_id': last_id}), 201

@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@persona_required('system_director')
def update_user(user_id):
    """Admin updates user details, role, or status."""
    data = request.get_json() or {}
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    university_id = data.get('university_id', '').strip() or None
    persona = (data.get('persona') or '').strip()
    if persona in PERSONA_DEFAULTS:
        role, default_title = PERSONA_DEFAULTS[persona]
        job_title = (data.get('job_title') or default_title).strip()
    else:
        role = data.get('role', 'USER').upper()
        job_title = data.get('job_title', '').strip() or PERSONA_DEFAULTS['system_director' if role == 'ADMIN' else 'field_farmer'][1]
    status = data.get('status', 'ACTIVE').upper()
    phone = data.get('phone', '').strip()
    new_pwd = data.get('password')

    if not name or not email:
        return jsonify({'success': False, 'error': 'Name and Email are required.'}), 400

    if new_pwd:
        pwd_hash = generate_password_hash(new_pwd)
        execute_db("""
            UPDATE users SET name = %s, email = %s, university_id = %s, role = %s, job_title = %s, status = %s, phone = %s, password_hash = %s
            WHERE user_id = %s
        """, (name, email, university_id, role, job_title, status, phone, pwd_hash, user_id))
    else:
        execute_db("""
            UPDATE users SET name = %s, email = %s, university_id = %s, role = %s, job_title = %s, status = %s, phone = %s
            WHERE user_id = %s
        """, (name, email, university_id, role, job_title, status, phone, user_id))

    log_audit_event('USER_UPDATED', 'USER', user_id, {'role': role, 'status': status})
    return jsonify({'success': True, 'message': 'User updated successfully.'})

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@persona_required('system_director')
def delete_user(user_id):
    """Admin deletes user with confirmation."""
    if user_id == g.current_user['user_id']:
        return jsonify({'success': False, 'error': 'Cannot delete your own administrator account.'}), 400

    execute_db("DELETE FROM users WHERE user_id = %s", (user_id,))
    log_audit_event('USER_DELETED', 'USER', user_id)
    return jsonify({'success': True, 'message': 'User deleted successfully.'})

# ----------------- DEVICES CRUD -----------------

@admin_bp.route('/devices', methods=['GET'])
@persona_required('system_director', 'iot_engineer')
def admin_list_devices():
    """Admin device registry list."""
    rows = query_db("""
        SELECT d.*, z.zone_name, u.username as owner_username,
               COUNT(s.sensor_id) as sensors_count
        FROM devices d
        LEFT JOIN zones z ON d.zone_id = z.zone_id
        LEFT JOIN users u ON d.user_id = u.user_id
        LEFT JOIN sensors s ON d.device_id = s.device_id
        GROUP BY d.device_id, z.zone_name, u.username
        ORDER BY d.device_id ASC
    """)
    return jsonify({'success': True, 'devices': rows})

@admin_bp.route('/devices', methods=['POST'])
@persona_required('system_director', 'iot_engineer')
def admin_create_device():
    """Registers a new agricultural hardware node with pairing password and QR code."""
    data = request.get_json(silent=True) or {}
    device_id = (data.get('device_id') or '').strip().upper()
    device_name = (data.get('device_name') or '').strip()
    zone_id = data.get('zone_id') or 1
    mcu = (data.get('microcontroller_type') or 'ESP32-S3 Edge AI + Sensors').strip()
    fw = (data.get('firmware_version') or 'v2.1.0').strip()
    pair_pwd = (data.get('pairing_password') or 'PIQ-2026').strip()
    is_sim = 1 if data.get('is_simulated') else 0

    if not device_id or not device_name:
        return jsonify({'success': False, 'error': 'Device ID and Name are required.', 'error_ar': 'الرقم التسلسلي واسم الجهاز مطلوبان.'}), 400

    if len(pair_pwd) < 4:
        return jsonify({'success': False, 'error': 'Pairing password must be at least 4 characters.', 'error_ar': 'يجب ألا تقل كلمة مرور الربط عن 4 خانات.'}), 400

    existing = query_db("SELECT device_id FROM devices WHERE UPPER(device_id) = %s", (device_id,), one=True)
    if existing:
        return jsonify({'success': False, 'error': 'Device ID already exists.', 'error_ar': f'الرقم التسلسلي {device_id} مسجل مسبقاً.'}), 409

    uid = g.current_user['user_id']
    pwd_hash = generate_password_hash(pair_pwd)
    execute_db("""
        INSERT INTO devices (
            device_id, device_name, zone_id, user_id, microcontroller_type,
            firmware_version, pairing_password_hash, qr_pairing_code, is_simulated, installed_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE)
    """, (device_id, device_name, zone_id, uid, mcu, fw, pwd_hash, f"PLANTIQ:{device_id}", is_sim))

    execute_db("INSERT IGNORE INTO user_devices (user_id, device_id) VALUES (%s, %s)", (uid, device_id))

    log_audit_event('DEVICE_REGISTERED', 'DEVICE', device_id, {'name': device_name})
    return jsonify({'success': True, 'message': 'Device registered successfully.', 'device_id': device_id}), 201

@admin_bp.route('/devices/<device_id>', methods=['PUT'])
@persona_required('system_director', 'iot_engineer')
def admin_update_device(device_id):
    """Updates device zone, status, firmware."""
    data = request.get_json() or {}
    name = data.get('device_name')
    zone_id = data.get('zone_id')
    status = data.get('status')
    fw = data.get('firmware_version')
    is_sim = 1 if data.get('is_simulated') else 0

    execute_db("""
        UPDATE devices 
        SET device_name = %s, zone_id = %s, status = %s, firmware_version = %s, is_simulated = %s
        WHERE device_id = %s
    """, (name, zone_id, status, fw, is_sim, device_id))

    log_audit_event('DEVICE_UPDATED', 'DEVICE', device_id, {'status': status})
    return jsonify({'success': True, 'message': 'Device updated successfully.'})

@admin_bp.route('/devices/<device_id>', methods=['DELETE'])
@persona_required('system_director', 'iot_engineer')
def admin_delete_device(device_id):
    """Deletes device node with confirmation."""
    execute_db("DELETE FROM devices WHERE device_id = %s", (device_id,))
    log_audit_event('DEVICE_DELETED', 'DEVICE', device_id)
    return jsonify({'success': True, 'message': 'Device deleted successfully.'})

# ----------------- SENSORS CRUD -----------------

@admin_bp.route('/sensors', methods=['GET'])
@persona_required('iot_engineer')
def admin_list_sensors():
    """Lists all sensors with calibration thresholds."""
    rows = query_db("""
        SELECT s.*, d.device_name, z.zone_name
        FROM sensors s
        JOIN devices d ON s.device_id = d.device_id
        LEFT JOIN zones z ON d.zone_id = z.zone_id
        ORDER BY s.device_id ASC, s.sensor_type ASC
    """)
    return jsonify({'success': True, 'sensors': rows})

@admin_bp.route('/sensors/<int:sensor_id>', methods=['PUT'])
@persona_required('iot_engineer')
def admin_update_sensor(sensor_id):
    """Calibrate offset and warning thresholds."""
    data = request.get_json() or {}
    offset = float(data.get('calibration_offset', 0.0))
    min_thresh = float(data.get('warning_threshold_min', 0.0))
    max_thresh = float(data.get('warning_threshold_max', 100.0))
    status = data.get('status', 'OPERATIONAL')

    execute_db("""
        UPDATE sensors 
        SET calibration_offset = %s, warning_threshold_min = %s, warning_threshold_max = %s, status = %s
        WHERE sensor_id = %s
    """, (offset, min_thresh, max_thresh, status, sensor_id))

    log_audit_event('SENSOR_CALIBRATED', 'SENSOR', sensor_id, {'offset': offset})
    return jsonify({'success': True, 'message': 'Sensor calibration updated.'})

@admin_bp.route('/sensors', methods=['POST'])
@persona_required('iot_engineer')
def admin_create_sensor():
    """Adds a new sensor attached to a device node."""
    data = request.get_json() or {}
    device_id = data.get('device_id', '').strip()
    sensor_type = data.get('sensor_type', 'SOIL_MOISTURE')
    sensor_name = data.get('sensor_name', '').strip()
    pin = data.get('pin_assignment', 'A0')
    offset = float(data.get('calibration_offset', 0.0))
    min_thresh = float(data.get('warning_threshold_min', 0.0))
    max_thresh = float(data.get('warning_threshold_max', 100.0))

    if not device_id or not sensor_name:
        return jsonify({'success': False, 'error': 'Device ID and Sensor Name are required.'}), 400

    last_id, _ = execute_db("""
        INSERT INTO sensors (device_id, sensor_type, sensor_name, pin_assignment, calibration_offset, warning_threshold_min, warning_threshold_max, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'OPERATIONAL')
    """, (device_id, sensor_type, sensor_name, pin, offset, min_thresh, max_thresh))

    log_audit_event('SENSOR_CREATED', 'SENSOR', last_id, {'device_id': device_id, 'name': sensor_name})
    return jsonify({'success': True, 'message': 'Sensor registered successfully.', 'sensor_id': last_id}), 201

@admin_bp.route('/sensors/<int:sensor_id>', methods=['DELETE'])
@persona_required('iot_engineer')
def admin_delete_sensor(sensor_id):
    """Deletes a sensor record from MySQL with audit logging."""
    execute_db("DELETE FROM sensors WHERE sensor_id = %s", (sensor_id,))
    log_audit_event('SENSOR_DELETED', 'SENSOR', sensor_id)
    return jsonify({'success': True, 'message': 'Sensor deleted successfully.'})

# ----------------- PLANTS & CROPS CRUD -----------------

@admin_bp.route('/plants', methods=['GET'])
@persona_required('system_director', 'plant_protection')
def admin_list_plants():
    """Lists crops agronomic parameters and zones."""
    crops = query_db("SELECT * FROM crops ORDER BY crop_name ASC")
    zones = query_db("SELECT * FROM zones ORDER BY zone_name ASC")
    return jsonify({'success': True, 'crops': crops, 'zones': zones})

@admin_bp.route('/plants', methods=['POST'])
@persona_required('system_director')
def admin_create_crop():
    """Adds a new crop agronomic profile."""
    data = request.get_json() or {}
    name = data.get('crop_name')
    sci = data.get('scientific_name')
    m_min = float(data.get('optimal_moisture_min', 40.0))
    m_max = float(data.get('optimal_moisture_max', 70.0))
    t_min = float(data.get('optimal_temp_min', 20.0))
    t_max = float(data.get('optimal_temp_max', 30.0))
    n = float(data.get('target_nitrogen', 70.0))
    p = float(data.get('target_phosphorus', 50.0))
    k = float(data.get('target_potassium', 80.0))

    last_id, _ = execute_db("""
        INSERT INTO crops (crop_name, scientific_name, optimal_moisture_min, optimal_moisture_max, optimal_temp_min, optimal_temp_max, target_nitrogen, target_phosphorus, target_potassium)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (name, sci, m_min, m_max, t_min, t_max, n, p, k))

    log_audit_event('CROP_CREATED', 'CROP', last_id, {'name': name})
    return jsonify({'success': True, 'message': 'Crop profile added.', 'crop_id': last_id}), 201

@admin_bp.route('/plants/<int:crop_id>', methods=['DELETE'])
@persona_required('system_director')
def admin_delete_crop(crop_id):
    """Deletes crop profile with confirmation."""
    execute_db("DELETE FROM crops WHERE crop_id = %s", (crop_id,))
    log_audit_event('CROP_DELETED', 'CROP', crop_id)
    return jsonify({'success': True, 'message': 'Crop profile removed.'})

# ----------------- AUDIT LOGS -----------------

@admin_bp.route('/logs', methods=['GET'])
@persona_required('system_director')
def admin_get_audit_logs():
    """Returns tamper-evident audit logs with filtering and pagination."""
    action = request.args.get('action', 'ALL')
    search = request.args.get('search', '').strip()
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    offset = (page - 1) * limit

    query = "SELECT * FROM audit_logs WHERE 1=1"
    args = []

    if action != 'ALL':
        query += " AND action = %s"
        args.append(action)

    if search:
        query += " AND (username LIKE %s OR entity_type LIKE %s OR entity_id LIKE %s)"
        args.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

    query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
    args.extend([limit, offset])

    logs = query_db(query, tuple(args))
    total_row = query_db("SELECT COUNT(*) as total FROM audit_logs", one=True)

    return jsonify({
        'success': True,
        'logs': logs,
        'total': total_row['total'],
        'page': page,
        'limit': limit
    })

# ----------------- SYSTEM SETTINGS -----------------

@admin_bp.route('/settings', methods=['GET'])
@persona_required('system_director', 'iot_engineer')
def admin_get_settings():
    """Returns runtime configuration parameters."""
    rows = query_db("""
        SELECT * FROM system_settings
        WHERE setting_key NOT IN ('gemini_runtime_key', 'iot_hardware_api_key', 'resend_runtime_key')
        ORDER BY setting_group ASC, setting_key ASC
    """)
    return jsonify({'success': True, 'settings': rows})

@admin_bp.route('/settings', methods=['PUT'])
@persona_required('system_director', 'iot_engineer')
def admin_update_settings():
    """Updates runtime configuration (e.g. Master Demo Mode switch)."""
    data = request.get_json() or {}
    secret_keys = {'gemini_runtime_key', 'iot_hardware_api_key', 'resend_runtime_key'}
    sanitized_log = {k: ('***' if k in secret_keys else v) for k, v in data.items()}
    for key, val in data.items():
        execute_db("""
            INSERT INTO system_settings (setting_key, setting_value)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE setting_value = %s
        """, (key, str(val), str(val)))

    log_audit_event('SETTINGS_UPDATED', 'SYSTEM', details=sanitized_log)
    return jsonify({'success': True, 'message': 'System settings saved.'})
