#!/bin/bash
# ==============================================================================
# PlantIQ One-Click Launcher for MacBook (macOS)
# Double-click in Finder to start XAMPP MySQL, Flask backend, and open browser.
# ==============================================================================
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "=================================================="
echo "   PlantIQ Smart Agriculture System (macOS)       "
echo "=================================================="

# 1. Start XAMPP MySQL if port 3306 is not already listening
if ! lsof -iTCP:3306 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "[1/4] Starting XAMPP MySQL server..."
  if [ -x "/Applications/XAMPP/xamppfiles/bin/mysql.server" ]; then
    sudo /Applications/XAMPP/xamppfiles/bin/mysql.server start || open -a XAMPP
  elif [ -x "/Applications/XAMPP/xamppfiles/xampp" ]; then
    sudo /Applications/XAMPP/xamppfiles/xampp startmysql || open -a XAMPP
  else
    open -a XAMPP || echo "[WARN] Please start XAMPP MySQL manually if needed."
  fi
  for i in {1..15}; do
    if lsof -iTCP:3306 -sTCP:LISTEN >/dev/null 2>&1; then break; fi
    sleep 1
  done
else
  echo "[1/4] MySQL (port 3306) is already running."
fi

# 2. Detect Python 3 & ensure packages are ready
PYTHON_BIN="$(command -v python3 || command -v python)"
if [ -z "$PYTHON_BIN" ]; then
  echo "[ERROR] Python 3 is not installed. Please install Python 3 from python.org."
  read -p "Press Enter to close..."
  exit 1
fi

echo "[2/4] Checking Python environment..."
if [ ! -d "$DIR/.venv" ]; then
  "$PYTHON_BIN" -m venv "$DIR/.venv" || true
fi
if [ -f "$DIR/.venv/bin/activate" ]; then
  source "$DIR/.venv/bin/activate"
  PYTHON_BIN="$DIR/.venv/bin/python"
fi

if ! "$PYTHON_BIN" -c "import flask, pymysql, werkzeug, dotenv, PIL" >/dev/null 2>&1; then
  echo "      Installing required Python packages..."
  "$PYTHON_BIN" -m pip install --upgrade pip >/dev/null 2>&1 || true
  "$PYTHON_BIN" -m pip install -r backend/requirements.txt
fi

# 3. Stop old server on port 5000 if running & ensure database is initialized
if lsof -iTCP:5000 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "[3/4] Restarting existing PlantIQ server on port 5000..."
  kill -9 $(lsof -t -iTCP:5000 -sTCP:LISTEN) >/dev/null 2>&1 || true
  sleep 1
else
  echo "[3/4] Checking local database..."
fi

"$PYTHON_BIN" -c "
import pymysql
try:
    c = pymysql.connect(host='localhost', user='root', password='', database='plantiq_db')
    cur = c.cursor()
    cur.execute('SELECT COUNT(*) FROM users')
    cnt = cur.fetchone()[0]
    c.close()
    raise SystemExit(0 if cnt > 0 else 2)
except Exception:
    raise SystemExit(2)
" || "$PYTHON_BIN" database/init_db.py

# 4. Launch Flask backend and open URL automatically in browser
echo "[4/4] Launching PlantIQ server..."
export PYTHONPATH="$DIR"
"$PYTHON_BIN" backend/app.py &
SERVER_PID=$!

for i in {1..20}; do
  if curl -s http://127.0.0.1:5000 >/dev/null 2>&1; then break; fi
  sleep 1
done

echo ""
echo "=================================================="
echo "  PlantIQ is LIVE! Open this URL in your browser:"
echo "  http://127.0.0.1:5000"
echo "=================================================="
echo "  (Keep this window open while using the site)"
echo ""
open "http://127.0.0.1:5000"

wait $SERVER_PID
