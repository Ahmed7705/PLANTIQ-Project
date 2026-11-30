import csv
import io
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, Response
from backend.db import query_db
from backend.auth_utils import token_required

reports_bp = Blueprint('reports_bp', __name__)

@reports_bp.route('/generate', methods=['GET'])
@token_required
def generate_report():
    """Generates comprehensive agronomic report from real MySQL database data with zone filtering & bilingual support."""
    period = request.args.get('period', 'week').lower()
    zone_id = request.args.get('zone_id', 'all')

    days = 1 if period == 'day' else (7 if period == 'week' else 30)
    start_date = datetime.now() - timedelta(days=days)

    # 1. Soil Telemetry Averages with Zone filtering
    soil_sql = """
        SELECT AVG(sd.moisture_value) as avg_moisture,
               MIN(sd.moisture_value) as min_moisture,
               MAX(sd.moisture_value) as max_moisture,
               AVG(sd.temperature) as avg_temp,
               AVG(sd.humidity) as avg_humidity,
               AVG(sd.ph_level) as avg_ph,
               AVG(sd.ec_salinity) as avg_ec,
               AVG(sd.nitrogen) as avg_n,
               AVG(sd.phosphorus) as avg_p,
               AVG(sd.potassium) as avg_k,
               COUNT(*) as reading_count
        FROM sensor_data sd
        JOIN devices d ON sd.device_id = d.device_id
        WHERE sd.timestamp >= %s
    """
    soil_args = [start_date]
    if zone_id and zone_id != 'all':
        soil_sql += " AND d.zone_id = %s"
        soil_args.append(zone_id)

    soil_stat = query_db(soil_sql, tuple(soil_args), one=True) or {}

    # Fetch Zone Name
    zone_name = "All Agricultural Zones"
    zone_name_ar = "كافة المناطق الزراعية"
    if zone_id and zone_id != 'all':
        z_row = query_db("SELECT zone_name FROM zones WHERE zone_id = %s", (zone_id,), one=True)
        if z_row:
            zone_name = z_row['zone_name']
            zone_name_ar = f"المنطقة {z_row['zone_name']}"

    # 2. Disease Detections in Period
    diseases = query_db("""
        SELECT disease_name, health_status, COUNT(*) as count, AVG(confidence) as avg_conf
        FROM plant_health
        WHERE timestamp >= %s
        GROUP BY disease_name, health_status
    """, (start_date,))

    # 3. Pest Detections in Period
    pests = query_db("""
        SELECT pest_type, threat_level, COUNT(*) as count
        FROM pest_detections
        WHERE timestamp >= %s
        GROUP BY pest_type, threat_level
    """, (start_date,))

    # 4. Alerts in Period
    alerts_stat = query_db("""
        SELECT severity, COUNT(*) as count
        FROM alerts
        WHERE timestamp >= %s
        GROUP BY severity
    """, (start_date,))

    # Construct Agronomic Recommendations based on measured values (bilingual)
    avg_m = float(soil_stat.get('avg_moisture') or 45.0)
    avg_t = float(soil_stat.get('avg_temp') or 28.0)
    avg_ec = float(soil_stat.get('avg_ec') or 1.85)
    recommendations_en = []
    recommendations_ar = []

    if avg_m < 35.0:
        recommendations_en.append("Soil moisture reading indicates root-zone dryness (below 35%). Inspect plants with the AI camera for dehydration stress and water moderately for 3 days.")
        recommendations_ar.append("قراءة مسبار التربة تشير لجفاف نسبي في منطقة الجذور (أقل من 35%). يُنصح بفحص النبتة عبر كاميرا الجهاز وسقايتها باعتدال لمدة 3 أيام.")
    elif avg_m > 65.0:
        recommendations_en.append("High soil moisture content detected. Improve soil aeration and reduce fertilizer concentration to protect roots.")
        recommendations_ar.append("نسبة رطوبة التربة مرتفعة. يُنصح بتحسين تهوية التربة وتقليل تركيز التسميد لحماية الجذور.")
    else:
        recommendations_en.append("Soil probe telemetry shows balanced fertility suitable for Corn, Tomato, Apple, and Saudi Lavender (unsuitable for Mango or Basil).")
        recommendations_ar.append("قراءات مسبار التربة متوازنة وتناسب زراعة الذرة والطماطم والتفاح والخزامى السعودية (ولا تناسب المانجو أو الريحان).")

    if avg_ec > 2.8:
        recommendations_en.append(f"Electrical conductivity is elevated ({avg_ec:.2f} mS/cm). Amend topsoil with organic compost and avoid salt-sensitive herbs like Basil.")
        recommendations_ar.append(f"الملوحة الكهربائية مرتفعة ({avg_ec:.2f} mS/cm). يُنصح بتحسين التربة السطحية بالسماد العضوي وتجنب زراعة النباتات الحساسة للملوحة مثل الريحان.")
    else:
        recommendations_en.append("Soil electrical conductivity and pH are optimal for nutrient uptake and recommended field crops.")
        recommendations_ar.append("درجة ملوحة وحموضة التربة متوازنة ومثالية لامتصاص العناصر الغذائية للمحاصيل المقترحة.")

    if any(d['health_status'] == 'DISEASED' for d in diseases):
        recommendations_en.append("Active foliar blights detected during period. Maintain copper fungicide protocol and crop pruning.")
        recommendations_ar.append("تم رصد إصابات فطرية في الأوراق خلال الفترة. يجب مواصلة الرش الوقائي بمبيد نحاسي وتقليم الأوراق المصابة.")

    if sum(p['count'] for p in pests) > 5:
        recommendations_en.append("Avian intrusion frequency was elevated. Continue acoustic deterrent auto-trigger cycle.")
        recommendations_ar.append("نشاط الطيور والآفات مرتفع في الحقل. استمر في تفعيل نظام المكافحة الصوتية التلقائي.")

    period_labels = {
        'day': ('24 Hours', 'آخر 24 ساعة'),
        'week': ('Past 7 Days', 'آخر 7 أيام'),
        'month': ('Past 30 Days', 'آخر 30 يوماً')
    }
    p_en, p_ar = period_labels.get(period, ('Past 7 Days', 'آخر 7 أيام'))

    return jsonify({
        'success': True,
        'report': {
            'academic_header': {
                'institution_en': 'Jazan University • College of Computer Science & Information Technology',
                'institution_ar': 'جامعة جازان • كلية علوم الحاسب وتقنية المعلومات',
                'project_name': 'PlantIQ - Autonomous Precision Agriculture Platform',
                'supervisor_en': 'Supervised by: Prof. Dr. Alaa Ibrahim Elsouri',
                'supervisor_ar': 'إشراف: أ.د. علاء إبراهيم السوري',
                'standard_compliance': 'Times New Roman 14pt/13pt/12pt Academic Print Compliance'
            },
            'period': p_en,
            'period_ar': p_ar,
            'period_key': period,
            'zone_id': zone_id,
            'zone_name': zone_name,
            'zone_name_ar': zone_name_ar,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'date_range': f"{start_date.strftime('%b %d, %Y')} - {datetime.now().strftime('%b %d, %Y')}",
            'soil_summary': {
                'avg_moisture': round(avg_m, 1),
                'min_moisture': round(float(soil_stat.get('min_moisture') or 38.0), 1),
                'max_moisture': round(float(soil_stat.get('max_moisture') or 50.0), 1),
                'avg_temperature': round(avg_t, 1),
                'avg_humidity': round(float(soil_stat.get('avg_humidity') or 62.0), 1),
                'avg_ph': round(float(soil_stat.get('avg_ph') or 6.5), 2),
                'avg_ec': round(avg_ec, 2),
                'avg_nitrogen': round(float(soil_stat.get('avg_n') or 72.0), 1),
                'avg_phosphorus': round(float(soil_stat.get('avg_p') or 58.0), 1),
                'avg_potassium': round(float(soil_stat.get('avg_k') or 85.0), 1),
                'total_readings': soil_stat.get('reading_count', 0)
            },
            'disease_summary': diseases,
            'pest_summary': pests,
            'alerts_summary': alerts_stat,
            'recommendations': recommendations_en,
            'recommendations_ar': recommendations_ar
        }
    })

