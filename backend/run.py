import os
import sys
import time
import socket
import subprocess
from pathlib import Path

# Set working directory to backend folder and add to path
backend_dir = Path(__file__).resolve().parent
root_dir = backend_dir.parent
os.chdir(backend_dir)
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

# Load .env variables
try:
    from dotenv import load_dotenv
    load_dotenv(backend_dir / ".env")
    load_dotenv(root_dir / ".env")
except ImportError:
    pass


def _is_port_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def ensure_postgres_running():
    """Start local PostgreSQL 16 on port 5433 if it is not already listening."""
    pg_port = 5433
    if _is_port_open("127.0.0.1", pg_port):
        return

    pg_bin = Path(r"C:\Program Files\PostgreSQL\16\bin\postgres.exe")
    pgdata_dir = root_dir / "pgdata"
    if not (pg_bin.exists() and pgdata_dir.exists()):
        return

    pid_file = pgdata_dir / "postmaster.pid"
    if pid_file.exists():
        try:
            pid_file.unlink()
        except OSError:
            pass

    print(f"[Launcher] PostgreSQL is not running on port {pg_port}. Starting it automatically...")
    subprocess.Popen(
        [str(pg_bin), "-D", str(pgdata_dir), "-p", str(pg_port), "-h", "127.0.0.1"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for _ in range(30):
        if _is_port_open("127.0.0.1", pg_port):
            print(f"[Launcher] PostgreSQL 16 is ready on port {pg_port}.")
            return
        time.sleep(0.5)
    print(f"[Launcher Warning] Timed out waiting for PostgreSQL on port {pg_port}.")


if __name__ == "__main__":
    import uvicorn

    ensure_postgres_running()

    host = "127.0.0.1"
    # Port 8001 is used to avoid Windows Hyper-V socket exclusion on 8000
    port = int(os.getenv("BACKEND_PORT", 8001))

    print("=" * 60)
    print("  FlakyGuard AI Backend Server")
    print(f"  API URL:  http://{host}:{port}")
    print(f"  API Docs: http://{host}:{port}/api/docs")
    print(f"  Database: PostgreSQL 16 on port 5433")
    print("=" * 60)

    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,
        reload_dirs=[str(backend_dir / "app")]
    )
