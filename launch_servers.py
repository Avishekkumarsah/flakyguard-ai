import os
import sys
import time
import socket
import subprocess
import threading
from pathlib import Path

root_dir = Path(__file__).resolve().parent
backend_dir = root_dir / "backend"
pgdata_dir = root_dir / "pgdata"
pid_file = pgdata_dir / "postmaster.pid"

# 1. Clean stale PostgreSQL pid
if pid_file.exists():
    try:
        pid_file.unlink()
        print("[Launcher] Cleaned stale postmaster.pid")
    except Exception as e:
        print(f"[Launcher] Notice on pid file: {e}")

# 2. Start PostgreSQL
pg_bin = r"C:\Program Files\PostgreSQL\16\bin\postgres.exe"
pg_cmd = [pg_bin, "-D", str(pgdata_dir), "-p", "5433", "-h", "127.0.0.1"]
print("[Launcher] Starting PostgreSQL 16 on port 5433...")
pg_proc = subprocess.Popen(pg_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

def stream_pg_logs():
    for line in iter(pg_proc.stdout.readline, ''):
        if line:
            print(f"[Postgres] {line.strip()}", flush=True)

threading.Thread(target=stream_pg_logs, daemon=True).start()

# 3. Wait for PostgreSQL to be ready
def wait_for_port(port, timeout=15):
    start = time.time()
    while time.time() - start < timeout:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return True
        except (OSError, ConnectionRefusedError):
            time.sleep(0.3)
    return False

if wait_for_port(5433):
    print("[Launcher] PostgreSQL is ready and accepting connections on port 5433!")
else:
    print("[Launcher Warning] PostgreSQL did not respond within timeout, continuing anyway...")

# 4. Start Backend API (Uvicorn)
os.chdir(backend_dir)
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

# Ensure environment is set
os.environ["DATABASE_URL"] = "postgresql://timetable_user:avishek@127.0.0.1:5433/flaky_test_db"
os.environ["BACKEND_PORT"] = "8001"
os.environ["BACKEND_HOST"] = "127.0.0.1"

print("[Launcher] Starting FlakyGuard Backend API on http://127.0.0.1:8001 ...")
import uvicorn
uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=False)
