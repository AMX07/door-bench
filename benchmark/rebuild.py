"""Rebuild local reports and deck assets from the archived trials. Requires FFmpeg."""
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    for step in (
        "verify",
        "consequences/run", "consequences/solo",
        "consequences/measure", "consequences/solo_measure",
        "consequences/report", "consequences/solo_report",
        "door_variants/run", "door_variants/gap", "door_variants/review",
        "can_trials/run", "can_trials/score", "consequences/pitch_media",
        "verify",
    ):
        subprocess.run([sys.executable, str(BASE / f"{step}.py")], check=True, cwd=BASE.parent)
