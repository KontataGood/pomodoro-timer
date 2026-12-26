# Pomodoro Timer

A cross-platform Pomodoro desktop application built with Python and PySide6 for Windows and macOS.

Pomodoro Timer helps you organize focus sessions and breaks using a clean, minimal desktop interface.

## Features

- Pomodoro timer with configurable focus, short break, and long break durations.
- Automatic switching between focus and break sessions.
- Session counter.
- Local session history stored in SQLite.
- Filterable session history and daily focus statistics.
- Floating mini timer synchronized with the main window and system tray.
- Session statistics.
- Russian and English localization.
- Multiple color themes.
- Selectable completion sounds with preview playback.
- System tray integration.
- Application startup on system login.
- Custom application icons for Windows and macOS.

## Download

See [GitHub Releases](https://github.com/KontataGood/pomodoro-timer/releases) for published builds. Starting with v1.2.0, releases include:

- `PomodoroTimer-Setup.exe`: recommended per-user installer with Start menu shortcut, optional desktop shortcut, and uninstaller.
- `PomodoroTimer-Portable.exe`: standalone executable without installation.
- `PomodoroTimer-macOS.zip`: macOS application bundle. The v1.2.0 build supports Apple Silicon (M-series) Macs only; no Intel Mac build is included.

The Windows installer preserves local history and preferences when uninstalling. Windows builds are currently unsigned; SmartScreen may display a warning.

## Requirements

- Python 3.10+
- pip

## Run from source

Clone the repository:

```bash
git clone https://github.com/KontataGood/pomodoro-timer.git
cd pomodoro-timer
```

Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies and run:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Build for Windows

On Windows, run:

```powershell
.\build_windows.bat
```

The build uses `PomodoroTimer_Windows.spec`.

The resulting application is available at:

```text
dist/PomodoroTimer.exe
```

### Build the Windows installer

Install Inno Setup 6 and PyInstaller, then run in PowerShell from the repository root:

```powershell
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean PomodoroTimer_Windows_OneDir.spec
$version = python -c "from pomodoro_timer.version import APP_VERSION; print(APP_VERSION)"
& "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" "/DAppVersion=$version" installer/PomodoroTimer.iss
```

The installer is written to `dist/installer/PomodoroTimer-Setup.exe`. The uncompressed OneDir build is in `dist/PomodoroTimer-OneDir/`.

## Build for macOS

On macOS, run:

```bash
chmod +x build_macos.sh
./build_macos.sh
```

The resulting application bundle is:

```text
dist/PomodoroTimer.app
```

**macOS distribution notice:** The application is currently unsigned and not notarized. macOS may display a security warning when opening it. Public distribution should use Apple code signing and notarization.

## GitHub Actions

The GitHub Actions workflow at `.github/workflows/build-desktop.yml` builds Windows and macOS versions on their respective runners.

To build test artifacts:

1. Push your changes to GitHub.
2. Open the repository's **Actions** tab.
3. Run **Build Desktop Apps**.
4. Download the generated Windows or macOS artifact.

## GitHub Release

To publish a release, create and push a version tag.

Replace `X.Y.Z` with the version you are preparing to release:

```bash
git tag vX.Y.Z
git push origin vX.Y.Z
```

The release workflow builds and tests both platforms before attaching the Windows installer, portable executable, and macOS ZIP listed above. The develop branch also has a regression-test workflow and a Windows installer preview workflow.

## Tests

Install pytest:

```bash
python -m pip install pytest
```

Run the test suite:

```bash
python -m pytest -q
```

## Performance

Development measurements on one Windows 11 PC (not guaranteed on other systems):

| Metric | Earlier measurement | Final development measurement |
| --- | ---: | ---: |
| Main timer CPU (one logical core) | 31.256% | 3.434% |
| Mini timer CPU | 3.126% | 0.781% |
| Both windows CPU | 37.667% | 3.127% |
| MainWindow construction | 775.470 ms | 63.017 ms |
| Statistics refresh (10,000 rows) | 49.989 ms | 1.550 ms |
| History refresh (10,000 rows) | 32.952 ms | 5.226 ms |

The median full startup measured over five runs was 0.941 s for OneDir and 2.656 s for OneFile. Readiness means the first event-loop callback after showing the window, not physical screen presentation. The 100-cycle memory test grew by 0.113 MiB after warm-up; this does not prove absence of leaks. Measurements were taken at different development stages and are indicative rather than controlled A/B comparisons.

SQLite migration of one million synthetic legacy records took 4.727 s, with integrity and summary checks passing. Indexes increased database size from 44.500 to 115.391 MiB.

Reproduce with disposable test data:

```bash
python -m pip install psutil
python -m tools.benchmark_performance --cpu --memory --native --rows 10000 --cycles 100
python -m tools.benchmark_migration
python -m tools.benchmark_startup
```

## Technologies

- Python
- PySide6 / Qt
- SQLite
- PyInstaller
- Inno Setup (Windows installer)
- GitHub Actions

## Project Structure

```text
pomodoro-timer/
├── .github/
│   └── workflows/
├── assets/
├── pomodoro_timer/
│   ├── core/
│   ├── services/
│   └── ui/
├── installer/
├── tools/
├── tests/
├── main.py
├── requirements.txt
├── build_windows.bat
├── build_macos.sh
├── PomodoroTimer_Windows.spec
├── PomodoroTimer_Windows_OneDir.spec
├── PomodoroTimer.spec
├── README.md
└── CHANGELOG.md
```

## Roadmap

- Experience and usability improvements (v1.3.0).
- Expanded customization (v2.0.0).
- Code signing and notarization for macOS distribution.

## License

See the repository for license information.
