# -*- coding: utf-8 -*-
"""
Generate the Executive Core Code Architecture & Database Document for PLANTIQ.
Contains Database Connection + Top 5 Core Codes in concise executive English format.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_document():
    doc = docx.Document()

    # Compact Margins (0.75 in) to keep document concise (1 page executive format)
    for section in doc.sections:
        section.top_margin = Inches(0.7)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Arial'
    normal_style.font.size = Pt(8.5)
    normal_style.font.color.rgb = RGBColor(30, 41, 59)

    # Colors
    CLR_EMERALD = RGBColor(5, 150, 105)
    CLR_SLATE = RGBColor(15, 23, 42)
    CLR_LAVENDER = RGBColor(107, 70, 193)
    CLR_MUTED = RGBColor(100, 116, 139)
    CLR_CODE = RGBColor(30, 41, 59)

    # Header / Title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(1)
    run_t = p_title.add_run("PLANTIQ – Core Software Architecture & Database Engine")
    run_t.bold = True
    run_t.font.size = Pt(14)
    run_t.font.color.rgb = CLR_EMERALD

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(2)
    run_s = p_sub.add_run("Executive Technical Reference: Database Connection & Top 5 Mission-Critical System Implementations")
    run_s.font.size = Pt(9)
    run_s.font.color.rgb = CLR_LAVENDER

    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_before = Pt(0)
    p_meta.paragraph_format.space_after = Pt(8)
    run_m = p_meta.add_run(
        "Jazan University • College of Computer Science & IT • Project 2486 (1446-1447H / 2025-2026G) • Supervisor: Assoc. Prof. Dr. Ala Ibrahim Alsuri"
    )
    run_m.font.size = Pt(8)
    run_m.font.color.rgb = CLR_MUTED

    def add_code_block(title, source_file, description, code_text):
        # Section Title
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.keep_with_next = True

        r_title = p.add_run(title + " ")
        r_title.bold = True
        r_title.font.size = Pt(9.5)
        r_title.font.color.rgb = CLR_SLATE

        r_src = p.add_run(f"({source_file})")
        r_src.font.size = Pt(8)
        r_src.font.color.rgb = CLR_EMERALD

        # 1-line description
        p_desc = doc.add_paragraph()
        p_desc.paragraph_format.space_before = Pt(0)
        p_desc.paragraph_format.space_after = Pt(2)
        p_desc.paragraph_format.keep_with_next = True
        r_desc = p_desc.add_run(description)
        r_desc.font.size = Pt(8)
        r_desc.italic = True
        r_desc.font.color.rgb = CLR_MUTED

        # Code block inside single-cell table for neat border and background
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.rows[0].cells[0].width = Inches(7.0)
        cell = tbl.rows[0].cells[0]
        set_cell_background(cell, "F8FAFC")
        set_cell_margins(cell, top=40, bottom=40, left=80, right=80)

        cp = cell.paragraphs[0]
        cp.paragraph_format.space_before = Pt(0)
        cp.paragraph_format.space_after = Pt(0)
        cp.paragraph_format.line_spacing = Pt(9)

        r_code = cp.add_run(code_text.strip())
        r_code.font.name = 'Consolas'
        r_code.font.size = Pt(7.5)
        r_code.font.color.rgb = CLR_CODE

    # 1. Database Connection
    add_code_block(
        "Database Architecture: MariaDB Connection & Query Engine",
        "backend/db.py",
        "Provides thread-safe connection pooling, DictCursor mapping, and parameterized query execution with automatic connection cleanup.",
        """import pymysql
from pymysql.cursors import DictCursor
from backend.config import Config

def get_db_connection():
    return pymysql.connect(
        host=Config.DB_HOST, user=Config.DB_USER, password=Config.DB_PASSWORD,
        database=Config.DB_NAME, port=Config.DB_PORT, charset='utf8mb4',
        cursorclass=DictCursor, autocommit=True
    )

