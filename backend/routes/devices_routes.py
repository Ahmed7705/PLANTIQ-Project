import json
from flask import Blueprint, request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from backend.db import query_db, execute_db
from backend.auth_utils import token_required, admin_required, log_audit_event
from backend.hardware.bridge import HardwareBridge

devices_bp = Blueprint('devices_bp', __name__)


def _extract_serial_from_input(raw_code: str) -> str:
    """Supports raw serial ('PIQ-2026-001'), QR URI ('PLANTIQ:PIQ-2026-001'), or JSON QR payload."""
    val = (raw_code or '').strip()
    if not val:
        return ''
    if val.startswith('{'):
        try:
            obj = json.loads(val)
            return str(obj.get('device_id') or obj.get('serial') or '').strip()
        except Exception:
            pass
    if val.upper().startswith('PLANTIQ:'):
        parts = val.split(':')
        if len(parts) >= 2:
            return parts[1].strip()
    return val


@devices_bp.route('', methods=['GET'])
@token_required
def list_devices():
    """Lists devices paired with the current user (or all devices for ADMIN)."""
    uid = g.current_user['user_id']
    role = g.current_user.get('role', 'USER')
    if role == 'ADMIN':
        rows = query_db("""
            SELECT d.device_id, d.device_name, d.zone_id, z.zone_name, z.crop_type,
                   d.microcontroller_type, d.firmware_version, d.qr_pairing_code,
                   d.ip_address, d.status, d.is_simulated, d.battery_level, d.solar_charging,
                   d.signal_rssi, d.last_heartbeat_at, d.installed_at,
                   COUNT(s.sensor_id) as sensors_count
            FROM devices d
            LEFT JOIN zones z ON d.zone_id = z.zone_id
            LEFT JOIN sensors s ON d.device_id = s.device_id
            GROUP BY d.device_id
            ORDER BY d.device_id ASC
        """)
    else:
        rows = query_db("""
            SELECT d.device_id, d.device_name, d.zone_id, z.zone_name, z.crop_type,
                   d.microcontroller_type, d.firmware_version, d.qr_pairing_code,
                   d.ip_address, d.status, d.is_simulated, d.battery_level, d.solar_charging,
                   d.signal_rssi, d.last_heartbeat_at, d.installed_at,
                   COUNT(s.sensor_id) as sensors_count
            FROM devices d
            INNER JOIN user_devices ud ON d.device_id = ud.device_id AND ud.user_id = %s
            LEFT JOIN zones z ON d.zone_id = z.zone_id
            LEFT JOIN sensors s ON d.device_id = s.device_id
            GROUP BY d.device_id
            ORDER BY d.device_id ASC
        """, (uid,))
    return jsonify({
        'success': True,
        'devices': rows,
        'requires_device_pairing': (role != 'ADMIN' and len(rows) == 0)
    })


@devices_bp.route('/pair', methods=['POST'])
@token_required
def pair_device_to_user():
    """
    Pairs a physical PlantIQ device to the logged-in user's account
    using Serial Number (or scanned Barcode/QR) + Device Pairing Password.
    """
    data = request.get_json(silent=True) or {}
    raw_serial = data.get('serial_number') or data.get('device_id') or data.get('qr_code') or ''
    serial = _extract_serial_from_input(raw_serial).upper()
    password = (data.get('device_password') or data.get('password') or '').strip()

    if not serial or not password:
        return jsonify({
            'success': False,
            'error': 'Serial number and device password are required.',
            'error_ar': 'يرجى إدخال الرقم التسلسلي للجهاز وكلمة مرور الربط.'
        }), 400

    device = query_db("""
        SELECT device_id, device_name, pairing_password_hash, qr_pairing_code, status
        FROM devices
        WHERE UPPER(device_id) = %s OR UPPER(qr_pairing_code) = %s
        LIMIT 1
    """, (serial, raw_serial.strip().upper()), one=True)

    if not device:
        return jsonify({
            'success': False,
            'error': 'Invalid device serial number or barcode.',
            'error_ar': 'الرقم التسلسلي أو الباركود غير مسجل لأي جهاز فعلي.'
        }), 404

    stored_hash = device.get('pairing_password_hash')
    if not stored_hash or not check_password_hash(stored_hash, password):
        return jsonify({
            'success': False,
            'error': 'Incorrect device pairing password.',
            'error_ar': 'كلمة مرور الجهاز غير صحيحة.'
        }), 401

    uid = g.current_user['user_id']
    execute_db("""
        INSERT IGNORE INTO user_devices (user_id, device_id)
        VALUES (%s, %s)
    """, (uid, device['device_id']))

    log_audit_event('DEVICE_PAIRED', 'DEVICE', device['device_id'], {'user_id': uid})

    paired_rows = query_db("SELECT device_id FROM user_devices WHERE user_id = %s", (uid,))
    paired_ids = [r['device_id'] for r in paired_rows]

    return jsonify({
        'success': True,
        'message': 'Device paired successfully.',
        'message_ar': 'تم ربط الجهاز بحسابك بنجاح!',
        'device_id': device['device_id'],
        'device_name': device['device_name'],
        'paired_devices': paired_ids,
        'has_paired_device': True
    })


