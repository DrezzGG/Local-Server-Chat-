# Changelog

## [0.9.0-beta] — Hybrid Kotlin + Python + Rust foundation

### Added
- New Rust crate at `native/rust-core`.
- JNI bridge exposed through the Java `RustCore` helper.
- Batched FNV-1a checksum utility with a Java fallback when the native library cannot load.
- Android NDK + Cargo NDK cross-compilation for `armeabi-v7a` and `arm64-v8a`.
- Rust source regression tests in the Python test suite.

### Improved
- Android app version updated to `0.9.0-beta`.
- Gradle packages native libraries from `src/main/jniLibs`.
- CI builds native Rust libraries before running tests and assembling the APK.
- Existing Python backend and v0.8 features remain in place to avoid a risky full rewrite.

### Notes
- FNV-1a is non-cryptographic; it must not be used for security-sensitive verification.
- Rust functionality is being introduced incrementally. Existing Python operations have not been wholesale replaced.
- Device-level performance and ABI loading still require testing on physical Android devices.

## [0.8.0-beta] — Big Update

### Added
- Pinned CHATGLOBAL room with persistent SQLite history.
- Global room file upload and authenticated global file downloads.
- Bot command routing for `/download URL` and `/downloadhd URL`.
- Bounded background video download queue for public YouTube/TikTok URLs.
- Bot queue, progress, success and failure feedback in the originating room.
- Downloader cleanup and queue cancellation during server shutdown.
- Backend unit tests for global/private file access, URL validation and admin command allow-list.
- Launcher icon and application label.

### Improved
- Fixed file authorization so global-room downloads still require a registered, authenticated user.
- Host terminal refresh interval reduced to approximately 0.9 seconds while open.
- Admin command module rebuilt with an explicit allow-list; arbitrary shell execution is not supported.
- README and GitHub Actions updated for the beta branch and test-first builds.

### Notes
- Video downloads require an internet connection and depend on source-site compatibility.
- Only public, non-DRM URLs are supported; no account cookies or access-control bypasses are used.
- HD availability depends on a compatible single-file source format.
- Terminal currently uses short-interval HTTP polling rather than a persistent event socket.


## Unreleased — v0.9.0 Beta UI refresh
- Reworked the host dashboard palette with a Material You-inspired dark appearance and a matching light appearance.
- Added a persistent appearance toggle in the header; the preference survives activity restarts.
- Refined rounded surfaces, section spacing, status/navigation contrast and the beta version label.
- Added a shareable device diagnostics report with device model, Android version, ABI, CPU core count, available RAM, server state and port.
- Kept the UI native and dependency-light for Android 8.0+ compatibility; no third-party source files were copied into the project.
