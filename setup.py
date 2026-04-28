"""
setup.py  —  One-time setup: creates venv + installs dependencies.

Run once before first use:
    python setup.py
"""
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).parent
VENV = BASE / "venv"


def run(cmd, **kw):
    print(f"  $ {' '.join(str(c) for c in cmd)}")
    subprocess.check_call(cmd, **kw)


def main():
    print("\n🔧  Video-to-Frames  |  One-time Setup\n")

    if VENV.exists():
        print("✅  Virtual environment already exists at ./venv")
        print("    To rebuild: delete the venv/ folder and re-run setup.py\n")
    else:
        print("📁  Creating virtual environment at ./venv ...")
        run([sys.executable, "-m", "venv", str(VENV)])
        print()

    pip = VENV / ("Scripts/pip.exe" if sys.platform == "win32" else "bin/pip")
    print("📦  Installing dependencies from requirements.txt ...")
    run([str(pip), "install", "--quiet", "-r", str(BASE / "requirements.txt")])
    print()

    python = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    print("✅  Setup complete!\n")
    print("─" * 50)
    print("  Run the extractor:")
    if sys.platform == "win32":
        print("    run.bat                      (Windows)")
        print(f"    {python} extract_frames.py")
    else:
        print("    bash run.sh                  (Linux/Mac)")
        print(f"    {python} extract_frames.py")
    print()
    print("  Examples:")
    print(f"    {python} extract_frames.py --fps 2")
    print(f"    {python} extract_frames.py --fps 10 --format png")
    print(f"    {python} extract_frames.py --every_n_sec 1 --resize 1280 720")
    print("─" * 50)
    print()


if __name__ == "__main__":
    main()
