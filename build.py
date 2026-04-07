"""
Build script for Screen Brightness Control Tool.
Creates a standalone .exe using PyInstaller.

Usage:
    python build.py
"""

import subprocess
import sys
import os

def build():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    src_main = os.path.join(project_dir, "src", "main.pyw")
    icon_path = os.path.join(project_dir, "assets", "icon.ico")
    assets_dir = os.path.join(project_dir, "assets")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "BrightnessControl",
        f"--icon={icon_path}",
        f"--add-data={assets_dir};assets",
        "--hidden-import=screen_brightness_control",
        "--hidden-import=wmi",
        "--hidden-import=pywin32",
        "--hidden-import=customtkinter",
        "--hidden-import=PIL",
        src_main,
    ]

    print("Building executable...")
    print(f"Command: {' '.join(cmd)}\n")

    result = subprocess.run(cmd, cwd=project_dir)

    if result.returncode == 0:
        dist_path = os.path.join(project_dir, "dist", "BrightnessControl.exe")
        print(f"\nBuild successful!")
        print(f"Executable: {dist_path}")
        size_mb = os.path.getsize(dist_path) / (1024 * 1024)
        print(f"Size: {size_mb:.1f} MB")
    else:
        print("\nBuild failed. Check the output above for errors.")
        sys.exit(1)


if __name__ == "__main__":
    build()