@devices_bp.route('/<device_id>/pairing-password', methods=['PUT'])
@token_required
def update_device_pairing_password(device_id):
    """Allows a paired user/admin to change the device pairing password so unauthorized users cannot pair."""
    uid = g.current_user['user_id']
    is_paired = query_db(
        "SELECT id FROM user_devices WHERE user_id = %s AND device_id = %s",
        (uid, device_id), one=True
    )
    if not is_paired and g.current_user.get('role') != 'ADMIN':
        return jsonify({'success': False, 'error': 'Access denied to this device.'}), 403

    data = request.get_json(silent=True) or {}
    current_pwd = (data.get('current_password') or '').strip()
    new_pwd = (data.get('new_password') or '').strip()

    if len(new_pwd) < 4:
        return jsonify({
            'success': False,
            'error': 'New device password must be at least 4 characters.',
            'error_ar': 'يجب ألا تقل كلمة مرور الجهاز الجديدة عن 4 خانات.'
        }), 400

    dev = query_db("SELECT pairing_password_hash FROM devices WHERE device_id = %s", (device_id,), one=True)
    if not dev:
        return jsonify({'success': False, 'error': 'Device not found.'}), 404

    if dev.get('pairing_password_hash') and current_pwd:
        if not check_password_hash(dev['pairing_password_hash'], current_pwd):
            return jsonify({
                'success': False,
                'error': 'Current device password is incorrect.',
                'error_ar': 'كلمة مرور الجهاز الحالية غير صحيحة.'
            }), 400
    elif dev.get('pairing_password_hash') and g.current_user.get('role') != 'ADMIN':
        return jsonify({
            'success': False,
            'error': 'Current device password is required.',
            'error_ar': 'يرجى إدخال كلمة مرور الجهاز الحالية.'
        }), 400

    new_hash = generate_password_hash(new_pwd)
    execute_db("UPDATE devices SET pairing_password_hash = %s WHERE device_id = %s", (new_hash, device_id))
    log_audit_event('DEVICE_PASSWORD_CHANGED', 'DEVICE', device_id, {'changed_by': uid})

    return jsonify({
        'success': True,
        'message': 'Device pairing password updated.',
        'message_ar': 'تم تحديث كلمة مرور ربط الجهاز بنجاح.'
    })


@devices_bp.route('/zones', methods=['GET'])
@token_required
def list_device_zones():
    """Returns all available farm zones for device assignment."""
    rows = query_db("SELECT zone_id, zone_name, crop_type FROM zones ORDER BY zone_id ASC")
    return jsonify({'success': True, 'zones': rows})


@devices_bp.route('', methods=['POST'])
@token_required
def create_device():
    """Registers a new agricultural hardware device for paired users and admins."""
    data = request.get_json(silent=True) or {}
    device_id = (data.get('device_id') or '').strip().upper()
    device_name = (data.get('device_name') or '').strip()
    zone_raw = data.get('zone_id')
    try:
        zone_id = int(zone_raw) if zone_raw not in (None, '', 'null') else 1
    except (TypeError, ValueError):
        zone_id = 1
    mcu = (data.get('microcontroller_type') or 'ESP32-S3 Edge AI + Sensors').strip()
    fw = (data.get('firmware_version') or 'v2.1.0').strip()
    pair_pwd = (data.get('pairing_password') or 'PIQ-2026').strip()
    is_sim = 1 if data.get('is_simulated') else 0
    solar = 1 if data.get('solar_charging', True) else 0
    try:
        battery = int(data.get('battery_level', 100))
    except (TypeError, ValueError):
        battery = 100

    if not device_id or not device_name:
        return jsonify({
            'success': False,
            'error': 'Device Serial Number and Name are required.',
            'error_ar': 'الرقم التسلسلي واسم الجهاز مطلوبان.'
        }), 400

    if len(pair_pwd) < 4:
        return jsonify({
            'success': False,
            'error': 'Pairing password must be at least 4 characters.',
            'error_ar': 'يجب ألا تقل كلمة مرور ربط الجهاز عن 4 خانات.'
        }), 400

    existing = query_db("SELECT device_id FROM devices WHERE UPPER(device_id) = %s", (device_id,), one=True)
    if existing:
        return jsonify({
            'success': False,
            'error': f'Device ID {device_id} is already registered.',
            'error_ar': f'الرقم التسلسلي {device_id} مسجل مسبقاً في المنظومة.'
        }), 409

    user_id = g.current_user.get('user_id', 1)
    pwd_hash = generate_password_hash(pair_pwd)

    execute_db("""
        INSERT INTO devices (
            device_id, device_name, zone_id, user_id, microcontroller_type,
            firmware_version, pairing_password_hash, qr_pairing_code,
            status, is_simulated, battery_level, solar_charging,
            signal_rssi, installed_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'ONLINE', %s, %s, %s, -58, CURRENT_DATE)
    """, (device_id, device_name, zone_id, user_id, mcu, fw, pwd_hash, f"PLANTIQ:{device_id}", is_sim, battery, solar))

    execute_db("INSERT IGNORE INTO user_devices (user_id, device_id) VALUES (%s, %s)", (user_id, device_id))
    log_audit_event('DEVICE_REGISTERED', 'DEVICE', device_id, {'name': device_name, 'user_id': user_id})

    return jsonify({
        'success': True,
        'message': f'Device {device_id} registered successfully.',
        'device_id': device_id
    }), 201


