# Building Baghchal Executable

This guide explains how to build Baghchal into an executable file (.exe on Windows, or a binary on Linux/Mac) that can be distributed and run on any computer.

## Prerequisites

1. Python 3.12 (or compatible version)
2. All dependencies installed:
   ```bash
   pip install -r requirements.txt
   ```

## Building the Executable

### Option 1: Using the Build Script (Recommended)

#### On Windows:
1. Double-click `build_exe.bat`
2. Wait for the build process to complete
3. Your executable will be in the `dist` folder: `dist\Baghchal.exe`
Note: The build script now also generates an application icon (`.ico`) from the provided PNG assets and packages the resulting executable into a zip file named `dist\Baghchal_win32.zip` (platform-specific name). This zip is convenient to upload for web downloads.

#### On Linux/Mac:
1. Open terminal in the project directory
2. Run: `./build_exe.sh`
3. Your executable will be in the `dist` folder: `dist/Baghchal`
Note: Icon generation is attempted on all platforms, but Windows-specific `.ico` files are only required for Windows executables. The scripts will still package the binary into a zip for distribution.

### Option 2: Manual Build

If the scripts don't work, you can build manually:

#### Windows:
```cmd
pyinstaller gui.py --name Baghchal --onefile --windowed --add-data "images;images" --add-data "settings.conf;." --clean --noconfirm
```

#### Linux/Mac:
```bash
pyinstaller gui.py --name Baghchal --onefile --noconsole --add-data "images:images" --add-data "settings.conf:." --clean --noconfirm
```

### Option 3: Using Python Script

```bash
python build_exe.py
```

## After Building

1. Navigate to the `dist` folder
2. You'll find:
   - **Windows**: `Baghchal.exe` (single executable file)
   - **Linux/Mac**: `Baghchal` (single executable file)

## Distributing the Game

The executable is **standalone** - it contains everything needed to run the game. You can:

1. Copy the executable file to any computer (same OS)
2. Share it with others
3. No installation required - just run the executable!

## Notes

- The first time you run the executable, it may be slightly slow (up to 10 seconds) as it extracts files to a temporary location
- All images and settings are bundled inside the executable
- The executable file will be quite large (typically 20-50 MB) because it includes Python and all dependencies

## Troubleshooting

### "PyInstaller not found"
```bash
pip install pyinstaller
```

### "Module not found" errors
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Build fails with image errors
Make sure the `images` folder exists and contains all required images:
- `images/blanks/blank_64x64.png`
- `images/tigers/tiger_64x64.png`
- `images/goats/goat_64x64.png`

## Cross-Platform Building

**Important**: The executable built on one OS will only run on that same OS. To create executables for other platforms:
- Windows executable: Build on Windows
- Linux executable: Build on Linux
- Mac executable: Build on Mac

If you need executables for multiple platforms, you'll need to build on each platform separately.

# make_icon.py
from PIL import Image
src = "images/tigers/tiger_64x64.png"
im = Image.open(src).convert("RGBA")
sizes = [(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)]
icons = [im.resize(s, Image.LANCZOS) for s in sizes]
icons[0].save("icon.ico", format="ICO", sizes=sizes)



