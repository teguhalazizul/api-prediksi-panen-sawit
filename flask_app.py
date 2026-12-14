"""
API Prediksi Panen Sawit (Flask) - untuk PythonAnywhere.

Endpoint:
  GET /                                   status & info model
  GET /curah-hujan?tanggal=YYYY-MM-DD     isi otomatis form (curah hujan, rata-rata panen 12 bulan, musim puncak)
  GET /prediksi?tanggal=YYYY-MM-DD        prediksi panen per sesi & total bulan
      parameter opsional: curah_hujan (mm, 0-2000), rata_panen_12bln (kg, 0-20000), musim_puncak (0/1)
"""
from datetime import date

from flask import Flask, jsonify, request

import prediksi as P

app = Flask(__name__)
app.json.ensure_ascii = False
app.json.sort_keys = False


class InputSalah(Exception):
    pass


@app.errorhandler(InputSalah)
def _input_salah(e):
    return jsonify({"error": str(e)}), 422


def _tanggal():
    teks = request.args.get("tanggal")
    if not teks:
        raise InputSalah("Parameter 'tanggal' wajib diisi (format YYYY-MM-DD).")
    try:
        return date.fromisoformat(teks)
    except ValueError:
        raise InputSalah(f"Tanggal '{teks}' tidak valid. Gunakan format YYYY-MM-DD.")


def _angka(nama, minimum, maksimum, tipe=float):
    teks = request.args.get(nama)
    if teks in (None, ""):
        return None
    try:
        v = tipe(teks)
    except ValueError:
        raise InputSalah(f"Parameter '{nama}' harus berupa angka.")
    if not (minimum <= v <= maksimum):
        raise InputSalah(f"Parameter '{nama}' harus antara {minimum} dan {maksimum}.")
    return v


@app.get("/")
def status():
    return jsonify(P.status())


@app.get("/curah-hujan")
def curah_hujan():
    return jsonify(P.isi_form(_tanggal()))


@app.get("/prediksi")
def prediksi():
    return jsonify(P.prediksi(
        _tanggal(),
        curah_hujan=_angka("curah_hujan", 0, 2000),
        rata_panen_12bln=_angka("rata_panen_12bln", 0, 20000),
        musim_puncak=_angka("musim_puncak", 0, 1, int),
    ))


if __name__ == "__main__":
    app.run(debug=True)
