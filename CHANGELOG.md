## [1.1.1] - 2026-12-24

### Added
- Added selectable completion sounds (Classic, Soft, Digital) with preview playback.
- Added Russian and English translations for sound selection.

### Fixed
- Removed the redundant Windows-only workflow so automated Windows builds consistently use the resource-aware PyInstaller spec.

# Changelog

All notable changes to this project are documented in this file.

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
