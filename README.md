# 🚗 Bursa Garasi — Setup Guide

## Struktur Folder

```
bursa-garasi/
├── app.py               ← Server Flask (jalankan ini)
├── requirements.txt     ← Dependensi Python
├── data/
│   └── cars.json        ← Data mobil (otomatis tersimpan)
├── static/
│   └── uploads/         ← Foto mobil yang diupload
└── templates/
    └── index.html       ← Halaman web utama
```

## Cara Menjalankan

### 1. Install dependensi
```bash
pip install -r requirements.txt
```

### 2. Jalankan server
```bash
python app.py
```

### 3. Buka browser
```
http://localhost:5000
```

---

## Akses via Tunnel (Cloudflare / Ngrok)

### Cloudflare Tunnel
```bash
cloudflared tunnel --url http://localhost:5000
```

### Ngrok
```bash
ngrok http 5000
```

---

## Login Admin

| Field    | Value       |
|----------|-------------|
| Username | `admin`     |
| Password | `bursa123`  |

> Untuk mengubah kredensial, edit variabel `CREDS` di dalam `templates/index.html`.

---

## API Endpoints

| Method | URL              | Keterangan            |
|--------|------------------|-----------------------|
| GET    | `/api/cars`      | Ambil semua data      |
| POST   | `/api/cars`      | Tambah kendaraan baru |
| PUT    | `/api/cars/<id>` | Update kendaraan      |
| DELETE | `/api/cars/<id>` | Hapus kendaraan       |

---

## Catatan
- Data disimpan permanen di `data/cars.json`
- Foto diupload ke `static/uploads/` secara otomatis
- Server berjalan di semua interface (`0.0.0.0`) agar bisa diakses via tunnel
