"""
Logika prediksi hasil panen kelapa sawit.
Proyek Akhir: Teguh Al Azizul (2355301197) - Politeknik Caltex Riau

Memuat model .pkl hasil notebook PA_TEGUH_PREDIKSI_PANEN_PARWOTO.ipynb (data 2018-2026):
- model_prediksi_panen.pkl : Multiple Linear Regression (target: total panen per bulan)
    fitur: rata_panen_12bln, curah_hujan, musim_puncak
- model_curah_hujan.pkl    : rata-rata historis curah hujan per bulan (cadangan); prakiraan SARIMA ada di metadata
- model_metadata.pkl       : fitur, metrik, curah hujan aktual & prakiraan, riwayat panen bulanan
"""
import pickle
from datetime import date
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent


def _muat(nama):
    with open(BASE / nama, "rb") as f:
        return pickle.load(f)


MODEL = _muat("model_prediksi_panen.pkl")
MODEL_HUJAN = _muat("model_curah_hujan.pkl")      # pandas Series: bulan (1-12) -> mm (rata-rata historis)
META = _muat("model_metadata.pkl")

FITUR = list(META["fitur_input"])
SESI_PER_BULAN = int(META["sesi_per_bulan"])
MAE_PER_SESI = float(META["mae_per_sesi_kg"])
BULAN_PUNCAK = set(META["bulan_puncak"])
HUJAN_AKTUAL = META["curah_hujan_aktual"]          # {"YYYY-MM": mm}
HUJAN_PRAKIRAAN = META["prakiraan_curah_hujan"]    # {"YYYY-MM": mm}
RIWAYAT = META["riwayat_panen_bulanan"]            # {"YYYY-MM": total kg}


def _kunci(tahun, bulan):
    return f"{tahun:04d}-{bulan:02d}"


def _curah_hujan_bulan(tahun, bulan):
    key = _kunci(tahun, bulan)
    if key in HUJAN_AKTUAL:
        return float(HUJAN_AKTUAL[key]), "CHIRPS aktual"
    if key in HUJAN_PRAKIRAAN:
        return float(HUJAN_PRAKIRAAN[key]), f"prediksi {META['model_curah_hujan']['metode']}"
    return float(MODEL_HUJAN[bulan]), "rata-rata historis"


def _rata_panen_12bln(tahun, bulan):
    """Rata-rata total panen bulanan pada 12 bulan tercatat terakhir sebelum bulan panen."""
    batas = _kunci(tahun, bulan)
    sebelum = sorted(k for k in RIWAYAT if k < batas)[-12:]
    if not sebelum:
        sebelum = sorted(RIWAYAT)[:12]
    nilai = sum(RIWAYAT[k] for k in sebelum) / len(sebelum)
    return nilai, f"{sebelum[0]} s/d {sebelum[-1]}"


def status():
    m = META["metrik_evaluasi_bulanan"]
    return {
        "status": "ok",
        "model": META["nama_model"],
        "algoritma": "Multiple Linear Regression",
        "fitur": FITUR,
        "cara_pakai": META["cara_pakai"],
        "evaluasi_bulanan": {"MAE_uji_kg": m["MAE"], "R2_uji": m["R2"], "MAPE_uji_persen": m["MAPE"]},
        "mae_per_sesi_kg": MAE_PER_SESI,
        "curah_hujan_aktual_sampai": META["model_curah_hujan"]["data_aktual_sampai"],
        "riwayat_panen_sampai": max(RIWAYAT),
        "tanggal_training": META["tanggal_training"],
    }


def isi_form(tgl: date):
    """Nilai bawaan form: curah hujan bulan panen, rata-rata panen 12 bulan terakhir, musim puncak."""
    ch, sumber = _curah_hujan_bulan(tgl.year, tgl.month)
    r12, rentang = _rata_panen_12bln(tgl.year, tgl.month)
    return {
        "tanggal": tgl.isoformat(),
        "curah_hujan": round(ch, 1),
        "sumber_curah_hujan": sumber,
        "rata_panen_12bln": round(r12, 1),
        "periode_rata_panen": rentang,
        "musim_puncak": int(tgl.month in BULAN_PUNCAK),
    }


def prediksi(tgl: date, curah_hujan=None, rata_panen_12bln=None, musim_puncak=None):
    form = isi_form(tgl)
    if curah_hujan is not None:
        form["curah_hujan"], form["sumber_curah_hujan"] = curah_hujan, "diisi pengguna"
    if rata_panen_12bln is not None:
        form["rata_panen_12bln"], form["periode_rata_panen"] = rata_panen_12bln, "diisi pengguna"
    if musim_puncak is not None:
        form["musim_puncak"] = musim_puncak

    x = pd.DataFrame([{f: form[f] for f in FITUR}])
    total_bulan = max(0.0, float(MODEL.predict(x)[0]))
    per_sesi = total_bulan / SESI_PER_BULAN
    return {
        **form,
        "prediksi_per_sesi_kg": round(per_sesi, 1),
        "rentang_kg": round(MAE_PER_SESI),
        "batas_bawah_kg": round(max(0.0, per_sesi - MAE_PER_SESI), 1),
        "batas_atas_kg": round(per_sesi + MAE_PER_SESI, 1),
        "prediksi_total_bulan_kg": round(total_bulan, 1),
        "sesi_per_bulan": SESI_PER_BULAN,
    }
