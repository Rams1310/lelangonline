# 🔨 Sistem Lelang Online Real-Time (Secure WebSocket)

Aplikasi lelang daring (*live auction*) berbasis jaringan yang dibangun menggunakan **Python (`asyncio` & `websockets`)** pada sisi server dan **HTML5/JavaScript Native** pada sisi klien. Seluruh jalur komunikasi diamankan menggunakan enkripsi **TLS/SSL (`wss://`)** dengan pertukaran data terstruktur berbasis **JSON**.

---

## ✨ Spesifikasi & Fitur Utama

1. **Arsitektur Client-Server:** Pemisahan peran antara Server pusat (pengelola *state* harga & validasi tawaran) dan Web Client (antarmuka interaktif pengguna).
2. **Concurrency / Multi-User (`asyncio`):** Server mampu melayani puluhan peserta lelang secara bersamaan tanpa *blocking* menggunakan pemrograman asinkron.
3. **Komunikasi Real-Time (WebSocket):** Pembaruan harga tertinggi, jumlah peserta aktif, dan riwayat tawaran langsung tersinkronisasi ke seluruh layar peserta dalam hitungan milidetik tanpa *reload* halaman.
4. **Keamanan Jaringan TLS/SSL (`wss://`):** Lalu lintas data dienkripsi menggunakan sertifikat digital X.509 (`cert.pem` dan `key.pem`).
5. **Pertukaran Data JSON:** Komunikasi dua arah menggunakan format objek JSON yang terstruktur dan mudah divalidasi.
6. **Validasi Penawaran Otomatis:** Server otomatis menolak nominal tawaran yang lebih rendah atau sama dengan harga tertinggi saat ini.

---

## 🏗️ Arsitektur Jaringan

```text
┌─────────────────────┐
│  Client 1 (Browser) │ ──┐
└─────────────────────┘   │
┌─────────────────────┐   │   Jalur Terenkripsi WSS (TLS/SSL)
│  Client 2 (Browser) │ ──┼───────────────────────────────────► ┌──────────────────────────────┐
└─────────────────────┘   │        Payload Format JSON          │   Python WebSocket Server    │
┌─────────────────────┐   │                                     │       (Port 8765 / Async)    │
│  Client N (Browser) │ ──┘                                     └──────────────┬───────────────┘
└─────────────────────┘                                                        │
                                                                               ▼
                                                                 ┌───────────────────────────┐
                                                                 │ • State Lelang Terpusat   │
                                                                 │ • Sertifikat SSL (.pem)   │
                                                                 └───────────────────────────┘
```

---

## 📁 Struktur Folder Proyek

```text
lelangonline/
├── generate_cert.py     # Skrip otomatis pembuat sertifikat SSL (cert.pem & key.pem)
├── lelang_server.py     # Program utama WebSocket Server terenkripsi (WSS)
├── lelang_client.html   # Antarmuka Web Client interaktif
├── requirements.txt     # Daftar pustaka Python yang dibutuhkan
├── .gitignore           # Daftar file sensitif/lokal yang dikecualikan dari Git
└── README.md            # Dokumentasi lengkap aplikasi
```

*(Catatan: File `cert.pem` dan `key.pem` tidak disertakan langsung di repositori demi keamanan private key, melainkan dibuat secara otomatis melalui `generate_cert.py`).*

---

## ⚙️ Prasyarat Sistem

- **Python 3.10 atau lebih baru** (Direkomendasikan Python 3.11+)
- **Web Browser Modern** (Google Chrome, Mozilla Firefox, atau Microsoft Edge)
- Jaringan Wi-Fi / LAN yang sama (jika diuji antar-perangkat)

---

## 🚀 Panduan Instalasi & Menjalankan Aplikasi

### 1. Unduh / Clone Repositori
```bash
git clone https://github.com/USERNAME_ANDA/NAMA_REPO_ANDA.git
cd NAMA_REPO_ANDA
```