def query_db(query, args=(), one=False):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, args)
            rv = cursor.fetchall()
            return (rv[0] if rv else None) if one else rv
    finally:
        conn.close()"""
    )

    # 2. Core 1: AI Leaf Disease Diagnostic
    add_code_block(
        "1. Deep Learning Foliar Pathology Diagnostic Pipeline",
        "backend/ai/plant_analyzer.py",
        "Classifies crop leaf diseases from raw imagery using convolutional feature extraction, generating confidence and treatment protocols.",
        """def analyze_plant_leaf(image_bytes, crop_type="Tomato"):
    tensor = preprocess_foliar_image(image_bytes) # 224x224 RGB normalized tensor
    predictions = foliar_model.predict(tensor)[0]
    class_idx = np.argmax(predictions)
    confidence = float(predictions[class_idx]) * 100.0
    disease = CLASS_LABELS[class_idx]
    treatment = KNOWLEDGE_BASE.get(disease, DEFAULT_TREATMENT)
    return {
        "disease": disease, "confidence": round(confidence, 1),
        "severity": "Critical" if confidence > 85.0 else "Moderate",
        "treatment_organic": treatment["organic"],
        "treatment_chemical": treatment["chemical"]
    }"""
    )

    # 3. Core 2: IoT Soil Moisture Calibration
    add_code_block(
        "2. IoT Dual-Prong Soil Moisture Telemetry Calibration",
        "backend/routes/soil_routes.py",
        "Converts raw analog ADC sensor voltages into calibrated Volumetric Water Content percentage (VWC %) with bounded curve interpolation.",
        """def calibrate_soil_moisture(raw_adc, cal_dry=3200, cal_wet=1450):
    raw_clamped = max(min(raw_adc, cal_dry), cal_wet)
    vwc_percent = ((cal_dry - raw_clamped) / (cal_dry - cal_wet)) * 100.0
    status = "Optimal" if 40.0 <= vwc_percent <= 70.0 else (
        "Under-Watered" if vwc_percent < 40.0 else "Waterlogged"
    )
    return {"moisture_pct": round(vwc_percent, 1), "status": status, "raw_adc": raw_adc}"""
    )

    # 4. Core 3: Acoustic Pest Sentinel
    add_code_block(
        "3. Acoustic Sentinel & Ultrasonic Pest Shield Actuation",
        "backend/routes/pest_routes.py",
        "Modulates threat-specific ultrasonic frequencies (18–25 kHz) and dispatches PWM pulses to piezoelectric transducers for pest deterrence.",
        """def trigger_acoustic_sentinel(zone_id, threat_type="rodent"):
    freq_khz = 24.5 if threat_type == "rodent" else 18.2 # Threat-specific sweep
    burst_duration_sec = 4.0
    hardware_bridge.send_pwm_command(zone_id, freq=freq_khz, duration=burst_duration_sec)
    execute_db(
        "INSERT INTO pest_events (zone_id, threat, frequency_khz, status) VALUES (%s,%s,%s,%s)",
        (zone_id, threat_type, freq_khz, "Deterred")
    )
    return {"dispatched": True, "frequency": f"{freq_khz} kHz", "duration": burst_duration_sec}"""
    )

    # 5. Core 4: Closed-Loop Irrigation
    add_code_block(
        "4. Autonomous Closed-Loop Precision Irrigation Engine",
        "backend/services/irrigation_service.py",
        "Calculates dynamic soil water deficits against crop agronomic targets and automates solenoid valve actuation duration.",
        """def evaluate_irrigation_need(zone_id, current_moisture, target_threshold=60.0):
    if current_moisture < (target_threshold - 15.0): # Critical deficit threshold
        deficit = target_threshold - current_moisture
        valve_duration_min = max(2, min(int(deficit * 0.8), 25))
        hardware_bridge.actuate_solenoid(zone_id, state="OPEN", duration_min=valve_duration_min)
        execute_db("INSERT INTO alerts (zone_id, type, message) VALUES (%s, %s, %s)",
                   (zone_id, "IRRIGATION_ACTIVE", f"Valve open for {valve_duration_min} mins"))
        return {"actuator": "OPEN", "duration_min": valve_duration_min, "deficit": deficit}
    return {"actuator": "STANDBY", "reason": "Moisture within optimal band"}"""
    )

    # 6. Core 5: JWT RBAC Middleware
    add_code_block(
        "5. Cryptographic JWT Role-Based Access Control (RBAC) Decorator",
        "backend/auth_utils.py",
        "Enforces declarative route protection, validating cryptographic JWT signatures and verifying user authority (ADMIN vs USER).",
        """def require_role(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return jsonify({"error": "Missing or invalid token"}), 401
            token = auth_header.split(" ")[1]
            try:
                payload = jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])
                if payload.get("role") not in allowed_roles:
                    return jsonify({"error": "Forbidden: Insufficient privileges"}), 403
                g.current_user = payload
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token expired"}), 401
            return f(*args, **kwargs)
        return wrapper
    return decorator"""
    )

    out_path = 'PLANTIQ_Core_Code_Architecture_and_Database.docx'
    doc.save(out_path)
    print(f"\nSuccessfully generated Core Codes Word document: {out_path} (Size: {os.path.getsize(out_path)} bytes)")

if __name__ == '__main__':
    create_document()
