@echo off
title PlantIQ Smart Agriculture Launcher
cd /d "%~dp0"

echo ==================================================
echo    PlantIQ Smart Agriculture System (Windows)
echo ==================================================

:: 1. Start XAMPP MySQL if port 3306 is not active
netstat -ano | findstr ":3306 " | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [1/4] Starting XAMPP MySQL...
    if exist "C:\xampp\mysql\bin\mysqld.exe" (
        start "" /B "C:\xampp\mysql\bin\mysqld.exe" --defaults-file="C:\xampp\mysql\bin\my.ini"
    ) else if exist "C:\xampp\xampp_start.exe" (
        start "" "C:\xampp\xampp_start.exe"
    ) else (
        echo [WARN] XAMPP not found in C:\xampp. Please make sure MySQL is started.
    )
    timeout /t 4 /nobreak >nul
) else (
    echo [1/4] MySQL on port 3306 is already running.
)

:: 2. Check Python dependencies
echo [2/4] Checking Python dependencies...
python -c "import flask, pymysql, werkzeug, dotenv, PIL" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    if exist "requirements.txt" (
        python -m pip install -r requirements.txt
    ) else (
        python -m pip install Flask python-dotenv PyMySQL Pillow requests
    )
)

:: 3. Ensure local DB exists & has initial records
echo [3/4] Verifying local database...
python -c "import pymysql; c=pymysql.connect(host='localhost',user='root',password='',database='plantiq_db'); cur=c.cursor(); cur.execute('SELECT COUNT(*) FROM users'); exit(0 if cur.fetchone()[0]>0 else 2)" >nul 2>&1
if errorlevel 1 (
    python database\init_db.py
)

:: 4. Start Flask & open browser once ready
netstat -ano | findstr ":5000 " | findstr "LISTENING" >nul 2>&1
if errorlevel 1 (
    echo [4/4] Starting PlantIQ server...
    set PYTHONPATH=%cd%
    start "PlantIQ Server" cmd /k "set PYTHONPATH=%cd% && python backend\app.py"
    timeout /t 3 /nobreak >nul
) else (
    echo [4/4] PlantIQ server on port 5000 is already running.
)
echo.
echo ==================================================
echo   PlantIQ is LIVE! Open this URL in your browser:
echo   http://127.0.0.1:5000
echo ==================================================
start "" "http://127.0.0.1:5000"
pause
