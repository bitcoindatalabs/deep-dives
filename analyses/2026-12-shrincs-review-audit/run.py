#!/home/sorukumar/dev/.venv/bin/python
"""Thin frontend exporter wrapper. Canonical research code lives in ~/dev/github/agent-swarm-audits/."""
import subprocess
from pathlib import Path

EXPORTER = Path.home() / "dev/github/agent-swarm-audits/src/export_deep_dive.py"
if __name__ == "__main__":
    subprocess.run(["/home/sorukumar/dev/.venv/bin/python", str(EXPORTER)], check=True)
