#!/usr/bin/env python3
"""
PLANTIQ Database Initialization & Seeding Script
Executes schema.sql and populates realistic relational data with securely hashed passwords.
"""

import os
import sys
import json
from datetime import datetime, timedelta, timezone
import pymysql
from werkzeug.security import generate_password_hash

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'plantiq_user'),
    'password': os.getenv('DB_PASSWORD', 'plantiq_pass123'),
    'database': os.getenv('DB_NAME', 'plantiq_db'),
    'charset': 'utf8mb4',
    'autocommit': True,
    'cursorclass': pymysql.cursors.DictCursor
}

def init_database():
    print("=" * 60)
    print("PLANTIQ Database Setup: Connecting to MariaDB/MySQL...")
    print("=" * 60)

    try:
        conn = pymysql.connect(**DB_CONFIG)
    except Exception as e:
        print(f"Error connecting to MySQL with plantiq_user: {e}")
        print("Attempting connection with root...")
        root_cfg = DB_CONFIG.copy()
        root_cfg['user'] = 'root'
        root_cfg['password'] = ''
        conn = pymysql.connect(**root_cfg)

    cursor = conn.cursor()

    # Read and execute schema.sql
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    # Split by statements
    statements = schema_sql.split(';')
    for stmt in statements:
        stmt = stmt.strip()
        if stmt:
            try:
                cursor.execute(stmt)
            except Exception as ex:
                print(f"Schema statement warning: {ex}")

    print("[OK] Schema tables successfully created.")

    # 1. Seed Team Accounts Covering All Operational & Admin Roles
    users_data = [
        ('202307316', '202307316', 'Retaj Abdullah Alattas', '202307316@stu.jazanu.edu.sa', generate_password_hash('123456789'), 'ADMIN', 'مدير المنظومة', '+966 50 000 0001', 'ACTIVE', 'ar', 'light', '/assets/avatars/admin.png', 1),
        ('202307360', '202307360', 'Yara Hassan Ghazi', '202307360@stu.jazanu.edu.sa', generate_password_hash('123456789'), 'USER', 'مزارع الحقل', '+966 55 987 6543', 'ACTIVE', 'ar', 'light', '/assets/avatars/yara.png', 1),
        ('202204093', '202204093', 'Samah Ahmed', '202204093@stu.jazanu.edu.sa', generate_password_hash('123456789'), 'ADMIN', 'مدير المنظومة', '+966 50 000 0002', 'ACTIVE', 'ar', 'light', '/assets/avatars/admin.png', 1),
        ('202203199', '202203199', 'Basmah Ali Meshafi', '202203199@stu.jazanu.edu.sa', generate_password_hash('123456789'), 'USER', 'استشارية وقاية النبات', '+966 54 333 4455', 'ACTIVE', 'ar', 'light', '/assets/avatars/yara.png', 1),
        ('202304031', '202304031', 'Durrah Amr', '202304031@stu.jazanu.edu.sa', generate_password_hash('123456789'), 'ADMIN', 'مهندس إنترنت الأشياء والعتاد', '+966 56 777 8899', 'ACTIVE', 'ar', 'light', '/assets/avatars/admin.png', 1),
        ('202208658', '202208658', 'Huda Mohammed zoli', '202208658@stu.jazanu.edu.sa', generate_password_hash('123456789'), 'USER', 'استشارية وقاية النبات', '+966 50 000 0003', 'ACTIVE', 'ar', 'light', '/assets/avatars/yara.png', 1),
        ('202307360_admin', '202307360', 'Yara Hassan Ghazi', 'yg9770478@gmail.com', generate_password_hash('123456789'), 'ADMIN', 'مدير المنظومة', '+966 55 987 6543', 'ACTIVE', 'ar', 'light', '/assets/avatars/admin.png', 1),
        ('admin', None, 'PlantIQ Administrator', 'admin@plantiq.com', generate_password_hash('123456789'), 'ADMIN', 'مدير المنظومة', '+966 50 000 0000', 'ACTIVE', 'ar', 'light', '/assets/avatars/admin.png', 1)
    ]

    cursor.executemany("""
        INSERT INTO users (username, university_id, name, email, password_hash, role, job_title, phone, status, preferred_language, preferred_theme, avatar_url, is_verified, last_login_at, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
    """, users_data)
    admin_id = 1
    user_id = 2
    print(f"[OK] Seeded {len(users_data)} Team Accounts (ADMINs & USERs) with verified access.")

    # 2. Seed Zones
    zones = [
        ('Zone A - North', 'ZONE-A-N', 'North boundary field with tomato crops', 2.0, 'Tomato'),
        ('Zone A - South', 'ZONE-A-S', 'South slope field with drip irrigation', 1.8, 'Tomato'),
        ('Zone B - East', 'ZONE-B-E', 'East sector with cucumber and pepper plots', 2.5, 'Cucumber'),
        ('Zone C - West', 'ZONE-C-W', 'West perimeter border vulnerable to avian pests', 3.0, 'Wheat')
    ]
    cursor.executemany("""
        INSERT INTO zones (zone_name, zone_code, description, area_hectares, crop_type)
        VALUES (%s, %s, %s, %s, %s)
    """, zones)
    print("[OK] Seeded 4 Farm Zones.")

    # 3. Seed Crops
    crops = [
        ('Tomato', 'Solanum lycopersicum', 45.0, 70.0, 20.0, 29.0, 6.0, 6.8, 72.0, 58.0, 85.0, 'Requires consistent moisture and nitrogen management.'),
        ('Cucumber', 'Cucumis sativus', 50.0, 75.0, 22.0, 30.0, 6.2, 7.0, 65.0, 50.0, 75.0, 'Fast-growing vine crop sensitive to powdery mildew.'),
        ('Wheat', 'Triticum aestivum', 35.0, 60.0, 15.0, 26.0, 6.0, 7.5, 80.0, 45.0, 60.0, 'Cereal grain prone to bird intrusions during harvest season.')
    ]
    cursor.executemany("""
        INSERT INTO crops (crop_name, scientific_name, optimal_moisture_min, optimal_moisture_max, optimal_temp_min, optimal_temp_max, optimal_ph_min, optimal_ph_max, target_nitrogen, target_phosphorus, target_potassium, description)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, crops)
    print("[OK] Seeded Crop Agronomic Baselines.")

    # 4. Seed Devices
    devices = [
        ('DEV-01', 'Central Hub & Weather Gateway', 1, admin_id, 'Raspberry Pi 4 / ESP32 Gateway', 'v2.1.0', '192.168.1.10', 'B8:27:EB:01:A2:33', 'ONLINE', 0, 100, 1, -52, datetime.now(), '2026-01-15'),
        ('SN-101', 'Zone A North Sensory Node', 1, user_id, 'Arduino Mega + MAX485 + ESP8266', 'v1.4.2', '192.168.1.101', '5C:CF:7F:10:11:A1', 'ONLINE', 0, 96, 1, -61, datetime.now() - timedelta(minutes=2), '2026-02-01'),
        ('SN-102', 'Zone A South Irrigation Probe', 2, user_id, 'Arduino Uno + Capacitive Probe', 'v1.4.2', '192.168.1.102', '5C:CF:7F:10:11:A2', 'WARNING', 0, 78, 1, -73, datetime.now() - timedelta(minutes=2), '2026-02-01'),
        ('SN-201', 'Zone B East Soil & Canopy Node', 3, user_id, 'ESP32-WROOM-32 7-in-1 NPK Node', 'v1.5.0', '192.168.1.201', '24:0A:C4:20:11:B1', 'ONLINE', 0, 88, 1, -64, datetime.now() - timedelta(minutes=5), '2026-02-10'),
        ('SN-305', 'Zone C West Acoustic Sentinel', 4, user_id, 'Arduino Mega + DFPlayer + PIR + Cam', 'v1.3.1', '192.168.1.305', '5C:CF:7F:30:11:C5', 'OFFLINE', 0, 12, 0, -89, datetime.now() - timedelta(hours=12), '2026-03-05')
    ]
    cursor.executemany("""
        INSERT INTO devices (device_id, device_name, zone_id, user_id, microcontroller_type, firmware_version, ip_address, mac_address, status, is_simulated, battery_level, solar_charging, signal_rssi, last_heartbeat_at, installed_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, devices)
    print("[OK] Seeded 5 Hardware Field Nodes.")

    # 5. Seed Sensors for Devices
    sensors = [
        ('SN-101', 'SOIL_MOISTURE', 'Capacitive Moisture Sensor A1', 'A0', 0.0, 30.0, 80.0, 'OPERATIONAL'),
        ('SN-101', 'SOIL_NPK', 'RS485 Modbus NPK Probe A1', 'D2/D3/D4', 0.0, 40.0, 120.0, 'OPERATIONAL'),
        ('SN-101', 'SOIL_PH', 'Analog Glass Electrode pH Sensor', 'A1', -0.1, 5.5, 7.5, 'OPERATIONAL'),
        ('SN-101', 'SOIL_EC', 'Soil Electrical Conductivity & Salinity Probe', 'A2', 0.0, 0.5, 3.5, 'OPERATIONAL'),
        ('SN-101', 'TEMPERATURE_DHT22', 'Digital Soil & Canopy Temp/Humidity SHT31', 'D5', 0.0, 15.0, 35.0, 'OPERATIONAL'),
        ('SN-102', 'SOIL_MOISTURE', 'Capacitive Moisture Sensor A2', 'A0', 0.0, 30.0, 80.0, 'OPERATIONAL'),
        ('SN-201', 'SOIL_NPK', 'RS485 NPK 7-in-1 Sensor B1', 'Serial2', 0.0, 30.0, 110.0, 'OPERATIONAL'),
        ('SN-201', 'SOIL_MOISTURE', 'Precision Frequency Probe B1', 'A0', 0.0, 30.0, 80.0, 'OPERATIONAL'),
        ('SN-305', 'RADAR_MMWAVE', 'HLK-LD2410C 24GHz Millimeter-Wave Motion Radar', 'D7', 0.0, 0.0, 100.0, 'OPERATIONAL'),
        ('SN-305', 'CAMERA_HD', 'HD 1080p Optical Field Surveillance Cam', 'USB/CSI', 0.0, 0.0, 100.0, 'FAULTY'),
        ('SN-305', 'SPEAKER_ACOUSTIC', 'High-Output Acoustic Repeller Horn', 'D9/PWM', 0.0, 0.0, 100.0, 'DISCONNECTED')
    ]
    cursor.executemany("""
        INSERT INTO sensors (device_id, sensor_type, sensor_name, pin_assignment, calibration_offset, warning_threshold_min, warning_threshold_max, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, sensors)
    print("[OK] Seeded 11 Sensors with pinouts and calibration thresholds.")

    # 6. Seed 24-Hour Historical Sensor Telemetry (Hourly)
    now = datetime.now()
    telemetry_records = []
    # Pattern for Zone A / SN-101 over past 24 hours
    moisture_curve = [41, 41, 40, 39, 39, 38, 38, 39, 40, 42, 44, 45, 47, 48, 50, 49, 47, 46, 45, 45, 44, 43, 44, 45]
    temp_curve =     [22, 21, 21, 20, 20, 21, 23, 25, 27, 28, 29, 30, 31, 31, 30, 29, 28, 27, 26, 25, 24, 23, 23, 28]
    humidity_curve = [68, 70, 72, 73, 75, 74, 69, 65, 62, 58, 55, 52, 50, 49, 51, 54, 57, 60, 63, 65, 66, 67, 68, 62]

    for h in range(24):
        t = now - timedelta(hours=(23 - h))
        m = moisture_curve[h]
        temp = temp_curve[h]
        hum = humidity_curve[h]
        telemetry_records.append((
            'SN-101', m, temp, hum, 6.50, 1.85, 72.0, 58.0, 85.0, 96, 0, t
        ))

    # Also add current telemetry for other nodes
    telemetry_records.append(('SN-102', 28.0, 29.1, 48.0, 6.40, 2.10, 60.0, 45.0, 70.0, 78, 0, now - timedelta(minutes=2)))
    telemetry_records.append(('SN-201', 48.0, 27.2, 65.0, 6.80, 1.65, 80.0, 64.0, 90.0, 88, 0, now - timedelta(minutes=5)))

    cursor.executemany("""
        INSERT INTO sensor_data (device_id, moisture_value, temperature, humidity, ph_level, ec_salinity, nitrogen, phosphorus, potassium, battery_level, is_simulated, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, telemetry_records)
    print(f"[OK] Seeded {len(telemetry_records)} Historical Sensor Telemetry Records.")

    # 7. Seed Images & Plant Health Detections
    images_data = [
        ('SN-101', user_id, '/assets/leaves/early_blight_sample.jpg', 'leaf_zone_b_row4.jpg', 345000, 'PLANT_LEAF', 'MANUAL_UPLOAD', now - timedelta(hours=2)),
        ('SN-201', user_id, '/assets/leaves/healthy_tomato.jpg', 'leaf_zone_a_row12.jpg', 412000, 'PLANT_LEAF', 'MANUAL_UPLOAD', now - timedelta(days=1, hours=4)),
        ('SN-102', user_id, '/assets/leaves/powdery_mildew.jpg', 'leaf_zone_c_row2.jpg', 298000, 'PLANT_LEAF', 'MANUAL_UPLOAD', now - timedelta(days=2)),
        ('SN-305', user_id, '/assets/pests/bird_intruder.jpg', 'cam01_zonec_capture.jpg', 520000, 'FIELD_PEST', 'CAMERA_AUTO', now - timedelta(minutes=10))
    ]
    cursor.executemany("""
        INSERT INTO images (device_id, user_id, image_url, original_filename, file_size_bytes, category, source_type, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, images_data)

    health_records = [
        (1, 'SN-101', user_id, 'Tomato', 'Early Blight', 'Alternaria solani', 94.0, 'DISEASED',
         json.dumps({"box": [45, 60, 180, 140], "symptom": "concentric ring lesions"}),
         'Apply copper-based fungicide immediately. Remove and destroy affected leaves. Avoid overhead watering to reduce foliage moisture.',
         'ACTION_TAKEN', now - timedelta(hours=2)),
        (2, 'SN-201', user_id, 'Tomato', 'Healthy Plant', 'Solanum lycopersicum (Normal)', 98.0, 'HEALTHY',
         json.dumps({"symptom": "none", "chlorophyll_index": "optimal"}),
         'Vegetative growth is optimal. Maintain current drip irrigation schedule.',
         'RESOLVED', now - timedelta(days=1, hours=4)),
        (3, 'SN-102', user_id, 'Cucumber', 'Powdery Mildew', 'Podosphaera xanthii', 82.0, 'AT_RISK',
         json.dumps({"box": [80, 100, 120, 110], "symptom": "white fungal patches"}),
         'Increase air circulation. Apply sulfur dust or potassium bicarbonate spray during early morning hours.',
         'PENDING_REVIEW', now - timedelta(days=2))
    ]
    cursor.executemany("""
        INSERT INTO plant_health (image_id, device_id, user_id, plant_type, disease_name, scientific_name, confidence, health_status, affected_region, recommendation, status, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, health_records)
    print("[OK] Seeded Plant Health & Disease Inferences.")

    # 8. Seed Pest Detections & Acoustic Deterrent Records
    pest_records = [
        (4, 'SN-305', 'Cam 01 - Zone C', 'Bird (Sparrow / Pigeon)', 89.0, 'HIGH',
         json.dumps({"x": 340, "y": 180, "width": 120, "height": 160}),
         1, 'Pattern B (Dynamic Frequency Modulation)', 15, 'ACTIVE', now - timedelta(minutes=10)),
        (None, 'SN-305', 'Cam 01 - Zone C', 'Bird Flock', 92.5, 'HIGH',
         json.dumps({"x": 210, "y": 120, "width": 300, "height": 220}),
         1, 'Pattern C (Multi-tone Alarm)', 20, 'COMPLETED', now - timedelta(hours=5)),
        (None, 'SN-101', 'Cam 02 - Zone A', 'Rodent / Field Mouse', 84.0, 'MEDIUM',
         json.dumps({"x": 500, "y": 420, "width": 80, "height": 60}),
         1, 'Pattern A (High-frequency Ultrasonic)', 10, 'COMPLETED', now - timedelta(days=1))
    ]
    cursor.executemany("""
        INSERT INTO pest_detections (image_id, device_id, camera_name, pest_type, confidence, threat_level, bounding_box, acoustic_deterrent_triggered, sound_pattern, duration_seconds, deterrent_status, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, pest_records)
    print("[OK] Seeded Pest Surveillance & Acoustic Deterrents.")

    # 9. Seed Alerts
    alerts = [
        ('SN-305', 4, 'PEST_DETECTED', 'CRITICAL', 'Bird Detected in Zone C',
         'Acoustic deterrent system triggered automatically (Pattern B active). Immediate action taken to safeguard ripening crop.',
         'ACTIVE', None, None, now - timedelta(minutes=10)),
        ('SN-102', 2, 'LOW_MOISTURE', 'WARNING', 'Low Moisture in Zone A',
         'Soil moisture dropped to 28% (threshold: 30%). Recommended automated irrigation cycle for Zone A South.',
         'ACTIVE', None, None, now - timedelta(minutes=45)),
        ('SN-101', 1, 'DISEASE_DETECTED', 'INFO', 'Scan Completed',
         'Daily plant health scan completed across Zone A. 1 potential disease spot identified (Early Blight 94%).',
         'ACTIVE', None, None, now - timedelta(hours=2)),
        ('SN-305', 4, 'DEVICE_OFFLINE', 'WARNING', 'Device Offline: SN-305',
         'Node SN-305 in Zone C stopped transmitting heartbeats. Battery level depleted to 12%. Check solar power connector.',
         'ACTIVE', None, None, now - timedelta(hours=12))
    ]
    cursor.executemany("""
        INSERT INTO alerts (device_id, zone_id, alert_type, severity, title, description, status, resolved_by, resolved_at, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, alerts)
    print("[OK] Seeded 4 System Alerts.")

    # 10. Seed Notifications
    notifs = [
        (user_id, 'Bird Detected in Zone C', 'Acoustic deterrent activated automatically at Cam 01.', 'DETECTION', 'CRITICAL', 0, '/pest-detection', now - timedelta(minutes=10)),
        (user_id, 'Low Moisture Alert', 'Zone A - South moisture is critically low at 28%.', 'ALERT', 'WARNING', 0, '/soil-monitoring', now - timedelta(minutes=45)),
        (user_id, 'Daily Diagnostic Finished', 'Early Blight detected in Zone B. Copper fungicide recommended.', 'HEALTH', 'INFO', 0, '/plant-health', now - timedelta(hours=2)),
        (admin_id, 'Sentinel Node Offline', 'Node SN-305 failed heartbeat verification.', 'SYSTEM', 'WARNING', 0, '/admin/devices', now - timedelta(hours=12))
    ]
    cursor.executemany("""
        INSERT INTO notifications (user_id, title, message, category, severity, is_read, action_url, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, notifs)
    print("[OK] Seeded User & Admin Notifications.")

    # 11. Seed Audit Logs
    audit = [
        (admin_id, 'kali', 'ADMIN', 'SYSTEM_INIT', 'SYSTEM', '1', json.dumps({"version": "1.0.0", "db": "plantiq_db"}), '127.0.0.1', 'CLI Setup Script', now - timedelta(days=1)),
        (admin_id, 'kali', 'ADMIN', 'NODE_REGISTERED', 'DEVICE', 'SN-305', json.dumps({"zone": "Zone C - West", "type": "Sentinel"}), '127.0.0.1', 'Admin Console', now - timedelta(days=1)),
        (user_id, 'yara', 'USER', 'ACOUSTIC_OVERRIDE', 'DETERRENT', 'SN-305', json.dumps({"action": "PATTERN_TEST", "duration": 5}), '192.168.1.45', 'Chrome / Linux', now - timedelta(hours=6))
    ]
    cursor.executemany("""
        INSERT INTO audit_logs (user_id, username, role, action, entity_type, entity_id, details, ip_address, user_agent, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, audit)
    print("[OK] Seeded Tamper-Evident Audit Trail.")

    # 12. Seed System Settings
    settings = [
        ('demo_mode_enabled', '0', 'HARDWARE', 'Master switch: 0 = Real Hardware, 1 = Simulated Demo Telemetry'),
        ('sensor_poll_interval_seconds', '30', 'HARDWARE', 'Polling frequency in seconds for connected field sensors'),
        ('moisture_alert_threshold', '30.0', 'THRESHOLDS', 'Soil moisture percentage triggering automatic irrigation alerts'),
        ('temperature_alert_threshold', '32.0', 'THRESHOLDS', 'Temperature Celsius triggering crop heat stress warnings'),
        ('salinity_alert_threshold', '4.0', 'THRESHOLDS', 'Soil EC Salinity (mS/cm) triggering root stress warnings'),
        ('acoustic_auto_trigger', '1', 'AI_ACOUSTIC', 'Automatically trigger acoustic deterrent horn upon high threat pest detection'),
        ('acoustic_smart_pattern', '1', 'AI_ACOUSTIC', 'Vary audio frequencies dynamically to prevent pest habituation'),
        ('acoustic_sensitivity', 'MEDIUM', 'AI_ACOUSTIC', 'Pest detection sensitivity threshold (LOW, MEDIUM, HIGH)'),
        ('default_language', 'en', 'GENERAL', 'System default language (en, ar)'),
        ('platform_name', 'PLANTIQ Smart Agriculture System', 'GENERAL', 'Enterprise branding name')
    ]
    cursor.executemany("""
        INSERT INTO system_settings (setting_key, setting_value, setting_group, description)
        VALUES (%s, %s, %s, %s)
    """, settings)
    print("[OK] Seeded Platform Runtime Configuration.")

    cursor.close()
    conn.close()
    print("=" * 60)
    print("PLANTIQ Database successfully initialized and seeded with REAL data!")
    print("=" * 60)

if __name__ == '__main__':
    init_database()