@reports_bp.route('/export', methods=['GET'])
@token_required
def export_report_csv():
    """Exports actual CSV agronomic dataset."""
    period = request.args.get('period', 'week').lower()
    zone_id = request.args.get('zone_id', 'all')
    days = 1 if period == 'day' else (7 if period == 'week' else 30)
    start_date = datetime.now() - timedelta(days=days)

    query = """
        SELECT sd.timestamp, d.device_name, COALESCE(z.zone_name, 'Zone A') as zone_name,
               sd.moisture_value, sd.temperature, sd.humidity, sd.ph_level, sd.ec_salinity,
               sd.nitrogen, sd.phosphorus, sd.potassium, sd.battery_level
        FROM sensor_data sd
        JOIN devices d ON sd.device_id = d.device_id
        LEFT JOIN zones z ON d.zone_id = z.zone_id
        WHERE sd.timestamp >= %s
    """
    args = [start_date]
    if zone_id and zone_id != 'all':
        query += " AND d.zone_id = %s"
        args.append(zone_id)

    query += " ORDER BY sd.timestamp DESC LIMIT 1000"
    rows = query_db(query, tuple(args))

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Timestamp', 'Device Name', 'Zone', 'Moisture (%)', 'Temperature (C)',
        'Humidity (%)', 'Soil pH', 'EC Salinity (mS/cm)', 'Nitrogen (mg/kg)',
        'Phosphorus (mg/kg)', 'Potassium (mg/kg)', 'Battery Level (%)'
    ])

    for r in rows:
        writer.writerow([
            r['timestamp'], r['device_name'], r['zone_name'],
            r['moisture_value'], r['temperature'], r['humidity'],
            r['ph_level'], r['ec_salinity'], r['nitrogen'],
            r['phosphorus'], r['potassium'], r['battery_level']
        ])

    filename = f"PlantIQ_Agronomic_Telemetry_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@reports_bp.route('/history', methods=['GET'])
