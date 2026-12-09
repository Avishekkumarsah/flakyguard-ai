import os
import sys
import subprocess
from pathlib import Path

root_dir = Path(__file__).resolve().parent
backend_dir = root_dir / "backend"
run_script = backend_dir / "run.py"

if __name__ == "__main__":
    subprocess.run([sys.executable, str(run_script)], cwd=str(backend_dir))
