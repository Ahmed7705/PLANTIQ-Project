# 04. Screen Specification & Component Layout

## 1. User Facing Screens (12 Screens)

### Screen 1: Landing Page
- **Purpose**: Brand introduction, architectural overview, core feature highlights, CTAs for login/registration.
- **Key Elements**: Hero banner with live stats preview, feature cards (Soil, Disease, Pest, Dashboard), 3-layer workflow diagram, interactive demo launcher.

### Screen 2: Login Page
- **Purpose**: Authenticate returning farm operators and administrators.
- **Key Elements**: Split-screen design (form on one side, agricultural scenery on the other), email/username input, password visibility toggle, remember-me checkbox, error banner.

### Screen 3: Register Page
- **Purpose**: Onboard new users into the agricultural platform.
- **Key Elements**: Split-screen design, full name, email, role selection (Farmer, Agronomist, Manager), secure password confirmation, terms acceptance.

### Screen 4: User Dashboard (Overview)
- **Purpose**: High-level telemetry aggregation for immediate operational decisions.
- **Key Elements**: KPI metric cards (Moisture %, Temperature °C, Crop Health Index %, Active Alerts), 24h Soil Moisture interactive line chart, Crop Health Distribution donut chart, Recent alerts feed with quick action buttons.

### Screen 5: Soil Monitoring
- **Purpose**: Deep-dive physical and chemical ground metrics.
- **Key Elements**: Circular gauges for Moisture, Temperature, and Soil pH with optimal threshold zones; NPK Nutrient progress bars (N, P, K in mg/kg); Temperature trend chart; Active Sensor Nodes data table with node ID, location/zone, moisture, temp, online/offline status, and last update.

### Screen 6: Plant Health & Disease Detection
- **Purpose**: AI-based foliar pathogen diagnosis.
- **Key Elements**: Drag & Drop image uploader + camera snap button; AI Diagnostic Result card featuring leaf preview, identified pathogen (e.g. Early Blight / *Alternaria solani*), confidence percentage, treatment recommendations, zone tag; Historical diagnostic records table with search & filter.

### Screen 7: Pest & Animal Detection
- **Purpose**: Visual surveillance and acoustic crop protection.
- **Key Elements**: Multi-camera grid (Cam 01 Zone C, Cam 02 Zone A) with real-time detection overlay (bounding box + threat label + confidence %); Acoustic Deterrent status card (Active / Standby, current pattern); Manual test controls ("Test Sound", "Stop Sound"); Deterrent settings (Auto-trigger toggle, AI smart pattern toggle, sensitivity slider); Weekly intrusion heatmap.

### Screen 8: Device Management
- **Purpose**: Hardware node health, sensor calibration status, battery and transmission diagnostics.
- **Key Elements**: Hardware inventory cards (Microcontroller, Soil Probes, NPK Sensor, Camera, Speaker, Wi-Fi); connection telemetry (RSSI, battery %, firmware version, latency); ping/test button; simulated vs real mode indicator.

### Screen 9: Alerts Center
- **Purpose**: Triage and resolve field anomalies.
- **Key Elements**: Severity filter tabs (All, Critical, Warning, Info); search bar; alert cards with timestamp, source node, description, badge; resolution action buttons ("Mark Read", "Resolve", "Dismiss").

### Screen 10: History & Trends
- **Purpose**: Long-term agricultural data retrospective.
- **Key Elements**: Timeframe picker (Day, Week, Month, Custom); multi-series time-series chart; export raw CSV/JSON; historical logs table with backend pagination.

### Screen 11: Reports & Analytics
- **Purpose**: Executive agronomic report generation.
- **Key Elements**: Report generator parameters (Zone, Period, Metrics); comprehensive summary preview with soil averages, disease instances, pest deterrent triggers; printable layout with dedicated Print / PDF export stylesheet.

### Screen 12: User Profile
- **Purpose**: Operator credentials and personalization.
- **Key Elements**: Avatar photo, full name, email, assigned role, account status, security settings (change password), language and notification preferences.

---

## 2. Administrator Management Screens (10 Screens)

### Screen 13: Admin Dashboard
- **Purpose**: Enterprise-wide control center.
- **Key Elements**: Platform KPIs (Total Registered Users, Active Devices, Total Sensors, Critical Unresolved Alerts, Today's AI Inferences); System node health map; Recent audit trail; Quick admin actions.

### Screen 14: Admin User Management (CRUD)
- **Purpose**: Manage system operators and roles.
- **Key Elements**: Users table (ID, Name, Email, Role: USER/ADMIN, Status: Active/Suspended, Created At, Last Login); Add User modal; Edit User modal; Delete User confirmation dialog.

### Screen 15: Admin Device Management (CRUD)
- **Purpose**: Register and configure agricultural hardware nodes.
- **Key Elements**: Devices table (Device ID, Location, Zone, Install Date, Status, Firmware); Add Device modal; Edit Device modal; Delete confirmation dialog.

### Screen 16: Admin Sensor Calibration (CRUD)
- **Purpose**: Calibrate sensor offsets and threshold boundaries.
- **Key Elements**: Sensors list; Min/Max threshold configuration (e.g. Moisture Alert Threshold < 30%); Zero-offset calibration inputs.

### Screen 17: Admin Crop & Zone Management (CRUD)
- **Purpose**: Organize farm fields and crop agronomic profiles.
- **Key Elements**: Zone definition (Zone A, B, C); Crop type assignment (Tomatoes, Wheat, Corn); Optimal NPK and pH requirement baselines.

### Screen 18: Admin AI & Detection Logs (CRUD)
- **Purpose**: Review and audit AI inferences.
- **Key Elements**: Image feed of pest and disease detections; AI confidence scores; Human-in-the-loop verification / label correction; Retrain flag.

### Screen 19: Admin System Alerts Management (CRUD)
- **Purpose**: System-wide alert rules and broadcast messages.
- **Key Elements**: Rule engine thresholds; Global broadcast creator; Mass alert dismissal.

### Screen 20: Admin Reports Engine
- **Purpose**: System performance and farm yield comparative analytics.
- **Key Elements**: Aggregate platform analytics across all nodes; PDF report compiler.

### Screen 21: Admin System & Audit Logs
- **Purpose**: Tamper-evident operational audit trail.
- **Key Elements**: Logs table (ID, Admin/User, Action Type: CREATE/UPDATE/DELETE/LOGIN, Target Entity, Details/Diff, IP Address, Timestamp); Export logs; Severity filter.

### Screen 22: Admin System Settings
- **Purpose**: Platform runtime parameters.
- **Key Elements**: Master Demo Mode toggle; Sensor polling frequency; AI model engine selection; Database maintenance and backup actions.
