# API Prediksi Panen Sawit

API untuk aplikasi Android Keranjang Pintar (Proyek Akhir, Politeknik Caltex Riau).
Memuat model Multiple Linear Regression (`model_prediksi_panen.pkl`, data panen 2018–2026, fitur: rata-rata panen 12 bulan terakhir, curah hujan, musim puncak) dan model curah hujan bulanan,
hasil notebook `PA_TEGUH_PREDIKSI_PANEN_PARWOTO.ipynb`. Dibuat dengan Flask, di-deploy di PythonAnywhere.

| Endpoint | Fungsi |
|---|---|
| `GET /` | Status & info model |
| `GET /curah-hujan?tanggal=2027-07-15` | Isi otomatis form: curah hujan, rata-rata panen 12 bulan terakhir, musim puncak |
| `GET /prediksi?tanggal=2027-07-15` | Prediksi panen per sesi (± rentang) dan total bulan |

Parameter opsional `/prediksi`: `curah_hujan` (mm, 0–2000), `rata_panen_12bln` (kg, 0–20000), `musim_puncak` (0/1),
dipakai bila petani mengubah isian form. Input tidak valid dijawab kode 422 dengan pesan `error`.

## File
- `flask_app.py` — endpoint API (Flask)
- `prediksi.py` — logika prediksi & pengisian curah hujan
- `model_prediksi_panen.pkl`, `model_curah_hujan.pkl`, `model_metadata.pkl` — model dari notebook
- `requirements.txt` — versi library (scikit-learn 1.6.1 wajib sama dengan saat training)

## Memperbarui model
1. Jalankan ulang notebook, salin 3 file `.pkl` terbaru ke folder ini, lalu `git commit` dan `git push`.
2. Di PythonAnywhere: buka Bash console, `cd api-prediksi-panen-sawit && git pull`, lalu klik **Reload** di tab Web.

## Menjalankan di laptop
```
pip install -r requirements.txt
python flask_app.py
```
Buka http://127.0.0.1:5000/prediksi?tanggal=2027-07-15
