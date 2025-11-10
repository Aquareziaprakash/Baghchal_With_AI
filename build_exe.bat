@echo off
REM Build script for Windows systems
REM This creates an executable file using PyInstaller

@echo off
echo Building Baghchal using Python build_exe.py (generates icon and packages zip)
echo ==============================================================

python - <<PYCODE
import importlib, sys
def try_install(pkg):
    try:
        importlib.import_module(pkg)
    except Exception:
        print(f"Installing {pkg}...")
        import subprocess
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', pkg])
try_install('PIL')
try_install('PyInstaller')
print('Dependencies checked.')
PYCODE

python build_exe.py

if %ERRORLEVEL% EQU 0 (
    echo Build script finished. Check the dist\ folder for the executable and zip package.
) else (
    echo Build failed. See output above for details.
)

pause



