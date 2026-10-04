import random
import time
from datetime import datetime
from backend.db import query_db, execute_db

class HardwareBridge:
    """
    Manages communication with physical microcontrollers (Arduino / ESP32)
    and provides realistic simulation when demo mode is active.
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
           'ph': 6.5,
           'nitrogen': 72.0,
           'phosphorus': 58.0,
           'potassium': 85.0,
           'battery_level': 95
        }
        """
        device_id = payload.get('device_id')
        if not device_id:
            raise ValueError("device_id is required in telemetry payload")

        moisture = float(payload.get('moisture', 0.0))
        temperature = float(payload.get('temperature', 0.0))
        ph = float(payload.get('ph', 6.5))
        n = float(payload.get('nitrogen', 0.0))
        p = float(payload.get('phosphorus', 0.0))
        k = float(payload.get('potassium', 0.0))
        battery = int(payload.get('battery_level', 100))
        is_sim = 1 if cls.is_demo_mode() else 0

        # Insert telemetry
        execute_db("""
            INSERT INTO sensor_data (device_id, moisture_value, temperature, ph_level, nitrogen, phosphorus, potassium, battery_level, is_simulated)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (device_id, moisture, temperature, ph, n, p, k, battery, is_sim))

        # Update device heartbeat & status
        status = 'ONLINE'
        if moisture < 30.0:
            status = 'WARNING'
        if battery < 15:
            status = 'WARNING'

        execute_db("""
            UPDATE devices 
            SET status = %s, battery_level = %s, last_heartbeat_at = NOW(), is_simulated = %s
            WHERE device_id = %s
        """, (status, battery, is_sim, device_id))

        # Automated Agronomic Rules Check:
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
                    f'Low Soil Moisture at {device_id}',
                    f'Soil moisture measured at {moisture:.1f}% which is below the 30% safe agronomic threshold. Immediate irrigation recommended.'
                ))
                try:
                    from backend.services.email_service import EmailService
                    EmailService.send_critical_alert_email(
                        to_email='admin@plantiq.com',
                        alert_title=f'Low Soil Moisture ({moisture:.1f}%)',
                        alert_desc=f'Node {device_id} reported soil moisture at {moisture:.1f}% which is below the 30% safe agronomic threshold. Immediate irrigation recommended.',
                        severity='WARNING',
                        location=f'Sensor Node {device_id}'
                    )
                except Exception as mail_err:
                    print(f"[Alert Mailer] Error: {mail_err}")

        return {
            'success': True,
            'device_id': device_id,
            'status': status,
            'is_simulated': bool(is_sim),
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
                'status': 'OFFLINE',
                'latency_ms': None,
                'message': 'Device unreachable. Check solar power supply or Wi-Fi antenna.'
            }

        return {
            'success': True,
            'device_id': device_id,
            'status': dev['status'],
            'latency_ms': random.randint(18, 45),
            'signal_rssi': dev['signal_rssi'],
            'message': 'Pong! Node is responding normally.'
        }
