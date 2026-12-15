from pathlib import Path
import subprocess
import sys
import os

os.chdir(Path(__file__).resolve().parent)
for script in ("produce.py", "strings.py"):
    subprocess.run([sys.executable, script], check=True)
