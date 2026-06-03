# EyeDrive

EyeDrive is a Windows desktop application for driver fatigue and distracted-driving detection. It uses a PySide2 interface, MySQL-backed user management, YOLOv5 object detection, and dlib facial landmark analysis to support real-time monitoring, detection history, profile management, administrator statistics, and report export.

## Features

- User login, registration, password change, and session management
- Default administrator account initialization on first database setup
- Real-time camera-based detection for fatigue and distracted-driving behaviors
- Blink, yawn, nod, phone, drink, and smoke event counting
- Personal detection history and profile management
- Administrator user management, dashboard statistics, rankings, and all-user reports
- Excel/PDF report export
- Dark high-tech PySide2 UI theme
- PyInstaller one-folder build and Inno Setup installer generation

## Project Structure

```text
EyeDrive/
├── auth/                 # Login, registration, password, and session UI
├── database/             # MySQL connection, initialization, and DAO layer
├── models/               # YOLOv5 model definitions
├── pages/                # Main application pages
├── services/             # Shared services such as report export
├── training/             # Model retraining helper scripts
├── utils/                # YOLOv5 utility modules
├── weights/              # Local model weights, ignored by Git
├── widgets/              # Shared UI widgets
├── build.bat             # PyInstaller build script
├── build_installer.bat   # Inno Setup installer build script
├── config.example.json   # Example configuration
├── eyedrive.spec         # PyInstaller spec file
├── installer.iss         # Inno Setup script
├── main_app.py           # Application entry point
└── ui_theme.py           # Shared UI theme
```

## Requirements

- Windows 10/11
- Python 3.8 environment
- MySQL 8.0 or another reachable MySQL-compatible server
- Camera device for real-time detection
- Python dependencies used by the project, including PySide2, torch, OpenCV, dlib, mysql-connector-python, bcrypt, pandas, matplotlib, openpyxl, reportlab, and PyInstaller

The current project was developed with a Conda environment named `python3.8`.

## Configuration

Copy the example config file and fill in your local database settings:

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
copy config.example.json config.json
```

Edit `config.json`:

```json
{
  "database": {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "YOUR_PASSWORD",
    "database": "eyedrive",
    "charset": "utf8mb4"
  }
}
```

The application creates the database tables automatically on first launch. The default administrator account is configured in `config.json`.

## Run In Development

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
conda activate python3.8
python main_app.py
```

If the database cannot be reached, login, registration, history, profile, and administrator pages will not work correctly.

## Build A Portable App

Generate the PyInstaller one-folder build:

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
conda activate python3.8
.\build.bat
```

Output:

```text
EyeDrive/dist/EyeDrive/
├── EyeDrive.exe
├── config.json
└── _internal/
```

To deploy the portable version, copy the whole `dist/EyeDrive/` folder to the target Windows computer.

## Build An Installer

Install Inno Setup 6 first. Then run:

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
.\build_installer.bat
```

Output:

```text
EyeDrive/installer/
├── EyeDrive_Setup.exe
├── EyeDrive_Setup-1.bin
└── EyeDrive_Setup-2.bin
```

Send `EyeDrive_Setup.exe` and all generated `.bin` files together. The installer will not work if the `.bin` files are missing.

## Files Not Stored In Git

The repository intentionally ignores local secrets, generated files, and large artifacts, including:

- `EyeDrive/config.json`
- `EyeDrive/avatars/`
- `EyeDrive/build/`
- `EyeDrive/dist/`
- `EyeDrive/installer/`
- `EyeDrive/weights/*.pt`
- `EyeDrive/weights/*.dat`

Model weights should be distributed separately, such as through a release package, cloud drive, or another artifact storage method.

## Git Workflow

Typical update workflow:

```powershell
git status
git add .
git commit -m "Describe the change"
git push
```

The current UI and packaging improvements are developed on the `ui-polish` branch.
