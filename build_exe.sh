#!/bin/bash
# Build script for Linux/Unix systems
# This creates an executable file using PyInstaller

echo "Building Baghchal using Python build_exe.py (generates icon and packages zip)"
echo "============================================================"

# Ensure dependencies
if ! python -c "import PIL" > /dev/null 2>&1; then
    echo "Pillow not found. Installing..."
    pip install pillow
fi

if ! python -c "import PyInstaller" > /dev/null 2>&1; then
    echo "PyInstaller not found. Installing..."
    pip install pyinstaller
fi

python build_exe.py

if [ $? -eq 0 ]; then
    echo "Build script finished. Check the dist/ folder for the executable and zip package."
else
    echo "Build failed. See output above for details."
    exit 1
fi



