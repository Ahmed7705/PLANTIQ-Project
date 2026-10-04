# 10. Comprehensive Testing Plan & QA Protocols

## 1. Testing Scope & Strategy
- **Authentication & RBAC**: Validate login with credentials (`kali` / `sss@admin`, `yara` / `farmer@plant`), token handling, password hashing verification, and strict 403 Forbidden enforcement on all `/api/admin/*` endpoints for non-admins.
- **Relational Integrity**: Verify foreign key cascading, constraint enforcement, and transaction rollbacks on error.
- **CRUD Operations**: Test Create, Read, Update, Delete across Users, Devices, Sensors, Alerts, and Crops, including confirmation dialogs.
- **Real vs Demo Data Distinctions**: Ensure every mock/simulated element is visibly badged as `SIMULATED DATA` or `DEMO MODE` without obscuring real hardware telemetry.
- **AI Diagnostics Pipeline**: Validate leaf image upload, format handling (JPG/PNG), confidence calculations, and acoustic trigger workflows.
- **Bilingual & Responsive Validation**: Test all screens under English (LTR) and Arabic (RTL) across Desktop (1440px), Laptop (1024px), Tablet (768px), and Mobile (375px/414px) viewports with zero horizontal overflow.

## 2. Test Cases Matrix

| Test ID | Area | Scenario | Input / Action | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Auth | Admin Login Success | Username: `kali`, Pass: `sss@admin` | HTTP 200, JWT issued, redirect to Admin Dashboard |
| **TC-02** | Auth | Normal User Login | Username: `yara`, Pass: `farmer@plant` | HTTP 200, JWT issued, redirect to User Dashboard |
| **TC-03** | Auth | Invalid Credentials | Username: `kali`, Pass: `wrongpass` | HTTP 401 Unauthorized, clear error message |
| **TC-04** | Security | RBAC Forbidden Check | User `yara` requests `GET /api/admin/users` | HTTP 403 Forbidden, request blocked |
| **TC-05** | Database | Password Hashing | Inspect `users.password_hash` column | Salted scrypt/pbkdf2 hash, plain text never stored |
| **TC-06** | Hardware | Soil Telemetry Ingestion | `POST /api/soil/telemetry` with sensor JSON | HTTP 201, logged to `sensor_data`, dashboard updates |
| **TC-07** | AI | Leaf Disease Inference | Upload leaf image to `POST /api/plant-health/analyze` | Returns disease label, confidence score, treatment advice |
| **TC-08** | AI | Pest Acoustic Trigger | Threat detected above threshold | Speaker status set to ACTIVE, event logged |
| **TC-09** | UI | Bilingual RTL Toggle | Switch language to Arabic (`AR`) | `dir="rtl"`, sidebar flips to right, labels in Arabic |
| **TC-10** | UI | Responsive Mobile Nav | Viewport width 375px | Sidebar collapses to drawer, burger menu operates |
| **TC-11** | Admin | User CRUD Lifecycle | Add user -> Edit role -> Delete user | Audit log recorded, confirmation modal required |
| **TC-12** | Reports | PDF / Print Export | Click "Export Report" button | Formatted printable view generated |
