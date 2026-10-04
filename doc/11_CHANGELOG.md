# 11. System Changelog & Engineering Milestones

## [1.0.0] - 2026-10-04 - Full-Stack Production Implementation

### Complete System Architecture
- **Database Engine (`MariaDB / plantiq_db`)**:
  - Implemented 13 normalized relational tables (`users`, `zones`, `crops`, `devices`, `sensors`, `sensor_data`, `images`, `plant_health`, `pest_detections`, `alerts`, `notifications`, `audit_logs`, `system_settings`) with foreign keys, cascading rules, and indexes.
  - Initialized with realistic agronomic telemetry: 4 zones, 3 crop profiles (Tomato, Cucumber, Bell Pepper), 5 hardware device nodes, 9 calibrated sensors, 26 historical data points, disease diagnoses, pest events, alerts, and audit trails.
  - Seeded initial Administrator account (`kali` / `sss@admin`, scrypt-hashed) and Farm Operator account (`yara` / `farmer@plant`, scrypt-hashed).

- **Backend REST API (`Python 3.13 / Flask`)**:
  - Registered 61 RESTful endpoints across 10 modular blueprints (`auth_routes`, `dashboard_routes`, `soil_routes`, `plant_health_routes`, `pest_routes`, `devices_routes`, `alerts_routes`, `reports_routes`, `notifications_routes`, `admin_routes`).
  - Signed JWT token authentication with role-based access control (`@admin_required` strictly enforcing HTTP 403 Forbidden for unauthorized users).
  - Modular AI engines:
    - `plant_analyzer.py`: Foliar disease diagnostic engine (*Alternaria solani*, powdery mildew, leaf spot, healthy) with confidence scores and chemical/cultural recommendations.
    - `pest_detector.py`: Computer Vision pest surveillance engine with bounding box generation, threat classification, and dynamic multi-frequency acoustic deterrent pattern triggering.
  - Microcontroller integration bridge (`bridge.py`) and full Arduino C++ firmware (`hardware/arduino/plantiq_node.ino`) supporting capacitive moisture (A0), pH (A1), MAX485 Modbus NPK (D2/D3/D4), DHT22 (D5), and acoustic horn (D9).
  - Explicit distinction between live hardware telemetry (`LIVE HARDWARE`) and fallback demo telemetry (`DEMO MODE`).

- **Frontend Application (`Vanilla HTML5 / CSS3 / Modern JS SPA`)**:
  - Reusable Design System (`frontend/css/style.css`): Agricultural Emerald (`#10B981`) accent, Dark Carbon (`#0B0F19`) primary theme, Light Snow secondary theme, responsive CSS logical properties for seamless LTR and RTL rendering.
  - Complete 22 screens implemented in `frontend/js/app.js`:
    1. Landing Page (Figure 6-10 style)
    2. Split-screen Login with quick credentials badge
    3. User Registration
    4. User Dashboard (Figure 6-11 style with 4 KPIs, SVG moisture line chart, crop health donut chart, recent alerts)
    5. Soil Monitoring (Figure 6-12 style with radial SVG gauges for Moisture, Temp, pH, and NPK progress bars)
    6. Plant Health & Foliar AI Diagnostics (leaf image upload, bounding/rings visual, confidence score, treatment recommendations)
    7. Pest & Animal Detection (live camera feeds, CV bounding boxes, threat level, acoustic deterrent start/stop controls)
    8. Hardware Device Registry (telemetry cards, online/warning/offline badges, battery %, ping action)
    9. Real-time Alerts Center (color-coded severity borders, resolve actions)
    10. Historical Event & Sensor Retrospective (filterable data table with pagination)
    11. Printable Agronomic PDF Report (dynamic statistics calculation, Jazan University branding, agronomic advice)
    12. User Profile & Security Settings (password change, contact update, theme/language selection)
    13. Admin Overview Dashboard (KPI cards, active nodes, live system audit trail)
    14. Admin Users Management (full CRUD table with Add User modal, Edit modal, and Delete confirmation dialog)
    15. Admin Devices Registry (add/edit/delete hardware nodes)
    16. Admin Sensors Calibration (real-time offset calibration and recalibrate actions)
    17. Admin Plant & Crop Library (agronomic profiles, optimal ranges)
    18. Admin Audit Trail (tamper-evident log of administrative actions)
    19. Admin System Settings (sensor intervals, camera threshold, acoustic timeout)
  - 100% Bilingual localization (`frontend/js/i18n.js`): complete English (LTR) and Arabic (RTL) dictionary with dynamic UI mirroring.
  - Zero emojis: 100% clean vector inline SVGs (`frontend/js/icons.js`).
  - Zero static placeholders: all data bound directly to backend REST endpoints.

### Verification & Quality Assurance
- Automated backend integration tests (`tests/test_live_api.py`): 10/10 tests passed (100% success).
- Live browser verification using Chrome DevTools MCP:
  - Admin login with `kali` / `sss@admin` verified.
  - Admin control center, audit logs, and Users CRUD modal verified.
  - Full Arabic RTL transformation verified (direction, header, sidebar, cards, tables).
  - Operator login with `yara` / `farmer@plant` verified.
  - RBAC verification: normal user blocked from admin menus and admin API endpoints (403 Forbidden).
  - Mobile responsiveness verified at 390px (iPhone) with collapsible drawer menu and zero horizontal overflow.
  - Light Snow and Dark Carbon themes verified.
  - Notifications bell with real unread count and dropdown verified.
