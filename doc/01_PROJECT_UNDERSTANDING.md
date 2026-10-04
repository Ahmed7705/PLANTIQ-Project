# 01. Project Understanding & Domain Analysis

## 1. Executive Summary
- **Project Name**: PLANTIQ – A Next-Generation AI System for Intelligent Agriculture & Sustainable Crop Management
- **Academic Context**: Jazan University, College of Engineering and Computer Sciences, Department of Information Technology (2025–2026)
- **Supervision**: Dr. Ala Ibrahim Mohammed Alsuri
- **Authors**: Yara Hassan Ghazi, Basmah Ali Meshafi, Samah Ahmed, Huda Mohammed Zoli, Retaj Abdullah Alattas, Durrah Amro
- **Core Mission**: Bridge traditional farming limitations through a unified edge-to-cloud IoT, Computer Vision, and AI-driven precision agriculture platform.

## 2. Problem Statement & Agricultural Challenges
1. **Unregulated Intrusion**: Crop damage caused by birds, wild boars, rodents, and other field pests without proactive or humane countermeasures.
2. **Delayed Disease Diagnosis**: Manual leaf inspection detects foliar blights and pathogens only after irreversible yield loss.
3. **Suboptimal Soil Management**: Guesswork in watering and fertilization degrades soil, depletes water tables, and wastes NPK chemicals.
4. **System Fragmentation**: Existing solutions address only one isolated domain (irrigation OR bird scares OR drone imagery) rather than an integrated operational hub.

## 3. Project Scope, Assumptions & Boundaries
- **In-Scope**:
  - Ground sensory nodes: Soil moisture, Temperature, Soil pH, NPK (Nitrogen, Phosphorus, Potassium via RS485).
  - Vision & Surveillance: High-definition camera feeds for pest/animal detection and leaf disease diagnostics.
  - Active Response: Intelligent multi-pattern acoustic deterrent system to scare pests without habituation.
  - Processing & Cloud: Flask REST API, MySQL relational storage, modular AI inference pipelines.
  - Web Application: Production dashboard, soil analytics, disease analysis, pest control, alerts, historical queries, PDF reports, settings, and full Administrator suite.
  - Bilingualism & Mobility: Full English (LTR) and Arabic (RTL) localization with responsive layouts.
- **Assumptions**:
  - Deployment zones possess cellular/Wi-Fi or mesh connectivity.
  - Nodes are powered by solar arrays with lithium backup.
  - Hardware fallback to simulated/demo data when physical devices are offline, with clear visual indicators.
- **Constraints**:
  - Sub-2-second response latency for pest deterrence.
  - High resilience against harsh outdoor agricultural climates.

## 4. Requirement Classification
| Requirement Domain | Status / Mechanism | Primary Component |
| :--- | :--- | :--- |
| Soil Sensing (Moisture, NPK, pH, Temp) | Implemented via REST API + Demo/Hardware engine | Backend `/api/soil`, `SensorController` |
| Image Capture & Pest Detection | Modular AI engine with bounding boxes | Backend `/api/detections/pest`, `AIAnalyzer` |
| Disease Classification & Confidence | Leaf diagnosis with treatment advice | Backend `/api/plant-health/analyze`, `AIAnalyzer` |
| Acoustic Deterrent System | Edge control & software simulation | Hardware node + `/api/hardware/deterrent` |
| Relational Storage & Logs | Production MySQL relational schema | Database `plantiq_db` |
| Role-Based Access Control (RBAC) | Secure JWT/Session with admin guards | Backend `/api/auth`, `/api/admin/*` |
| Arabic RTL & English LTR | Complete CSS logical property adaptation | Frontend i18n engine (`app-i18n.js`) |
