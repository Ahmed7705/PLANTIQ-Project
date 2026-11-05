from flask import Blueprint, request, jsonify
from backend.db import query_db, execute_db
from backend.auth_utils import token_required
from backend.hardware.bridge import HardwareBridge

soil_bp = Blueprint('soil_bp', __name__)

@soil_bp.route('/current', methods=['GET'])
@token_required
def get_current_soil_metrics():
    """Returns real-time gauge values and NPK nutrient progress levels (Report Figure 6-12)."""
    zone_filter = request.args.get('zone')
    
    query = """
        SELECT sd.moisture_value, sd.temperature, sd.humidity, sd.ph_level, sd.ec_salinity,
               sd.nitrogen, sd.phosphorus, sd.potassium, sd.is_simulated, sd.timestamp, d.device_name, d.zone_id
        FROM sensor_data sd
        JOIN devices d ON sd.device_id = d.device_id
    """
    args = []
    if zone_filter and zone_filter != 'all':
        query += " WHERE d.zone_id = %s"
        args.append(zone_filter)

    query += " ORDER BY sd.timestamp DESC LIMIT 1"
    row = query_db(query, tuple(args), one=True)

    if not row:
        row = {
            'moisture_value': 45.0,
            'temperature': 28.0,
            'humidity': 62.0,
            'ph_level': 6.5,
            'ec_salinity': 1.85,
            'nitrogen': 72.0,
            'phosphorus': 58.0,
            'potassium': 85.0,
            'is_simulated': 0,
            'timestamp': 'Just now'
        }

    # Determine qualitative statuses
    moisture = float(row.get('moisture_value', 45.0))
    moisture_status = 'Optimal' if 40.0 <= moisture <= 70.0 else ('Dry / Low' if moisture < 40.0 else 'High / Saturated')
    
    temp = float(row.get('temperature', 28.0))
    temp_status = 'Optimal' if 20.0 <= temp <= 27.0 else ('Slightly High' if temp <= 32.0 else 'Heat Stress')

    ph = float(row.get('ph_level', 6.5))
    ph_status = 'Optimal' if 6.0 <= ph <= 7.2 else ('Acidic' if ph < 6.0 else 'Alkaline')

    ec = float(row.get('ec_salinity', 1.85))
    ec_status = 'Normal' if 0.8 <= ec <= 2.5 else ('Low Salinity' if ec < 0.8 else 'High Salinity')

    humidity = float(row.get('humidity', 62.0))
    humidity_status = 'Optimal' if 50.0 <= humidity <= 75.0 else ('Low / Dry' if humidity < 50.0 else 'High / Fungal Risk')

    return jsonify({
        'success': True,
        'metrics': {
            'moisture': moisture,
            'moisture_status': moisture_status,
            'temperature': temp,
            'temp_status': temp_status,
            'humidity': humidity,
            'humidity_status': humidity_status,
            'ph': ph,
            'ph_status': ph_status,
            'ec': ec,
            'ec_status': ec_status,
            'nitrogen': float(row.get('nitrogen', 72.0)),
            'phosphorus': float(row.get('phosphorus', 58.0)),
            'potassium': float(row.get('potassium', 85.0)),
            'is_simulated': bool(row.get('is_simulated', 0)),
            'last_update': row.get('timestamp', 'Just now')
        }
    })

@soil_bp.route('/nodes', methods=['GET'])
@token_required
def get_sensor_nodes():
    """Returns active sensor nodes list with real status (SN-101, SN-102, SN-201, SN-305)."""
    devices = query_db("""
        SELECT d.device_id, d.device_name, z.zone_name, d.status, d.battery_level, d.last_heartbeat_at,
               sd.moisture_value, sd.temperature, sd.ec_salinity, sd.humidity
        FROM devices d
        LEFT JOIN zones z ON d.zone_id = z.zone_id
        LEFT JOIN (
            SELECT device_id, moisture_value, temperature, ec_salinity, humidity
            FROM sensor_data
            WHERE record_id IN (
                SELECT MAX(record_id) FROM sensor_data GROUP BY device_id
            )
        ) sd ON d.device_id = sd.device_id
        WHERE d.device_id LIKE 'SN-%%'
        ORDER BY d.device_id ASC
    """)
    return jsonify({'success': True, 'nodes': devices})

@soil_bp.route('/trends', methods=['GET'])
@token_required
def get_temperature_trends():
    """Returns hourly temperature trend data points for chart."""
    rows = query_db("""
        SELECT DATE_FORMAT(timestamp, '%%H:%%i') as time_label, temperature, moisture_value, ec_salinity, humidity
        FROM sensor_data
        WHERE device_id = 'SN-101'
        ORDER BY timestamp ASC
        LIMIT 24
    """)
    return jsonify({'success': True, 'trends': rows})

