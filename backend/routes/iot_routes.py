import os
import json
import time
import hmac
import base64
from functools import wraps
from datetime import datetime
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from backend.config import Config
from backend.db import query_db, execute_db
from backend.auth_utils import token_required, persona_required, decode_token
from backend.hardware.bridge import HardwareBridge
from backend.ai.plant_analyzer import PlantHealthAnalyzer

iot_bp = Blueprint('iot_bp', __name__)


def _get_expected_iot_key() -> str:
    """Loads the active IoT Hardware API Key from environment or DB system_settings (never hardcoded in Git)."""
    env_key = os.getenv('IOT_API_KEY', '').strip()
    if env_key:
        return env_key
    try:
        row = query_db(
            "SELECT setting_value FROM system_settings WHERE setting_key = 'iot_hardware_api_key' LIMIT 1",
            one=True
        )
        if row and row.get('setting_value'):
            return row['setting_value'].strip()
    except Exception:
        pass
    return ''


def iot_auth_required(f):
    """
    Authenticates physical IoT devices via:
      1. Header: X-Device-Key: <IOT_API_KEY>
      2. Header: Authorization: Bearer <IOT_API_KEY> (or valid logged-in user JWT for web testing)
      3. Body/Form/Query: api_key=<IOT_API_KEY>
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        expected = _get_expected_iot_key()
        provided = (request.headers.get('X-Device-Key') or '').strip()

        auth_hdr = (request.headers.get('Authorization') or '').strip()
        bearer_val = auth_hdr[7:].strip() if auth_hdr.lower().startswith('bearer ') else ''

        if not provided and bearer_val:
            # Check if bearer_val is a valid web user JWT first
            jwt_payload = decode_token(bearer_val)
            if jwt_payload and jwt_payload.get('user_id'):
                from backend.auth_utils import get_user_paired_devices
                if jwt_payload.get('role') == 'ADMIN' or get_user_paired_devices(jwt_payload['user_id']):
                    return f(*args, **kwargs)
                return jsonify({
                    "success": False,
                    "requires_device_pairing": True,
                    "error": "Pair a device first.",
                    "error_ar": "يرجى ربط الجهاز أولاً."
                }), 403
            provided = bearer_val

        if not provided:
            json_body = request.get_json(silent=True) or {}
            provided = (
                str(json_body.get('api_key') or '')
                or str(request.form.get('api_key') or '')
                or str(request.args.get('api_key') or '')
            ).strip()

        if not expected:
            return jsonify({
                "success": False,
                "error": "IoT Hardware API Key is not configured on the server."
            }), 500

        if not provided or not hmac.compare_digest(provided, expected):
            return jsonify({
                "success": False,
                "error": "Unauthorized IoT device. Pass valid X-Device-Key header or api_key.",
                "error_ar": "فشل مصادقة الجهاز: يرجى إرسال مفتاح المصادقة الصحيح في الترويسة X-Device-Key."
            }), 401

        return f(*args, **kwargs)
    return decorated


def _ensure_device_exists(device_id: str, device_name: str = None, zone_id: int = 1) -> str:
    """
    Maps or ensures the hardware device_id exists in `devices`.
    Defaults to the official single PlantIQ unit `PIQ-2026-001`.
    """
    clean_id = (device_id or 'PIQ-2026-001').strip()[:50]
    if clean_id in {'SN-101', 'SN-102', 'SN-201', 'SN-202', 'SN-305'}:
        clean_id = 'PIQ-2026-001'
    existing = query_db("SELECT device_id FROM devices WHERE device_id = %s", (clean_id,), one=True)
    if existing:
        return clean_id

    iot_user = query_db("SELECT user_id FROM users ORDER BY FIELD(user_id, 5, 1) DESC, user_id ASC LIMIT 1", one=True)
    owner_id = iot_user['user_id'] if iot_user else 1

    zone_row = query_db("SELECT zone_id FROM zones WHERE zone_id = %s", (zone_id,), one=True)
    if not zone_row:
        first_zone = query_db("SELECT zone_id FROM zones ORDER BY zone_id ASC LIMIT 1", one=True)
        zone_id = first_zone['zone_id'] if first_zone else 1

    execute_db("""
        INSERT INTO devices (
            device_id, device_name, zone_id, user_id, microcontroller_type,
            firmware_version, status, is_simulated, battery_level, solar_charging,
            signal_rssi, installed_at, last_heartbeat_at
        ) VALUES (%s, %s, %s, %s, 'ESP32-S3 Wi-Fi / Edge AI', 'v2.0.0', 'ONLINE', 0, 100, 1, -60, CURRENT_DATE, NOW())
    """, (clean_id, device_name or f'PlantIQ Field Unit ({clean_id})', zone_id, owner_id))
    return clean_id


def evaluate_soil_and_crops(ph: float, ec: float, n_val: float, p_val: float, k_val: float, moisture: float = 48.0):
    """
    Evaluates soil probe readings to determine:
      1. Soil classification
      2. Nutrient / moisture deficiencies
      3. Suitable crops/fruits to plant
      4. Unsuitable crops to avoid
    """
    if ec > 2.6:
        soil_type_ar = "تربة رملية طميية مرتفعة الملوحة"
        soil_type_en = "Saline Sandy-Loam Soil"
    elif ph < 6.0:
        soil_type_ar = "تربة طينية مائلة للحموضة"
        soil_type_en = "Acidic Loamy Soil"
    elif ph > 7.6:
        soil_type_ar = "تربة قلوية كلسية"
        soil_type_en = "Alkaline Calcareous Soil"
    else:
        soil_type_ar = "تربة طينية رملية خصبة متوازنة"
        soil_type_en = "Balanced Fertile Sandy-Loam Soil"

    deficiencies_ar = []
    deficiencies_en = []
    if moisture < 30.0:
        deficiencies_ar.append(f"جفاف في التربة ({moisture:.1f}%) — تحتاج سقاية يدوية للجذور لمدة 3 أيام")
        deficiencies_en.append(f"Low soil moisture ({moisture:.1f}%) — water plant roots manually for 3 days")
    if n_val < 65.0:
        deficiencies_ar.append(f"نقص في النيتروجين ({n_val:.0f} mg/kg) — تحتاج تسميداً عضوياً نيتروجينياً")
        deficiencies_en.append(f"Nitrogen deficiency ({n_val:.0f} mg/kg) — add organic nitrogen fertilizer")
    if p_val < 55.0:
        deficiencies_ar.append(f"نقص في الفوسفور ({p_val:.0f} mg/kg) — تحتاج دعماً بالفوسفور لتقوية الجذور")
        deficiencies_en.append(f"Phosphorus deficiency ({p_val:.0f} mg/kg) — supplement phosphorus for root growth")
    if k_val < 75.0:
        deficiencies_ar.append(f"نقص في البوتاسيوم ({k_val:.0f} mg/kg) — تحتاج سلفات البوتاسيوم لدعم الثمار")
        deficiencies_en.append(f"Potassium deficiency ({k_val:.0f} mg/kg) — add potassium sulfate for fruiting")

    if not deficiencies_ar:
        deficiencies_ar.append("العناصر الغذائية (NPK) والحموضة متوازنة وجاهزة للزراعة")
        deficiencies_en.append("Primary NPK nutrients and pH are balanced and ready for planting")

    if ec <= 2.6 and 5.8 <= ph <= 7.5:
        suitable = [
            {"name_ar": "الذرة", "name_en": "Corn", "match_percent": 96},
            {"name_ar": "الطماطم", "name_en": "Tomato", "match_percent": 94},
            {"name_ar": "التفاح", "name_en": "Apple", "match_percent": 89},
            {"name_ar": "الخزامى السعودية", "name_en": "Saudi Lavender", "match_percent": 93},
            {"name_ar": "القمح", "name_en": "Wheat", "match_percent": 91},
        ]
        unsuitable = [
            {"name_ar": "المانجو", "name_en": "Mango", "reason_ar": "يحتاج تربة طميية عميقة منخفضة الأملاح ومناخاً رطباً"},
            {"name_ar": "الريحان", "name_en": "Basil", "reason_ar": "حساس لملوحة التربة الحالية ويحتاج تربة عضوية خفيفة"},
        ]
    else:
        suitable = [
            {"name_ar": "القمح", "name_en": "Wheat", "match_percent": 88},
            {"name_ar": "الخزامى السعودية", "name_en": "Saudi Lavender", "match_percent": 90},
            {"name_ar": "الشعير", "name_en": "Barley", "match_percent": 92},
        ]
        unsuitable = [
            {"name_ar": "المانجو", "name_en": "Mango", "reason_ar": "غير مناسب لارتفاع الملوحة أو القلوية الحالية"},
            {"name_ar": "الريحان", "name_en": "Basil", "reason_ar": "يتأثر بشدة بملوحة وحموضة التربة الحالية"},
            {"name_ar": "التفاح", "name_en": "Apple", "reason_ar": "يحتاج تعديل الحموضة والملوحة قبل الزراعة"},
        ]

    suit_names_ar = "، ".join(c["name_ar"] for c in suitable)
    unsuit_names_ar = "، ".join(c["name_ar"] for c in unsuitable)

    return {
        "soil_type_ar": soil_type_ar,
        "soil_type_en": soil_type_en,
        "deficiencies_ar": deficiencies_ar,
        "deficiencies_en": deficiencies_en,
        "suitable_crops": suitable,
        "unsuitable_crops": unsuitable,
        "suitable_list_ar": [c["name_ar"] for c in suitable],
        "unsuitable_list_ar": [c["name_ar"] for c in unsuitable],
        "screen_display_ar": f"{soil_type_ar} | يناسبها: {suit_names_ar} | لا يناسبها: {unsuit_names_ar}",
        "screen_display_en": f"{soil_type_en} | Suitable: {', '.join(c['name_en'] for c in suitable)} | Avoid: {', '.join(c['name_en'] for c in unsuitable)}"
    }


@iot_bp.route('', methods=['GET'])
@iot_bp.route('/', methods=['GET'])
def iot_api_index():
    """Public discovery endpoint listing all online IoT hardware ingestion URLs."""
    base = request.host_url.rstrip('/')
    return jsonify({
        "success": True,
        "service": "PlantIQ Online Hardware IoT Ingestion API",
        "status": "ONLINE",
        "auth_header": "X-Device-Key",
        "endpoints": {
            "soil_probe_ingest": f"{base}/api/iot/soil",
            "pest_deterrent_ingest": f"{base}/api/iot/pest",
            "plant_camera_ingest": f"{base}/api/iot/plant-health",
            "device_heartbeat": f"{base}/api/iot/heartbeat",
            "device_latest_status": f"{base}/api/iot/status?device_id=PIQ-2026-001"
        }
    })


@iot_bp.route('/credentials', methods=['GET'])
@persona_required('iot_engineer')
def get_iot_credentials():
    """Returns active IoT authentication credentials & registered device IDs to authenticated team members."""
    devices = query_db("SELECT device_id, device_name, zone_id, status FROM devices ORDER BY device_id ASC")
    return jsonify({
        "success": True,
        "header_name": "X-Device-Key",
        "iot_api_key": _get_expected_iot_key(),
        "online_base_url": "https://plantiq-three.vercel.app",
        "devices": devices
    })


@iot_bp.route('/soil', methods=['POST'])
@iot_auth_required
def ingest_soil_probe():
    """
    1. Receives Soil Insertion Probe readings from ESP32 / Arduino.
    2. Saves reading directly to MySQL `sensor_data` & updates `devices`.
    3. Returns soil deficiencies + suitable & unsuitable crops for the device screen.
    """
    data = request.get_json(silent=True) or {}
    try:
        device_id = _ensure_device_exists(
            data.get('device_id', 'PIQ-2026-001'),
            device_name=data.get('device_name'),
            zone_id=int(data.get('zone_id', 1))
        )

        payload = {
            'device_id': device_id,
            'moisture': float(data.get('moisture', data.get('moisture_value', 46.0))),
            'temperature': float(data.get('temperature', 27.0)),
            'humidity': float(data.get('humidity', 58.0)),
            'ph': float(data.get('ph', data.get('ph_level', 6.6))),
            'ec': float(data.get('ec', data.get('ec_salinity', 1.65))),
            'nitrogen': float(data.get('nitrogen', data.get('n', 76.0))),
            'phosphorus': float(data.get('phosphorus', data.get('p', 60.0))),
            'potassium': float(data.get('potassium', data.get('k', 85.0))),
            'battery_level': int(data.get('battery_level', 95)),
            'motion_detected': bool(data.get('motion_detected', False)),
        }

        bridge_res = HardwareBridge.ingest_sensor_telemetry(payload)
        suitability = evaluate_soil_and_crops(
            ph=payload['ph'],
            ec=payload['ec'],
            n_val=payload['nitrogen'],
            p_val=payload['phosphorus'],
            k_val=payload['potassium'],
            moisture=payload['moisture']
        )

        latest_row = query_db(
            "SELECT record_id, timestamp FROM sensor_data WHERE device_id = %s ORDER BY record_id DESC LIMIT 1",
            (device_id,), one=True
        )

        return jsonify({
            "success": True,
            "message": "تم حفظ قراءات مقياس التربة في قاعدة البيانات بنجاح",
            "record_id": latest_row['record_id'] if latest_row else None,
            "device_id": device_id,
            "saved_metrics": bridge_res['metrics_saved'],
            "crop_suitability": suitability,
            "timestamp": datetime.now().isoformat()
        }), 201
    except Exception as err:
        return jsonify({"success": False, "error": str(err)}), 400


@iot_bp.route('/pest', methods=['POST'])
@iot_auth_required
def ingest_pest_event():
    """
    Receives Bird / Animal detection & Ultrasonic/Predator Acoustic Deterrent event from hardware
    and saves it to MySQL `pest_detections` and `alerts`.
    """
    data = request.get_json(silent=True) or {}
    try:
        device_id = _ensure_device_exists(
            data.get('device_id', 'SN-305'),
            device_name=data.get('device_name'),
            zone_id=int(data.get('zone_id', 3))
        )
        camera_name = str(data.get('camera_name', f'Field Cam ({device_id})'))[:50]
        pest_type = str(data.get('pest_type', 'Bird (Sparrow Flock)'))[:80]
        confidence = float(data.get('confidence', 92.0))
        threat_level = str(data.get('threat_level', 'HIGH')).upper()
        if threat_level not in {'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'}:
            threat_level = 'HIGH'

        sound_pattern = str(
            data.get('sound_pattern', 'Pattern B (Falcon + 22.5 kHz Ultrasonic)')
        )[:50]
        duration_seconds = int(data.get('duration_seconds', 15))
        triggered = 1 if data.get('acoustic_deterrent_triggered', True) else 0
        deterrent_status = 'ACTIVE' if triggered else 'STANDBY'
        bbox = data.get('bounding_box') or {"x": 240, "y": 150, "width": 130, "height": 160}

        det_id, _ = execute_db("""
            INSERT INTO pest_detections (
                device_id, camera_name, pest_type, confidence, threat_level,
                bounding_box, acoustic_deterrent_triggered, sound_pattern,
                duration_seconds, deterrent_status
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            device_id, camera_name, pest_type, confidence, threat_level,
            json.dumps(bbox), triggered, sound_pattern, duration_seconds, deterrent_status
        ))

        execute_db("UPDATE devices SET status = 'ONLINE', last_heartbeat_at = NOW() WHERE device_id = %s", (device_id,))

        if threat_level in {'HIGH', 'CRITICAL'}:
            execute_db("""
                INSERT INTO alerts (device_id, alert_type, severity, title, description, status)
                VALUES (%s, 'PEST_DETECTED', %s, %s, %s, 'ACTIVE')
            """, (
                device_id,
                'CRITICAL' if threat_level == 'CRITICAL' else 'WARNING',
                f"{pest_type} Detected ({camera_name})",
                f"Hardware camera detected {pest_type} ({confidence:.1f}%). Emitted {sound_pattern} for {duration_seconds}s."
            ))

        return jsonify({
            "success": True,
            "message": "تم حفظ حدث رصد الطيور/الحيوانات وتفعيل الردع الصوتي في قاعدة البيانات",
            "detection_id": det_id,
            "device_id": device_id,
            "pest_type": pest_type,
            "confidence": confidence,
            "sound_pattern_emitted": sound_pattern,
            "duration_seconds": duration_seconds,
            "deterrent_status": deterrent_status,
            "timestamp": datetime.now().isoformat()
        }), 201
    except Exception as err:
        return jsonify({"success": False, "error": str(err)}), 400


