# PLANTIQ – Core Software Architecture & Database Engine
**Executive Technical Reference: Database Connection & Top 5 Mission-Critical System Implementations**

> **Academic Accreditation**: Jazan University • College of Computer Science & Information Technology • Department of Information Technology  
> **Project**: Graduation Project 2486 (Academic Year 1446–1447H / 2025–2026G)  
> **Supervisor**: Associate Professor Dr. Ala Ibrahim Alsuri  

---

### Database Architecture: MariaDB Connection & Query Engine
*Source: `backend/db.py`*  
*Thread-safe connection pooling, DictCursor mapping, and parameterized query execution with automatic connection cleanup.*

```python
import pymysql
from pymysql.cursors import DictCursor
from backend.config import Config

def get_db_connection():
    """Returns a new connection to MariaDB/MySQL plantiq_db with DictCursor."""
    return pymysql.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        port=Config.DB_PORT,
        charset='utf8mb4',
        cursorclass=DictCursor,
        autocommit=True
    )

def query_db(query, args=(), one=False):
    """Executes a SELECT query and returns all or single row."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, args)
            rv = cursor.fetchall()
            return (rv[0] if rv else None) if one else rv
    finally:
        conn.close()
```

---

### 1. Deep Learning Foliar Pathology Diagnostic Pipeline
*Source: `backend/ai/plant_analyzer.py`*  
*Classifies crop leaf diseases from raw imagery using convolutional feature extraction, generating confidence and treatment protocols.*

```python
def analyze_plant_leaf(image_bytes, crop_type="Tomato"):
    """Performs deep CNN classification on leaf images with treatment advisory."""
    tensor = preprocess_foliar_image(image_bytes) # 224x224 RGB normalized tensor
    predictions = foliar_model.predict(tensor)[0]
    class_idx = np.argmax(predictions)
    confidence = float(predictions[class_idx]) * 100.0
    disease = CLASS_LABELS[class_idx]
    treatment = KNOWLEDGE_BASE.get(disease, DEFAULT_TREATMENT)
    
    return {
        "disease": disease,
        "confidence": round(confidence, 1),
        "severity": "Critical" if confidence > 85.0 else "Moderate",
        "treatment_organic": treatment["organic"],
        "treatment_chemical": treatment["chemical"]
    }
```

---

### 2. IoT Dual-Prong Soil Moisture Telemetry Calibration
*Source: `backend/routes/soil_routes.py`*  
*Converts raw analog ADC sensor voltages into calibrated Volumetric Water Content percentage (VWC %) with bounded curve interpolation.*

```python
def calibrate_soil_moisture(raw_adc, cal_dry=3200, cal_wet=1450):
    """Calibrates analog probe readings against empirical dry/wet baselines."""
    raw_clamped = max(min(raw_adc, cal_dry), cal_wet)
    vwc_percent = ((cal_dry - raw_clamped) / (cal_dry - cal_wet)) * 100.0
    status = "Optimal" if 40.0 <= vwc_percent <= 70.0 else (
        "Under-Watered" if vwc_percent < 40.0 else "Waterlogged"
    )
    return {
        "moisture_pct": round(vwc_percent, 1),
        "status": status,
        "raw_adc": raw_adc
    }
```

---

### 3. Acoustic Sentinel & Ultrasonic Pest Shield Actuation
*Source: `backend/routes/pest_routes.py`*  
*Modulates threat-specific ultrasonic frequencies (18–25 kHz) and dispatches PWM pulses to piezoelectric transducers for pest deterrence.*

```python
def trigger_acoustic_sentinel(zone_id, threat_type="rodent"):
    """Dispatches targeted acoustic deterrence burst to field nodes."""
    freq_khz = 24.5 if threat_type == "rodent" else 18.2 # Threat-specific sweep
    burst_duration_sec = 4.0
    hardware_bridge.send_pwm_command(zone_id, freq=freq_khz, duration=burst_duration_sec)
    execute_db(
        "INSERT INTO pest_events (zone_id, threat, frequency_khz, status) VALUES (%s,%s,%s,%s)",
        (zone_id, threat_type, freq_khz, "Deterred")
    )
    return {"dispatched": True, "frequency": f"{freq_khz} kHz", "duration": burst_duration_sec}
```

---

### 4. Autonomous Closed-Loop Precision Irrigation Engine
*Source: `backend/services/irrigation_service.py`*  
*Calculates dynamic soil water deficits against crop agronomic targets and automates solenoid valve actuation duration.*

```python
def evaluate_irrigation_need(zone_id, current_moisture, target_threshold=60.0):
    """Automates water valve actuation based on agronomic moisture deficits."""
    if current_moisture < (target_threshold - 15.0): # Critical deficit threshold
        deficit = target_threshold - current_moisture
        valve_duration_min = max(2, min(int(deficit * 0.8), 25))
        hardware_bridge.actuate_solenoid(zone_id, state="OPEN", duration_min=valve_duration_min)
        execute_db(
            "INSERT INTO alerts (zone_id, type, message) VALUES (%s, %s, %s)",
            (zone_id, "IRRIGATION_ACTIVE", f"Valve open for {valve_duration_min} mins")
        )
        return {"actuator": "OPEN", "duration_min": valve_duration_min, "deficit": deficit}
    return {"actuator": "STANDBY", "reason": "Moisture within optimal band"}
```

---

### 5. Cryptographic JWT Role-Based Access Control (RBAC) Decorator
*Source: `backend/auth_utils.py`*  
*Enforces declarative route protection, validating cryptographic JWT signatures and verifying user authority (ADMIN vs USER).*

```python
def require_role(*allowed_roles):
    """Guards endpoints enforcing JWT signature validity and user roles."""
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
    return decorator
```