@token_required
def get_historical_records():
    """Returns combined historical audit of sensors, alerts, plant health, and detections with filters."""
    category = request.args.get('category', 'all').lower()
    timeframe = request.args.get('timeframe', 'all').lower()
    search = request.args.get('search', '').strip().lower()
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 25))
    offset = (page - 1) * limit

    # Timeframe SQL conditions
    time_cond_sd = ""
    time_cond_ph = ""
    time_cond_pd = ""
    time_cond_al = ""

    if timeframe == 'today':
        time_cond_sd = " WHERE sd.timestamp >= NOW() - INTERVAL 24 HOUR"
        time_cond_ph = " WHERE timestamp >= NOW() - INTERVAL 24 HOUR"
        time_cond_pd = " WHERE timestamp >= NOW() - INTERVAL 24 HOUR"
        time_cond_al = " WHERE timestamp >= NOW() - INTERVAL 24 HOUR"
    elif timeframe == '7d':
        time_cond_sd = " WHERE sd.timestamp >= NOW() - INTERVAL 7 DAY"
        time_cond_ph = " WHERE timestamp >= NOW() - INTERVAL 7 DAY"
        time_cond_pd = " WHERE timestamp >= NOW() - INTERVAL 7 DAY"
        time_cond_al = " WHERE timestamp >= NOW() - INTERVAL 7 DAY"
    elif timeframe == '30d':
        time_cond_sd = " WHERE sd.timestamp >= NOW() - INTERVAL 30 DAY"
        time_cond_ph = " WHERE timestamp >= NOW() - INTERVAL 30 DAY"
        time_cond_pd = " WHERE timestamp >= NOW() - INTERVAL 30 DAY"
        time_cond_al = " WHERE timestamp >= NOW() - INTERVAL 30 DAY"

    # Query KPI counts
    sensors_c = query_db(f"SELECT COUNT(*) as c FROM sensor_data sd {time_cond_sd}", one=True)['c']
    diseases_c = query_db(f"SELECT COUNT(*) as c FROM plant_health {time_cond_ph}", one=True)['c']
    pests_c = query_db(f"SELECT COUNT(*) as c FROM pest_detections {time_cond_pd}", one=True)['c']
    alerts_c = query_db(f"SELECT COUNT(*) as c FROM alerts {time_cond_al}", one=True)['c']

    # Build queries per category
    if category == 'sensors':
        sql = f"""
            SELECT 'SENSOR' as record_type, sd.record_id as id, d.device_name as source,
                   CONCAT('Moisture: ', sd.moisture_value, '%%, Temp: ', sd.temperature, '°C, pH: ', sd.ph_level, ', EC: ', sd.ec_salinity, ' mS/cm') as summary,
                   'OPTIMAL' as badge_level, sd.timestamp
            FROM sensor_data sd
            JOIN devices d ON sd.device_id = d.device_id
            {time_cond_sd}
            ORDER BY sd.timestamp DESC LIMIT %s OFFSET %s
        """
        rows = query_db(sql, (limit, offset))
        total_matched = sensors_c

    elif category == 'diseases':
        sql = f"""
            SELECT 'DISEASE' as record_type, health_id as id, COALESCE(plant_type, 'Foliage') as source,
                   CONCAT(disease_name, ' (', ROUND(confidence), '%%) - ', health_status) as summary,
                   health_status as badge_level, timestamp
            FROM plant_health
            {time_cond_ph}
            ORDER BY timestamp DESC LIMIT %s OFFSET %s
        """
        rows = query_db(sql, (limit, offset))
        total_matched = diseases_c

    elif category == 'detections' or category == 'pests':
        sql = f"""
            SELECT 'PEST' as record_type, detection_id as id, camera_name as source,
                   CONCAT(pest_type, ' (', ROUND(confidence), '%%) - Threat: ', threat_level) as summary,
                   threat_level as badge_level, timestamp
            FROM pest_detections
            {time_cond_pd}
            ORDER BY timestamp DESC LIMIT %s OFFSET %s
        """
        rows = query_db(sql, (limit, offset))
        total_matched = pests_c

    elif category == 'alerts':
        sql = f"""
            SELECT 'ALERT' as record_type, alert_id as id, COALESCE(device_id, 'SYSTEM') as source,
                   title as summary, severity as badge_level, timestamp
            FROM alerts
            {time_cond_al}
            ORDER BY timestamp DESC LIMIT %s OFFSET %s
        """
        rows = query_db(sql, (limit, offset))
        total_matched = alerts_c

    else:
        # All combined
        sql = f"""
            SELECT 'SENSOR' as record_type, sd.record_id as id, d.device_name as source,
                   CONCAT('Moisture: ', sd.moisture_value, '%%, Temp: ', sd.temperature, '°C, pH: ', sd.ph_level) as summary,
                   'OPTIMAL' as badge_level, sd.timestamp
            FROM sensor_data sd
            JOIN devices d ON sd.device_id = d.device_id
            {time_cond_sd}
            UNION ALL
            SELECT 'DISEASE' as record_type, health_id as id, COALESCE(plant_type, 'Foliage') as source,
                   CONCAT(disease_name, ' (', ROUND(confidence), '%%)') as summary,
                   health_status as badge_level, timestamp
            FROM plant_health
            {time_cond_ph}
            UNION ALL
            SELECT 'PEST' as record_type, detection_id as id, camera_name as source,
                   CONCAT(pest_type, ' (', ROUND(confidence), '%%)') as summary,
                   threat_level as badge_level, timestamp
            FROM pest_detections
            {time_cond_pd}
            UNION ALL
            SELECT 'ALERT' as record_type, alert_id as id, COALESCE(device_id, 'SYSTEM') as source,
                   title as summary, severity as badge_level, timestamp
            FROM alerts
            {time_cond_al}
            ORDER BY timestamp DESC LIMIT %s OFFSET %s
        """
        rows = query_db(sql, (limit, offset))
        total_matched = sensors_c + diseases_c + pests_c + alerts_c

    # In-memory filter if search keyword is provided
    if search:
        rows = [r for r in rows if search in str(r.get('summary', '')).lower() or search in str(r.get('source', '')).lower()]

    return jsonify({
        'success': True,
        'records': rows,
        'total': total_matched,
        'page': page,
        'limit': limit,
        'counts': {
            'total': sensors_c + diseases_c + pests_c + alerts_c,
            'sensors': sensors_c,
            'diseases': diseases_c,
            'pests': pests_c,
            'alerts': alerts_c
        }
    })

