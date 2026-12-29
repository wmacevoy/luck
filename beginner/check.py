"""Run every chapter's numbers.  Run: pixi run -e test python beginner/check.py

A chapter's script asserts what its text claims; this fails if any of them does."""
import runpy
import sys
from pathlib import Path

for path in sorted((Path(__file__).resolve().parent / "numbers").glob("ch*.py")):
    print(f"==== {path.name}")
    sys.stdout.flush()
    runpy.run_path(str(path), run_name="__main__")

print("==== page_check.py")
sys.stdout.flush()
runpy.run_path(str(Path(__file__).resolve().parent / "page_check.py"), run_name="__main__")
