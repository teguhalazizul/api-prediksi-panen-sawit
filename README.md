# API Prediksi Panen Sawit

API untuk aplikasi Android Keranjang Pintar (Proyek Akhir, Politeknik Caltex Riau).
Memuat model Multiple Linear Regression (`model_prediksi_panen.pkl`) dan model curah hujan bulanan,
hasil notebook `PA_TEGUH_PREDIKSI_PANEN_PARWOTO.ipynb`. Di-deploy di Render (Docker).

| Endpoint | Fungsi |
|---|---|
| `GET /` | Status & info model |
| `GET /curah-hujan?tanggal=2027-07-15` | Isi otomatis form: curah hujan & status pupuk |
| `GET /prediksi?tanggal=2027-07-15` | Prediksi panen per sesi (± rentang) dan total bulan |

Parameter opsional `/prediksi`: `curah_hujan`, `hujan_lag3`, `frekuensi_pupuk` (bila petani mengubah isian form).
Dokumentasi interaktif: `/docs`.

## Memperbarui model
1. Jalankan ulang notebook, lalu salin 3 file `.pkl` terbaru ke folder ini.
2. `git commit` dan `git push` — Render otomatis men-deploy ulang.

## Menjalankan di laptop
```
pip install -r requirements.txt
uvicorn app:app --reload
```
