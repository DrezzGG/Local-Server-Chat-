Drezz Local Server-Chat

Aplikasi server chat lokal berbasis Android untuk komunikasi antarperangkat melalui jaringan Wi-Fi atau hotspot.

Drezz Local Server-Chat adalah proyek aplikasi Android yang memungkinkan sebuah smartphone menjadi server komunikasi lokal. Perangkat lain dapat bergabung dan mengakses ruang chat melalui browser tanpa perlu menginstal aplikasi tambahan.

Proyek ini dirancang agar ringan, praktis, dan dapat dijalankan langsung dari smartphone Android tanpa Termux atau komputer.

---

🎯 Tujuan Proyek

Tujuan utama Drezz Local Server-Chat adalah membangun sistem komunikasi lokal yang dapat dijalankan sepenuhnya melalui perangkat Android.

Beberapa tujuan pengembangannya:

- Mengubah smartphone Android menjadi server chat lokal.
- Memungkinkan beberapa perangkat terhubung melalui Wi-Fi atau hotspot yang sama.
- Memungkinkan pemilik server ikut berkomunikasi di dalam chat.
- Menyediakan komunikasi real-time.
- Menyimpan riwayat pesan agar tidak hilang ketika halaman dimuat ulang.
- Mendukung percakapan publik dan pribadi.
- Memungkinkan pengiriman serta pengunduhan file.
- Mempermudah pengguna bergabung melalui QR Code.
- Menyediakan sistem yang sederhana tanpa ketergantungan pada server cloud.

✨ Fitur dan Rencana Pengembangan

Fitur Tahap 1 — Fondasi Chat

- [x] Server Flask lokal.
- [x] WebSocket untuk komunikasi real-time.
- [x] Database SQLite untuk penyimpanan pesan.
- [x] Antarmuka chat berbasis HTML.
- [x] WebView agar host dapat ikut menggunakan chat.
- [x] Riwayat pesan.
- [x] Memuat pesan sebelumnya.
- [x] Validasi username.
- [ ] Pengujian menyeluruh pada perangkat Android.

Fitur Pengembangan Berikutnya

- [ ] Daftar pengguna online.
- [ ] Private chat antar pengguna.
- [ ] Pengiriman file.
- [ ] Pengunduhan file.
- [ ] QR Code untuk bergabung ke server.
- [ ] Informasi koneksi dan alamat server.
- [ ] Peningkatan tampilan antarmuka.
- [ ] Penanganan koneksi terputus dan reconnect.
- [ ] Peningkatan pengelolaan database dan penyimpanan.

Daftar ini merupakan target pengembangan, bukan klaim bahwa semua fitur sudah tersedia.

🏗️ Arsitektur Sistem

Drezz Local Server-Chat menggunakan pendekatan server-client lokal.

          ANDROID HOST
       Drezz Local Server-Chat
                |
         Android Foreground
              Service
                |
        Chaquopy + Python
                |
          Flask Server
                |
           WebSocket
                |
          SQLite Database
                |
       ---------------------
       |         |         |
     Client 1  Client 2  Client 3
       |         |         |
     Browser   Browser   Browser

Host menjalankan server dari aplikasi Android. Perangkat lain mengakses alamat IP lokal host melalui browser selama berada dalam jaringan yang sama.

Host juga dapat membuka halaman chat melalui WebView di dalam aplikasi.

🧰 Teknologi

Teknologi| Fungsi
Android Native| Aplikasi utama
Java| Integrasi Android
Python 3.11| Backend
Chaquopy| Menjalankan Python di Android
Flask| HTTP server
Flask-Sock| WebSocket
SQLite| Database pesan
HTML| Struktur antarmuka
CSS| Desain antarmuka
JavaScript| Interaksi chat
Gradle| Sistem build
GitHub Actions| Otomatisasi build APK

📱 Persyaratan

- Android 8.0 atau lebih baru.
- Perangkat Android dengan dukungan arsitektur yang dikonfigurasi dalam proyek.
- Wi-Fi atau hotspot untuk menghubungkan perangkat.
- Browser modern untuk perangkat client.

