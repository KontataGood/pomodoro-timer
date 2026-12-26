# Changelog

All notable changes to this project are documented in this file.

## [1.2.0] - 2026-12-26

### Added
- Windows per-user installer based on Inno Setup and a OneDir build, with optional desktop shortcut, Start menu shortcut, and uninstaller.
- Dedicated develop CI and installer preview workflow with installation, startup, and uninstall smoke tests.
- Reproducible benchmarks for CPU, memory, startup, SQLite queries and legacy schema migration.
- Regression and integration tests for shared services, lazy pages, timer controls and settings.

### Changed
- Extracted AudioService, SettingsService, TimerController and NotificationService from the main window.
- Separated history, statistics and settings pages, theme styles, page navigation and system tray controllers.
- Unified timer commands across the main window, mini timer and tray.
- Load secondary pages and multimedia resources only when needed.
- Cache timer rendering resources and tray icons; avoid redundant updates and hidden-widget animations.
- Use indexed SQLite queries, bounded history results and transactional summary counters instead of loading the entire history for statistics.
- Automatically migrate existing SQLite history without replacing existing session records.
- Prepare Windows releases with installer and portable executable, alongside the macOS ZIP.

### Fixed
- Close SQLite connections deterministically, including on Windows.
- Apply changed timer durations to inactive modes as well as the current mode.
- Persist history retention preferences and restore mini timer edge-snapping preferences.
- Close the mini timer when closing the idle main window, and stop the timer when quitting through the tray.
- Correct the Russian running-state text in the tray.

### Performance
- On the development Windows PC, median CPU usage of the main timer decreased from 31.256% to 3.434% of one logical core.
- The OneDir build reached a median startup readiness time of 0.941 s over five runs.
- The 100-cycle memory benchmark showed 0.113 MiB RSS growth after warm-up.
- SQLite migration passed integrity and summary checks with up to one million synthetic records.
- Measurements are indicative, hardware-dependent development results; see README for conditions and trade-offs.

## [1.1.1] - 2026-12-24

### Added
- Added selectable completion sounds (Classic, Soft, Digital) with preview playback.
- Added Russian and English translations for sound selection.

### Fixed
- Removed the redundant Windows-only workflow so automated Windows builds consistently use the resource-aware PyInstaller spec.

## [1.1.0] - 2026-12-18

### Added
- Added focus, short break, and long break mode controls to the mini timer.
- Added Russian and English labels and active-mode highlighting in the mini timer.
- Added smooth crossfade transitions when switching between application pages.

### Improved
- Kept mini timer controls synchronized with the main timer and application theme.
- Refined the main window layout, sidebar alignment, icon sizing, and card styling.
- Improved the visual consistency between the sidebar and page cards.

### Fixed
- Improved sidebar navigation interaction and mini timer visibility controls.

## [1.0.0] - 2026-11-01

### Added
- Cross-platform desktop application support for Windows and macOS.
- Pomodoro timer with configurable focus, short break, and long break durations.
- Session history stored locally in an SQLite database.
- History dialog displaying completed focus and break sessions.
- Session timestamps and durations.
- Statistics for completed sessions.
- System tray integration.
- Application startup on system login.
- Russian and English localization.
- Multiple color themes.
- Custom application icons for Windows and macOS.

### Improved
- Updated sidebar navigation and active page styling.
- Improved application resource handling.
- Added platform-specific application build configurations.
- Improved Windows application packaging with PyInstaller.

### Fixed
- Preserve remaining time when switching timer modes.
- Improved application startup and resource loading.

### Tests
- Added automated tests for timer functionality.
- Added automated tests for session history storage and retrieval.

## [0.2.1] - 2026-10-21

### Added
- Session history stored locally in an SQLite database.
- History dialog displaying completed sessions, timestamps, and durations.

### Tests
- Added automated tests for session history storage and retrieval.

## [0.2.0] - 2026-10-20

### Added
- Configurable focus, short break, and long break durations.
- Russian and English localization.
- Multiple color themes.

### Fixed
- Preserve remaining time when switching timer modes.

## [0.1.0]

- Initial release.