@reports_bp.route('/history/export', methods=['GET'])
@token_required
def export_historical_records_csv():
    """Exports historical events as CSV file."""
    category = request.args.get('category', 'all').lower()
    timeframe = request.args.get('timeframe', 'all').lower()

    # Timeframe condition
    cond = ""
    if timeframe == 'today':
        cond = "WHERE timestamp >= NOW() - INTERVAL 24 HOUR"
    elif timeframe == '7d':
        cond = "WHERE timestamp >= NOW() - INTERVAL 7 DAY"
    elif timeframe == '30d':
        cond = "WHERE timestamp >= NOW() - INTERVAL 30 DAY"

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Timestamp', 'Type', 'Source', 'Summary & Description', 'Severity / Status'])

    if category == 'sensors':
        rows = query_db(f"SELECT sd.timestamp, 'SENSOR' as type, d.device_name as source, CONCAT('Moisture: ', sd.moisture_value, '%%, Temp: ', sd.temperature, 'C, pH: ', sd.ph_level) as summary, 'OPTIMAL' as status FROM sensor_data sd JOIN devices d ON sd.device_id = d.device_id {cond.replace('timestamp', 'sd.timestamp')} ORDER BY sd.timestamp DESC LIMIT 1000")
    elif category == 'diseases':
        rows = query_db(f"SELECT timestamp, 'DISEASE' as type, plant_type as source, CONCAT(disease_name, ' (', ROUND(confidence), '%%)') as summary, health_status as status FROM plant_health {cond} ORDER BY timestamp DESC LIMIT 1000")
    elif category == 'pests':
        rows = query_db(f"SELECT timestamp, 'PEST' as type, camera_name as source, CONCAT(pest_type, ' (', ROUND(confidence), '%%)') as summary, threat_level as status FROM pest_detections {cond} ORDER BY timestamp DESC LIMIT 1000")
    elif category == 'alerts':
        rows = query_db(f"SELECT timestamp, 'ALERT' as type, device_id as source, title as summary, severity as status FROM alerts {cond} ORDER BY timestamp DESC LIMIT 1000")
    else:
        rows = query_db(f"""
            SELECT sd.timestamp, 'SENSOR' as type, d.device_name as source, CONCAT('Moisture: ', sd.moisture_value, '%%, Temp: ', sd.temperature, 'C') as summary, 'OPTIMAL' as status FROM sensor_data sd JOIN devices d ON sd.device_id = d.device_id {cond.replace('timestamp', 'sd.timestamp')}
            UNION ALL
            SELECT timestamp, 'DISEASE' as type, plant_type as source, disease_name as summary, health_status as status FROM plant_health {cond}
            UNION ALL
            SELECT timestamp, 'PEST' as type, camera_name as source, pest_type as summary, threat_level as status FROM pest_detections {cond}
            UNION ALL
            SELECT timestamp, 'ALERT' as type, device_id as source, title as summary, severity as status FROM alerts {cond}
            ORDER BY timestamp DESC LIMIT 1500
        """)

    for r in rows:
        writer.writerow([r['timestamp'], r['type'], r['source'] or 'System', r['summary'], r['status']])

    filename = f"PlantIQ_History_Logs_{category}_{timeframe}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
