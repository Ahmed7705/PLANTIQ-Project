# PLANTIQ - Smart Agriculture System 🌿🤖

**PLANTIQ** is an integrated IoT and AI-driven smart agriculture platform designed to monitor crop health, manage automated irrigation, analyze soil telemetry in real-time, and detect plant diseases and pests through computer vision.

---

## 🌟 Key Features

- **Real-Time IoT Monitoring**: Continuous telemetry for soil moisture, environmental temperature, relative humidity, light intensity, and NPK nutrients.
- **AI Plant Health Diagnostics**: Automated detection and multi-stage classification of crop diseases using computer vision models.
- **AI Pest Detection**: Early detection and risk scoring for common agricultural pests.
- **Automated Smart Irrigation**: Automated relay switching and water conservation algorithms based on real-time soil and weather thresholds.
- **Interactive Web Dashboard**: Modern, responsive UI with bilingual support (Arabic / English), dark/light modes, live metrics, and interactive charts.
- **Role-Based Access Control**: Secure JWT-based authentication for Administrators, Farm Managers, and Agronomists.
- **RESTful API Backend**: Scalable modular Flask architecture with SQLite/PostgreSQL persistence.

---

## 🏗️ Architecture Overview

```
PLANTIQ Project/
├── backend/          # Flask REST API, AI inference engines, hardware bridge
├── frontend/         # Responsive Single Page Application (HTML5, Modern CSS, Vanilla JS)
├── database/         # SQL schemas, migration, and seed scripts
├── hardware/         # Arduino / ESP32 node sketches and sensor interfaces
├── doc/              # Comprehensive technical, architectural, and UI/UX documentation
└── docs/             # Source specification documents
```

---

## 🚀 Quick Start

### 1. Backend Setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt # (or Flask, flask-cors, PyJWT, werkzeug)
python app.py
```

### 2. Frontend Launch
Serve the `frontend/` directory with any static HTTP server or live server:
```bash
cd frontend
python3 -m http.server 3000
```
Open your browser at `http://localhost:3000`.

---

## 📄 License
This project is licensed under the MIT License.
