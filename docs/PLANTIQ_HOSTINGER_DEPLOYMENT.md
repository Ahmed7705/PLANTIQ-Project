# PLANTIQ – Hostinger MySQL and Vercel Operations Guide

**Prepared:** 5 November 2026  
**Repository:** `Ahmed7705/PLANTIQ-Project`  
**Production branch:** `production`

> Security note: credentials pasted into chat/screenshots must be treated as exposed. Rotate the Hostinger SSH password and the PLANTIQ MySQL password before use. This guide deliberately does not reproduce either old password. Store new passwords in a password manager and enter them only in Hostinger/Vercel or your local ignored `.env` file.

## 1. Deployment architecture

- **Application/API:** Flask on Vercel, sourced from the GitHub `production` branch.
- **Database:** MySQL-compatible database on Hostinger.
- **Database migrations:** run from a trusted local workstation with the project repository and a local `.env` file.
- **Do not deploy the Flask project as a PHP/Laravel app.** The `php artisan migrate --force` command from the other project is not valid for PLANTIQ.

The Hostinger SSH account/path supplied for the other project is not proof that PLANTIQ has a deployable application directory there. Keep PLANTIQ's current Vercel app deployment separate unless a separate Python-capable Hostinger runtime is deliberately configured.

## 2. PLANTIQ database connection details

The following values were visible in the Hostinger hPanel screenshots:

| Setting | Value |
|---|---|
| MySQL server hostname | `srv915.hstgr.io` |
| MySQL server IP shown by hPanel | `77.37.35.178` |
| MySQL port | `3306` |
| Database name | `u321859428_plantiq_db` |
| Database user | `u321859428_plantiq_user` |
| Database password | **Set a new rotated password; do not store it in this document or GitHub** |
| Remote access row | `%` (Any Host) is currently shown |

Hostinger documents port 3306 for remote MySQL and requires a Remote MySQL access rule for the source host. The `%` rule allows connections from any source IP. It is convenient for a platform with changing outbound IPs, but it broadens the database's network exposure. Keep a strong unique DB password and remove the wildcard rule when you can replace it with a stable allowlisted source IP.

Vercel documents dynamic outbound IP ranges by default. Static outbound IPs are a Pro feature (or use the relevant higher-tier network option). The current Vercel team is on Hobby, so do not assume a fixed Vercel IP can be allowlisted.

## 3. Environment variables

Set these in **Vercel → Project plantiq → Settings → Environment Variables**, targeting **Production** (and Preview only if you intend to test against the same database there):

```dotenv
DB_HOST=srv915.hstgr.io
DB_PORT=3306
DB_USER=u321859428_plantiq_user
DB_PASSWORD=<NEW_ROTATED_DATABASE_PASSWORD>
DB_NAME=u321859428_plantiq_db
SECRET_KEY=<GENERATE_A_LONG_RANDOM_SECRET>
```

Use the same values in the local project-root `.env` file when running migrations. Do not paste the password into GitHub, source code, chat, screenshots, or this document.

Optional connection tuning:
```dotenv
DB_CONNECT_TIMEOUT=10
DB_READ_TIMEOUT=30
DB_WRITE_TIMEOUT=30
```

Only set `DB_SSL_CA` if Hostinger supplies the correct CA certificate file and the connection has been tested with it. Do not guess a CA path.

The repository's `.gitignore` already excludes `.env` and `.env.local`. Keep local secrets in `.env`, never in a committed file.

## 4. Rotate the exposed credentials first

1. In Hostinger, change the password of MySQL user `u321859428_plantiq_user`.
2. Update `DB_PASSWORD` in Vercel with the new value and in your local ignored `.env`.
3. Change the exposed SSH account password in hPanel.
4. Prefer SSH key authentication instead of password automation. Do not use `sshpass` or place passwords in shell history.
5. Keep the old project database `u321859428_cvstudio` separate; do not delete or overwrite it.

## 5. Local setup and safe schema migration

The current repository has `database/schema.sql` and `database/init_db.py`. **Do not run `database/init_db.py` against production.** The original schema contains `DROP TABLE IF EXISTS` statements and the initializer inserts demo data; rerunning it can destroy/reseed data.

