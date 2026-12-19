# Drezz Local Server-Chat

**Version:** 0.9.0 Beta  
**Platform:** Android 8.0+ (API 26+)  
**Application ID:** `com.drezz.localserverchat`  
**Architectures:** `armeabi-v7a`, `arm64-v8a`

Drezz Local Server-Chat turns an Android phone into a local-network chat server. Devices on the same Wi-Fi or hotspot can join from a browser; the host can manage the server and join the chat from the Android app.

## v0.9.0 Beta — Hybrid Runtime Foundation

Version 0.9 starts the transition to a hybrid Kotlin + Python + Rust architecture while retaining the existing v0.8 backend and user-facing behavior.

### Runtime responsibilities
- **Kotlin / Java:** Android UI, foreground service, lifecycle and platform integration.
- **Python 3.11 / Chaquopy:** existing Flask backend, WebSocket chat, SQLite, administration, file handling and download queue.
- **Rust:** optional native Android library for batched, performance-sensitive utility work through JNI.
- **Fallback:** Rust helpers include a Java fallback so the app does not depend on native loading to preserve basic behavior.

### Rust core
- Rust crate: `native/rust-core`.
- JNI library name: `libdrezz_core.so`.
- Android ABIs: `armeabi-v7a` and `arm64-v8a`.
- Initial utility: batched FNV-1a 64-bit checksum exposed by `RustCore`.
- The checksum is non-cryptographic and is not suitable for authentication, signatures or security verification.
- GitHub Actions cross-compiles both Android ABIs with the Android NDK and Cargo NDK.

The Rust layer is intentionally introduced incrementally. Existing Python services are not rewritten just to move code into Rust; this avoids unnecessary JNI overhead, duplicated logic and regressions on lower-memory Android devices.

## Retained v0.8 features

### Chat
- Pinned **CHATGLOBAL** room at the top of the chat list.
- Persistent global chat history backed by SQLite.
- Private one-to-one conversations.
- Online user list and WebSocket message delivery.
- Host can join from the in-app WebView.
- Global and private file sharing with authenticated downloads.

### Drezz Bot Video Queue
- `/download URL` — request a standard-quality public video.
- `/downloadhd URL` — request the best available single-file video format.
- Queue-based background processing.
- Bot posts queued, progress, completed, and failed status in the originating room.
- Finished files are shared back into that global or private conversation.

**Download limitations:** only publicly accessible, non-DRM YouTube/TikTok URLs are accepted. The downloader does not use login cookies, account credentials, or access-control bypasses. Users must have permission to save and share the media. Format availability depends on the source; HD is not guaranteed. Downloads are limited to 500 MB per item and require an internet connection on the host phone.

### Host dashboard and administration
- Android host dashboard, network address, QR join code, uptime and storage metrics.
- Server terminal with approximately 0.9-second live refresh while the terminal tab is open.
- Admin commands are sent to the local server endpoint; arbitrary shell commands are not executed.
- Connection, chat, file and downloader events are logged.

### Storage and reliability
- SQLite WAL mode and persistent chat history.
- Bounded download queue and temporary-file cleanup.
- Downloader jobs waiting in the queue are cancelled when the server shuts down.
- Existing upload and file access checks are retained and global/private conversation access is validated.

## Commands

| Command | Description |
|---|---|
| `/download URL` | Queue a standard video download |
| `/downloadhd URL` | Queue the best available MP4 format |
| `/help` | Show supported admin commands in the host terminal |

Send download commands as chat messages in CHATGLOBAL or a private conversation. The bot replies in the same room.

## Build

GitHub Actions builds the Rust native libraries for both Android ABIs, runs Python unit tests, then assembles the APK.

- With the configured signing bundle: release APK artifact.
- Without release signing secrets: debug APK artifact.

A debug APK is for testing. Keep the same release signing key for future install-over updates.

## Known Beta Limitations
- Rust integration is being expanded incrementally; not every backend operation has moved to native code.
- Video extraction depends on YouTube/TikTok changing their public site formats; some URLs or formats may fail.
- HD depends on the source offering a compatible single-file video stream; no FFmpeg merge step is bundled.
- The terminal refreshes frequently but currently uses short-interval polling rather than a persistent terminal event socket.
- Host performance, simultaneous clients, download speed and storage capacity depend on the Android device and local network.
- This is a beta release; test chat, uploads, downloads, native library loading and server restart behavior before relying on it.

## License

MIT. See [LICENSE](LICENSE).

**Developer:** DrezzGG  
**Repository:** https://github.com/DrezzGG/Local-Server-Chat-
