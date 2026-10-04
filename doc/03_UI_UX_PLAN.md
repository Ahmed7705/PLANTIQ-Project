# 03. UI / UX Plan & Design System Specification

## 1. Visual Identity & Design Principles
- **Theme Aesthetics**: Premium, data-dense, minimalist, high-tech agricultural aesthetic.
- **Color System**:
  - Primary Brand Accent: Agricultural Emerald (`#10B981` / `#059669`)
  - Primary Surface (Dark Mode): Deep Carbon `#0B0F17`, Card Surfaces `#111827`, Borders `#1F2937`
  - Primary Surface (Light Mode): Clean Snow `#F8FAFC`, Card Surfaces `#FFFFFF`, Borders `#E2E8F0`
  - Functional Accents:
    - Normal / Optimal: Emerald (`#10B981`)
    - Warning / Attention: Amber (`#F59E0B`)
    - Critical / Hazard: Crimson (`#EF4444`)
    - Informational / Secondary: Indigo/Cyan (`#3B82F6` / `#06B6D4`)
- **Typography**: Inter / Outfit for English, Cairo / Tajawal for Arabic. Clear tabular numerical fonts for sensor telemetry.
- **Iconography**: Clean SVG icons (Feather/Lucide style). **Zero Emojis** in UI elements.

## 2. Information Architecture & Navigation
- **Top Bar (Global Header)**:
  - Left / Start: Active page title, dynamic breadcrumbs, node connectivity pill.
  - Right / End: Live data/simulation indicator badge, Global search, Notification bell with live badge count & dropdown drawer, Language switcher (`EN` / `العربية`), Theme toggle, Profile avatar with role dropdown.
- **Side Navigation (Sidebar)**:
  - Brand header: PlantIQ logo + agricultural leaf icon + version.
  - User Navigation Group:
    - Dashboard
    - Soil Monitoring
    - Plant Health (Disease Detection)
    - Pest Detection
    - Device Management
    - Alerts (with counter badge)
    - History & Trends
    - Reports & Analytics
    - Settings
    - Profile
  - Admin Navigation Group (Visible strictly to `ADMIN`):
    - Admin Dashboard
    - User Management
    - Device Management
    - Sensor Calibration
    - Crop & Zone Management
    - AI & Detections
    - System Alerts
    - Audit Logs
    - System Settings
  - Bottom Profile summary card showing Name, Role badge, and Quick Logout.

## 3. Localization & RTL Framework
- Bidirectional support:
  - English: `dir="ltr"`, `lang="en"`, left-anchored sidebar.
  - Arabic: `dir="rtl"`, `lang="ar"`, right-anchored sidebar.
- Layout adaptation via CSS Logical Properties: `margin-inline`, `padding-inline`, `inset-inline-start`, `border-inline-start`.
- Mirrored visual elements: Carousels, progress gauges, chevron controls, tables, and timeline flows flip naturally.
