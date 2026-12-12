"""Build the one-minute edit and its 48 kHz stereo score."""

from pathlib import Path
import os, subprocess, sys

os.chdir(Path(__file__).resolve().parents[1])
for folder in ("cut", "release/life"):
    Path(folder).mkdir(parents=True, exist_ok=True)
subprocess.run(["node", "produce.cjs"], check=True)
subprocess.run([sys.executable, "short/score.py"], check=True)
subprocess.run([sys.executable, "short/finish.py"], check=True)
