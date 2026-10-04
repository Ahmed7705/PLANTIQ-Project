from flask import Blueprint, request, jsonify
from backend.db import query_db, execute_db
from backend.auth_utils import token_required
from backend.hardware.bridge import HardwareBridge

devices_bp = Blueprint('devices_bp', __name__)

@devices_bp.route('', methods=['GET'])
@token_required
def list_devices():
    """Lists all agricultural hardware nodes with real connection diagnostics."""
    rows = query_db("""
        SELECT d.device_id, d.device_name, z.zone_name, d.microcontroller_type, d.firmware_version,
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
