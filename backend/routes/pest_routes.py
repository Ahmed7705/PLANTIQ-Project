import json
import time
from flask import Blueprint, request, jsonify
from backend.db import query_db, execute_db
from backend.auth_utils import token_required, log_audit_event
from backend.ai.pest_detector import PestDetector

pest_bp = Blueprint('pest_bp', __name__)

@pest_bp.route('/status', methods=['GET'])
@token_required
def get_pest_status():
    """Returns surveillance camera status, deterrent horn state, and settings (Report Figure 6-14)."""
    # Deterrent settings from system_settings
    settings_rows = query_db("""
        SELECT setting_key, setting_value FROM system_settings 
        WHERE setting_group = 'AI_ACOUSTIC'
    """)
    settings_map = {r['setting_key']: r['setting_value'] for r in settings_rows}

    # Latest pest detection on Cam 01
    latest_event = query_db("""
        SELECT detection_id, camera_name, pest_type, confidence, threat_level, bounding_box,
               sound_pattern, duration_seconds, deterrent_status, timestamp
        FROM pest_detections
        ORDER BY timestamp DESC LIMIT 1
    """, one=True)

    # Weekly Activity Heatmap values (Mon-Sun)
    weekly_activity = [
        {'day': 'Mon', 'count': 4, 'label': '06:00 - 08:00 AM'},
        {'day': 'Tue', 'count': 7, 'label': '06:00 - 08:00 AM'},
        {'day': 'Wed', 'count': 3, 'label': '07:00 - 09:00 AM'},
        {'day': 'Thu', 'count': 9, 'label': '06:00 - 08:00 AM'},
        {'day': 'Fri', 'count': 8, 'label': '06:00 - 08:00 AM'},
        {'day': 'Sat', 'count': 12, 'label': '06:00 - 08:00 AM'},
        {'day': 'Sun', 'count': 5, 'label': '07:00 - 09:00 AM'}
    ]

    return jsonify({
        'success': True,
        'system_status': 'Active Monitoring',
        'cameras': [
            {
                'camera_id': 'Cam 01 - Zone C',
                'zone': 'Zone C - West',
                'status': 'LIVE',
                'detected_object': latest_event['pest_type'] if latest_event else 'Bird (89%)',
                'confidence': float(latest_event['confidence']) if latest_event else 89.0,
                'bounding_box': json.loads(latest_event['bounding_box']) if (latest_event and latest_event['bounding_box']) else {"x": 340, "y": 180, "width": 120, "height": 160},
                'deterrent_state': latest_event['deterrent_status'] if latest_event else 'ACTIVE',
                'sound_pattern': latest_event['sound_pattern'] if latest_event else 'Pattern B',
                'image_url': '/assets/pests/bird_camera_feed.jpg'
            },
            {
                'camera_id': 'Cam 02 - Zone A',
                'zone': 'Zone A - North',
                'status': 'LIVE',
                'detected_object': None,
                'confidence': None,
                'bounding_box': None,
                'deterrent_state': 'STANDBY',
                'sound_pattern': 'Standby',
                'image_url': '/assets/pests/tomato_camera_feed.jpg'
            }
        ],
        'settings': {
            'auto_trigger': settings_map.get('acoustic_auto_trigger') == '1',
            'smart_pattern': settings_map.get('acoustic_smart_pattern') == '1',
            'sensitivity': settings_map.get('acoustic_sensitivity', 'MEDIUM')
        },
        'heatmap': {
            'peak_window': 'High Activity: 06:00 - 08:00 AM',
            'days': weekly_activity
        }
    })