@devices_bp.route('/<device_id>', methods=['GET'])
@token_required
def get_device_detail(device_id):
    """Returns diagnostic breakdown of a paired hardware node (or any node for ADMIN) and its sensors."""
    uid = g.current_user['user_id']
    role = g.current_user.get('role', 'USER')
    if role == 'ADMIN':
        device = query_db("""
            SELECT d.device_id, d.device_name, d.zone_id, d.microcontroller_type,
                   d.firmware_version, d.qr_pairing_code, d.ip_address, d.mac_address,
                   d.status, d.battery_level, d.solar_charging, d.signal_rssi,
                   d.last_heartbeat_at, d.installed_at, z.zone_name, z.crop_type
            FROM devices d
            LEFT JOIN zones z ON d.zone_id = z.zone_id
            WHERE UPPER(d.device_id) = %s
        """, (device_id.upper(),), one=True)
    else:
        device = query_db("""
            SELECT d.device_id, d.device_name, d.zone_id, d.microcontroller_type,
                   d.firmware_version, d.qr_pairing_code, d.ip_address, d.mac_address,
                   d.status, d.battery_level, d.solar_charging, d.signal_rssi,
                   d.last_heartbeat_at, d.installed_at, z.zone_name, z.crop_type
            FROM devices d
            INNER JOIN user_devices ud ON d.device_id = ud.device_id AND ud.user_id = %s
            LEFT JOIN zones z ON d.zone_id = z.zone_id
            WHERE UPPER(d.device_id) = %s
        """, (uid, device_id.upper()), one=True)

    if not device:
        return jsonify({'success': False, 'error': 'Device not found or not paired'}), 404

    sensors = query_db("SELECT * FROM sensors WHERE device_id = %s", (device_id,))
    latest_telemetry = query_db("""
        SELECT * FROM sensor_data WHERE device_id = %s ORDER BY timestamp DESC LIMIT 1
    """, (device_id,), one=True)

    return jsonify({
        'success': True,
        'device': device,
        'sensors': sensors,
        'latest_telemetry': latest_telemetry
    })


@devices_bp.route('/<device_id>', methods=['PUT'])
@token_required
def update_device(device_id):
    """Updates device zone, name, status, microcontroller, or firmware."""
    data = request.get_json() or {}
    name = data.get('device_name')
    zone_id = data.get('zone_id')
    status = data.get('status')
    fw = data.get('firmware_version')
    mcu = data.get('microcontroller_type')

    device = query_db("SELECT device_id FROM devices WHERE device_id = %s", (device_id,), one=True)
    if not device:
        return jsonify({'success': False, 'error': 'Device not found.'}), 404

    execute_db("""
        UPDATE devices
        SET device_name = COALESCE(%s, device_name),
            zone_id = COALESCE(%s, zone_id),
            status = COALESCE(%s, status),
            firmware_version = COALESCE(%s, firmware_version),
            microcontroller_type = COALESCE(%s, microcontroller_type),
            is_simulated = 0
        WHERE device_id = %s
    """, (name, zone_id, status, fw, mcu, device_id))

    return jsonify({'success': True, 'message': f'Device {device_id} updated successfully.'})


@devices_bp.route('/<device_id>', methods=['DELETE'])
@admin_required
def delete_device(device_id):
    """Removes a hardware device node (Admin only)."""
    device = query_db("SELECT device_id FROM devices WHERE device_id = %s", (device_id,), one=True)
    if not device:
        return jsonify({'success': False, 'error': 'Device not found.'}), 404

    execute_db("DELETE FROM alerts WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM pest_detections WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM plant_health WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM images WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM sensor_data WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM sensors WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM user_devices WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM devices WHERE device_id = %s", (device_id,))

    return jsonify({'success': True, 'message': f'Device {device_id} deleted successfully.'})


@devices_bp.route('/<device_id>/ping', methods=['POST'])
@token_required
def ping_device(device_id):
    """Pings node to verify online network latency and RSSI."""
    res = HardwareBridge.ping_device(device_id)
    return jsonify(res)


@devices_bp.route('/telemetry', methods=['POST'])
def receive_telemetry():
    """Hardware endpoint accepting JSON payload from microcontroller (alias for /api/iot/soil)."""
    from backend.routes.iot_routes import ingest_soil_probe
    return ingest_soil_probe()
