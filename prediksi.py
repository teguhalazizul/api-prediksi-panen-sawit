"""
Logika prediksi hasil panen kelapa sawit.
Proyek Akhir: Teguh Al Azizul (2355301197) - Politeknik Caltex Riau

Memuat model .pkl hasil notebook PA_TEGUH_PREDIKSI_PANEN_PARWOTO.ipynb:
- model_prediksi_panen.pkl : Multiple Linear Regression (target: total panen per bulan)
- model_curah_hujan.pkl    : klimatologi curah hujan bulanan (CHIRPS, Petapahan Jaya)
- model_metadata.pkl       : fitur, metrik, curah hujan aktual & prakiraan, jadwal pupuk
"""
import math
import pickle
from datetime import date
from pathlib import Path

import pandas as pd

BASE = Path(__file__).parent


def _muat(nama):
    with open(BASE / nama, "rb") as f:
        return pickle.load(f)


MODEL = _muat("model_prediksi_panen.pkl")
MODEL_HUJAN = _muat("model_curah_hujan.pkl")      # pandas Series: bulan (1-12) -> mm
META = _muat("model_metadata.pkl")

FITUR = list(META["fitur_input"])
SESI_PER_BULAN = int(META["sesi_per_bulan"])
MAE_PER_SESI = float(META["mae_per_sesi_kg"])
BULAN_PUPUK = set(META["bulan_pupuk"])
HUJAN_AKTUAL = META["curah_hujan_aktual"]          # {"YYYY-MM": mm}
HUJAN_PRAKIRAAN = META["prakiraan_curah_hujan"]    # {"YYYY-MM": mm}


def _geser_bulan(tahun, bulan, n):
    idx = tahun * 12 + (bulan - 1) + n
    return idx // 12, idx % 12 + 1


def _curah_hujan_bulan(tahun, bulan):
    key = f"{tahun:04d}-{bulan:02d}"
    if key in HUJAN_AKTUAL:
        return float(HUJAN_AKTUAL[key]), "CHIRPS aktual"
    if key in HUJAN_PRAKIRAAN:
        return float(HUJAN_PRAKIRAAN[key]), f"prediksi {META['model_curah_hujan']['metode']}"
    return float(MODEL_HUJAN[bulan]), "rata-rata historis"


def status():
    m = META["metrik_evaluasi_bulanan"]
    return {
        "status": "ok",
        "model": META["nama_model"],
        "algoritma": "Multiple Linear Regression",
        "fitur": FITUR,
        "cara_pakai": META["cara_pakai"],
        "evaluasi_bulanan": {"MAE_uji_kg": m["MAE_uji"], "R2_uji": m["R2_uji"]},
        "mae_per_sesi_kg": MAE_PER_SESI,
        "curah_hujan_aktual_sampai": META["model_curah_hujan"]["data_aktual_sampai"],
        "tanggal_training": META["tanggal_training"],
    }


def isi_form(tgl: date):
    """Nilai bawaan form: curah hujan bulan panen, 3 bulan sebelumnya, dan status pupuk."""
    ch, sumber = _curah_hujan_bulan(tgl.year, tgl.month)
    th3, bl3 = _geser_bulan(tgl.year, tgl.month, -3)
    lag3, sumber_lag3 = _curah_hujan_bulan(th3, bl3)
    return {
        "tanggal": tgl.isoformat(),
        "curah_hujan": round(ch, 1),
        "sumber_curah_hujan": sumber,
        "hujan_lag3": round(lag3, 1),
        "bulan_hujan_lag3": f"{th3:04d}-{bl3:02d}",
        "sumber_hujan_lag3": sumber_lag3,
        "frekuensi_pupuk": int(tgl.month in BULAN_PUPUK),
    }


def prediksi(tgl: date, curah_hujan=None, hujan_lag3=None, frekuensi_pupuk=None):
    form = isi_form(tgl)
    if curah_hujan is not None:
        form["curah_hujan"], form["sumber_curah_hujan"] = curah_hujan, "diisi pengguna"
    if hujan_lag3 is not None:
        form["hujan_lag3"], form["sumber_hujan_lag3"] = hujan_lag3, "diisi pengguna"
    if frekuensi_pupuk is not None:
        form["frekuensi_pupuk"] = frekuensi_pupuk

    b = tgl.month
    nilai = {
        "curah_hujan": form["curah_hujan"],
        "hujan_lag3": form["hujan_lag3"],
        "frekuensi_pupuk": form["frekuensi_pupuk"],
        "sin_bulan": math.sin(2 * math.pi * b / 12),
        "cos_bulan": math.cos(2 * math.pi * b / 12),
        "bulan": b,
        "kuartal": (b - 1) // 3 + 1,
    }
    x = pd.DataFrame([{f: nilai[f] for f in FITUR}])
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
