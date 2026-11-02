# PLANTIQ - Intelligent Agriculture & Sustainable Crop Management System

PLANTIQ is a full-stack, enterprise-grade smart agriculture platform designed and implemented for Jazan University (Supervised by Dr. Ala Ibrahim Alsuri). The platform combines real-time IoT soil and climate telemetry, Computer Vision plant pathology diagnostics, automated pest surveillance with multi-frequency acoustic deterrence, role-based access control, and complete administrative oversight.

> [!TIP]
> **🔐 Official Test Accounts & User Credentials / بيانات الدخول الرسمية**:
> All stakeholder accounts (Super Admin, Academic Supervisor, Field Farmer, Agronomist, IoT Technician, and Project Evaluator) along with passwords and role permissions are fully documented in [CREDENTIALS.md](CREDENTIALS.md).

---

## Technical Stack

- **Frontend**: Vanilla HTML5, Modern CSS3 (CSS logical properties for bidirectional RTL/LTR support, responsive Grid/Flexbox), ES6+ JavaScript SPA orchestrator. Clean vector inline SVGs (no emojis).
- **Backend**: Python 3.13, Flask REST API framework, modular blueprints (61 registered endpoints), signed JWT authentication, scrypt password hashing, PyMySQL connection pool.
- **Database**: MariaDB / MySQL (`plantiq_db`) with 13 normalized relational tables, foreign keys, cascade rules, indexes, and automated audit logging.
- **AI / Computer Vision**:
  - Foliar Disease Diagnostic Engine (*Alternaria solani*, powdery mildew, leaf spot, healthy) with confidence scoring and agronomic chemical/cultural treatment advice.
  - Pest & Avian Surveillance Engine with dynamic bounding box localization, threat scoring, and automated acoustic deterrent control (Patterns A, B, and C).
- **Hardware Integration**:
  - Microcontroller firmware (`hardware/arduino/plantiq_node.ino`) supporting capacitive soil moisture (A0), analog pH (A1), MAX485 Modbus RTU NPK sensor (D2/D3/D4), DHT22 temperature/humidity (D5), and acoustic horn output (D9).
  - Telemetry bridge (`backend/hardware/bridge.py`) supporting live sensor ingestion and clearly labeled simulation mode (`LIVE HARDWARE` vs `DEMO MODE`).

---

## System Architecture

```
Hardware Layer (Arduino / ESP32 / MAX485 Modbus / DHT22 / Sensors)
       ↓ (HTTP REST / JSON Telemetry)
Flask REST API Backend (Python 3.13 on Port 5000)
       ↓
AI Diagnostic & Pest Detection Engines (OpenCV / Computer Vision)
       ↓
MariaDB Relational Database (`plantiq_db`)
       ↓
PLANTIQ Single Page Application (Bilingual Arabic RTL & English LTR)
```

---

## Directory Structure

```
PLANTIQ Project/
├── backend/
│   ├── app.py                  # Flask application factory and SPA server
│   ├── config.py               # Environment configuration and secrets
│   ├── db.py                   # PyMySQL connection pool and query helpers
│   ├── auth_utils.py           # JWT token generation, scrypt hashing, RBAC guards
│   ├── ai/
│   │   ├── plant_analyzer.py   # Foliar disease diagnosis engine
│   │   └── pest_detector.py    # Pest surveillance & acoustic deterrent engine
│   ├── hardware/
│   │   └── bridge.py           # Telemetry ingest & hardware simulation bridge
│   └── routes/                 # 10 modular blueprint route handlers
├── database/
│   ├── schema.sql              # DDL schema for 13 relational tables
│   └── init_db.py              # Database initialization and seed script
├── hardware/
│   └── arduino/
│       └── plantiq_node.ino    # Arduino C++ microcontroller firmware
├── frontend/
│   ├── index.html              # Core SPA HTML5 shell
│   ├── css/
│   │   └── style.css           # Complete responsive design system (Dark & Light)
│   ├── js/
│   │   ├── icons.js            # Scalable vector icons (zero emojis)
│   │   ├── i18n.js             # Bilingual dictionary (English & Arabic)
│   │   ├── api.js              # Unified REST API client
│   │   └── app.js              # SPA router and screen orchestrator (22 screens)
│   └── assets/                 # High-resolution agricultural imagery & branding
├── doc/                        # 11 comprehensive engineering & UI/UX specifications
├── tests/
│   └── test_live_api.py        # Automated backend integration test suite
└── README.md
```

---

## Initial System Credentials

### Administrator Account
- **Username**: `kali`
- **Password**: `sss@admin`
- **Role**: `ADMIN`
- **Access**: Full system access, User Management CRUD, Device Registry, Sensor Calibration, Plant Profiles, Audit Logs, Settings.

### Farm Operator Account
- **Username**: `yara`
- **Password**: `farmer@plant`
- **Role**: `USER`
- **Access**: Farm Dashboard, Soil Monitoring, Plant Health Diagnostics, Pest Surveillance & Deterrent Controls, Alerts, Historical Reports.

*Note: All passwords are stored as cryptographic scrypt hashes in MariaDB and are never stored as plain text.*

---

## Setup & Execution

### 1. Database Initialization
Ensure MariaDB/MySQL is running:
```bash
sudo systemctl start mariadb
python3 database/init_db.py
```

### 2. Launch the Application Server
Run the Flask server from the repository root:
```bash
python3 backend/app.py
```
The server will start on `http://localhost:5000` serving both the REST API and the frontend SPA.

### 3. Accessing the Platform
Open your browser and navigate to:
```
http://localhost:5000
```

### 4. Running Integration Tests
To verify all REST endpoints, RBAC security guards, and database operations:
```bash
python3 tests/test_live_api.py
```
All 10 integration tests must pass with 100% success.

---

## Features & Verification Summary

1. **User Dashboard**: Real-time KPIs (Crop Health Index, Average Moisture, Temperature, Alerts), 24h soil moisture trend line chart, crop health distribution donut chart, and recent alert stream.
2. **Soil Monitoring**: Interactive radial gauges for Moisture, Temperature, and pH with threshold-aware status badges and NPK nutrient progress bars.
3. **Plant Health & Disease Diagnostics**: Foliar image upload, leaf lesion detection, confidence scoring, and agronomic treatment recommendations.
4. **Pest & Animal Surveillance**: Real camera feed overlays with detected object bounding boxes, threat classifications, and dynamic acoustic deterrent activation.
5. **Hardware Management**: Real-time telemetry, connection status (Online/Warning/Offline), battery percentages, and ping connectivity tests.
6. **Alerts Center**: Severity-coded alerts (Critical, Warning, Info) with resolution tracking.
7. **Reports & Exports**: Dynamic agronomic summary calculated from live database records with print-to-PDF support.
8. **Admin Control Center**: Enterprise administrative dashboard, User RBAC CRUD with modal workflows, device and sensor management, and tamper-evident audit logging.
9. **Bilingual RTL/LTR**: Dynamic switching between English (LTR) and Arabic (RTL) with complete layout mirroring.
10. **Design System**: Emerald green agricultural aesthetic, Dark Carbon and Light Snow themes, touch-friendly mobile drawer navigation, and zero emojis.
