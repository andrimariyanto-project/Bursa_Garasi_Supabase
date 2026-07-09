# Setup Bursa Garasi — Render + Supabase (Gratis, Tanpa Kartu Kredit)

Arsitektur: app Flask jalan di **Render** (compute), data mobil & foto disimpan permanen di **Supabase** (database + storage). Domain `bursagarasi.web.id` diarahkan ke Render.

---

## BAGIAN 1 — Setup Supabase (storage permanen)

### 1. Buat project
1. Daftar di [supabase.com](https://supabase.com) pakai email (tanpa kartu kredit)
2. Klik **New Project** → kasih nama (misal `bursa-garasi`) → pilih region terdekat (Singapore) → set password database (simpan baik-baik) → **Create**
3. Tunggu ~2 menit sampai project siap

### 2. Buat tabel `cars`
1. Buka menu **SQL Editor** (sidebar kiri) → **New query**
2. Copy-paste isi file `supabase_schema.sql` yang aku sertakan → klik **Run**
3. Cek di menu **Table Editor**, tabel `cars` harus sudah muncul (kosong)

### 3. Buat storage bucket buat foto
1. Buka menu **Storage** (sidebar kiri) → **New bucket**
2. Nama bucket: `car-images`
3. **Public bucket** → aktifkan (biar foto bisa diakses langsung dari browser tanpa auth)
4. **Create bucket**

### 4. Ambil API keys
1. Buka menu **Project Settings** (ikon gear) → **API**
2. Catat dua nilai ini:
   - **Project URL** → contoh: `https://xxxxxxxxxxxx.supabase.co`
   - **service_role key** (bagian "Project API keys", yang **service_role**, BUKAN yang `anon public`) — key ini rahasia, jangan pernah taruh di frontend/browser

> ⚠️ Penting: pakai `service_role` key karena app ini yang melakukan insert/update/delete dari server. Jangan pernah expose key ini ke publik (misal jangan commit ke GitHub public repo tanpa `.gitignore`).

---

## BAGIAN 2 — Deploy ke Render

### 1. Push project ke GitHub
```bash
cd bursa-garasi
git init
git add .
git commit -m "Bursa Garasi - Supabase version"
git branch -M main
git remote add origin https://github.com/<username>/bursa-garasi.git
git push -u origin main
```
(Pastikan `.env` **tidak ikut ke-push** — sudah ada di `.gitignore`)

### 2. Buat Web Service di Render
1. Daftar di [render.com](https://render.com) (tanpa kartu kredit) → **New** → **Web Service**
2. Connect ke repo GitHub kamu (`bursa-garasi`)
3. Isi konfigurasi:
   - **Name**: `bursa-garasi`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: Free
4. Scroll ke **Environment Variables**, tambahkan:
   | Key | Value |
   |-----|-------|
   | `SUPABASE_URL` | (Project URL dari Supabase) |
   | `SUPABASE_KEY` | (service_role key dari Supabase) |
   | `SUPABASE_BUCKET` | `car-images` |
5. Klik **Create Web Service** → tunggu build selesai (~2-3 menit)
6. Cek URL sementara `https://bursa-garasi-xxxx.onrender.com` — pastikan tampil & bisa tambah data mobil

### 3. Pasang custom domain
1. Di dashboard service Render → tab **Settings** → **Custom Domains** → **Add Custom Domain**
2. Masukkan `bursagarasi.web.id` dan `www.bursagarasi.web.id`
3. Render kasih instruksi DNS. Biasanya:
   | Type  | Name | Value |
   |-------|------|-------|
   | CNAME | www  | (target dari Render, contoh: `bursa-garasi-xxxx.onrender.com`) |
   | A     | @    | (IP yang diberikan Render, biasanya `216.24.57.1`) |
4. Tambahkan record itu di panel DNS domain `.web.id` kamu
5. Tunggu propagasi DNS (bisa sampai beberapa jam) — Render otomatis pasang SSL/HTTPS begitu domain terverifikasi

---

## Catatan penting

- **Cold start**: free tier Render "tidur" setelah 15 menit gak ada traffic, request pertama setelah itu bakal lambat (~30-50 detik) buat bangunin lagi. Ini trade-off dari free tier, bukan bug.
- **750 jam/bulan gratis** — cukup buat 1 service jalan 24/7 (1 bulan ≈ 730 jam)
- Ganti kredensial admin default (`admin`/`bursa123`) di `templates/index.html` sebelum go-live
- Supabase free tier: 500 MB database + 1 GB storage — lebih dari cukup buat data mobil + ratusan foto
