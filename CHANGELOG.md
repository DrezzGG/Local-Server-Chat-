# Changelog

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
