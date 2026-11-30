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

is_mysql_up() {
  nc -z 127.0.0.1 3306 >/dev/null 2>&1 && return 0
  if command -v python3 >/dev/null 2>&1; then
    python3 -c "import socket; s=socket.socket(); s.settimeout(1); s.connect(('127.0.0.1',3306)); s.close()" >/dev/null 2>&1 && return 0
  fi
  return 1
}

# 1. Start XAMPP MySQL only if port 3306 is not already listening
if ! is_mysql_up; then
  echo "[1/4] Starting XAMPP MySQL server..."
  if [ -x "/Applications/XAMPP/xamppfiles/bin/mysql.server" ]; then
    sudo /Applications/XAMPP/xamppfiles/bin/mysql.server start || open -a XAMPP
  elif [ -x "/Applications/XAMPP/xamppfiles/xampp" ]; then
    sudo /Applications/XAMPP/xamppfiles/xampp startmysql || open -a XAMPP
  else
    open -a XAMPP || echo "[WARN] Please start XAMPP MySQL manually if needed."
  fi
  for i in {1..15}; do
    if is_mysql_up; then break; fi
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
  if [ -f "$DIR/requirements.txt" ]; then
    "$PYTHON_BIN" -m pip install -r "$DIR/requirements.txt"
  elif [ -f "$DIR/backend/requirements.txt" ]; then
    "$PYTHON_BIN" -m pip install -r "$DIR/backend/requirements.txt"
  else
    "$PYTHON_BIN" -m pip install Flask python-dotenv PyMySQL Pillow requests
  fi
fi

# Create default local XAMPP .env on Mac if missing
if [ ! -f "$DIR/.env" ]; then
  cat > "$DIR/.env" <<'EOF'
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=plantiq_db
SECRET_KEY=plantiq-secret-key-2026-jazan-it-grad
EOF
  echo "      Created local .env for XAMPP MySQL (127.0.0.1 / root / plantiq_db)."
fi

# 3. Pick a completely free port on macOS (avoiding AirPlay Receiver on port 5000)
PORT=""
for candidate in 5050 5055 8050 8085 8888 9050; do
  if ! lsof -iTCP:$candidate -sTCP:LISTEN >/dev/null 2>&1; then
    PORT=$candidate
    break
  fi
done
if [ -z "$PORT" ]; then
  PORT=5050
  kill -9 $(lsof -t -iTCP:$PORT -sTCP:LISTEN) >/dev/null 2>&1 || true
  sleep 1
fi
export PORT
echo "[3/4] Checking local database (plantiq_db) on port $PORT..."

"$PYTHON_BIN" -c "
import os, pymysql
from dotenv import load_dotenv
load_dotenv('.env')
host = os.getenv('DB_HOST') or '127.0.0.1'
port = int(os.getenv('DB_PORT') or 3306)
user = os.getenv('DB_USER') or 'root'
pwd = os.getenv('DB_PASSWORD') or ''
db = os.getenv('DB_NAME') or 'plantiq_db'
try:
    c = pymysql.connect(host=host, port=port, user=user, password=pwd, database=db)
    cur = c.cursor()
    cur.execute('SELECT COUNT(*) FROM users')
    cnt = cur.fetchone()[0]
    c.close()
    raise SystemExit(0 if cnt > 0 else 2)
except Exception:
    try:
        c0 = pymysql.connect(host=host, port=port, user=user, password=pwd)
        c0.cursor().execute(f'CREATE DATABASE IF NOT EXISTS \`{db}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
        c0.close()
    except Exception:
        pass
    raise SystemExit(2)
" || "$PYTHON_BIN" database/init_db.py

# 4. Launch Flask backend and open URL automatically in browser
echo "[4/4] Launching PlantIQ server..."
export PYTHONPATH="$DIR"
"$PYTHON_BIN" backend/app.py &
SERVER_PID=$!

for i in {1..20}; do
  if curl -s "http://127.0.0.1:$PORT" >/dev/null 2>&1; then break; fi
  sleep 1
done

echo ""
echo "=================================================="
echo "  PlantIQ is LIVE! Open this URL in your browser:"
echo "  http://127.0.0.1:$PORT"
echo "=================================================="
echo "  (Keep this window open while using the site)"
echo ""
open "http://127.0.0.1:$PORT"

wait $SERVER_PID || read -p "Press Enter to close..."