A safer runner, `database/migrate.py`, is included on the `production` branch. It:
- removes the baseline schema's DROP TABLE statements at runtime;
- converts CREATE TABLE into CREATE TABLE IF NOT EXISTS;
- creates missing base tables without dropping existing rows;
- records one-time SQL migrations from `database/migrations/*.sql`;
- does not seed demo users or demo records.

### Windows PowerShell commands

From the cloned/downloaded project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a project-root `.env` file containing the database values from section 3, then run:

```powershell
python database/migrate.py
```

Expected output includes a successful connection, the list of 13 PLANTIQ application tables, and a final `[DONE]` message. The migration history table `plantiq_schema_migrations` is an additional internal table.

Before running a migration on a database containing valuable data, take a Hostinger database backup from hPanel/phpMyAdmin. New schema changes should be added as a new, numbered SQL file in `database/migrations/` (for example, `001_add_sensor_index.sql`). Do not edit an already-applied migration file.

## 6. Hostinger Remote MySQL screen

The current screenshot shows the database `u321859428_plantiq_db` already listed under Remote MySQL with access host `%`. That indicates the remote rule was added. To review or remove it:

**hPanel → Websites → seemamedical.com → Databases → Remote MySQL**

The website name in that menu is the account/site selected in hPanel; it is not automatically PLANTIQ's application directory.

## 7. SSH access notes

The SSH connection details supplied from the other project were:

| Setting | Value |
|---|---|
| SSH host/IP | `141.136.33.25` |
| SSH port | `65002` |
| SSH username | `u321859428` |
| Password | **Rotate the exposed password; do not store it here** |
| Old project directory | `domains/seemamedical.com/public_html` — belongs to the other project, not confirmed for PLANTIQ |

After adding an SSH public key in Hostinger, the connection format is:

```bash
ssh -i ~/.ssh/plantiq_hostinger -p 65002 u321859428@141.136.33.25
```

On Windows, generate a dedicated key with:

```powershell
ssh-keygen -t ed25519 -C "PLANTIQ Hostinger access"
Get-Content $env:USERPROFILE\.ssh\id_ed25519.pub
```

Add the public key in hPanel's SSH Access area. Never send the private key to anyone. Confirm the actual PLANTIQ directory before using any remote `cd` or deployment command.

## 8. Vercel production checks

1. In **Project Settings → Environments → Production**, Branch Tracking should be `production`.
2. Add the variables in section 3 to the Production environment.
3. Push a commit to GitHub branch `production`; Vercel should create a Production Deployment.
4. Confirm the deployment reaches **Ready**.
5. Test a real API endpoint that exists in the Flask route definitions. A page loading successfully does not by itself prove that database-backed APIs are working.
6. Review Vercel runtime logs for DB authentication, access-denied, timeout, or connection-limit errors.

## 9. Important remaining production items

- **Database connectivity:** not fully verified until the rotated password is added to Vercel and the migration runner completes successfully.
- **Vercel network access:** the current Hostinger wildcard `%` rule is broad. Review a move to static egress IPs / a more restricted database network before production data is stored.
- **AI and email:** Gemini and Resend/SMTP keys must be set separately in Vercel for those features.
- **Image uploads:** PLANTIQ currently writes uploaded files to local storage. Vercel function storage is ephemeral; configure persistent object storage (for example, Vercel Blob or S3-compatible storage) before relying on uploaded plant images in production.
- **Backups:** enable a regular Hostinger DB backup and test a restore procedure.

## 10. Quick connection checklist

- [ ] Rotate the old exposed MySQL password.
- [ ] Rotate the old exposed SSH password and configure SSH key access.
- [ ] Confirm MySQL host `srv915.hstgr.io`, port `3306`, database and user.
- [ ] Review the Hostinger `%` remote-access rule.
- [ ] Add `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, and `SECRET_KEY` to Vercel Production.
- [ ] Create local ignored `.env` with the same DB values.
- [ ] Back up the empty/new database before schema setup.
- [ ] Run `python database/migrate.py`; do not run `database/init_db.py` in production.
- [ ] Verify 13 application tables are present.
- [ ] Push to `production` and inspect the Vercel Production Deployment and runtime logs.