@iot_bp.route('/plant-health', methods=['POST'])
@iot_auth_required
def ingest_plant_health():
    """
    Receives Plant Camera diagnosis from ESP32-CAM / Raspberry Pi and saves to `plant_health`.
    Supports 3 flexible hardware modes:
      1. JSON with direct diagnosis fields (`plant_type`, `disease_name`, `health_status`, `recommendation`)
      2. JSON with `image_base64` (runs AI leaf disease analyzer automatically!)
      3. `multipart/form-data` with `image` file upload (runs AI leaf analyzer automatically!)
    """
    try:
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        iot_user = query_db("SELECT user_id FROM users ORDER BY FIELD(user_id, 4, 2, 1) DESC, user_id ASC LIMIT 1", one=True)
        user_id = iot_user['user_id'] if iot_user else 1

        if 'image' in request.files and request.files['image'].filename:
            file = request.files['image']
            device_id = _ensure_device_exists(request.form.get('device_id', 'SN-101'))
            plant_type = request.form.get('plant_type', 'Tomato')
            filename = secure_filename(f"iot_cam_{int(time.time())}_{file.filename}")
            file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
            file.save(file_path)
            image_url = '/assets/leaves/early_blight_sample.jpg' if os.getenv('VERCEL') else f"/uploads/{filename}"
            ai_res = PlantHealthAnalyzer.analyze_image(file_path, plant_type=plant_type)
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 2048
        else:
            data = request.get_json(silent=True) or {}
            device_id = _ensure_device_exists(
                data.get('device_id', 'SN-101'),
                device_name=data.get('device_name'),
                zone_id=int(data.get('zone_id', 1))
            )
            plant_type = str(data.get('plant_type', 'Tomato'))[:60]

            if data.get('image_base64'):
                raw_b64 = data['image_base64'].split(',')[-1]
                img_bytes = base64.b64decode(raw_b64)
                filename = f"iot_b64_{int(time.time())}.jpg"
                file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
                with open(file_path, 'wb') as f:
                    f.write(img_bytes)
                image_url = '/assets/leaves/early_blight_sample.jpg'
                file_size = len(img_bytes)
                ai_res = PlantHealthAnalyzer.analyze_image(file_path, plant_type=plant_type)
            else:
                filename = "iot_edge_capture.jpg"
                image_url = str(data.get('image_url', '/assets/leaves/early_blight_sample.jpg'))
                file_size = 4096
                health_status = str(data.get('health_status', 'DISEASED')).upper()
                if health_status not in {'HEALTHY', 'AT_RISK', 'DISEASED'}:
                    health_status = 'DISEASED'

                ai_res = {
                    'plant_type': plant_type,
                    'disease_name': str(data.get('disease_name', 'Leaf Dehydration & Nutrient Stress')),
                    'disease_name_ar': str(data.get('disease_name_ar', data.get('disease_name', 'إجهاد جفاف ونقص عناصر'))),
                    'scientific_name': str(data.get('scientific_name', 'Physiological / Foliar Diagnosis')),
                    'health_status': health_status,
                    'confidence': float(data.get('confidence', 93.0)),
                    'recommendation': str(data.get(
                        'recommendation',
                        'تقليل مستوى التسميد الكيميائي، تحسين الطبقة السطحية للتربة، وسقاية جذور النبتة لمدة 3 أيام مع إزالة الأوراق المتضررة.'
                    )),
                    'affected_region': data.get('affected_region') or {'box': [110, 80, 220, 190], 'severity_score': 0.88}
                }

        img_id, _ = execute_db("""
            INSERT INTO images (device_id, user_id, image_url, original_filename, file_size_bytes, category, source_type)
            VALUES (%s, %s, %s, %s, %s, 'PLANT_LEAF', 'CAMERA_AUTO')
        """, (device_id, user_id, image_url, filename, file_size))

        rec_text = ai_res.get('recommendation_ar') or ai_res.get('recommendation')
        health_id, _ = execute_db("""
            INSERT INTO plant_health (
                image_id, device_id, user_id, plant_type, disease_name,
                scientific_name, confidence, health_status, affected_region,
                recommendation, status
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'PENDING_REVIEW')
        """, (
            img_id, device_id, user_id, ai_res['plant_type'], ai_res['disease_name'],
            ai_res.get('scientific_name', ''), ai_res['confidence'], ai_res['health_status'],
            json.dumps(ai_res.get('affected_region')), rec_text
        ))

        execute_db("UPDATE devices SET status = 'ONLINE', last_heartbeat_at = NOW() WHERE device_id = %s", (device_id,))

        if ai_res['health_status'] in {'DISEASED', 'AT_RISK'}:
            execute_db("""
                INSERT INTO alerts (device_id, zone_id, alert_type, severity, title, description, status)
                VALUES (%s, 1, 'DISEASE_DETECTED', 'WARNING', %s, %s, 'ACTIVE')
            """, (
                device_id,
                f"{ai_res['disease_name']} ({ai_res['plant_type']})",
                f"Plant camera on {device_id} diagnosed {ai_res['disease_name']} ({ai_res['confidence']}%). Care: {rec_text[:140]}"
            ))

        return jsonify({
            "success": True,
            "message": "تم حفظ تشخيص كاميرا النبات وخطة العلاج في قاعدة البيانات",
            "health_id": health_id,
            "device_id": device_id,
            "diagnosis": {
                "plant_type": ai_res['plant_type'],
                "disease_name": ai_res['disease_name'],
                "disease_name_ar": ai_res.get('disease_name_ar', ai_res['disease_name']),
                "health_status": ai_res['health_status'],
                "confidence": ai_res['confidence'],
                "treatment_steps": rec_text
            },
            "timestamp": datetime.now().isoformat()
        }), 201
    except Exception as err:
        return jsonify({"success": False, "error": str(err)}), 400


