# 02. System Plan & Architectural Blueprint

## 1. Multi-Tier System Topology
The PLANTIQ platform adheres to a 3-layer architecture directly mirroring Figure 6-1 of the graduation project report:

```mermaid
graph TD
    subgraph Layer 1: Perception & Hardware Layer
        S1[Capacitive Moisture Sensor] --> MC[Microcontroller: Arduino / ESP32]
        S2[RS485 Modbus NPK Sensor] --> MC
        S3[Soil pH & Temp Probe] --> MC
        CAM[HD Camera / ESP32-CAM] --> MC
        MC --> SPK[Acoustic Speaker / Sound Deterrent]
    end

    subgraph Layer 2: Processing & Data Layer
        MC -- "Wi-Fi / HTTP REST / JSON" --> API[Flask Backend REST API]
        API --> AI[AI Analyzer: OpenCV / Deep Learning]
        AI --> API
        API --> DB[(MySQL Relational Database)]
    end

    subgraph Layer 3: Application Layer
        API <--> UI[Web Application: LTR/RTL, Dark/Light, Mobile-Ready]
        UI <--> User[Farmer / Agricultural Manager / Admin]
    end
```

## 2. Core Subsystems
1. **Perception & Edge Controller (`SensorController`, `CameraModule`)**:
   - Gathers sensor telemetry every configured interval (e.g., 30s or on demand).
   - Captures snapshots or RTSP stream frames for computer vision processing.
   - Listens for remote trigger commands (e.g., activate acoustic frequency pattern B).

2. **Backend Processing & API Gateway (`SystemController`, `AlertManager`, `DataManager`)**:
   - Ingests hardware payloads, validates bounds, logs records to MySQL.
   - Evaluates agronomic rules (e.g., Moisture < 30% -> Alert: "Irrigation Needed").
   - Dispatches pest events to acoustic controller and creates notifications.

3. **Intelligent Diagnostics Subsystem (`AIAnalyzer`)**:
   - Disease diagnosis: Analyzes uploaded leaf imagery, identifies pathotypes (e.g. *Alternaria solani*, powdery mildew), calculates confidence %, and formats treatment guides.
   - Pest detection: Classifies birds/pests, outputs bounding box coordinates, initiates deterrence.

4. **Web Portal & Management Console (`UserInterface`)**:
   - User portal (12 screens) and Administrator portal (10 screens).
   - High visual fidelity matching report design: dark/light modes, crisp typography, responsive layout, zero fluff.
