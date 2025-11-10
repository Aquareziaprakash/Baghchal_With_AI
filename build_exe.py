#!/usr/bin/env python
"""
Build script to create executable file using PyInstaller
Run this script to create a distributable .exe file
"""
import PyInstaller.__main__
import os
import sys
from PIL import Image
import shutil
import zipfile

# Get the directory of this script
script_dir = os.path.dirname(os.path.abspath(__file__))

# PyInstaller arguments
args = [
    'gui.py',  # Main script
    '--name=Baghchal',  # Name of executable
    '--onefile',  # Create a single file executable
    '--windowed',  # No console window (for GUI apps)
    # Include images directory (PyInstaller uses different separators per OS)
    f"--add-data=images{os.pathsep}images",
    f"--add-data=settings.conf{os.pathsep}.",
    # The build script will generate 'assets/icon.ico' and pass it to PyInstaller
    # If the icon doesn't exist PyInstaller will skip it
    # We set a placeholder here; we will replace it after creating the icon
    '--icon=assets/icon.ico',
    '--clean',  # Clean PyInstaller cache
    '--noconfirm',  # Replace output directory without asking
]

# Change to script directory
os.chdir(script_dir)
# Ensure assets directory exists
assets_dir = os.path.join(script_dir, 'assets')
os.makedirs(assets_dir, exist_ok=True)

# Try to generate an .ico file from an existing PNG
def generate_icon():
    # Prefer tiger_64x64.png if available
    candidates = [
        os.path.join(script_dir, 'images', 'tigers', 'tiger_64x64.png'),
        os.path.join(script_dir, 'images', 'tigers', 'tiger_48x48.png'),
        os.path.join(script_dir, 'images', 'goats', 'goat_64x64.png'),
    ]
    for c in candidates:
        if os.path.exists(c):
            try:
                img = Image.open(c).convert('RGBA')
                # Create multiple sizes for the ico
                sizes = [(64,64),(48,48),(32,32),(16,16)]
                icons = [img.resize(s, Image.LANCZOS) for s in sizes]
                ico_path = os.path.join(assets_dir, 'icon.ico')
                icons[0].save(ico_path, format='ICO', sizes=sizes)
                return ico_path
            except Exception as e:
                print(f"Warning: failed to generate icon from {c}: {e}")
    return None


icon_path = generate_icon()
if icon_path and os.path.exists(icon_path):
    # Replace the placeholder icon arg with the real path
    for i, a in enumerate(args):
        if a.startswith('--icon='):
            args[i] = f"--icon={icon_path}"
            break

# Run PyInstaller
PyInstaller.__main__.run(args)

# Zip the result (Windows .exe) for easy download
dist_dir = os.path.join(script_dir, 'dist')
exe_name = 'Baghchal.exe' if sys.platform.startswith('win') else 'Baghchal'
exe_path = os.path.join(dist_dir, exe_name)
zip_path = os.path.join(script_dir, 'dist', f'Baghchal_{sys.platform}.zip')
if os.path.exists(exe_path):
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(exe_path, arcname=os.path.basename(exe_path))
            # include README and settings for convenience
            readme = os.path.join(script_dir, 'BUILD_INSTRUCTIONS.md')
            if os.path.exists(readme):
                zf.write(readme, arcname='BUILD_INSTRUCTIONS.md')
        print(f"Packaged executable into: {zip_path}")
    except Exception as e:
        print(f"Warning: failed to create zip archive: {e}")

print("\n" + "="*50)
print("Build completed!")
print("="*50)
print(f"Executable location: {exe_path if os.path.exists(exe_path) else 'Not found'}")
print(f"Packaged zip: {zip_path if os.path.exists(zip_path) else 'Not created'}")
print("="*50)