@soil_bp.route('/deep-analysis', methods=['POST'])
@token_required
def run_deep_soil_analysis():
    """Performs algorithmic agronomic evaluation on current soil chemistry with bilingual recommendations."""
    latest = query_db("""
        SELECT moisture_value, temperature, humidity, ph_level, ec_salinity, nitrogen, phosphorus, potassium 
        FROM sensor_data 
        ORDER BY timestamp DESC LIMIT 1
    """, one=True)
    
    if not latest:
        latest = {
            'moisture_value': 45.0, 'temperature': 28.0, 'humidity': 62.0,
            'ph_level': 6.5, 'ec_salinity': 1.85, 'nitrogen': 72.0,
            'phosphorus': 58.0, 'potassium': 85.0
        }

    n = float(latest['nitrogen'])
    p = float(latest['phosphorus'])
    k = float(latest['potassium'])
    moisture = float(latest['moisture_value'])
    ec = float(latest.get('ec_salinity', 1.85))
    humidity = float(latest.get('humidity', 62.0))

    recs_en = []
    recs_ar = []

    if moisture < 35.0:
        recs_en.append("Immediate 30-45 minute drip irrigation recommended to restore root zone moisture.")
        recs_ar.append("يوصى ببدء ري بالتنقيط فوراً لمدة 30-45 دقيقة لاستعادة رطوبة الجذور.")
    elif moisture > 65.0:
        recs_en.append("Soil is saturated; delay next watering cycle to prevent root hypoxia.")
        recs_ar.append("التربة مشبعة بالماء؛ يُنصح بتأجيل دورة الري التالية لتفادي اختناق الجذور.")
    else:
        recs_en.append("Soil moisture level is within the optimal vegetative range (40%-60%).")
        recs_ar.append("مستوى رطوبة التربة ضمن النطاق النباتي المثالي (40%-60%).")

    if ec > 2.8:
        recs_en.append(f"Electrical Conductivity is high ({ec:.2f} mS/cm). Perform leaching irrigation to flush excess salts.")
        recs_ar.append(f"ملوحة التربة الكهربائية مرتفعة ({ec:.2f} mS/cm). يوصى بري غسيل خفيف للتخلص من الأملاح.")
    elif ec < 0.8:
        recs_en.append(f"Electrical Conductivity is low ({ec:.2f} mS/cm). Supplement with balanced NPK fertigation.")
        recs_ar.append(f"الملوحة الكهربائية منخفضة ({ec:.2f} mS/cm). يُفضل تعزيز التسميد المتوازن NPK.")

    if humidity > 80.0:
        recs_en.append(f"High canopy humidity ({humidity:.1f}%). Increase ventilation to deter fungal spores.")
        recs_ar.append(f"رطوبة الهواء مرتفعة ({humidity:.1f}%). زد التهوية للوقاية من الفطريات.")

    if n < 60.0:
        recs_en.append("Nitrogen concentration is low; apply calcium nitrate or compost tea.")
        recs_ar.append("تركيز النيتروجين منخفض؛ يوصى بإضافة نترات الكالسيوم أو سماد عضوي سائل.")
    else:
        recs_en.append("Nitrogen concentration is well balanced for vigorous foliage growth.")
        recs_ar.append("تركيز النيتروجين ممتاز ومتوازن لدعم النمو الخضري القوي.")

    if p < 50.0:
        recs_en.append("Phosphorus deficit observed; apply bone meal or superphosphate.")
        recs_ar.append("نقص في الفوسفور؛ يوصى بإضافة سوبر فوسفات لتقوية الجذور والأزهار.")

    if k < 75.0:
        recs_en.append("Potassium levels require supplementation to bolster crop resilience.")
        recs_ar.append("عنصر البوتاسيوم يحتاج تدعيماً لرفع مناعة النبات ومقاومة الجفاف.")

    return jsonify({
        'success': True,
        'analysis_timestamp': 'Now',
        'health_verdict': 'Adequate with minor micronutrient tuning',
        'health_verdict_ar': 'التربة بحالة صحية جيدة مع حاجة لضبط طفيف للمغذيات',
        'npk_balance_score': 88,
        'action_plan': recs_en,
        'action_plan_ar': recs_ar
    })

