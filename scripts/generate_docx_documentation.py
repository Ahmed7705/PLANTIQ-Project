#!/usr/bin/env python3
"""
PLANTIQ - Comprehensive Screens & Roles Specification Document Generator
Generates a professional Word document (.docx) documenting all 23 screens across 3 roles:
- Public (5 screens)
- Farmer / User (11 screens)
- Administrator (7 screens)
Each screen contains title, route, role, a 2-3 line English technical description, and full-resolution screenshot.
"""

import os
import sys
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_documentation():
    doc = Document()

    # Page Margins: 0.75 in
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    # Color Palette Constants
    COLOR_LEAF_GREEN = RGBColor(0x76, 0x88, 0x65)      # Deep Lavender Leaf Green for text contrast
    COLOR_DARK_LAVENDER = RGBColor(0x56, 0x43, 0x72)    # Dark Lavender for high-contrast headings
    COLOR_MED_LAVENDER = RGBColor(0x85, 0x69, 0xA8)     # Medium Lavender
    COLOR_BODY = RGBColor(0x25, 0x20, 0x33)             # Deep Charcoal
    COLOR_MUTED = RGBColor(0x6A, 0x62, 0x78)            # Muted Lavender Gray

    # 1. Title Page / Header
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(12)
    title_p.paragraph_format.space_after = Pt(4)
    title_run = title_p.add_run("PLANTIQ: Smart Agriculture Platform")
    title_run.font.name = "Segoe UI"
    title_run.font.size = Pt(26)
    title_run.font.bold = True
    title_run.font.color.rgb = COLOR_DARK_LAVENDER

    subtitle_p = doc.add_paragraph()
    subtitle_p.paragraph_format.space_after = Pt(14)
    sub_run = subtitle_p.add_run("Comprehensive System Architecture & Screen Specification Catalog\nLavender Plant Design Edition • Multi-Role UI Verification")
    sub_run.font.name = "Segoe UI"
    sub_run.font.size = Pt(12)
    sub_run.font.color.rgb = COLOR_LEAF_GREEN

    # Meta Overview Box
    meta_table = doc.add_table(rows=1, cols=1)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_cell = meta_table.cell(0, 0)
    meta_cell.width = Inches(7.0)
    set_cell_background(meta_cell, "F7F5F0") # Warm white background
    set_cell_margins(meta_cell, top=140, bottom=140, left=200, right=200)

    mp = meta_cell.paragraphs[0]
    mp.paragraph_format.space_after = Pt(4)
    m1 = mp.add_run("Project: ")
    m1.bold = True
    m1.font.color.rgb = COLOR_DARK_LAVENDER
    mp.add_run("PLANTIQ – Autonomous AI-Powered Smart Agriculture & Pest Deterrence System\n")

    m2 = mp.add_run("Institution: ")
    m2.bold = True
    m2.font.color.rgb = COLOR_DARK_LAVENDER
    mp.add_run("Jazan University • College of Computer Science & Information Technology\n")

    m3 = mp.add_run("Supervised By: ")
    m3.bold = True
    m3.font.color.rgb = COLOR_DARK_LAVENDER
    mp.add_run("Dr. Ala Ibrahim Alsuri\n")

    m4 = mp.add_run("Palette Hierarchy: ")
    m4.bold = True
    m4.font.color.rgb = COLOR_DARK_LAVENDER
    mp.add_run("Lavender Leaf Green (#A8B59A - Dominant), Light Lavender (#C8B6E2), Medium Lavender (#A68BC7), Dark Lavender (#85709F), Warm White (#F7F5F0)\n")

    m5 = mp.add_run("Audit Coverage: ")
    m5.bold = True
    m5.font.color.rgb = COLOR_DARK_LAVENDER
    mp.add_run("23 Screen Architectures across 3 User Roles (Public, Farmer/User, System Administrator) • 100% Passed Multi-Device Audit")

    doc.add_paragraph().paragraph_format.space_after = Pt(16)

    # Screen Definitions Data
    BASE_SCREENSHOT_DIR = "/home/kali/Desktop/projects/PLANTIQ Project/artifacts_screenshots/audit"

    ROLES_SECTIONS = [
        {
            "role_title": "Part 1: Public & Authentication Screens",
            "role_badge": "Public Access (No Authentication Required)",
            "role_desc": "Publicly accessible entry points facilitating visitor discovery, zero-trust account authentication, automated self-service registration, and cryptographic email verification workflows.",
            "screens": [
                {
                    "title": "1. Landing Page",
                    "route": "#/landing",
                    "badge": "Public",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_landing_en.png",
                    "description": "The public marketing and telemetry showcase introduces visitors to PLANTIQ's autonomous agricultural surveillance platform. It features dynamic animated hero carousels with Ken Burns transitions, live floating HUD metrics, structured service capabilities, and immediate call-to-actions for registration and farmer login."
                },
                {
                    "title": "2. User Login",
                    "route": "#/login",
                    "badge": "Public",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_login_en.png",
                    "description": "Secure authentication portal providing zero-trust credential verification with encrypted password hashing and JWT token issuance. The split-screen aesthetic integrates botanical artwork on the left with high-contrast form controls, password visibility toggles, and direct links to password recovery."
                },
                {
                    "title": "3. User Registration",
                    "route": "#/register",
                    "badge": "Public",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_register_en.png",
                    "description": "Self-service onboarding gateway allowing prospective farm managers and agronomists to provision platform accounts. Upon submission, the backend automatically generates a secure 6-digit one-time passcode (OTP) and dispatches a verified transactional email via Resend to confirm the applicant's identity."
                },
                {
                    "title": "4. Email OTP Verification",
                    "route": "#/verify-email",
                    "badge": "Public",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_verify-email_en.png",
                    "description": "Multi-factor email validation screen enforcing platform security by requiring newly registered users to enter their 6-digit OTP code within 15 minutes. Upon successful verification, the account status transitions to ACTIVE and immediate authorized access is granted."
                },
                {
                    "title": "5. Forgot Password Recovery",
                    "route": "#/forgot-password",
                    "badge": "Public",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_forgot-password_en.png",
                    "description": "Self-recovery identity portal enabling users who lost access to receive a time-limited password reset code delivered directly to their registered email address. Protects user privacy by withholding account existence status while safely dispatching the reset payload."
                }
            ]
        },
        {
            "role_title": "Part 2: Farmer & Agronomist Operator Screens",
            "role_badge": "Farmer / Field Operator Role (USER Access)",
            "role_desc": "Operational intelligence center providing farmers and agronomists with live telemetry monitoring, AI-assisted agronomic prescriptions, camera disease diagnostics, acoustic pest deterrence, and exportable reports.",
            "screens": [
                {
                    "title": "6. Farmer Overview Dashboard",
                    "route": "#/dashboard",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_dashboard_en.png",
                    "description": "Executive agricultural summary highlighting essential field KPIs: average soil moisture (45%), ambient temperature (28°C), and crop health index (92%). Features interactive 24-hour SVG moisture trend curves, donut charts illustrating disease distributions, and an active alert feed."
                },
                {
                    "title": "7. Soil Monitoring & AI Prescription",
                    "route": "#/soil",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_soil_en.png",
                    "description": "Precision agronomic dashboard showcasing 5 real-time circular telemetry gauges: Soil Moisture, Temperature, Air Humidity, Soil EC (Salinity), and pH level. Integrates NPK nutrient progress indicators and deep AI-driven prescription models computing automated irrigation and nutrient dosages."
                },
                {
                    "title": "8. Plant Health & Leaf AI Diagnostics",
                    "route": "#/plant-health",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_plant-health_en.png",
                    "description": "Deep-learning computer vision diagnostics laboratory where farm workers upload leaf images or inspect camera captures to detect blight, powdery mildew, and nutrient deficiencies. Generates confidence scores and structured organic/chemical treatment recommendations."
                },
                {
                    "title": "9. Pest Surveillance & Acoustic Deterrence",
                    "route": "#/pest",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_pest_en.png",
                    "description": "Autonomous crop protection console monitoring high-resolution camera feeds and mmWave radar signals for avian, rodent, or insect intrusions. Enables operators to inspect pest activity histograms and trigger frequency-varying ultrasonic deterrence patterns."
                },
                {
                    "title": "10. IoT Devices Fleet Registry",
                    "route": "#/devices",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_devices_en.png",
                    "description": "Hardware operational grid displaying all active field microcontroller nodes (ESP32/Arduino). Tracks real-time telemetry including solar battery percentages, firmware versions, wireless signal quality, sector placement, and connected sensor counts."
                },
                {
                    "title": "11. Agronomic Alerts Center",
                    "route": "#/alerts",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_alerts_en.png",
                    "description": "Comprehensive notification command triage displaying urgent farm anomalies categorized into CRITICAL, WARNING, and INFO tiers. Facilitates immediate triage of low-moisture alerts, salinity spikes, or pest breaches with single-click resolution actions."
                },
                {
                    "title": "12. Historical Sensor Logs",
                    "route": "#/history",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_history_en.png",
                    "description": "Time-series telemetry archive maintaining immutable historical logs of soil readings, environmental fluctuations, and hardware statuses. Empowers agronomists to query past conditions across custom date intervals and export datasets into standardized CSV files."
                },
                {
                    "title": "13. Agronomic Reports & Export",
                    "route": "#/reports",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_reports_en.png",
                    "description": "Formal analytical document generator calculating 30-day water efficiency gains, soil nutrient stability indices, and pest reduction percentages. Generates print-ready executive summaries equipped with project headers and supervisory attribution."
                },
                {
                    "title": "14. Virtual Agronomist AI Chat",
                    "route": "#/ai-chat",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_ai-chat_en.png",
                    "description": "Interactive conversational assistant powered by Google Gemini 3.8 Flash, grounded in real-time sensor measurements. Provides farmers with expert agricultural guidance, irrigation schedules, and tailored answers to custom crop questions in English and Arabic."
                },
                {
                    "title": "15. User Profile Management",
                    "route": "#/profile",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_profile_en.png",
                    "description": "Farmer account identity portal providing management of contact credentials, mobile numbers, preferred regional dialects, and notification dispatch methods. Displays personal audit records including last login timestamps and assigned farm roles."
                },
                {
                    "title": "16. User Preferences & Settings",
                    "route": "#/settings",
                    "badge": "Farmer Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_settings_en.png",
                    "description": "Personalized interface preferences center enabling operators to switch between Dark Carbon and Warm White Light modes, toggle Arabic RTL bidirectional layout, and customize email alert notifications for critical threshold breaches."
                }
            ]
        },
        {
            "role_title": "Part 3: Platform Administrator Screens",
            "role_badge": "System Administrator Role (ADMIN Access)",
            "role_desc": "High-privileged administrative command center managing multi-tenant user access control, device hardware provisioning, multi-depth sensor calibrations, botanical crop libraries, audit trails, and system runtime settings.",
            "screens": [
                {
                    "title": "17. Administrator Command Center",
                    "route": "#/admin-dashboard",
                    "badge": "Administrator Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_admin-dashboard_en.png",
                    "description": "Enterprise infrastructure control deck monitoring overall platform health, total registered users, active IoT microcontrollers, database query response times, system uptime metrics, and resource consumption telemetry."
                },
                {
                    "title": "18. Enterprise Users Management",
                    "route": "#/admin-users",
                    "badge": "Administrator Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_admin-users_en.png",
                    "description": "Privileged identity administration table providing full lifecycle management for system accounts. Enables administrators to provision new accounts, enforce Role-Based Access Control (ADMIN vs USER), suspend suspicious users, and trigger password resets."
                },
                {
                    "title": "19. IoT Hardware Provisioning & Fleet Registry",
                    "route": "#/admin-devices",
                    "badge": "Administrator Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_admin-devices_en.png",
                    "description": "Hardware provisioning registry for field hardware engineering. Allows technical staff to register new ESP32 telemetry nodes, assign MAC addresses, configure target farm sectors (Zone A–D), and verify real-time heartbeat pings."
                },
                {
                    "title": "20. Multi-Depth Soil Sensors Calibration",
                    "route": "#/admin-sensors",
                    "badge": "Administrator Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_admin-sensors_en.png",
                    "description": "Precision sensor engineering console facilitating offset calibrations for soil moisture, salinity, and temperature probes across 10cm, 30cm, and 50cm depths. Allows adjusting warning threshold boundaries and analog pin assignments."
                },
                {
                    "title": "21. Botanical Crop Library",
                    "route": "#/admin-plants",
                    "badge": "Administrator Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_admin-plants_en.png",
                    "description": "Comprehensive agronomic knowledge repository defining optimal moisture limits, pH tolerance bands, germination cycles, and disease susceptibilities for regional crops (Tomatoes, Wheat, Corn, Citrus, Date Palms)."
                },
                {
                    "title": "22. System Security Audit Trail & Event Logs",
                    "route": "#/admin-logs",
                    "badge": "Administrator Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_admin-logs_en.png",
                    "description": "Immutable compliance and security audit viewer logging all administrative actions, authentication attempts, device activations, and sensor calibrations with client IP addresses, browser user-agents, and precise timestamps."
                },
                {
                    "title": "23. Platform Runtime & Threshold Configuration",
                    "route": "#/admin-settings",
                    "badge": "Administrator Role",
                    "screenshot": f"{BASE_SCREENSHOT_DIR}/desktop_admin-settings_en.png",
                    "description": "Global platform runtime configuration portal allowing administrators to adjust hardware sensor polling intervals, AI acoustic deterrent firing thresholds, Resend email SMTP credentials, and Google Gemini API keys."
                }
            ]
        }
    ]

    total_screens_rendered = 0

    for section_data in ROLES_SECTIONS:
        # Section Header
        sec_h = doc.add_paragraph()
        sec_h.paragraph_format.space_before = Pt(24)
        sec_h.paragraph_format.space_after = Pt(4)
        sh_run = sec_h.add_run(section_data["role_title"])
        sh_run.font.name = "Segoe UI"
        sh_run.font.size = Pt(18)
        sh_run.font.bold = True
        sh_run.font.color.rgb = COLOR_DARK_LAVENDER

        # Role Badge & Description
        desc_p = doc.add_paragraph()
        desc_p.paragraph_format.space_after = Pt(12)
        b_run = desc_p.add_run(f"[{section_data['role_badge']}]\n")
        b_run.bold = True
        b_run.font.color.rgb = COLOR_LEAF_GREEN
        b_run.font.size = Pt(10.5)

        d_run = desc_p.add_run(section_data["role_desc"])
        d_run.font.color.rgb = COLOR_BODY
        d_run.font.size = Pt(10.5)

        # Screens in this section
        for s in section_data["screens"]:
            total_screens_rendered += 1

            # Screen Header
            sh = doc.add_paragraph()
            sh.paragraph_format.space_before = Pt(14)
            sh.paragraph_format.space_after = Pt(2)
            s_title = sh.add_run(s["title"])
            s_title.font.name = "Segoe UI"
            s_title.font.size = Pt(14)
            s_title.font.bold = True
            s_title.font.color.rgb = COLOR_DARK_LAVENDER

            s_route = sh.add_run(f"  ({s['route']})")
            s_route.font.name = "Segoe UI"
            s_route.font.size = Pt(10)
            s_route.font.italic = True
            s_route.font.color.rgb = COLOR_MUTED

            # 2-3 Line English Description
            dp = doc.add_paragraph()
            dp.paragraph_format.space_after = Pt(8)
            d_run = dp.add_run(s["description"])
            d_run.font.name = "Segoe UI"
            d_run.font.size = Pt(10)
            d_run.font.color.rgb = COLOR_BODY

            # Screenshot
            img_path = s["screenshot"]
            if os.path.exists(img_path):
                img_p = doc.add_paragraph()
                img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                img_p.paragraph_format.space_before = Pt(4)
                img_p.paragraph_format.space_after = Pt(2)
                img_run = img_p.add_run()
                img_run.add_picture(img_path, width=Inches(6.8))

                # Caption
                cap_p = doc.add_paragraph()
                cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cap_p.paragraph_format.space_after = Pt(16)
                cap_run = cap_p.add_run(f"Figure {total_screens_rendered}: {s['title']} ({s['badge']}) - Lavender Botanical Theme")
                cap_run.font.name = "Segoe UI"
                cap_run.font.size = Pt(8.5)
                cap_run.font.italic = True
                cap_run.font.color.rgb = COLOR_MUTED
            else:
                warn_p = doc.add_paragraph(f"[Image not found: {img_path}]")
                warn_p.runs[0].font.color.rgb = RGBColor(0xEF, 0x44, 0x44)

        # Page break after each role section except the last
        if section_data != ROLES_SECTIONS[-1]:
            doc.add_page_break()

    # Save Word Document
    output_path = "/home/kali/Desktop/projects/PLANTIQ Project/docs/PLANTIQ_Screens_Documentation.docx"
    doc.save(output_path)
    print(f"Successfully generated Word document with {total_screens_rendered} screens at: {output_path}")
    print(f"File size: {os.path.getsize(output_path) / (1024*1024):.2f} MB")

if __name__ == '__main__':
    create_documentation()

