# -*- coding: utf-8 -*-
"""
Generate the comprehensive Word document (.docx) for PLANTIQ.
Covers all 29 screens with exact 2-line concise descriptions, Light Mode screenshots,
and the physical prototype & Jada 30 milestone screen.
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

def set_cell_margins(cell, top=100, bottom=100, left=120, right=120):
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
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(30, 41, 59) # Slate Dark

    # Brand Colors
    CLR_EMERALD = RGBColor(5, 150, 105)
    CLR_SLATE = RGBColor(15, 23, 42)
    CLR_LAVENDER = RGBColor(107, 70, 193)
    CLR_MUTED = RGBColor(100, 116, 139)

    # Helper: Add Section Header
    def add_section_header(title, subtitle=None):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(22)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(15)
        run.font.color.rgb = CLR_EMERALD

        if subtitle:
            p_sub = doc.add_paragraph()
            p_sub.paragraph_format.space_before = Pt(0)
            p_sub.paragraph_format.space_after = Pt(12)
            run_sub = p_sub.add_run(subtitle)
            run_sub.font.size = Pt(9.5)
            run_sub.font.color.rgb = CLR_MUTED

    # Helper: Add Screen Entry with EXACTLY 2 Lines of Explanation
    def add_screen_entry(screen_num, screen_title, route, role, line1, line2, image_filename, caption_text):
        # Heading
        p_head = doc.add_paragraph()
        p_head.paragraph_format.space_before = Pt(16)
        p_head.paragraph_format.space_after = Pt(2)
        p_head.paragraph_format.keep_with_next = True

        run_num = p_head.add_run(f"Screen {screen_num}: {screen_title} ")
        run_num.bold = True
        run_num.font.size = Pt(12)
        run_num.font.color.rgb = CLR_SLATE

        run_route = p_head.add_run(f"(Route: {route})")
        run_route.font.size = Pt(9)
        run_route.font.color.rgb = CLR_LAVENDER

        # Role Tag Pill
        p_role = doc.add_paragraph()
        p_role.paragraph_format.space_before = Pt(0)
        p_role.paragraph_format.space_after = Pt(4)
        p_role.paragraph_format.keep_with_next = True
        run_role_lbl = p_role.add_run("Target User Role: ")
        run_role_lbl.bold = True
        run_role_lbl.font.size = Pt(8.5)
        run_role_lbl.font.color.rgb = CLR_EMERALD

        run_role_val = p_role.add_run(role)
        run_role_val.font.size = Pt(8.5)
        run_role_val.font.color.rgb = CLR_LAVENDER

        # Exactly 2 concise lines of explanation
        p_desc = doc.add_paragraph()
        p_desc.paragraph_format.space_before = Pt(0)
        p_desc.paragraph_format.space_after = Pt(8)
        p_desc.paragraph_format.line_spacing = 1.15
        p_desc.paragraph_format.keep_with_next = True

        r1 = p_desc.add_run(f"• Purpose & Context: {line1}\n")
        r2 = p_desc.add_run(f"• Insights & Actions: {line2}")
        for r in [r1, r2]:
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(51, 65, 85)

        # Image
        img_path = os.path.join('doc_screenshots', image_filename)
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(2)
            p_img.paragraph_format.space_after = Pt(2)
            p_img.paragraph_format.keep_with_next = True
            doc.add_picture(img_path, width=Inches(6.2))
        else:
            p_img = doc.add_paragraph(f"[Screenshot Placeholder: {image_filename}]")
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Caption
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(14)
        run_cap = p_cap.add_run(caption_text)
        run_cap.italic = True
        run_cap.font.size = Pt(8.5)
        run_cap.font.color.rgb = CLR_MUTED

    # =========================================================================
    # COVER / HEADER
    # =========================================================================
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(2)
    r_title = p_title.add_run("PLANTIQ – Comprehensive Screen Guide & User Operations Manual")
    r_title.bold = True
    r_title.font.size = Pt(20)
    r_title.font.color.rgb = CLR_EMERALD

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("Next-Generation Smart Agriculture System (IoT Soil Sensing, Computer Vision & Agronomic AI)")
    r_sub.font.size = Pt(11)
    r_sub.font.color.rgb = CLR_LAVENDER

    # Academic Notice Box
    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_before = Pt(0)
    p_meta.paragraph_format.space_after = Pt(16)
    r_meta = p_meta.add_run(
        "Kingdom of Saudi Arabia • Jazan University • College of Computer Science & Information Technology\n"
        "Department of Information Technology • Supervised by Associate Professor Dr. Ala Ibrahim Alsuri\n"
        "Graduation Project Team 2486 • Academic Year 1446-1447H (2025-2026G)"
    )
    r_meta.font.size = Pt(9.5)
    r_meta.font.color.rgb = CLR_MUTED

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # =========================================================================
    # ROLE-BASED ACCESS CONTROL (RBAC) TABLE
    # =========================================================================
    p_rbac = doc.add_paragraph()
    p_rbac.paragraph_format.space_before = Pt(6)
    p_rbac.paragraph_format.space_after = Pt(6)
    r_rbac = p_rbac.add_run("Platform User Roles & Access Privileges Matrix")
    r_rbac.bold = True
    r_rbac.font.size = Pt(12.5)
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
        hdr_cells[i].paragraphs[0].runs[0].font.size = Pt(8.5)
        hdr_cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        hdr_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_background(hdr_cells[i], "059669")
        set_cell_margins(hdr_cells[i], top=80, bottom=80, left=90, right=90)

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
            p.runs[0].font.size = Pt(8)
            if col_idx == 2: # Role badge
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.runs[0].bold = True
                if text == "ADMIN":
                    p.runs[0].font.color.rgb = CLR_EMERALD
                else:
                    p.runs[0].font.color.rgb = CLR_LAVENDER
            set_cell_background(row_cells[col_idx], "F8FAFC" if row_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(row_cells[col_idx], top=70, bottom=70, left=90, right=90)

    for row in table.rows:
        for idx, width in enumerate(col_widths):
            row.cells[idx].width = width

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # =========================================================================
    # SECTION 1: PUBLIC & ONBOARDING SCREENS
    # =========================================================================
    add_section_header("Section 1: Public & Authentication Screens", "Shared entry points accessible to all prospective users, operators, and evaluators.")

    add_screen_entry(
        "1A", "Public Landing Page (Split AgTech Showcase)", "#/landing",
        "Public / All Roles",
        "Acts as the primary public gateway showcasing PlantIQ's solar-powered IoT field station, real-time soil telemetry, and AI capabilities.",
        "Features one-click access to the live dashboard, dark/light theme toggles, and seamless transition to user onboarding.",
        "01_landing_hero.png",
        "Figure 1: Public Landing Page featuring the uncropped IoT field station and split AgTech showcase."
    )

    add_screen_entry(
        "1B", "Intelligent Features & IoT Architecture", "#/landing#features",
        "Public / All Roles",
        "Illustrates the 3-layer smart agriculture architecture spanning physical edge sensing, cloud AI inference, and responsive web dashboards.",
        "Presents interactive capability cards for precision irrigation, foliar pathology detection, and automated acoustic pest deterrence.",
        "02_landing_features.png",
        "Figure 2: Intelligent Features and IoT multi-layer architecture breakdown."
    )

    add_screen_entry(
        "1C", "About PlantIQ & Physical Prototype", "#/about",
        "Public / Academic Evaluators",
        "Documents the physical IoT hardware prototype, calibrated dual-prong soil sensors, and the stage presentation pitch at Jada 30 in Jazan.",
        "Highlights official Jazan University academic accreditation under Dr. Ala Ibrahim Alsuri (Project 2486) and links directly to live operations.",
        "29_about_project_prototype.png",
        "Figure 3: PlantIQ Physical Prototype & Academic Milestone Presentation at Jada 30."
    )

    add_screen_entry(
        "2", "User Sign In Portal", "#/login",
        "Public / Registered Users",
        "Secures farm operational controls and sensor telemetry behind JSON Web Token (JWT) cryptographic authentication.",
        "Features a high-definition dashboard backdrop, clean input validation, and instant redirection to role-specific workspaces.",
        "03_login.png",
        "Figure 4: Secure Sign In portal with framed dashboard showcase and role authentication."
    )

    add_screen_entry(
        "3", "Account Registration Interface", "#/register",
        "Prospective Farmers & Evaluators",
        "Allows prospective farm operators and agronomists to self-register with role selection and scrypt-hashed credentials.",
        "Triggers an automated OTP verification sequence to confirm user identity prior to granting farm access.",
        "04_register.png",
        "Figure 5: User Registration interface for new farm operators and evaluators."
    )

    add_screen_entry(
        "4", "Email OTP Verification Portal", "#/verify-email",
        "Unverified Registered Accounts",
        "Validates account authenticity through a 6-digit cryptographic one-time passcode sent directly to the user's email.",
        "Displays a live 60-second resend countdown timer and automatically activates verified accounts upon validation.",
        "05_verify_email.png",
        "Figure 6: Email OTP verification screen with countdown resend timer."
    )

    add_screen_entry(
        "5", "Password Recovery Portal", "#/forgot-password",
        "Users Requiring Credential Reset",
        "Enables self-service recovery for users who lost their credentials via time-limited password reset tokens.",
        "Validates email registration status and dispatches secure recovery links through the platform email service.",
        "06_forgot_password.png",
        "Figure 7: Password recovery portal with secure reset link issuance."
    )

    # =========================================================================
    # SECTION 2: FARMER & FIELD OPERATIONS ROLE SCREENS
    # =========================================================================
    add_section_header("Section 2: Farmer & Field Operations Screens", "Operational interfaces dedicated to daily farm management, irrigation, and field sensor tracking.")

    add_screen_entry(
        "6A", "Field Operations Dashboard (Overview & Weather)", "#/dashboard",
        "Field Farmer, Farm Manager",
        "Delivers a real-time operational cockpit summarizing farm vital signs, active alerts, and microclimate weather conditions.",
        "Displays 4 executive KPI cards with live trend badges, allowing farmers to initiate instant emergency responses.",
        "07_farmer_dashboard_top.png",
        "Figure 8: Field Dashboard overview displaying operational KPIs and weather status."
    )

    add_screen_entry(
        "6B", "Field Operations Dashboard (Telemetry & Alerts)", "#/dashboard#trends",
        "Field Farmer, Farm Manager",
        "Plots continuous soil moisture and temperature curves alongside a real-time table of urgent field events.",
        "Enables operators to filter historical telemetry by date and acknowledge or dismiss resolved system alerts.",
        "08_farmer_dashboard_bottom.png",
        "Figure 9: Telemetry trend visualizations and active field alerts table."
    )

    add_screen_entry(
        "7A", "Soil Monitoring & 5-Gauge Telemetry", "#/soil",
        "Field Farmer, Agronomist",
        "Measures root-zone health in real time across 5 vital agronomic parameters: Moisture, Nitrogen, Phosphorus, Potassium, and pH.",
        "Uses color-coded circular gauges with dynamic thresholds (Optimal, Warning, Critical) to guide automated irrigation.",
        "09_soil_gauges.png",
        "Figure 10: Real-time 5-parameter soil health gauges with threshold status."
    )

    add_screen_entry(
        "7B", "Soil Telemetry Historical Logs Table", "#/soil#history",
        "Field Farmer, Agronomist",
        "Maintains an auditable historical ledger of continuous root-zone readings collected from deployed hardware probes.",
        "Enables agronomists to sort, filter, and export soil chemistry data to track long-term nutrient depletion.",
        "10_soil_table.png",
        "Figure 11: Soil telemetry historical logs with sample calibration records."
    )

    add_screen_entry(
        "8", "Field Hardware & IoT Nodes Registry", "#/devices",
        "Field Farmer, Hardware Technician",
        "Catalogs all deployed ESP32 and Arduino field nodes, tracking battery charge, online status, and RSSI wireless signal strength.",
        "Allows technicians to dispatch ping diagnostics, detect offline nodes, and monitor remote power sustainability.",
        "11_farmer_devices.png",
        "Figure 12: Connected field hardware nodes registry with live connectivity health."
    )

    add_screen_entry(
        "9", "Centralized Field Alerts Hub", "#/alerts",
        "Field Farmer, Agronomist, Supervisor",
        "Aggregates automated threshold warnings, pest intrusions, and sensor anomalies into a single prioritized queue.",
        "Provides severity badges (Critical, Warning, Info), one-click resolution actions, and detailed incident timestamps.",
        "12_farmer_alerts.png",
        "Figure 13: Centralized field alerts hub with severity indicators and action logs."
    )

    add_screen_entry(
        "10", "Historical Analytics & Seasonal Trends", "#/history",
        "Field Farmer, Agronomist",
        "Visualizes longitudinal environmental trends across custom calendar periods to evaluate seasonal crop responses.",
        "Features multi-series interactive charts comparing soil moisture depletion rates against ambient temperature spikes.",
        "13_history_trends.png",
        "Figure 14: Multi-variable historical telemetry trends and agronomic analysis."
    )

    add_screen_entry(
        "11", "Agronomic Reports & PDF Export Portal", "#/reports",
        "Field Farmer, Farm Owner, Evaluator",
        "Compiles field sensor statistics, pathology records, and water consumption into structured performance summaries.",
        "Generates comprehensive, printer-ready PDF documentation with executive AI recommendations in one click.",
        "14_agronomic_reports.png",
        "Figure 15: Farm health report generator and PDF export interface."
    )

    # =========================================================================
    # SECTION 3: AGRONOMIST & CROP INTELLIGENCE SCREENS
    # =========================================================================
    add_section_header("Section 3: Agronomist & Crop Intelligence Screens", "Specialized machine learning and artificial intelligence tools for disease detection and pest deterrence.")

    add_screen_entry(
        "12A", "AI Leaf Disease Diagnostic Panel", "#/plant-health",
        "Agronomist, Crop Protection Specialist",
        "Analyzes foliar photos using deep convolutional neural networks to identify plant diseases with high confidence scores.",
        "Supports image drag-and-drop or camera capture and returns instant diagnosis, severity rating, and chemical/organic treatments.",
        "15_plant_health_diagnostic.png",
        "Figure 16: AI Plant Disease Detection diagnostic panel with leaf scan preview."
    )

    add_screen_entry(
        "12B", "Disease Detection Diagnostic History Table", "#/plant-health#history",
        "Agronomist, Crop Protection Specialist",
        "Archives all historical computer vision leaf analyses to track pathogen progression and treatment efficacy over time.",
        "Displays visual thumbnail previews, confidence levels, timestamps, and zone-specific historical disease trends.",
        "16_plant_health_history.png",
        "Figure 17: Historical disease detection records with treatment recommendations."
    )

    add_screen_entry(
        "13", "Autonomous Pest Detection & Acoustic Sentinel", "#/pest",
        "Agronomist, Field Farmer",
        "Detects avian and rodent crop threats via optical sensors and triggers bio-acoustic/ultrasonic deterrence frequencies.",
        "Displays live sentinel status (Armed/Active), deterrence activity logs, and a manual acoustic test trigger button.",
        "17_pest_sentinel.png",
        "Figure 18: Autonomous pest detection and automated acoustic deterrent interface."
    )

    add_screen_entry(
        "14", "Intelligent AI Agronomist Consultation Chat", "#/ai-chat",
        "Agronomist, Field Farmer, Supervisor",
        "Delivers round-the-clock conversational farming expertise powered by Google Gemini AI adapted for regional crops.",
        "Provides streaming answers for fertilizer dosages, pest identification, irrigation calculations, and planting schedules.",
        "18_ai_agronomist_chat.png",
        "Figure 19: Intelligent AI Agronomist consultation chat for precision farming advice."
    )

    # =========================================================================
    # SECTION 4: SHARED ACCOUNT MANAGEMENT SCREENS
    # =========================================================================
    add_section_header("Section 4: Shared Account Management Screens", "Universal account configurations and user preferences shared across all platform profiles.")

    add_screen_entry(
        "15", "User Profile Management Interface", "#/profile",
        "Universal (All Authenticated Roles)",
        "Empowers users to manage personal identity, contact details, organizational affiliation, and security credentials.",
        "Features password change forms, role verification badges, and account metadata tracking.",
        "19_user_profile.png",
        "Figure 20: User Profile management and personal information settings."
    )

    add_screen_entry(
        "16", "System Preferences & Alarm Thresholds", "#/settings",
        "Universal (All Authenticated Roles)",
        "Tailors system appearance and notifications through instant light/dark theme toggles and Arabic/English language switching.",
        "Configures personalized soil moisture alarm thresholds and selects preferred alert notification channels.",
        "20_user_settings.png",
        "Figure 21: User application preferences and alert threshold configuration."
    )

    # =========================================================================
    # SECTION 5: SUPER ADMINISTRATOR PORTAL SCREENS
    # =========================================================================
    add_section_header("Section 5: Super Administrator Portal Screens", "Governance, hardware calibration, security auditing, and platform-wide configuration controls.")

    add_screen_entry(
        "17A", "System Administration Overview (Top Metrics)", "#/admin-dashboard",
        "Super Administrator, Academic Supervisor",
        "Provides executive visibility over platform computing infrastructure, total user population, and active IoT devices.",
        "Displays high-level platform health KPIs and navigation shortcuts to user governance, device, and calibration modules.",
        "21_admin_dashboard_top.png",
        "Figure 22: System Administrator control center with platform-wide health metrics."
    )

    add_screen_entry(
        "17B", "System Administration Overview (Audit Trail Feed)", "#/admin-dashboard#audit",
        "Super Administrator, Academic Supervisor",
        "Monitors real-time administrative actions, device configuration changes, and user sign-in events across the platform.",
        "Supplies supervisors with a live security event stream and direct links to the deep compliance audit trail.",
        "22_admin_dashboard_bottom.png",
        "Figure 23: Platform administrative activity logs and throughput metrics."
    )

    add_screen_entry(
        "18", "User & Role Access Management Portal", "#/admin-users",
        "Super Administrator",
        "Centralizes user identity governance, allowing administrators to manage farmer, agronomist, and supervisor credentials.",
        "Features actions to add users, adjust role permissions, reset passwords, and toggle account activation states.",
        "23_admin_users.png",
        "Figure 24: Complete user management table with role assignment and account controls."
    )

    add_screen_entry(
        "19", "Master Hardware & IoT Device Registry", "#/admin-devices",
        "Super Administrator, Hardware Technician",
        "Maintains full supervisory authority over all registered field microcontrollers, communication gateways, and sensors.",
        "Shows MAC addresses, firmware versions, heartbeat status, and tools to commission new hardware or reboot remote nodes.",
        "24_admin_devices.png",
        "Figure 25: Master hardware registry and node management interface."
    )

    add_screen_entry(
        "20", "Sensor Calibration & Zero-Offset Configuration", "#/admin-sensors",
        "Super Administrator, Hardware Technician",
        "Calibrates analog sensor readings against certified standards using zero-offset and slope adjustment multipliers.",
        "Displays live voltage conversion curves, tolerance margins, and historical calibration audit dates for every probe.",
        "25_admin_sensors.png",
        "Figure 26: Sensor calibration and analog zero-offset configuration table."
    )

    add_screen_entry(
        "21", "Crops & Agricultural Zones Management", "#/admin-plants",
        "Super Administrator, Agronomist",
        "Configures regional crop profiles and defines agricultural zones with customized soil moisture and nutrient thresholds.",
        "Enables admins to register new cultivars, map sensor nodes to physical plots, and fine-tune automated irrigation rules.",
        "26_admin_crops_zones.png",
        "Figure 27: Crop database and zone management table with agronomic thresholds."
    )

    add_screen_entry(
        "22", "Security Audit & Compliance Trail Logs", "#/admin-logs",
        "Super Administrator, Academic Supervisor",
        "Records an immutable security ledger capturing user actions, IP addresses, authentication events, and system overrides.",
        "Provides search filters by event type, date range, and severity to satisfy strict institutional compliance standards.",
        "27_admin_audit_logs.png",
        "Figure 28: Security audit log table providing transparent compliance traceability."
    )

    add_screen_entry(
        "23", "Platform Global Settings & Maintenance Mode", "#/admin-settings",
        "Super Administrator",
        "Governs platform-wide operational thresholds, database automated backup schedules, and API rate limiting parameters.",
        "Allows administrators to trigger instant database archives and activate emergency maintenance mode during upgrades.",
        "28_admin_settings.png",
        "Figure 29: Global platform configuration and operational maintenance settings."
    )

    # Save Word document
    out_path = 'PLANTIQ_User_Manual_and_Screens_Guide.docx'
    doc.save(out_path)
    print(f"\nSuccessfully generated Word document: {out_path} (Size: {os.path.getsize(out_path)} bytes)")

if __name__ == '__main__':
    create_document()
