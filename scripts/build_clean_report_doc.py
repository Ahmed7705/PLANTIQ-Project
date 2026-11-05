# -*- coding: utf-8 -*-
"""
PLANTIQ - Academic Report Word Document Generator (.docx)
Strictly adheres to user formatting specifications:
1. Font family: Times New Roman across all elements.
2. Font color: 100% Solid Black (RGBColor(0, 0, 0)) for all text.
3. Font sizes:
   - 14 pt bold for Main Headings.
   - 13 pt bold for Subheadings / Screen Titles.
   - 12 pt for Normal Body Text.
4. Line spacing: 1.5 lines for all body text paragraphs.
5. Sequential numbering: 1., 2., 3., ...
6. Includes the missing About & Physical Prototype screen (#/about).
7. Pure natural 2-3 line academic narrative description directly under each screen title (no bullets, no purpose/context tags).
8. Full Light Mode screenshots in Lavender Botanical Theme.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=140, bottom=140, left=180, right=180):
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

    # Page Margins: Standard 1 inch for academic reports
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # Pure Black Color Constant
    CLR_BLACK = RGBColor(0, 0, 0)
    FONT_FAMILY = "Times New Roman"

    # Default Normal Style
    normal_style = doc.styles['Normal']
    normal_style.font.name = FONT_FAMILY
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = CLR_BLACK

    # 1. Main Document Title (14 pt, Bold, Black)
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(4)
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("PLANTIQ: Smart Agriculture Platform & Screen Specification Catalog")
    r_title.bold = True
    r_title.font.name = FONT_FAMILY
    r_title.font.size = Pt(14)
    r_title.font.color.rgb = CLR_BLACK

    # Subtitle (12 pt, Black, 1.5 line spacing)
    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(14)
    p_sub.paragraph_format.line_spacing = 1.5
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run("Autonomous IoT Soil Telemetry, Computer Vision Plant Diagnostics & Pest Deterrence\nJazan University • College of Computer Science & Information Technology • Project 2486")
    r_sub.font.name = FONT_FAMILY
    r_sub.font.size = Pt(12)
    r_sub.font.color.rgb = CLR_BLACK

    # Academic Project Meta Box
    meta_table = doc.add_table(rows=1, cols=1)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = meta_table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, "F9F9F9")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)

    mp = cell.paragraphs[0]
    mp.paragraph_format.space_after = Pt(2)
    mp.paragraph_format.line_spacing = 1.5
    
    def add_meta_line(label, text):
        run_lbl = mp.add_run(label)
        run_lbl.bold = True
        run_lbl.font.name = FONT_FAMILY
        run_lbl.font.size = Pt(12)
        run_lbl.font.color.rgb = CLR_BLACK
        run_txt = mp.add_run(text + "\n")
        run_txt.font.name = FONT_FAMILY
        run_txt.font.size = Pt(12)
        run_txt.font.color.rgb = CLR_BLACK

    add_meta_line("Project Title: ", "PLANTIQ – Autonomous AI-Powered Smart Agriculture System")
    add_meta_line("Academic Institution: ", "Jazan University • College of Computer Science & Information Technology")
    add_meta_line("Academic Supervision: ", "Dr. Ala Ibrahim Alsuri (Graduation Project Team 2486)")
    add_meta_line("Visual Design Identity: ", "Lavender Botanical Theme (#A8B59A Leaf Green dominant, Light Mode)")
    add_meta_line("System Coverage: ", "30 Complete Operational Screens • Multi-Device Architecture (Computer, iPad, Phone)")

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # Helper: Add Screen Entry strictly with user formatting
    # - Subheading: 13 pt, bold, black, Times New Roman
    # - Description: 12 pt, black, Times New Roman, line spacing 1.5, exactly 2-3 lines of pure natural text
    # - Screenshot image centered
    # - Caption: 10 pt, italic, black, Times New Roman
    def add_screen_entry(number, title, route, description, image_filename):
        # 1. Screen Title (13 pt, Bold, Black)
        p_head = doc.add_paragraph()
        p_head.paragraph_format.space_before = Pt(18)
        p_head.paragraph_format.space_after = Pt(4)
        p_head.paragraph_format.keep_with_next = True

        r_num = p_head.add_run(f"{number}. {title} ")
        r_num.bold = True
        r_num.font.name = FONT_FAMILY
        r_num.font.size = Pt(13)
        r_num.font.color.rgb = CLR_BLACK

        r_route = p_head.add_run(f"({route})")
        r_route.font.name = FONT_FAMILY
        r_route.font.size = Pt(11)
        r_route.font.italic = True
        r_route.font.color.rgb = CLR_BLACK

        # 2. Natural Description (12 pt, Black, Line Spacing 1.5, No Bullets, No Labels)
        p_desc = doc.add_paragraph()
        p_desc.paragraph_format.space_before = Pt(0)
        p_desc.paragraph_format.space_after = Pt(8)
        p_desc.paragraph_format.line_spacing = 1.5
        p_desc.paragraph_format.keep_with_next = True

        r_desc = p_desc.add_run(description.strip())
        r_desc.font.name = FONT_FAMILY
        r_desc.font.size = Pt(12)
        r_desc.font.color.rgb = CLR_BLACK

        # 3. Screenshot Image
        img_path = os.path.join('doc_screenshots', image_filename)
        if not os.path.exists(img_path):
            img_path = os.path.join('artifacts_screenshots/audit', image_filename)

        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(4)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.keep_with_next = True
            doc.add_picture(img_path, width=Inches(6.4))
        else:
            p_err = doc.add_paragraph(f"[Image file not found: {image_filename}]")
            p_err.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # 4. Image Caption (10 pt, Italic, Black)
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(18)
        r_cap = p_cap.add_run(f"Figure {number}: {title} Interface View.")
        r_cap.font.name = FONT_FAMILY
        r_cap.font.size = Pt(10)
        r_cap.font.italic = True
        r_cap.font.color.rgb = CLR_BLACK

    # =========================================================================
    # COMPLETE LIST OF 30 SCREENS (1..30, Natural Flowing Descriptions)
    # =========================================================================

    SCREENS = [
        (
            1, "Public Landing Page", "#/landing",
            "The Public Landing Page serves as the primary visual gateway to the PlantIQ platform, showcasing real-time agricultural telemetry, weather conditions, and autonomous field station capabilities. It provides visitors with interactive service overviews, live sensor previews, and direct onboarding pathways for farmers and agronomists.",
            "01_landing_hero.png"
        ),
        (
            2, "System Architecture & Intelligent Features", "#/landing#features",
            "The Intelligent Features section illustrates PlantIQ's multi-layer architecture spanning physical edge sensing, cloud AI inference, and responsive agronomic dashboards. It details core platform capabilities including precision irrigation control, foliar pathology analysis, and automated acoustic pest deterrence.",
            "02_landing_features.png"
        ),
        (
            3, "About Project & Physical Prototype", "#/about",
            "The About & Prototype screen highlights PlantIQ's academic research foundation at Jazan University along with empirical validation of the physical IoT robotics platform. It documents field demonstrations conducted at Jada 30, showcasing water conservation metrics and calibrated soil sensing hardware.",
            "03_about_prototype.png"
        ),
        (
            4, "User Authentication & Sign In", "#/login",
            "The Secure Sign In portal provides zero-trust identity verification using encrypted credentials and JSON Web Token (JWT) session issuance. The interface features botanical artwork, instant password visibility controls, and seamless role-based routing to designated operational workspaces.",
            "03_login.png"
        ),
        (
            5, "Account Provisioning & Registration", "#/register",
            "The Account Registration interface allows prospective farm operators and agronomists to self-provision platform accounts with tailored operational roles. Upon submission, credentials are cryptographically hashed and an automated one-time passcode sequence is triggered for identity verification.",
            "04_register.png"
        ),
        (
            6, "Email OTP Verification Portal", "#/verify-email",
            "The Email OTP Verification screen enforces account security by requiring newly registered users to enter a six-digit verification code sent directly to their email. It features a live 60-second resend countdown timer and automatically activates verified accounts upon validation.",
            "05_verify_email.png"
        ),
        (
            7, "Password Recovery Portal", "#/forgot-password",
            "The Password Recovery portal provides self-service credential restoration through time-limited reset codes delivered to registered user email addresses. It preserves user privacy while securely guiding operators through password renewal and account reactivation.",
            "06_forgot_password.png"
        ),
        (
            8, "Field Operations Dashboard", "#/dashboard",
            "The Field Operations Dashboard delivers a real-time operational overview of farm microclimates, active IoT sensors, and live telemetry cards. Operators can monitor ambient temperature, solar radiation, humidity, and immediate pump status indicators at a single glance.",
            "07_farmer_dashboard_top.png"
        ),
        (
            9, "Live Telemetry & Field Status Charts", "#/dashboard",
            "The lower section of the dashboard displays dynamic telemetry trend charts for soil moisture, conductivity, and diurnal temperature fluctuations. It enables farm managers to spot agronomic anomalies and observe environmental trends across designated cultivation zones.",
            "08_farmer_dashboard_bottom.png"
        ),
        (
            10, "Soil Intelligence & Telemetry Gauges", "#/soil",
            "The Soil Intelligence screen provides radial telemetry gauges monitoring multi-depth soil moisture, ambient temperature, electrical conductivity, and nitrogen-phosphorus-potassium (NPK) ratios. It delivers automated agronomic prescriptions and optimal irrigation window recommendations.",
            "09_soil_gauges.png"
        ),
        (
            11, "Soil Sensor Registry & Calibration Data", "#/soil",
            "The soil telemetry data table tracks granular sensor readings across specific soil depths and field coordinates with timestamped historical records. Agronomists can evaluate salinity levels, organic matter content, and soil pH variations across active farm sectors.",
            "10_soil_table.png"
        ),
        (
            12, "Field IoT Devices & Hardware Nodes", "#/devices",
            "The Device Registry interface manages connected IoT edge nodes, LoRaWAN gateways, and solar field stations deployed throughout the farm. It monitors hardware battery levels, telemetry signal strengths, transmission intervals, and real-time connectivity status.",
            "11_farmer_devices.png"
        ),
        (
            13, "Real-Time Field Alerts Center", "#/alerts",
            "The Alerts Center monitors operational emergencies and environmental threshold violations including severe drought stress, critical frost, and system battery alerts. Operators can review warning severity levels, filter by zone, and acknowledge resolved alerts directly.",
            "12_farmer_alerts.png"
        ),
        (
            14, "Telemetry Historical Trends & Analysis", "#/history",
            "The Historical Telemetry module provides multi-variable environmental logs with dynamic date filtering and trend visualization over time. It allows researchers and farm operators to analyze sensor cycles, irrigation efficiency, and climate records over daily, weekly, or seasonal ranges.",
            "13_history_trends.png"
        ),
        (
            15, "Agronomic Analytical Reports & Export", "#/reports",
            "The Agronomic Reports engine compiles comprehensive operational summaries covering crop water usage, nutrient depletion indices, and disease frequency. It enables one-click document generation and data export in standardized CSV, PDF, and spreadsheet formats.",
            "14_agronomic_reports.png"
        ),
        (
            16, "Plant Pathology & Leaf AI Diagnostics", "#/plant-health",
            "The Plant Health diagnostic screen leverages deep-learning computer vision models to identify foliar diseases from uploaded crop photographs. The model computes diagnostic confidence percentages and suggests targeted chemical and organic treatment protocols.",
            "15_plant_health_diagnostic.png"
        ),
        (
            17, "Pathology Inspection History & Logs", "#/plant-health",
            "The historical pathology log archives previous foliar diagnostic scans with thumbnail previews, classification tags, and pathogen severity ratings. Agronomists can track disease progression patterns across specific greenhouse sectors and crop varieties.",
            "16_plant_health_history.png"
        ),
        (
            18, "Acoustic Pest Deterrence & Radar Sentinel", "#/pest",
            "The Pest Sentinel module interfaces with millimeter-wave radar and ultrasonic frequency emitters to detect and deter crop-damaging wildlife autonomously. It displays real-time intrusion radars, active deterrent cycles, and historical threat logs without chemical pesticides.",
            "17_pest_sentinel.png"
        ),
        (
            19, "Virtual Agronomist AI Chat Assistant", "#/ai-chat",
            "The AI Agronomist Chat screen provides an intelligent conversational assistant tailored for localized crop guidance, pest remediation, and soil diagnostics. Farmers can interact in English or Arabic to receive immediate scientific recommendations based on live field conditions.",
            "18_ai_agronomist_chat.png"
        ),
        (
            20, "Farmer Profile & Farm Entity Details", "#/profile",
            "The User Profile interface manages operator credentials, farm location coordinates, contact details, and account security settings. It allows users to update personal data, review administrative permissions, and configure localized timezones.",
            "19_user_profile.png"
        ),
        (
            21, "User Account Preferences & Settings", "#/settings",
            "The System Settings panel allows operators to configure personal interface preferences including language selection, metric unit toggles, and notification channels. It supports email and SMS telemetry threshold alerts for field management.",
            "20_user_settings.png"
        ),
        (
            22, "System Administration Dashboard", "#/admin-dashboard",
            "The Administrative Dashboard provides superusers with platform-wide oversight encompassing total registered accounts, active edge nodes, and server health telemetry. It presents system throughput charts, error rates, and real-time database storage statistics.",
            "21_admin_dashboard_top.png"
        ),
        (
            23, "Platform Performance & Server Health", "#/admin-dashboard",
            "The lower administration section monitors infrastructure performance metrics including API response latencies, memory utilization, and background worker queues. It ensures continuous platform reliability and high availability across distributed deployments.",
            "22_admin_dashboard_bottom.png"
        ),
        (
            24, "User & Tenant Account Management", "#/admin-users",
            "The User Management module governs role-based access control, account activation status, and institutional privilege assignments. System administrators can create accounts, edit operational permissions, and audit user logins across the organization.",
            "23_admin_users.png"
        ),
        (
            25, "Hardware Fleet & Edge Controller Registry", "#/admin-devices",
            "The Admin Device Registry oversees all deployed edge hardware nodes, firmware versions, and secure MAC addresses. Administrators can provision new sensor nodes, trigger remote firmware upgrades, and monitor communication protocols.",
            "24_admin_devices.png"
        ),
        (
            26, "Multi-Depth Soil Sensors Calibration", "#/admin-sensors",
            "The Sensor Calibration screen provides technical configuration tools to adjust polynomial calibration curves and analog offsets for soil moisture and EC sensors. It guarantees high precision sensor telemetry tailored to local soil compositions.",
            "25_admin_sensors.png"
        ),
        (
            27, "Crop Botanical Catalog & Thresholds Library", "#/admin-plants",
            "The Plant Catalog management screen configures ideal agronomic growth thresholds for various crop types, including soil moisture ranges and nutrient tolerances. It enables agricultural specialists to update diagnostic models and cultivation benchmarks.",
            "26_admin_crops_zones.png"
        ),
        (
            28, "Security Audit Trail & Compliance Ledger", "#/admin-logs",
            "The Audit Logs screen records an immutable chronological trail of administrative actions, user authentication events, and critical system overrides. It provides multi-parameter filtering by date, severity, and IP address to maintain strict security compliance.",
            "27_admin_audit_logs.png"
        ),
        (
            29, "Platform Global Configuration & Maintenance", "#/admin-settings",
            "The Global System Configuration screen manages platform-wide operational thresholds, automated database backup schedules, and API rate limiting parameters. Administrators can trigger instant system snapshots and toggle maintenance modes.",
            "28_admin_settings.png"
        ),
        (
            30, "Jada 30 Innovation & Live Prototype Validation", "#/about#prototype",
            "This section documents the physical hardware prototype presentation and validation pitch conducted at Jada 30 in Jazan. It highlights the cyber-physical agricultural robotics development under Dr. Ala Ibrahim Alsuri and confirms field testing on regional crops.",
            "29_about_project_prototype.png"
        )
    ]

    for item in SCREENS:
        add_screen_entry(item[0], item[1], item[2], item[3], item[4])

    # Save to both target file locations
    out1 = 'PLANTIQ_User_Manual_and_Screens_Guide.docx'
    out2 = 'docs/PLANTIQ_Screens_Documentation.docx'
    doc.save(out1)
    doc.save(out2)
    print(f"\nSuccessfully generated formatted academic Word documentation:")
    print(f" - {out1} ({os.path.getsize(out1)} bytes)")
    print(f" - {out2} ({os.path.getsize(out2)} bytes)")

if __name__ == '__main__':
    create_document()