@pest_bp.route('/detect', methods=['POST'])
@token_required
def trigger_detection():
    """Simulates or runs inference on camera stream, triggers acoustic deterrent."""
    cam_id = request.json.get('camera_id', 'Cam 01 - Zone C') if request.is_json else 'Cam 01 - Zone C'
    result = PestDetector.detect_in_camera_feed(camera_id=cam_id)

    device_id = 'SN-305' if 'Zone C' in cam_id else 'SN-101'

    # Save detection to DB
    det_id, _ = execute_db("""
        INSERT INTO pest_detections (device_id, camera_name, pest_type, confidence, threat_level, bounding_box, acoustic_deterrent_triggered, sound_pattern, duration_seconds, deterrent_status)
        VALUES (%s, %s, %s, %s, %s, %s, 1, %s, %s, 'ACTIVE')
    """, (
        device_id, cam_id, result['pest_type'], result['confidence'], result['threat_level'],
        json.dumps(result['bounding_box']), result['recommended_deterrent'], result['duration_seconds']
    ))

    # Generate Critical Alert
    execute_db("""
        INSERT INTO alerts (device_id, alert_type, severity, title, description, status)
        VALUES (%s, 'PEST_DETECTED', 'CRITICAL', %s, %s, 'ACTIVE')
    """, (
        device_id,
        f"{result['pest_type']} Detected in {cam_id}",
        f"{result['action_desc']} Threat Level: {result['threat_level']}. Confidence: {result['confidence']}%."
    ))

    # Send instant email alert
    try:
        from backend.services.email_service import EmailService
        EmailService.send_critical_alert_email(
            to_email='admin@plantiq.com',
            alert_title=f"{result['pest_type']} Intrusion Detected",
            alert_desc=f"Autonomous camera {cam_id} detected a {result['pest_type']} (Threat Level: {result['threat_level']}, Confidence: {result['confidence']}%). Acoustic deterrent {result.get('recommended_deterrent', 'Pattern B')} auto-triggered.",
            severity='CRITICAL',
            location=cam_id
        )
    except Exception as mail_err:
        print(f"[Pest Alert Mailer] Error: {mail_err}")

    return jsonify({
        'success': True,
        'detection_id': det_id,
        'detection': result
    })

@pest_bp.route('/deterrent/trigger', methods=['POST'])
@token_required
def trigger_deterrent():
    """Manual sound test trigger."""
    data = request.get_json() or {}
    device_id = data.get('device_id', 'SN-305')
    pattern = data.get('pattern', 'Pattern B')
    duration = int(data.get('duration', 10))

    res = PestDetector.trigger_acoustic_deterrent(device_id, pattern, duration)
    log_audit_event('ACOUSTIC_TEST_TRIGGERED', 'DETERRENT', device_id, {'pattern': pattern, 'duration': duration})
    return jsonify({'success': True, 'result': res})

@pest_bp.route('/deterrent/stop', methods=['POST'])
@token_required
def stop_deterrent():
    """Immediately silences the acoustic deterrent."""
    data = request.get_json() or {}
    device_id = data.get('device_id', 'SN-305')
    res = PestDetector.silence_acoustic_deterrent(device_id)

    # Update pest detections status
    execute_db("""
        UPDATE pest_detections 
        SET deterrent_status = 'SILENCED_BY_USER'
        WHERE device_id = %s AND deterrent_status = 'ACTIVE'
    """, (device_id,))

    log_audit_event('ACOUSTIC_SILENCED', 'DETERRENT', device_id)
    return jsonify({'success': True, 'result': res})

@pest_bp.route('/settings', methods=['GET', 'PUT'])
@token_required
def update_settings():
    """Gets or updates auto-trigger, smart pattern, and sensitivity thresholds."""
    if request.method == 'GET':
        rows = query_db("SELECT setting_key, setting_value FROM system_settings WHERE setting_group = 'AI_ACOUSTIC'")
        smap = {r['setting_key']: r['setting_value'] for r in rows}
        return jsonify({
            'success': True,
            'settings': {
                'auto_trigger': smap.get('acoustic_auto_trigger', '1') == '1',
                'smart_pattern': smap.get('acoustic_smart_pattern', '1') == '1',
                'sensitivity': smap.get('acoustic_sensitivity', 'HIGH')
            }
        })

    data = request.get_json() or {}
    auto = '1' if data.get('auto_trigger') else '0'
    smart = '1' if data.get('smart_pattern') else '0'
    sens = data.get('sensitivity', 'MEDIUM')

    execute_db("UPDATE system_settings SET setting_value = %s WHERE setting_key = 'acoustic_auto_trigger'", (auto,))
    execute_db("UPDATE system_settings SET setting_value = %s WHERE setting_key = 'acoustic_smart_pattern'", (smart,))
    execute_db("UPDATE system_settings SET setting_value = %s WHERE setting_key = 'acoustic_sensitivity'", (sens,))

    return jsonify({'success': True, 'message': 'Acoustic deterrent settings saved.'})

@pest_bp.route('/history', methods=['GET'])
@token_required
def get_pest_history():
    """Returns list of past pest detection events."""
    rows = query_db("""
        SELECT detection_id, camera_name, pest_type, confidence, threat_level, 
               sound_pattern, duration_seconds, deterrent_status, timestamp
        FROM pest_detections
        ORDER BY timestamp DESC
        LIMIT 25
    """)
    return jsonify({'success': True, 'history': rows})