@iot_bp.route('/heartbeat', methods=['POST'])
@iot_auth_required
def ingest_device_heartbeat():
    """Updates physical device connection status, battery %, solar state, RSSI, and IP."""
    data = request.get_json(silent=True) or {}
    try:
        device_id = _ensure_device_exists(
            data.get('device_id', 'PIQ-2026-001'),
            device_name=data.get('device_name'),
            zone_id=int(data.get('zone_id', 1))
        )
        battery = int(data.get('battery_level', 96))
        solar = 1 if data.get('solar_charging', True) else 0
        rssi = int(data.get('signal_rssi', -58))
        ip_addr = str(data.get('ip_address', request.remote_addr or '192.168.1.105'))[:45]
        fw = str(data.get('firmware_version', 'v2.0.0'))[:30]
        status = str(data.get('status', 'ONLINE')).upper()
        if status not in {'ONLINE', 'OFFLINE', 'WARNING', 'MAINTENANCE'}:
            status = 'ONLINE'

        execute_db("""
            UPDATE devices
            SET status = %s, battery_level = %s, solar_charging = %s,
                signal_rssi = %s, ip_address = %s, firmware_version = %s,
                is_simulated = 0, last_heartbeat_at = NOW()
            WHERE device_id = %s
        """, (status, battery, solar, rssi, ip_addr, fw, device_id))

        return jsonify({
            "success": True,
            "message": "تم تحديث حالة اتصال الجهاز في قاعدة البيانات",
            "device_id": device_id,
            "status": status,
            "battery_level": battery,
            "solar_charging": bool(solar),
            "signal_rssi": rssi,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as err:
        return jsonify({"success": False, "error": str(err)}), 400


@iot_bp.route('/status', methods=['GET'])
@iot_auth_required
def get_iot_device_status():
    """Returns the latest saved DB records for a hardware device so engineers can verify ingestion."""
    device_id = request.args.get('device_id', 'PIQ-2026-001').strip()
    if device_id in {'SN-101', 'SN-305'}:
        device_id = 'PIQ-2026-001'
    dev = query_db(
        "SELECT device_id, device_name, zone_id, status, battery_level, solar_charging, signal_rssi, firmware_version, last_heartbeat_at FROM devices WHERE device_id = %s",
        (device_id,), one=True
    )
    if not dev:
        return jsonify({"success": False, "error": f"Device {device_id} not found"}), 404

    latest_soil = query_db("""
        SELECT record_id, moisture_value, temperature, humidity, ph_level, ec_salinity,
               nitrogen, phosphorus, potassium, battery_level, timestamp
        FROM sensor_data WHERE device_id = %s ORDER BY record_id DESC LIMIT 1
    """, (device_id,), one=True)

    suitability = None
    if latest_soil:
        suitability = evaluate_soil_and_crops(
            ph=float(latest_soil.get('ph_level') or 6.6),
            ec=float(latest_soil.get('ec_salinity') or 1.65),
            n_val=float(latest_soil.get('nitrogen') or 76.0),
            p_val=float(latest_soil.get('phosphorus') or 60.0),
            k_val=float(latest_soil.get('potassium') or 85.0),
            moisture=float(latest_soil.get('moisture_value') or 48.0),
        )

    latest_pest = query_db("""
        SELECT detection_id, camera_name, pest_type, confidence, sound_pattern, deterrent_status, timestamp
        FROM pest_detections ORDER BY detection_id DESC LIMIT 1
    """, one=True)

    latest_health = query_db("""
        SELECT health_id, plant_type, disease_name, confidence, health_status, recommendation, timestamp
        FROM plant_health ORDER BY health_id DESC LIMIT 1
    """, one=True)

    return jsonify({
        "success": True,
        "device": dev,
        "latest_soil_reading": latest_soil,
        "crop_suitability": suitability,
        "latest_pest_detection": latest_pest,
        "latest_plant_diagnosis": latest_health
    })
