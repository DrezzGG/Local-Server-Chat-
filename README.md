# Drezz Local Server-Chat

**Version:** 0.8.0 Beta  
**Platform:** Android 8.0+ (API 26+)  
**Application ID:** `com.drezz.localserverchat`  
**Architectures:** `armeabi-v7a`, `arm64-v8a`

Drezz Local Server-Chat turns an Android phone into a local-network chat server. Devices on the same Wi-Fi or hotspot can join from a browser; the host can manage the server and join the chat from the Android app.

## v0.8.0 Beta — Big Update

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

## Architecture

- **Android / Java:** host application, foreground service, dashboard and WebView.
- **Chaquopy / Python 3.11:** embedded backend runtime.
- **Flask + Flask-Sock:** HTTP routes and WebSocket chat.
- **SQLite:** user, conversation, message and file metadata.
- **yt-dlp:** optional public video extraction and download worker.
- **GitHub Actions:** automated backend tests and APK builds.

## Build

Open **Actions → Build Drezz Local Server Chat** and run the workflow, or push to `release/**`. The workflow runs Python unit tests before Gradle assembles the APK.

- With the configured signing bundle: release APK artifact.
- Without release signing secrets: debug APK artifact.

A debug APK is for testing. Keep the same release signing key for future install-over updates.

## Known Beta Limitations

- Video extraction depends on YouTube/TikTok changing their public site formats; some URLs or formats may fail.
- HD depends on the source offering a compatible single-file video stream; no FFmpeg merge step is bundled.
- The terminal refreshes frequently but currently uses short-interval polling rather than a persistent terminal event socket.
- Host performance, simultaneous clients, download speed and storage capacity depend on the Android device and local network.
- This is a beta release; test chat, uploads, downloads and server restart behavior before relying on it.

## License

MIT. See [LICENSE](LICENSE).

**Developer:** DrezzGG  
**Repository:** https://github.com/DrezzGG/Local-Server-Chat-
