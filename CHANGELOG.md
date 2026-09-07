# Changelog

All notable changes to BackupLens will be documented in this file.

## [1.0.3] - 2026-09-07

### Added
- Filter the category list by friendly category or backup domain name

### Fixed
- Extract files with the correct `iphone_backup_decrypt` domain argument
- Report extraction failures instead of copying encrypted backup blobs as output
- Keep backup database operations on one worker thread to satisfy SQLite thread affinity
- Prevent stale background queries from replacing files for the latest category selection

## [1.0.0] - 2026-04-03

### Added
- Initial release
- Decrypt encrypted iPhone/iPad backups (iOS 13+)
- Browse files by category (Camera Roll, Apps, Health, Messages, etc.)
- Search across all files
- Extract individual files or bulk export
- Auto-detect backup location on Windows and macOS
- Cross-platform support (Windows, macOS, Linux)
- Path traversal protection during extraction
- Warm, trustworthy GUI with platform-native fonts
