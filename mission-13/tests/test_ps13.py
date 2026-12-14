"""Mission 13 test suite: runs each module's verification harness and requires [PASS]."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODULES = [
    "skill_package_loader.py",
    "a2a_card_and_task_hub.py",
    "progressive_skill_router.py",
    "skillscan_interop_sentinel.py",
]


def test_harness_prints_pass():
    for name in MODULES:
        out = subprocess.run([sys.executable, str(ROOT / name)], capture_output=True, cwd=ROOT, text=True, encoding="utf-8", errors="replace")
        assert out.returncode == 0, f"{name} failed: {out.stderr}"
        assert "[PASS]" in out.stdout, f"{name} printed no [PASS]"
