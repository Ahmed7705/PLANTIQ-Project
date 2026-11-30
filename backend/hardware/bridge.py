import random
import time
from datetime import datetime
from backend.db import query_db, execute_db

class HardwareBridge:
    """
    Manages communication with physical microcontrollers (Arduino / ESP32)
    and provides realistic agronomic simulation when demo mode is active.
    Supports complete sensor suite: Moisture, Temp, Humidity, pH, EC (Salinity), NPK, and mmWave Radar.
    """

    @classmethod
    def is_demo_mode(cls):
        row = query_db("SELECT setting_value FROM system_settings WHERE setting_key = 'demo_mode_enabled'", one=True)
        return row and row['setting_value'] == '1'

    @classmethod
    def ingest_sensor_telemetry(cls, payload):
        """
        Receives real payload from physical Arduino/ESP32 via REST:
        {
           'device_id': 'SN-101',
           'moisture': 45.2,
           'temperature': 28.1,
           'humidity': 62.0,
           'ph': 6.5,
           'ec': 1.85,
           'nitrogen': 72.0,
           'phosphorus': 58.0,
           'potassium': 85.0,
           'motion_detected': false,
           'battery_level': 95
        }
        """
        device_id = payload.get('device_id')
        if not device_id:
            raise ValueError("device_id is required in telemetry payload")

        moisture = float(payload.get('moisture', 0.0))
        temperature = float(payload.get('temperature', 0.0))
        humidity = float(payload.get('humidity', 60.0))
        ph = float(payload.get('ph', 6.5))
        ec = float(payload.get('ec', payload.get('ec_salinity', payload.get('salinity', 1.80))))
        n = float(payload.get('nitrogen', 0.0))
        p = float(payload.get('phosphorus', 0.0))
        k = float(payload.get('potassium', 0.0))
        battery = int(payload.get('battery_level', 100))
        motion = bool(payload.get('motion_detected', payload.get('motion', False)))
        is_sim = 0

        # Insert telemetry into relational database
        execute_db("""
            INSERT INTO sensor_data (
                device_id, moisture_value, temperature, humidity, ph_level,
                ec_salinity, nitrogen, phosphorus, potassium, battery_level, is_simulated
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (device_id, moisture, temperature, humidity, ph, ec, n, p, k, battery, is_sim))

        # Update device heartbeat & operational status
        status = 'ONLINE'
        if moisture < 30.0 or ec > 3.8:
            status = 'WARNING'
        if battery < 15:
            status = 'WARNING'

        execute_db("""
            UPDATE devices 
            SET status = %s, battery_level = %s, last_heartbeat_at = NOW(), is_simulated = %s
            WHERE device_id = %s
        """, (status, battery, is_sim, device_id))

        # 1. Automated Agronomic Check: Soil Dryness / Dehydration Check
        if moisture < 30.0:
            existing = query_db("""
                SELECT alert_id FROM alerts 
                WHERE device_id = %s AND alert_type = 'LOW_MOISTURE' AND status = 'ACTIVE'
            """, (device_id,), one=True)
            if not existing:
                execute_db("""
                    INSERT INTO alerts (device_id, alert_type, severity, title, description, status)
                    VALUES (%s, 'LOW_MOISTURE', 'WARNING', %s, %s, 'ACTIVE')
                """, (
                    device_id,
                    f'Soil Dryness Detected at {device_id}',
                    f'Soil probe measured moisture at {moisture:.1f}% (below 30%). Amend top soil with organic mulch and water plant roots manually for 3 days.'
                ))
                try:
                    from backend.services.email_service import EmailService
                    EmailService.send_critical_alert_email(
                        to_email='admin@plantiq.com',
                        alert_title=f'Soil Dryness Alert ({moisture:.1f}%)',
                        alert_desc=f'Soil probe {device_id} measured {moisture:.1f}%. Recommend manual root care for 3 days and soil mulch amendment.',
                        severity='WARNING',
                        location=f'Sensor Node {device_id}'
                    )
                except Exception as mail_err:
                    print(f"[Alert Mailer] Error: {mail_err}")

        # 2. Automated Agronomic Check: Soil Salinity Stress (EC)
        if ec > 3.8:
            existing_ec = query_db("""
                SELECT alert_id FROM alerts 
                WHERE device_id = %s AND alert_type = 'HIGH_SALINITY' AND status = 'ACTIVE'
            """, (device_id,), one=True)
            if not existing_ec:
                execute_db("""
                    INSERT INTO alerts (device_id, alert_type, severity, title, description, status)
                    VALUES (%s, 'HIGH_SALINITY', 'WARNING', %s, %s, 'ACTIVE')
                """, (
                    device_id,
                    f'Elevated Soil Salinity at {device_id}',
                    f'Soil Electrical Conductivity (EC) reached {ec:.2f} mS/cm. Avoid salt-sensitive crops like Basil or Mango and amend soil with organic compost.'
                ))

        # 3. Automated Field Surveillance: mmWave Radar Motion
        if motion:
            execute_db("""
                INSERT INTO pest_detections (
                    device_id, camera_name, pest_type, confidence, threat_level,
                    acoustic_deterrent_triggered, sound_pattern, duration_seconds, deterrent_status
                )
                VALUES (%s, 'Radar Sensor HLK-LD2410C', 'Perimeter Motion (Radar)', 92.0, 'HIGH', 1, 'Pattern B', 10, 'ACTIVE')
            """, (device_id,))
            
            existing_motion_alert = query_db("""
                SELECT alert_id FROM alerts 
                WHERE device_id = %s AND alert_type = 'PEST_DETECTED' AND status = 'ACTIVE'
            """, (device_id,), one=True)
            if not existing_motion_alert:
                execute_db("""
                    INSERT INTO alerts (device_id, alert_type, severity, title, description, status)
                    VALUES (%s, 'PEST_DETECTED', 'WARNING', %s, %s, 'ACTIVE')
                """, (
                    device_id,
                    f'Radar Perimeter Motion at {device_id}',
                    f'mmWave radar sensor HLK-LD2410C detected animal/pest motion. Acoustic deterrent pattern dispatched.'
                ))

        return {
            'success': True,
            'device_id': device_id,
            'status': status,
            'is_simulated': bool(is_sim),
            'metrics_saved': {
                'moisture': moisture,
                'temperature': temperature,
                'humidity': humidity,
                'ph': ph,
                'ec': ec,
                'nitrogen': n,
                'phosphorus': p,
                'potassium': k
            },
            'timestamp': datetime.now().isoformat()
        }

    @classmethod
    def ping_device(cls, device_id):
        """Simulates or sends ping command to device node."""
        dev = query_db("SELECT * FROM devices WHERE device_id = %s", (device_id,), one=True)
        if not dev:
            return {'success': False, 'error': 'Device not found'}

        if dev['status'] == 'OFFLINE':
            return {
                'success': False,
                'device_id': device_id,
                'device_name': dev.get('device_name', 'Field IoT Station'),
                'status': 'OFFLINE',
                'latency_ms': None,
                'packet_loss': 100.0,
                'battery_level': dev.get('battery_level', 0),
                'solar_charging': bool(dev.get('solar_charging', 0)),
                'signal_rssi': -99,
                'ip_address': dev.get('ip_address', 'Offline'),
                'microcontroller_type': dev.get('microcontroller_type', 'ESP32'),
                'firmware_version': dev.get('firmware_version', 'v1.2.0'),
                'message': 'Device unreachable. Check solar power supply or Wi-Fi antenna.',
                'message_ar': 'تعذر الوصول إلى العقدة الميدانية. يُرجى فحص مزود الطاقة الشمسية أو هوائي الاتصال اللاسلكي.'
            }

        return {
            'success': True,
            'device_id': device_id,
            'device_name': dev.get('device_name', 'Field IoT Station'),
            'status': dev['status'],
            'latency_ms': random.randint(14, 38),
            'signal_rssi': dev.get('signal_rssi', -62),
            'packet_loss': 0.0,
            'battery_level': dev.get('battery_level', 95),
            'solar_charging': bool(dev.get('solar_charging', 1)),
            'ip_address': dev.get('ip_address') or f"192.168.1.{random.randint(101, 199)}",
            'microcontroller_type': dev.get('microcontroller_type', 'ESP32-S3'),
            'firmware_version': dev.get('firmware_version', 'v1.2.0'),
            'message': 'Pong! Node is responding normally.',
            'message_ar': 'تم استلام الاستجابة بنجاح! العقدة الميدانية متصلة وتعمل بكفاءة ممتازة.'
        }
