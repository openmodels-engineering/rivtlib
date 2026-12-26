
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Support for dark mode toggle in user settings (#42).

## - 2026-12-26

### Added
- OAuth2 login integration with GitHub and Google (#35).
- Export data to CSV feature on the dashboard (#38).

### Changed
- Improved query caching, reducing API response times by 30% (#39).

### Deprecated
- Legacy `/v1/auth` endpoint; use `/v2/auth` instead (#36).

### Removed
- Support for Node.js 16 (#33).

### Fixed
- Memory leak when uploading files larger than 50MB (#40).

### Security
- Patched XSS vulnerability in markdown preview parser (#41).

## - 2026-10-15

### Added
- Initial public release.

[Unreleased]: https://github.com
: https://github.com
: https://github.com