### 2. Instal Pustaka Pendukung
Jalankan perintah berikut di terminal/CMD untuk menginstal `websockets` dan `cryptography`:
```bash
pip install -r requirements.txt
```

### 3. Buat Sertifikat Keamanan SSL/TLS
Jalankan skrip pembuat sertifikat satu kali sebelum menyalakan server:
```bash
python generate_cert.py
```
Perintah ini akan menghasilkan file `cert.pem` dan `key.pem` serta menampilkan alamat **IP LAN** komputer Anda.

### 4. Jalankan WebSocket Server
```bash
python lelang_server.py
```
Jika berhasil, terminal akan menampilkan informasi alamat akses lokal (`wss://localhost:8765`) dan alamat jaringan (`wss://<IP-LAN>:8765`).

### 5. Buka Web Client & Hubungkan
1. Klik ganda file **`lelang_client.html`** untuk membukanya di browser.
2. **Izin Sertifikat Self-Signed (Wajib dilakukan 1 kali):**  
   Karena sertifikat SSL dibuat secara mandiri (*self-signed*), klik tautan peringatan kuning (**`di sini`**) pada halaman web untuk membuka `https://localhost:8765`, lalu pilih **Advanced / Tingkat Lanjut $\rightarrow$ Proceed / Terima Risiko dan Lanjutkan**. Tutup tab peringatan tersebut.
3. Kembali ke tab **Sistem Lelang Real-Time**, isi **Nama Anda**, lalu klik tombol **Hubungkan**.
4. Status di pojok kanan atas akan berubah hijau menjadi **`🔒 WSS TERENKRIPSI`**.

---

## 💻 Pengujian Multi-Perangkat (Jaringan Lokal / Wi-Fi)

1. Pastikan perangkat Server dan perangkat Client terhubung ke **jaringan Wi-Fi/Hotspot yang sama**.
2. Jalankan `python generate_cert.py` dan `python lelang_server.py` di perangkat Server, lalu catat **IP LAN** yang tampil di terminal (contoh: `192.168.30.244`).
3. Salin file `lelang_client.html` ke perangkat Client dan buka di browser.
4. Ganti kolom `localhost` dengan IP Server (`192.168.30.244`), masukkan nama peserta, izinkan sertifikat SSL melalui tautan peringatan kuning satu kali, lalu klik **Hubungkan**.

---

## 📦 Dokumentasi Format Payload JSON

### 1. Pesan dari Client ke Server
- **Bergabung ke Ruang Lelang (`join`):**
  ```json
  {
    "type": "join",
    "username": "Ramadhan"
  }
  ```
- **Mengajukan Penawaran (`bid`):**
  ```json
  {
    "type": "bid",
    "amount": 12500000
  }
  ```
- **Reset Data Lelang (`reset`):**
  ```json
  {
    "type": "reset"
  }
  ```

### 2. Pesan Broadcast dari Server ke Client
- **Pembaruan Status Lelang (`state_update`):**
  ```json
  {
    "type": "state_update",
    "data": {
      "item": "MacBook Pro M3 16GB/512GB (Unit Lelang)",
      "highest_bid": 12500000,
      "highest_bidder": "Ramadhan",
      "total_bids": 2
    },
    "online_users": 3,
    "log": "[13:05:12] Ramadhan mengajukan tawaran Rp 12,500,000"
  }
  ```
- **Notifikasi Sistem (`system`) & Validasi Error (`error`):**
  ```json
  {
    "type": "error",
    "message": "Tawaran ditolak! Harus lebih tinggi dari Rp 12,500,000"
  }
  ```

---

## 🛠️ Pemecahan Masalah (Troubleshooting)

- **Status tetap `TERPUTUS` saat klik Hubungkan:** Pastikan terminal yang menjalankan `python lelang_server.py` masih aktif dan Anda sudah menyetujui sertifikat *self-signed* melalui browser.
- **Gagal terhubung dari perangkat lain via Wi-Fi:** Periksa **Windows Defender Firewall** pada komputer Server dan izinkan akses jaringan (*Private Network*) untuk aplikasi Python.