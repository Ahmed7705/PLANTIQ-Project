# -*- coding: utf-8 -*-
"""
Generate the comprehensive Word document (.docx) for PLANTIQ.
Covers all screens, 3-line explanations, half-line captions, Light Mode screenshots, and sample tables.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_document():
    doc = docx.Document()

    # Page setup - 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Arial'
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(30, 41, 59) # Slate Dark

    # Colors
    CLR_EMERALD = RGBColor(5, 150, 105)
    CLR_SLATE = RGBColor(15, 23, 42)
    CLR_LAVENDER = RGBColor(133, 112, 159)
    CLR_MUTED = RGBColor(100, 116, 139)

    # Helper: Add Section Header
    def add_section_header(title, subtitle=None):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(24)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(16)
        run.font.color.rgb = CLR_EMERALD

        if subtitle:
            p_sub = doc.add_paragraph()
            p_sub.paragraph_format.space_before = Pt(0)
            p_sub.paragraph_format.space_after = Pt(14)
            run_sub = p_sub.add_run(subtitle)
            run_sub.font.size = Pt(10)
            run_sub.font.color.rgb = CLR_MUTED

    # Helper: Add Screen Entry
    def add_screen_entry(screen_num, screen_title, route, role, line1, line2, line3, image_filename, caption_text):
        # Heading
        p_head = doc.add_paragraph()
        p_head.paragraph_format.space_before = Pt(18)
        p_head.paragraph_format.space_after = Pt(3)
        p_head.paragraph_format.keep_with_next = True

        run_num = p_head.add_run(f"Screen {screen_num}: {screen_title} ")
        run_num.bold = True
        run_num.font.size = Pt(12.5)
        run_num.font.color.rgb = CLR_SLATE

        run_route = p_head.add_run(f"(Route: {route})")
        run_route.font.size = Pt(9.5)
        run_route.font.color.rgb = CLR_LAVENDER

        # Role Tag Pill
        p_role = doc.add_paragraph()
        p_role.paragraph_format.space_before = Pt(0)
        p_role.paragraph_format.space_after = Pt(6)
        p_role.paragraph_format.keep_with_next = True
        run_role_lbl = p_role.add_run("Target User Role: ")
        run_role_lbl.bold = True
        run_role_lbl.font.size = Pt(9)
        run_role_lbl.font.color.rgb = CLR_EMERALD

        run_role_val = p_role.add_run(role)
        run_role_val.font.size = Pt(9)
        run_role_val.font.color.rgb = CLR_LAVENDER

        # Exactly 3 lines of explanation
        p_desc = doc.add_paragraph()
        p_desc.paragraph_format.space_before = Pt(0)
        p_desc.paragraph_format.space_after = Pt(10)
        p_desc.paragraph_format.line_spacing = 1.2
        p_desc.paragraph_format.keep_with_next = True

        r1 = p_desc.add_run(f"1. Operational Context: {line1}\n")
        r2 = p_desc.add_run(f"2. Displayed Indicators & Metrics: {line2}\n")
        r3 = p_desc.add_run(f"3. User Actions & Controls: {line3}")
        for r in [r1, r2, r3]:
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(51, 65, 85)

        # Image
        img_path = os.path.join('doc_screenshots', image_filename)
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(4)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.keep_with_next = True
            doc.add_picture(img_path, width=Inches(6.2))
        else:
            p_img = doc.add_paragraph(f"[Screenshot Placeholder: {image_filename}]")
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Half-line Caption
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(3)
        p_cap.paragraph_format.space_after = Pt(16)
        run_cap = p_cap.add_run(caption_text)
        run_cap.italic = True
        run_cap.font.size = Pt(9)
        run_cap.font.color.rgb = CLR_MUTED

    # =========================================================================
    # COVER / HEADER
    # =========================================================================
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run("PLANTIQ – Comprehensive Screen Guide & User Operations Manual")
    r_title.bold = True
    r_title.font.size = Pt(21)
    r_title.font.color.rgb = CLR_EMERALD

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(14)
    r_sub = p_sub.add_run("Next-Generation Smart Agriculture System (IoT Soil Sensing, Computer Vision & Agronomic AI)")
    r_sub.font.size = Pt(11.5)
    r_sub.font.color.rgb = CLR_LAVENDER

    # Academic Notice Box
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_before = Pt(0)
    p_meta.paragraph_format.space_after = Pt(18)
    r_meta = p_meta.add_run("Kingdom of Saudi Arabia • Jazan University • College of Engineering & Computer Sciences\nDepartment of Information Technology • Supervised by Dr. Ala Ibrahim Alsuri • Graduation Project Team 2486 (2027)")
    r_meta.font.size = Pt(9.5)
    r_meta.font.color.rgb = CLR_MUTED

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # =========================================================================
    # ROLE-BASED ACCESS CONTROL (RBAC) TABLE
    # =========================================================================
    p_rbac = doc.add_paragraph()
    p_rbac.paragraph_format.space_before = Pt(8)
    p_rbac.paragraph_format.space_after = Pt(6)
    r_rbac = p_rbac.add_run("Platform User Roles & Access Privileges Matrix")
    r_rbac.bold = True
    r_rbac.font.size = Pt(13)
    r_rbac.font.color.rgb = CLR_SLATE

    table = doc.add_table(rows=7, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    col_widths = [Inches(1.2), Inches(1.1), Inches(1.0), Inches(1.5), Inches(1.7)]
    headers = ["Role Title", "Username", "Authority", "Assigned Purpose", "Accessible Interface Routes"]

    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].text = title
        hdr_cells[i].paragraphs[0].runs[0].bold = True
        hdr_cells[i].paragraphs[0].runs[0].font.size = Pt(9)
        hdr_cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        hdr_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_background(hdr_cells[i], "059669")
        set_cell_margins(hdr_cells[i], top=100, bottom=100, left=100, right=100)

    role_data = [
        ("Super Administrator", "admin", "ADMIN", "Full platform governance, security logs & telemetry", "All Public, Farmer & Admin screens"),
        ("Project Supervisor", "dr_ala", "ADMIN", "Academic evaluation & live audit review", "All Public, Farmer & Admin screens"),
        ("Field Farmer", "farmer", "USER", "Soil health monitoring, irrigation & alert dispatch", "Field Dashboard, Soil, Pest, Devices, Alerts"),
        ("Agronomist Specialist", "agronomist", "USER", "AI disease diagnostic & precision crop advisory", "Plant Health, AI Chat, History & Reports"),
        ("IoT Hardware Tech", "technician", "ADMIN", "Battery monitoring, node calibration & zero-offset", "Hardware Registry, Sensor Calibration"),
        ("Platform Evaluator", "evaluator", "USER", "Demonstration testing & agronomic PDF export", "Dashboard, Soil, Plant Health, Reports")
    ]

    for row_idx, rdata in enumerate(role_data, start=1):
        row_cells = table.rows[row_idx].cells
        for col_idx, text in enumerate(rdata):
            row_cells[col_idx].text = text
            p = row_cells[col_idx].paragraphs[0]
            p.runs[0].font.size = Pt(8.5)
            if col_idx == 2: # Role badge
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.runs[0].bold = True
                if text == "ADMIN":
                    p.runs[0].font.color.rgb = CLR_EMERALD
                else:
                    p.runs[0].font.color.rgb = CLR_LAVENDER
            set_cell_background(row_cells[col_idx], "F8FAFC" if row_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(row_cells[col_idx], top=80, bottom=80, left=100, right=100)

    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width

    doc.add_paragraph().paragraph_format.space_after = Pt(14)

    # =========================================================================
    # SECTION 1: PUBLIC & ONBOARDING SCREENS (Documented Once)
    # =========================================================================
    add_section_header("Section 1: Public & Authentication Screens", "Shared entry points accessible to all prospective users, operators, and evaluators.")

    add_screen_entry(
        "1A", "Public Landing Page (Split AgTech Showcase)", "#/landing",
        "Public / All Roles",
        "Serves as the high-impact gateway introducing PlantIQ's autonomous agricultural capabilities to farmers and stakeholders.",
        "Displays real-time multi-spectral drone imagery, live IoT soil telemetry chips, and a high-contrast dual-color palette.",
        "Allows visitors to launch the live field dashboard, toggle instant daylight/night themes, or explore system features.",
        "01_landing_hero.png",
        "Figure 1: Public Landing Page featuring the interactive Split AgTech Showcase."
    )

    add_screen_entry(
        "1B", "Intelligent Features & IoT Architecture", "#/landing#features",
        "Public / All Roles",
        "Elaborates on the three-layer hardware-to-cloud architecture that powers automated precision crop monitoring.",
        "Presents high-level feature cards for soil sensing, AI leaf diagnostics, acoustic pest deterrence, and live telemetry.",
        "Enables users to navigate to detailed feature documentation and transition seamlessly into user registration.",
        "02_landing_features.png",
        "Figure 2: Intelligent Features and IoT architecture breakdown."
    )

    add_screen_entry(
        "2", "User Sign In Portal", "#/login",
        "Public / Registered Users",
        "Provides a secure authentication barrier protecting agronomic sensor records and farm operational controls.",
        "Includes input fields for username/email and encrypted password, with instant client-side credential validation.",
        "Grants authenticated access via JSON Web Tokens (JWT) and redirects users dynamically to their role-specific landing views.",
        "03_login.png",
        "Figure 3: Secure Sign In portal with role-based authentication."
    )

    add_screen_entry(
        "3", "Account Registration Interface", "#/register",
        "Prospective Farmers & Evaluators",
        "Enables new agricultural operators and farm managers to register for platform access with verified credentials.",
        "Collects full name, unique username, validated email, initial role assignment, and scrypt-hashed security passwords.",
        "Submits account details to the backend API and initiates the email verification workflow via automated OTP issuance.",
        "04_register.png",
        "Figure 4: User Registration interface for new farm operators."
    )

    add_screen_entry(
        "4", "Email OTP Verification Portal", "#/verify-email",
        "Unverified Registered Accounts",
        "Ensures account authenticity and prevents automated registration spam by verifying user email ownership.",
        "Features a 6-digit cryptographic OTP entry block, live verification status messages, and a 60-second resend countdown timer.",
        "Validates the one-time code against active database tokens and promotes the user account to fully active status.",
        "05_verify_email.png",
        "Figure 5: Email OTP verification screen with countdown resend timer."
    )

    add_screen_entry(
        "5", "Password Recovery Portal", "#/forgot-password",
        "Users Requiring Credential Reset",
        "Provides an automated self-service mechanism for operators who have lost access to their platform passwords.",
        "Contains an email input field and security status indicators connected to the backend mail dispatch service.",
        "Generates a time-bound single-use reset token delivered to the registered inbox for secure password recreation.",
        "06_forgot_password.png",
        "Figure 6: Password recovery portal with secure reset link issuance."
    )

    # =========================================================================
    # SECTION 2: FARMER & FIELD OPERATIONS ROLE SCREENS
    # =========================================================================
    add_section_header("Section 2: Farmer & Field Operations Screens", "Operational interfaces dedicated to daily farm management, irrigation, and field sensor tracking.")

    add_screen_entry(
        "6A", "Field Operations Dashboard (Overview & Weather)", "#/dashboard",
        "Field Farmer, Farm Manager",
        "Delivers a consolidated mission-control cockpit summarizing field health, active alerts, and immediate weather conditions.",
        "Displays 4 operational KPI metric cards, live sensor status indicators, and localized microclimate weather readings.",
        "Allows farmers to immediately spot operational anomalies and trigger rapid-response irrigation or alert reviews.",
        "07_farmer_dashboard_top.png",
        "Figure 7: Field Dashboard overview displaying operational KPIs and weather status."
    )

    add_screen_entry(
        "6B", "Field Operations Dashboard (Telemetry & Alerts)", "#/dashboard#trends",
        "Field Farmer, Farm Manager",
        "Provides actionable real-time telemetry trends and immediate incident notifications across all monitored farm zones.",
        "Features an interactive moisture-temperature area chart and a priority-ranked table of active field alerts.",
        "Enables farm operators to filter telemetry by time window and acknowledge or dismiss resolved field alerts.",
        "08_farmer_dashboard_bottom.png",
        "Figure 8: Telemetry trend visualizations and active field alerts table."
    )

    add_screen_entry(
        "7A", "Soil Monitoring & 5-Gauge Telemetry", "#/soil",
        "Field Farmer, Agronomist",
        "Monitors root-zone physical and chemical parameters to optimize water conservation and fertilizer deployment.",
        "Displays five circular gauges indicating moisture percentage, NPK nutrient parts-per-million, pH balance, and temperature.",
        "Provides real-time threshold indicators (Optimal, Warning, Critical) that advise farmers on irrigation scheduling.",
        "09_soil_gauges.png",
        "Figure 9: Real-time 5-parameter soil health gauges with threshold status."
    )

    add_screen_entry(
        "7B", "Soil Telemetry Historical Logs Table", "#/soil#history",
        "Field Farmer, Agronomist",
        "Maintains a detailed historical ledger of soil telemetry readings for trend evaluation and agronomic auditing.",
        "Contains a structured table with timestamps, node IDs, moisture levels, nitrogen/phosphorus/potassium values, and EC metrics.",
        "Allows operators to sort through sample sensor readings, export log data, and identify seasonal soil degradation patterns.",
        "10_soil_table.png",
        "Figure 10: Soil telemetry historical logs with sample calibration records."
    )

    add_screen_entry(
        "8", "Field Hardware & IoT Nodes Registry", "#/devices",
        "Field Farmer, Hardware Technician",
        "Tracks the operational health, battery levels, and telemetry connectivity of deployed physical field sensor units.",
        "Presents an inventory table with node identifiers, zone assignments, battery percentages, and RSSI signal strength.",
        "Allows farmers to verify hardware online status, identify low-battery field probes, and trigger manual device pings.",
        "11_farmer_devices.png",
        "Figure 11: Connected field hardware nodes registry with live connectivity health."
    )

    add_screen_entry(
        "9", "Centralized Field Alerts Hub", "#/alerts",
        "Field Farmer, Agronomist, Supervisor",
        "Centralizes all automated threshold exceptions, disease detections, and hardware anomalies in a single prioritized view.",
        "Displays color-coded severity badges (Critical Red, Warning Amber, Info Blue) with precise timestamps and incident details.",
        "Enables operators to filter alerts by status, mark warnings as resolved, and review automated mitigation actions.",
        "12_farmer_alerts.png",
        "Figure 12: Centralized field alerts hub with severity indicators and action logs."
    )

    add_screen_entry(
        "10", "Historical Analytics & Seasonal Trends", "#/history",
        "Field Farmer, Agronomist",
        "Facilitates long-term agronomic analysis by mapping environmental sensor data across custom date and seasonal ranges.",
        "Provides multi-variable line graphs tracking soil moisture decay curves, solar radiation, and root temperature fluctuations.",
        "Allows users to select specific date intervals, correlate weather events with crop stress, and refine farming practices.",
        "13_history_trends.png",
        "Figure 13: Multi-variable historical telemetry trends and agronomic analysis."
    )

    add_screen_entry(
        "11", "Agronomic Reports & PDF Export Portal", "#/reports",
        "Field Farmer, Farm Owner, Evaluator",
        "Synthesizes field telemetry, disease incidence, and water usage into formal agronomic reports for management review.",
        "Displays executive summary cards, crop zone health indices, and recommendations generated by the platform AI engine.",
        "Enables one-click generation and instant PDF downloading of comprehensive, printer-ready farm performance audits.",
        "14_agronomic_reports.png",
        "Figure 14: Farm health report generator and PDF export interface."
    )

    # =========================================================================
    # SECTION 3: AGRONOMIST & CROP INTELLIGENCE SCREENS
    # =========================================================================
    add_section_header("Section 3: Agronomist & Crop Intelligence Screens", "Specialized machine learning and artificial intelligence tools for disease detection and pest deterrence.")

    add_screen_entry(
        "12A", "AI Leaf Disease Diagnostic Panel", "#/plant-health",
        "Agronomist, Crop Protection Specialist",
        "Applies deep computer vision convolutional models to classify foliar pathologies and suggest chemical/organic treatments.",
        "Features an interactive drag-and-drop leaf image upload zone, camera capture button, and live image preview window.",
        "Triggers server-side neural inference and instantly outputs classified disease name, confidence score, and treatment advice.",
        "15_plant_health_diagnostic.png",
        "Figure 15: AI Plant Disease Detection diagnostic panel with leaf scan preview."
    )

    add_screen_entry(
        "12B", "Disease Detection Diagnostic History Table", "#/plant-health#history",
        "Agronomist, Crop Protection Specialist",
        "Maintains an immutable archive of all past leaf inspections to monitor pathogen spread and treatment efficacy over time.",
        "Displays a populated history table with thumbnail previews, detected pathology names, confidence levels, and inspection dates.",
        "Allows agronomists to filter past diagnoses by crop zone, re-inspect previous leaf samples, and audit treatment outcomes.",
        "16_plant_health_history.png",
        "Figure 16: Historical disease detection records with treatment recommendations."
    )

    add_screen_entry(
        "13", "Autonomous Pest Detection & Acoustic Sentinel", "#/pest",
        "Agronomist, Field Farmer",
        "Protects grain and vegetable crops from avian and rodent pest damage through autonomous computer vision and sound deterrence.",
        "Shows camera detection feeds, active deterrent state (Armed/Active), and automated ultrasonic frequency modulation logs.",
        "Allows operators to manually trigger acoustic deterrence bursts, inspect detection timestamps, and review pest activity trends.",
        "17_pest_sentinel.png",
        "Figure 17: Autonomous pest detection and automated acoustic deterrent interface."
    )

    add_screen_entry(
        "14", "Intelligent AI Agronomist Consultation Chat", "#/ai-chat",
        "Agronomist, Field Farmer, Supervisor",
        "Provides 24/7 interactive agricultural guidance powered by Google Gemini AI fine-tuned for regional agronomic contexts.",
        "Features a conversational chat interface with real-time response streaming, code/treatment formatting, and quick suggestion prompts.",
        "Allows farmers to query fertilizer calculations, pest symptom differentials, and optimal planting calendars conversationally.",
        "18_ai_agronomist_chat.png",
        "Figure 18: Intelligent AI Agronomist consultation chat for precision farming advice."
    )

    # =========================================================================
    # SECTION 4: SHARED ACCOUNT MANAGEMENT SCREENS (Documented Once)
    # =========================================================================
    add_section_header("Section 4: Shared Account Management Screens", "Universal account configurations and user preferences shared across all platform profiles.")

    add_screen_entry(
        "15", "User Profile Management Interface", "#/profile",
        "Universal (All Authenticated Roles)",
        "Empowers operators to manage personal credentials, contact parameters, and organizational identity within PlantIQ.",
        "Displays user avatar initials, full name, registered email address, assigned role badge, and credential update inputs.",
        "Enables users to update account details, change passwords securely, and review account registration metadata.",
        "19_user_profile.png",
        "Figure 19: User Profile management and personal information settings."
    )

    add_screen_entry(
        "16", "System Preferences & Alarm Thresholds", "#/settings",
        "Universal (All Authenticated Roles)",
        "Customizes user experience parameters, display options, and alert delivery mechanisms to suit individual operational workflows.",
        "Features toggle switches for light/dark themes, bilingual language selection (English/Arabic), and notification channels.",
        "Allows operators to establish custom soil moisture thresholds and configure email and in-app sound alert preferences.",
        "20_user_settings.png",
        "Figure 20: User application preferences and alert threshold configuration."
    )

    # =========================================================================
    # SECTION 5: SUPER ADMINISTRATOR PORTAL SCREENS (Exclusive to ADMIN)
    # =========================================================================
    add_section_header("Section 5: Super Administrator Portal Screens", "Governance, hardware calibration, security auditing, and platform-wide configuration controls.")

    add_screen_entry(
        "17A", "System Administration Overview (Top Metrics)", "#/admin-dashboard",
        "Super Administrator, Academic Supervisor",
        "Provides executive-level oversight of platform computing resources, user population, and global hardware deployment.",
        "Displays four platform summary cards: Total Users (8 Active), Total Devices (5 Online), Calibrated Sensors, and Open Alerts.",
        "Enables administrators to inspect platform health at a glance and jump directly to specialized subsystem management modules.",
        "21_admin_dashboard_top.png",
        "Figure 21: System Administrator control center with platform-wide health metrics."
    )

    add_screen_entry(
        "17B", "System Administration Overview (Audit Trail Feed)", "#/admin-dashboard#audit",
        "Super Administrator, Academic Supervisor",
        "Monitors real-time administrative actions, node registrations, and system overrides across all authenticated actors.",
        "Displays a live administrative audit trail table listing actor usernames, action types, entity targets, and timestamps.",
        "Provides supervisors with full accountability oversight and allows instant navigation to the comprehensive security audit log.",
        "22_admin_dashboard_bottom.png",
        "Figure 22: Platform administrative activity logs and throughput metrics."
    )

    add_screen_entry(
        "18", "User & Role Access Management Portal", "#/admin-users",
        "Super Administrator",
        "Administers platform user identities, role assignments (ADMIN vs USER), and account verification statuses.",
        "Presents a complete user registry table containing usernames, full names, emails, roles, verification states, and actions.",
        "Allows admins to create new users, modify role privileges, reset passwords, and toggle account activation states.",
        "23_admin_users.png",
        "Figure 23: Complete user management table with role assignment and account controls."
    )

    add_screen_entry(
        "19", "Master Hardware & IoT Device Registry", "#/admin-devices",
        "Super Administrator, Hardware Technician",
        "Maintains centralized administrative authority over all physical ESP32 and Arduino telemetry nodes deployed in the field.",
        "Features an inventory table detailing device names, MAC addresses, assigned farm zones, firmware versions, and online statuses.",
        "Enables hardware technicians to register new microcontrollers, update firmware configurations, and reboot remote field units.",
        "24_admin_devices.png",
        "Figure 24: Master hardware registry and node management interface."
    )

    add_screen_entry(
        "20", "Sensor Calibration & Zero-Offset Configuration", "#/admin-sensors",
        "Super Administrator, Hardware Technician",
        "Ensures measurement accuracy across analog moisture, pH, and NPK probes through mathematical zero-offset calibrations.",
        "Displays an analytical sensor table with raw voltage readings, calibration coefficients, tolerance limits, and last calibration dates.",
        "Allows technicians to adjust analog-to-digital conversion multipliers and calibrate field probes against certified lab standards.",
        "25_admin_sensors.png",
        "Figure 25: Sensor calibration and analog zero-offset configuration table."
    )

    add_screen_entry(
        "21", "Crops & Agricultural Zones Management", "#/admin-plants",
        "Super Administrator, Agronomist",
        "Configures crop varieties and associates them with specific farm zones, each with tailored agronomic threshold baselines.",
        "Presents a structured catalog of cultivated crops (e.g., Tomatoes, Wheat, Date Palms) and their optimal moisture/NPK profiles.",
        "Enables administrators to create new farm zones, adjust irrigation trigger baselines, and assign specific IoT probes to crops.",
        "26_admin_crops_zones.png",
        "Figure 26: Crop database and zone management table with agronomic thresholds."
    )

    add_screen_entry(
        "22", "Security Audit & Compliance Trail Logs", "#/admin-logs",
        "Super Administrator, Academic Supervisor",
        "Provides a tamper-evident audit trail documenting every critical system event, authentication attempt, and parameter change.",
        "Features an immutable audit table showing IP addresses, actor usernames, event classifications, target IDs, and precise timestamps.",
        "Allows supervisors and compliance auditors to search security logs, investigate unauthorized access attempts, and verify system integrity.",
        "27_admin_audit_logs.png",
        "Figure 27: Security audit log table providing transparent compliance traceability."
    )

    add_screen_entry(
        "23", "Platform Global Settings & Maintenance Mode", "#/admin-settings",
        "Super Administrator",
        "Governs platform-wide operational parameters, backup routines, API rate limiting, and emergency maintenance controls.",
        "Displays configuration cards for database auto-backup frequency, telemetry sampling rates, and system maintenance toggles.",
        "Allows administrators to save global configurations, initiate instant database backups, and place the platform in safe maintenance mode.",
        "28_admin_settings.png",
        "Figure 28: Global platform configuration and operational maintenance settings."
    )

    # Save Word document
    out_path = 'PLANTIQ_User_Manual_and_Screens_Guide.docx'
    doc.save(out_path)
    print(f"\nSuccessfully generated Word document: {out_path} (Size: {os.path.getsize(out_path)} bytes)")

if __name__ == '__main__':
    create_document()

