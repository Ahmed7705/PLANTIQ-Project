# 05. Technical Architecture & Component Interaction

## 1. Edge Hardware & Communication
- **Microcontroller**: Arduino Uno / Mega / ESP32.
- **Sensor Interfaces**:
  - Capacitive Soil Moisture Sensor: Analog Pin `A0`.
  - RS485 MAX485 Modbus Interface: SoftwareSerial / HardwareSerial pins `D2`, `D3`, DE/RE on `D4` for NPK Sensor reading 7-in-1 register queries.
  - DHT22 Soil / Ambient Temperature & Humidity: Digital Pin `D5`.
  - Analog Soil pH Sensor: Analog Pin `A1`.
  - ESP32-CAM / USB Camera: Video frame capture.
  - Audio Actuator: DFPlayer Mini / Piezo Buzzer / Speaker amplifier on Pin `D9` for multi-frequency acoustic deterrent signals.
- **Payload Format (JSON over HTTP REST)**:
  ```json
  {
    "device_id": "DEV-01",
    "timestamp": 1728000000,
    "moisture": 45.2,
    "temperature": 28.1,
    "ph": 6.5,
    "nitrogen": 72,
    "phosphorus": 58,
    "potassium": 85,
    "battery_level": 94,
    "signal_rssi": -65
  }
  ```

## 2. Backend Services & Pipeline
- **Framework**: Python 3.13 + Flask 3.1 + PyMySQL.
- **Blueprint Structure**:
  - `auth_bp`: Authentication, Registration, Password reset, JWT/Session tokens.
  - `dashboard_bp`: Summary metrics, aggregate calculations, recent alerts.
  - `soil_bp`: Real-time telemetry, historical time-series, NPK analytics, deep analysis recommendations.
  - `plant_health_bp`: Image upload processing, leaf disease detection, symptom classification.
  - `pest_bp`: Camera feed simulation/real streams, object detection inferences, acoustic sound triggers.
  - `device_bp`: Device node registry, heartbeat ping, online/offline status monitor.
  - `alerts_bp`: System alerts CRUD, acknowledgement, severity triage.
  - `reports_bp`: Aggregate agronomic report compiler and PDF/print generator.
  - `admin_bp`: User management, device administration, audit logging, system settings.
  - `notifications_bp`: Real-time notification channel, unread badge counters.

## 3. Computer Vision & AI Inference Service
- **Modular AI Interface (`backend/ai/analyzer.py`)**:
  - Disease Detection Engine: Accepts image tensor or file path, passes through image preprocessing (resizing to 224x224, color normalization, contrast enhancement), runs inference, maps class probabilities to pathogenic labels (e.g., Early Blight, Powdery Mildew, Healthy).
  - Pest Detection Engine: Accepts camera frame, evaluates object class, confidence threshold (minimum 85%), returns bounding box `[x, y, w, h]` and threat rating (High/Medium/Low).
  - Acoustic Deterrent Controller: When threat > threshold, selects audio pattern (Frequency modulation between 18kHz - 25kHz ultrasonic and audible distress calls) to prevent animal habituation.

## 4. Hardware Simulation & Live Switch
- The architecture features an isolated `HardwareBridge` service:
  - If physical hardware communicates: updates live records in MySQL with flag `is_simulated = 0`.
  - If hardware is unattached or in testing: `SimulationEngine` generates realistic agronomic physics-based trends with clear visual indicator `is_simulated = 1` ("DEMO MODE").
  - Seamless toggle in Admin and User settings ensures zero frontend code changes when deploying physical hardware in the field.