Performa dan jumlah koneksi yang dapat ditangani bergantung pada kemampuan perangkat host, RAM, penyimpanan, serta kualitas jaringan.

🚀 Cara Kerja

1. Pengguna membuka Drezz Local Server-Chat.
2. Pengguna menjalankan server.
3. Aplikasi menjalankan backend Python melalui Chaquopy.
4. Flask membuka layanan pada port lokal "8080".
5. Perangkat lain terhubung ke jaringan Wi-Fi atau hotspot yang sama.
6. Pengguna membuka alamat server melalui browser.
7. Komunikasi chat berlangsung melalui WebSocket.
8. Pesan disimpan menggunakan SQLite.

🔨 Build APK

Proyek menggunakan GitHub Actions untuk membangun APK tanpa harus menggunakan komputer pribadi.

Workflow build berada di:

".github/workflows/build-apk.yml"

Secara umum prosesnya:

1. Buka tab Actions pada repository.
2. Pilih workflow build.
3. Jalankan workflow.
4. Tunggu proses build selesai.
5. Unduh APK dari bagian Artifacts jika build berhasil.

Untuk pengujian awal, gunakan build debug. Signing permanen digunakan untuk menghasilkan APK release yang dapat diperbarui tanpa perlu menghapus instalasi sebelumnya, selama sertifikat signing tetap sama.

🔐 Privasi dan Keamanan

Drezz Local Server-Chat dirancang untuk penggunaan jaringan lokal.

Beberapa hal yang perlu diperhatikan:

- Server hanya boleh dijalankan ketika dibutuhkan.
- Pengguna harus memahami siapa saja yang dapat mengakses jaringan host.
- Jaringan lokal bukan jaminan enkripsi end-to-end.
- Jangan menganggap komunikasi sudah aman untuk data sensitif sebelum mekanisme keamanan tambahan diterapkan.
- Pengelolaan file dan validasi input perlu diperhatikan dalam pengembangan berikutnya.

📌 Batasan Proyek

- Koneksi client bergantung pada jaringan lokal.
- Server bergantung pada perangkat Android yang menjadi host.
- Server dapat berhenti jika aplikasi atau sistem Android menghentikan prosesnya.
- Kapasitas pesan dan file dibatasi oleh penyimpanan perangkat.
- Jumlah pengguna yang dapat terhubung bergantung pada sumber daya perangkat dan jaringan.
- Aplikasi tidak ditujukan sebagai pengganti layanan chat cloud berskala besar.

🗺️ Roadmap

Tahap| Fokus| Status
Tahap 1| Fondasi server dan chat publik| Dalam pengujian
Tahap 2| Online users dan private chat| Direncanakan
Tahap 3| File sharing| Direncanakan
Tahap 4| QR Code dan kemudahan koneksi| Direncanakan
Tahap 5| Penyempurnaan UI dan stabilitas| Direncanakan

📖 Prinsip Pengembangan

Pengembangan Drezz Local Server-Chat mengikuti beberapa prinsip:

1. Android First — aplikasi dirancang untuk dijalankan langsung di Android.
2. Local Network — komunikasi utama berlangsung melalui jaringan lokal.
3. No Termux Required — pengguna tidak perlu menjalankan perintah melalui Termux.
4. Lightweight — penggunaan sumber daya harus diperhatikan.
5. Persistent Storage — riwayat pesan perlu tersimpan secara lokal.
6. Modular Development — fitur dikembangkan secara bertahap tanpa merusak fondasi yang sudah ada.
7. Practical UI — antarmuka harus mudah digunakan oleh host maupun client.

👨‍💻 Repository

Project: Drezz Local Server-Chat
Developer: DrezzGG
Platform: Android
License: MIT

Repository:

https://github.com/DrezzGG/Local-Server-Chat-

📄 License

This project is licensed under the MIT License.

Lihat file "LICENSE" untuk informasi lebih lanjut.

---

Drezz Local Server-Chat — Your Android, Your Local Chat Server.
