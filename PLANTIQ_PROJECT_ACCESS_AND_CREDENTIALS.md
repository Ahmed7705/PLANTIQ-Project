# PLANTIQ – Project Access & Cloud Credentials Reference
> **Strictly Confidential – Internal Development Team & Evaluators Only**  
> **Repository:** `Ahmed7705/PLANTIQ-Project` (Private Repository)  
> **Project:** PLANTIQ Smart Agriculture System (مشروع تخرج 2486)  
> **Supervisor:** Assoc. Prof. Dr. Ala Ibrahim Alsuri (جامعة جازان)

---

## [1] HOSTINGER CLOUD DATABASE

| Parameter | Configuration Value |
|---|---|
| **Database Name** | `u321859428_plantiq_db` |
| **Database Username** | `u321859428_plantiq_user` |
| **Database Password** | `plantiq_db@2026#DB!Y7mQ9` |
| **MySQL Host** | `srv915.hstgr.io` |
| **MySQL Server IP** | `77.37.35.178` |
| **MySQL Port** | `3306` |
| **Remote MySQL Access** | `%` (Allowed from any remote IP / Vercel dynamic egress) |
| **Connection Status** | **VERIFIED & WORKING** (Connection test successful) |

---

## [2] VERCEL ACCOUNT & PRODUCTION PROJECT

| Parameter | Configuration Value |
|---|---|
| **Vercel Login Email** | `a715038805@gmail.com` |
| **Vercel Username** | `a715038805-8615` |
| **Vercel Team** | `it-88c8` |
| **Vercel Team ID** | `team_WjqMNEyJQcu6nPpwOQOBd9xA` |
| **Project Name** | `plantiq` |
| **Vercel Project ID** | `prj_n3MyCboorTWdGa8P1O0Xh9LNcFON` |
| **Production Live URL** | [https://plantiq-three.vercel.app](https://plantiq-three.vercel.app) |
| **Project Dashboard** | [https://vercel.com/it-88c8/plantiq](https://vercel.com/it-88c8/plantiq) |
| **Production Branch** | `production` |

---

## [3] GITHUB REPOSITORY

| Parameter | Configuration Value |
|---|---|
| **GitHub Username** | `Ahmed7705` |
| **Repository Name** | `PLANTIQ-Project` |
| **Repository URL** | [https://github.com/Ahmed7705/PLANTIQ-Project](https://github.com/Ahmed7705/PLANTIQ-Project) |
| **Primary Development Branch** | `feature/lavender-redesign` |
| **Production Tracking Branch** | `production` |

---

## [4] VERCEL PRODUCTION ENVIRONMENT VARIABLES

Add or verify these environment variables in **Vercel → Project Settings → Environment Variables → Production**:

```dotenv
# Cloud Database (Hostinger)
DB_HOST=srv915.hstgr.io
DB_PORT=3306
DB_USER=u321859428_plantiq_user
DB_PASSWORD=plantiq_db@2026#DB!Y7mQ9
DB_NAME=u321859428_plantiq_db
SECRET_KEY=Q8OnUQ7Na_cfCE-lLbmHT9U_PSvoHEksM9p4H1o1n_SbxtHCTOj_74Ge_l8dPyPN

# Email Dispatcher Service (Resend)
RESEND_API_KEY=re_dUxVsJZg_3VDVa4mcT9Y6u65mpEwSdi9u
SMTP_HOST=smtp.resend.com
SMTP_PORT=465
SMTP_USER=resend
SMTP_PASS=re_dUxVsJZg_3VDVa4mcT9Y6u65mpEwSdi9u
SMTP_FROM=PLANTIQ <notifications@cancv.com>
```

---

## [5] DATABASE MIGRATION & SCHEMA INITIALIZATION

- **Safe Migration Runner:** `database/migrate.py`
- **Original Schema Definition:** `database/schema.sql`
- **Migration Directory:** `database/migrations/`
- **Target Engine:** MySQL 8.0 / MariaDB 10.11
- **Expected Application Tables (13):**
  1. `users`
  2. `zones`
  3. `plants`
  4. `devices`
  5. `sensors`
  6. `sensor_readings`
  7. `soil_readings`
  8. `images`
  9. `plant_health`
  10. `pest_detections`
  11. `irrigation_logs`
  12. `alerts`
  13. `audit_logs`

### Local Execution Command for Hostinger Migration:
```bash
python database/migrate.py
```

---

## [6] APPLICATION ARCHITECTURE & RUNTIME

- **Backend Framework:** Python Flask (Serverless WSGI on Vercel)
- **Frontend Stack:** Modern Vanilla JavaScript (ES6+), HTML5, CSS3
- **Design System:** Lavender Botanical Light Mode (`#A8B59A`)
- **Database Driver:** PyMySQL
- **Deployment Platform:** Vercel (Edge CDN + Python Serverless Runtime)
- **Database Cloud Host:** Hostinger Premium Cloud (`srv915.hstgr.io`)
- **Email Service:** Resend API / SMTP SSL (`PLANTIQ <notifications@cancv.com>`)

---

## [7] VERIFIED STATUS & CHECKLIST

- [x] **Hostinger DB Connection:** Verified (`srv915.hstgr.io:3306` handshake successful).
- [x] **Vercel Production Deployment:** Configured (`production` branch tracking).
- [x] **Environment Variables Formatted:** Ready for Vercel production deployment.
- [ ] **Database Migration Execution:** Run `database/migrate.py` when ready to seed 13 cloud tables.

