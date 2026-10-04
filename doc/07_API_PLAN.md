# 07. REST API Plan & Endpoint Specifications

## 1. Protocol Standards
- **Base URL**: `/api`
- **Content-Type**: `application/json` (or `multipart/form-data` for image uploads)
- **Authentication**: Bearer Token or Session Cookie (`plantiq_token`)
- **Status Codes**:
  - `200 OK`: Request succeeded
  - `201 Created`: Resource successfully created
  - `400 Bad Request`: Validation failure
  - `401 Unauthorized`: Not logged in / token invalid
  - `403 Forbidden`: Role permission denied (e.g. non-admin accessing admin endpoint)
  - `404 Not Found`: Resource missing
  - `500 Internal Error`: Server exception

## 2. Authentication API (`/api/auth`)
- `POST /api/auth/login`: `{ username_or_email, password }` -> Returns `{ user, token }`
- `POST /api/auth/register`: `{ name, email, username, password, role }` -> Returns `{ message, user_id }`
- `POST /api/auth/logout`: Clears session / invalidates token
- `GET /api/auth/me`: Returns current authenticated user profile & permissions
- `PUT /api/auth/profile`: Update user name, email, language, theme preferences
- `PUT /api/auth/password`: `{ current_password, new_password }`

## 3. Dashboard API (`/api/dashboard`)
- `GET /api/dashboard/summary`: Overall telemetry, moisture avg, temp avg, crop health %, active alerts count
- `GET /api/dashboard/moisture-trends`: 24h soil moisture time-series points
- `GET /api/dashboard/crop-health`: Distribution % (Healthy, At Risk, Diseased)
- `GET /api/dashboard/recent-alerts`: Last 5 system alerts

## 4. Soil Monitoring API (`/api/soil`)
- `GET /api/soil/current`: Gauges data (Moisture %, Temp °C, pH level, N, P, K mg/kg, status)
- `GET /api/soil/trends?range=24h`: Detailed historical telemetry for charts
- `GET /api/soil/nodes`: Active sensor node list with status, zone, last update
- `POST /api/soil/deep-analysis`: Triggers agronomic AI algorithm returning soil deficiency analysis and fertilization/watering schedule
- `POST /api/soil/telemetry`: Hardware ingest endpoint (Arduino HTTP POST payload)

## 5. Plant Health & Disease Detection API (`/api/plant-health`)
- `POST /api/plant-health/analyze`: Multipart image upload -> Returns `{ disease, scientific_name, confidence, recommendation, affected_zone, image_url }`
- `GET /api/plant-health/history`: Paginated list of leaf diagnoses with thumbnails, labels, confidence, and timestamps
- `POST /api/plant-health/field-scan`: Triggers autonomous camera sweep across farm zones

## 6. Pest & Animal Detection API (`/api/pest`)
- `GET /api/pest/status`: Camera grid statuses, active deterrent modes, auto-trigger settings
- `POST /api/pest/detect`: Frame ingestion or simulated scan -> Returns detected bounding boxes, threat levels
- `POST /api/pest/deterrent/trigger`: `{ sound_pattern, duration }` -> Activates edge speaker/buzzer
- `POST /api/pest/deterrent/stop`: Immediately silences acoustic alarm
- `PUT /api/pest/settings`: Updates sensitivity level, auto-trigger toggle, AI smart pattern toggle
- `GET /api/pest/history`: Weekly activity heatmap and historical detection events

## 7. Devices & Hardware API (`/api/devices`)
- `GET /api/devices`: List all registered hardware nodes (Arduino, NPK, Moisture, Camera, etc.)
- `GET /api/devices/:id`: Detailed node diagnostics (firmware, battery, RSSI, error codes)
- `POST /api/devices/:id/ping`: Sends ping test packet to verify live link
- `POST /api/devices/telemetry`: Microcontroller ingest gateway

## 8. Alerts API (`/api/alerts`)
- `GET /api/alerts`: List alerts with severity/status/search filters and pagination
- `PUT /api/alerts/:id/resolve`: Marks an alert as resolved
- `PUT /api/alerts/read-all`: Marks all active alerts as read
- `DELETE /api/alerts/:id`: Dismisses/removes an alert

## 9. Reports & History API (`/api/reports` & `/api/history`)
- `GET /api/history`: Comprehensive historical log query across sensors, alerts, and detections
- `GET /api/reports/generate?period=week&zone=all`: Generates structured report payload
- `GET /api/reports/export-pdf`: Generates downloadable formatted report

## 10. Notifications API (`/api/notifications`)
- `GET /api/notifications`: Retrieves current user notifications + unread count
- `PUT /api/notifications/:id/read`: Marks notification as read
- `PUT /api/notifications/read-all`: Marks all as read

## 11. Admin API (`/api/admin/*`) — RBAC Protected
- `GET /api/admin/stats`: Enterprise KPI totals (Users, Devices, Sensors, Alerts, Inferences)
- `GET /api/admin/users`: Full user list with roles and statuses
- `POST /api/admin/users`: Admin creates new user
- `PUT /api/admin/users/:id`: Admin updates user (role, status, profile)
- `DELETE /api/admin/users/:id`: Admin deletes user (with confirmation)
- `GET /api/admin/devices`: Device registry management
- `POST /api/admin/devices`: Register new field node
- `PUT /api/admin/devices/:id`: Update node zone/firmware
- `DELETE /api/admin/devices/:id`: Remove field node
- `GET /api/admin/sensors`: Sensor threshold settings & offsets
- `PUT /api/admin/sensors/:id`: Calibrate sensor thresholds
- `GET /api/admin/logs`: Tamper-evident audit trail with filtering
- `GET /api/admin/settings`: Platform config (Demo mode master toggle, AI backend mode)
- `PUT /api/admin/settings`: Update platform config