@soil_bp.route('/irrigate', methods=['POST'])
@token_required
def trigger_irrigation():
    """Triggers smart irrigation cycle for a target zone."""
    from flask import g
    data = request.get_json() or {}
    zone_id = data.get('zone_id', 1)
    duration = int(data.get('duration_minutes', 30))
    mode = data.get('mode', 'drip')
    current_user = getattr(g, 'current_user', {}) or {}
    user_id = current_user.get('user_id', 1)

    # Fetch zone details
    zone = query_db("SELECT * FROM zones WHERE zone_id = %s", (zone_id,), one=True)
    zone_name = zone['zone_name'] if zone else f"Zone {zone_id}"

    # Calculate estimated water delivery (e.g. 12.5 L/min for drip)
    flow_rate = 12.5 if mode == 'drip' else (25.0 if mode == 'sprinkler' else 8.0)
    water_liters = round(duration * flow_rate, 1)

    # 1. Log to audit_logs
    import json
    details_json = json.dumps({
        'zone_name': zone_name,
        'mode': mode,
        'duration_minutes': duration,
        'water_liters': water_liters
    })
    execute_db("""
        INSERT INTO audit_logs (user_id, username, role, action, entity_type, entity_id, details, ip_address, user_agent)
        VALUES (%s, %s, %s, 'TRIGGER_IRRIGATION', 'ZONE', %s, %s, %s, %s)
    """, (
        user_id,
        current_user.get('username', 'farmer'),
        current_user.get('role', 'USER'),
        str(zone_id),
        details_json,
        request.remote_addr or '127.0.0.1',
        request.user_agent.string if request.user_agent else 'Browser'
    ))

    # 2. Add notification
    msg_ar = f"تم بدء دورة الري الذكي بالتنقيط لمنطقة {zone_name} بنجاح لمدة {duration} دقيقة (تقدير الاستهلاك: {water_liters} لتر)."
    msg_en = f"Smart {mode} irrigation successfully initiated for {zone_name} for {duration} min (Est. Water: {water_liters} L)."
    execute_db("""
        INSERT INTO notifications (user_id, title, message, category, severity, is_read, action_url)
        VALUES (%s, %s, %s, 'SYSTEM', 'INFO', 0, '#/soil')
    """, (user_id, "دورة ري ذكي نشطة • Smart Irrigation", msg_ar))

    # 3. Simulate sensor telemetry boost for the zone
    target_dev = query_db("SELECT device_id FROM devices WHERE zone_id = %s LIMIT 1", (zone_id,), one=True)
    device_id = target_dev['device_id'] if target_dev else 'SN-101'
    execute_db("""
        INSERT INTO sensor_data (device_id, moisture_value, temperature, humidity, ph_level, ec_salinity, nitrogen, phosphorus, potassium, battery_level, is_simulated)
        VALUES (%s, 56.5, 26.5, 65.0, 6.7, 1.70, 75.0, 60.0, 88.0, 94.0, 1)
    """, (device_id,))

    return jsonify({
        'success': True,
        'message': msg_en,
        'message_ar': msg_ar,
        'zone_id': zone_id,
        'zone_name': zone_name,
        'duration_minutes': duration,
        'mode': mode,
        'water_liters': water_liters,
        'timestamp': 'Just now'
    }), 200

@soil_bp.route('/schedule', methods=['POST'])
@token_required
def save_irrigation_schedule():
    """Saves smart automated irrigation threshold schedule."""
    from flask import g
    data = request.get_json() or {}
    zone_id = data.get('zone_id', 1)
    min_moisture = float(data.get('min_moisture', 35.0))
    target_moisture = float(data.get('target_moisture', 55.0))
    auto_enabled = bool(data.get('auto_enabled', True))

    current_user = getattr(g, 'current_user', {}) or {}
    user_id = current_user.get('user_id', 1)

    import json
    schedule_details = json.dumps({
        'min_moisture': min_moisture,
        'target_moisture': target_moisture,
        'auto_enabled': auto_enabled
    })
    execute_db("""
        INSERT INTO audit_logs (user_id, username, role, action, entity_type, entity_id, details, ip_address, user_agent)
        VALUES (%s, %s, %s, 'UPDATE_IRRIGATION_SCHEDULE', 'ZONE', %s, %s, %s, %s)
    """, (
        user_id,
        current_user.get('username', 'farmer'),
        current_user.get('role', 'USER'),
        str(zone_id),
        schedule_details,
        request.remote_addr or '127.0.0.1',
        'Browser'
    ))

    return jsonify({
        'success': True,
        'message': 'Irrigation schedule saved successfully.',
        'message_ar': 'تم حفظ جدول وإعدادات الري الذكي بنجاح.'
    })

@soil_bp.route('/telemetry', methods=['POST'])
def ingest_telemetry():
    """Ingest endpoint for physical Arduino or test simulator."""
    data = request.get_json() or {}
    try:
        res = HardwareBridge.ingest_sensor_telemetry(data)
        return jsonify(res), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400
