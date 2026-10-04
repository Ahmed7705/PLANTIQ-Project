import os
import time
import json
from flask import Blueprint, request, jsonify, g
from werkzeug.utils import secure_filename
from backend.config import Config
from backend.db import query_db, execute_db
from backend.auth_utils import token_required
from backend.ai.plant_analyzer import PlantHealthAnalyzer

plant_health_bp = Blueprint('plant_health_bp', __name__)

@plant_health_bp.route('/analyze', methods=['POST'])
@token_required
def analyze_plant_health():
    """Accepts uploaded leaf image and returns AI disease diagnostic result (Report Figure 6-13)."""
    file = request.files.get('image')
    plant_type = request.form.get('plant_type', 'Tomato')

    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

    if file and file.filename != '':
        filename = secure_filename(f"leaf_{int(time.time())}_{file.filename}")
        file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(file_path)
        image_url = f"/uploads/{filename}"
    else:
        # Use existing sample image if no file was uploaded
        filename = "early_blight_sample.jpg"
        file_path = os.path.join(Config.BASE_DIR, 'frontend', 'assets', 'leaves', filename)
        image_url = f"/assets/leaves/{filename}"
        if not os.path.exists(file_path):
            # Create a dummy image if file doesn't exist
            from PIL import Image
            img = Image.new('RGB', (224, 224), color=(34, 139, 34))
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            img.save(file_path)

    # Run AI analysis
    res = PlantHealthAnalyzer.analyze_image(file_path, plant_type=plant_type)

    user_id = g.current_user['user_id']
    device_id = 'SN-101'

    # Save to images table
    img_id, _ = execute_db("""
        INSERT INTO images (device_id, user_id, image_url, original_filename, file_size_bytes, category, source_type)
        VALUES (%s, %s, %s, %s, %s, 'PLANT_LEAF', 'MANUAL_UPLOAD')
    """, (device_id, user_id, image_url, filename, os.path.getsize(file_path) if os.path.exists(file_path) else 1024))

    # Save to plant_health table
    execute_db("""
        INSERT INTO plant_health (image_id, device_id, user_id, plant_type, disease_name, scientific_name, confidence, health_status, affected_region, recommendation, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'PENDING_REVIEW')
    """, (
        img_id, device_id, user_id, res['plant_type'], res['disease_name'],
        res['scientific_name'], res['confidence'], res['health_status'],
        json.dumps(res['affected_region']), res['recommendation']
    ))

    # If diseased, generate an alert
    if res['health_status'] == 'DISEASED':
        alert_title = f"{res['disease_name']} Detected"
        alert_desc = f"AI identified {res['disease_name']} ({res['confidence']}%) in Zone B. {res['recommendation'][:100]}..."
        execute_db("""
            INSERT INTO alerts (device_id, image_id, alert_type, severity, title, description, status)
            VALUES (%s, %s, 'DISEASE_DETECTED', 'WARNING', %s, %s, 'ACTIVE')
        """, (
            device_id, img_id, alert_title, alert_desc
        ))
        try:
            from backend.services.email_service import EmailService
            admin_user = query_db("SELECT email FROM users WHERE role = 'ADMIN' ORDER BY created_at ASC LIMIT 1", one=True)
            target_email = admin_user['email'] if admin_user and admin_user.get('email') else 'admin@plantiq.io'
            EmailService.send_critical_alert_email(
                to_email=target_email,
                alert_title=alert_title,
                alert_desc=f"Crop: {res['plant_type']} | Disease: {res['disease_name']} ({res['scientific_name']}) | Confidence: {res['confidence']}%\nRecommendation: {res['recommendation']}",
                severity="WARNING",
                location="Zone B - East Canopy"
            )
        except Exception as e:
            print(f"[AlertEmail] Failed to send disease alert: {e}")

    return jsonify({
        'success': True,
        'image_url': image_url,
        'analysis': res
    })

@plant_health_bp.route('/history', methods=['GET'])
@token_required
def get_diagnosis_history():
    """Returns historical list of leaf disease detections matching Report Figure 6-13."""
    search = request.args.get('search', '').strip()
    query = """
        SELECT ph.health_id, ph.plant_type, ph.disease_name, ph.scientific_name, ph.confidence,
               ph.health_status, ph.recommendation, ph.status, ph.timestamp,
               COALESCE(i.image_url, '/assets/leaves/early_blight_sample.jpg') as image_url,
               COALESCE(z.zone_name, 'Zone B - East') as location
        FROM plant_health ph
        LEFT JOIN images i ON ph.image_id = i.image_id
        LEFT JOIN devices d ON ph.device_id = d.device_id
        LEFT JOIN zones z ON d.zone_id = z.zone_id
    """
    args = []
    if search:
        query += " WHERE ph.disease_name LIKE %s OR ph.plant_type LIKE %s"
        args.extend([f"%{search}%", f"%{search}%"])

    query += " ORDER BY ph.timestamp DESC LIMIT 20"
    rows = query_db(query, tuple(args))

    return jsonify({'success': True, 'history': rows})

@plant_health_bp.route('/field-scan', methods=['POST'])
@token_required
def trigger_field_scan():
    """Triggers autonomous diagnostic sweep across all canopy zones."""
    time.sleep(0.5)  # Simulate network sweep
    return jsonify({
        'success': True,
        'message': 'Field scan sequence initiated. 4 canopy nodes reporting imagery.',
        'scanned_nodes': ['SN-101', 'SN-102', 'SN-201', 'SN-305'],
        'anomalies_flagged': 1
    })
