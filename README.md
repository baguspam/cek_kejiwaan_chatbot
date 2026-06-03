# Chatbot Kejiwaan

Aplikasi screening awal emosi negatif berbasis cerita pasien. **Bukan pengganti diagnosis dokter, psikolog, atau psikiater.**

## Stack

- Backend: FastAPI, PostgreSQL, Redis, SQLAlchemy, Alembic
- Frontend: Vue 3 + Vite
- Infra: Docker Compose

## Quick Start

```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# opsional: isi GEMINI_API_KEY di backend/.env untuk fase LLM
docker compose up --build
```

Akses:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

## Endpoint Utama

- `GET /api/v1/health` cek API, PostgreSQL, Redis
- `GET /api/v1/emotions` daftar master emosi
- `POST /api/v1/emotions/analyze` analisis cerita pasien
- `GET /api/v1/patients` daftar pasien
- `POST /api/v1/patients` tambah pasien

Contoh payload analisis:

```json
{
  "text": "Saya merasa sedih, kecewa, dan takut gagal.",
  "duration_seconds": 60,
  "patient_id": null,
  "input_method": "text"
}
```

## Catatan Koreksi

- `backend/scripts/seed_emotions.py` sudah disesuaikan dengan model saat ini: `Emotion.label`, bukan `Emotion.name`.
- Import database seeder sudah menjadi `app.core.database.SessionLocal`.
- Import `EmotionKeyword` sudah dari `app.models.emotion_keyword`.
- Model `LlmResult` yang sebelumnya terpotong sudah diperbaiki.
- Folder endpoint sudah memakai `__init__.py`, bukan `__init__py`.
- Ditambahkan service scoring keyword dan API analisis teks.
- Ditambahkan frontend Vue 3 untuk input pasien, input cerita, dan visualisasi hasil emosi.

## Status Pengembangan

- [x] Foundation backend
- [x] Database models + migration + seed
- [x] Patient API sederhana
- [x] Emotion scoring engine berbasis keyword
- [x] Frontend Vue 3 awal
- [ ] Integrasi Gemini / LangChain untuk ringkasan klinis
- [ ] Login dan role user
- [ ] Riwayat sesi detail
- [ ] Voice recording + speech-to-text

## Update Login & Dashboard

Frontend sekarang memiliki:

- Login pasien memakai email dan password
- Registrasi pasien dengan email, nama pasien, no. KTP, tanggal lahir, jenis kelamin, usia otomatis, dan password
- Halaman home/dashboard seperti mockup dengan kartu Pasien Aktif, Riwayat Pasien, Diagnosa, dan Total Pasien
- API base URL otomatis mengikuti host/IP browser, misalnya `http://10.36.15.130:5173` akan memanggil `http://10.36.15.130:8000/api/v1`

Endpoint baru:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`

Jika database sudah pernah jalan sebelum update ini, jalankan ulang:

```bash
docker compose down
docker compose up --build
```

Jika migration bermasalah karena data development lama, reset volume database:

```bash
docker compose down -v
docker compose up --build
```
