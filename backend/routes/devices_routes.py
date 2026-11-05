from flask import Blueprint, request, jsonify, g
from backend.db import query_db, execute_db
from backend.auth_utils import token_required
from backend.hardware.bridge import HardwareBridge

devices_bp = Blueprint('devices_bp', __name__)

@devices_bp.route('', methods=['GET'])
@token_required
def list_devices():
    """Lists all agricultural hardware nodes with real connection diagnostics."""
    rows = query_db("""
        SELECT d.device_id, d.device_name, d.zone_id, z.zone_name, z.crop_type,
               d.microcontroller_type, d.firmware_version,
               d.ip_address, d.status, d.is_simulated, d.battery_level, d.solar_charging,
               d.signal_rssi, d.last_heartbeat_at, d.installed_at,
               COUNT(s.sensor_id) as sensors_count
        FROM devices d
        LEFT JOIN zones z ON d.zone_id = z.zone_id
        LEFT JOIN sensors s ON d.device_id = s.device_id
        GROUP BY d.device_id
        ORDER BY d.device_id ASC
    """)
    return jsonify({'success': True, 'devices': rows})


@devices_bp.route('/zones', methods=['GET'])
@token_required
def list_device_zones():
    """Returns all available farm zones for device assignment."""
    rows = query_db("SELECT zone_id, zone_name, crop_type FROM zones ORDER BY zone_id ASC")
    return jsonify({'success': True, 'zones': rows})


@devices_bp.route('', methods=['POST'])
@token_required
def create_device():
    """
    Registers a new agricultural hardware device or IoT sensory node.
    Accessible to authorized users (farmers, agronomists, admins).
    """
    data = request.get_json() or {}
    device_id = data.get('device_id', '').strip()
    device_name = data.get('device_name', '').strip()
    zone_id = data.get('zone_id', 1)
    mcu = data.get('microcontroller_type', 'ESP32-S3 Wi-Fi / LoRa')
    fw = data.get('firmware_version', 'v1.2.0')
    is_sim = 1 if data.get('is_simulated') else 0
    solar = 1 if data.get('solar_charging', True) else 0
    battery = int(data.get('battery_level', 100))

    if not device_id or not device_name:
        return jsonify({'success': False, 'error': 'Device ID and Name are required.'}), 400

    existing = query_db("SELECT device_id FROM devices WHERE device_id = %s", (device_id,), one=True)
    if existing:
        return jsonify({'success': False, 'error': f'Device ID {device_id} is already registered.'}), 409

    user_id = g.current_user.get('user_id') if hasattr(g, 'current_user') and g.current_user else 1

    execute_db("""
        INSERT INTO devices (
            device_id, device_name, zone_id, user_id, microcontroller_type,
            firmware_version, status, is_simulated, battery_level, solar_charging,
            signal_rssi, installed_at
        ) VALUES (%s, %s, %s, %s, %s, %s, 'ONLINE', %s, %s, %s, -65, CURRENT_DATE)
    """, (device_id, device_name, zone_id, user_id, mcu, fw, is_sim, battery, solar))

    # Auto-attach standard agricultural sensors
    default_sensors = [
        ('SOIL_MOISTURE', f'{device_name} - Moisture Probe', 'A0', 30.00, 80.00),
        ('SOIL_PH', f'{device_name} - Glass pH Probe', 'A1', 5.50, 7.50),
        ('TEMPERATURE_DHT22', f'{device_name} - Canopy Temp/Hum', 'D5', 15.00, 35.00),
        ('SOIL_NPK', f'{device_name} - Modbus NPK Probe', 'RS485', 40.00, 120.00)
    ]
    for stype, sname, pin, wmin, wmax in default_sensors:
        execute_db("""
            INSERT INTO sensors (device_id, sensor_type, sensor_name, pin_assignment, calibration_offset, warning_threshold_min, warning_threshold_max, status)
            VALUES (%s, %s, %s, %s, 0.00, %s, %s, 'OPERATIONAL')
        """, (device_id, stype, sname, pin, wmin, wmax))

    # Seed initial baseline telemetry reading
    execute_db("""
        INSERT INTO sensor_data (device_id, moisture_value, temperature, humidity, ph_level, ec_salinity, nitrogen, phosphorus, potassium, battery_level, is_simulated, timestamp)
        VALUES (%s, 48.5, 27.2, 58.0, 6.6, 1.75, 75.0, 60.0, 88.0, %s, %s, NOW())
    """, (device_id, battery, is_sim))

    return jsonify({
        'success': True,
        'message': f'Device {device_id} registered successfully with active sensory suite.',
        'device_id': device_id
    }), 201


@devices_bp.route('/<device_id>', methods=['GET'])
@token_required
def get_device_detail(device_id):
    """Returns deep diagnostic breakdown of a specific hardware node and its sensors."""
    device = query_db("""
        SELECT d.*, z.zone_name, z.crop_type
        FROM devices d
        LEFT JOIN zones z ON d.zone_id = z.zone_id
        WHERE d.device_id = %s
    """, (device_id,), one=True)

    if not device:
        return jsonify({'success': False, 'error': 'Device not found'}), 404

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
    is_sim = 1 if data.get('is_simulated') else 0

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
            is_simulated = %s
        WHERE device_id = %s
    """, (name, zone_id, status, fw, mcu, is_sim, device_id))

    return jsonify({'success': True, 'message': f'Device {device_id} updated successfully.'})


@devices_bp.route('/<device_id>', methods=['DELETE'])
@token_required
def delete_device(device_id):
    """Removes a hardware device node and cascades related sensors and telemetry records."""
    device = query_db("SELECT device_id FROM devices WHERE device_id = %s", (device_id,), one=True)
    if not device:
        return jsonify({'success': False, 'error': 'Device not found.'}), 404

    execute_db("DELETE FROM alerts WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM pest_detections WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM plant_health WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM images WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM sensor_data WHERE device_id = %s", (device_id,))
    execute_db("DELETE FROM sensors WHERE device_id = %s", (device_id,))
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
    """Hardware endpoint accepting JSON payload from microcontroller."""
    data = request.get_json() or {}
    try:
        res = HardwareBridge.ingest_sensor_telemetry(data)
        return jsonify(res), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400
