"""Sistem Klasifikasi Kualitas Air (sisi User). Model dibuat di training.ipynb."""
import json
import math
import os
import sqlite3
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, g, redirect, render_template, request, session, url_for

from parameter import PARAMETER, STANDAR
from penjelasan import jalur_pohon, kontribusi_forest

BASE = Path(__file__).parent
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(24)
app.config["DATABASE"] = BASE / "kualitas_air.db"

INFO = json.loads((BASE / "model" / "info.json").read_text())
MODEL = {n: joblib.load(BASE / "model" / f"{n}.joblib") for n in ("decision_tree", "random_forest")}
NAMA = {"decision_tree": "Decision Tree", "random_forest": "Random Forest"}
KOLOM = [p["kolom"] for p in PARAMETER]          # urutan sama dengan saat training
KOLOM_DB = [k.lower() for k in KOLOM]

# Tabel mengikuti ERD (Gambar 3.4): data_air, model, hasil_klasifikasi
SKEMA = f"""
CREATE TABLE IF NOT EXISTS data_air (
    id_data INTEGER PRIMARY KEY, {", ".join(k + " REAL NOT NULL" for k in KOLOM_DB)},
    potability INTEGER);
CREATE TABLE IF NOT EXISTS model (
    id_model INTEGER PRIMARY KEY, nama_model TEXT, tanggal_training TEXT, metode TEXT,
    akurasi REAL, presisi REAL, recall REAL, f1_score REAL,
    UNIQUE (nama_model, tanggal_training));
CREATE TABLE IF NOT EXISTS hasil_klasifikasi (
    id_hasil INTEGER PRIMARY KEY,
    id_data INTEGER NOT NULL REFERENCES data_air(id_data),
    id_model INTEGER NOT NULL REFERENCES model(id_model),
    hasil_prediksi TEXT, tanggal_prediksi TEXT);
"""


def db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.executescript(SKEMA)
    return g.db


@app.teardown_appcontext
def tutup_db(_):
    if "db" in g:
        g.pop("db").close()


def id_model(nama):
    waktu, m = INFO["tanggal_training"], INFO["model"][nama]
    db().execute(
        "INSERT OR IGNORE INTO model (nama_model, tanggal_training, metode, akurasi, presisi, recall, f1_score)"
        " VALUES (?,?,?,?,?,?,?)",
        (nama, waktu, NAMA[nama], m["accuracy"], m["precision"], m["recall"], m["f1"]))
    return db().execute("SELECT id_model FROM model WHERE nama_model=? AND tanggal_training=?",
                        (nama, waktu)).fetchone()[0]


def validasi(form):
    """Kembalikan (nilai, kesalahan). Koma desimal diterima."""
    nilai, salah = {}, {}
    for p in PARAMETER:
        k = p["kolom"]
        teks = form.get(k, "").strip().replace(",", ".")
        if not teks:
            salah[k] = "Data belum lengkap: wajib diisi."
            continue
        try:
            x = float(teks)
        except ValueError:
            salah[k] = "Harus berupa angka."
            continue
        if not math.isfinite(x):
            salah[k] = "Harus berupa angka."
        elif x < 0:
            salah[k] = "Tidak boleh negatif."
        elif k == "ph" and x > 14:
            salah[k] = "pH harus di antara 0 dan 14."
        else:
            nilai[k] = x
    return nilai, salah


def halaman_input(isian, salah=None):
    return render_template("input.html", aktif="input", parameter=PARAMETER,
                           isian=isian, salah=salah or {})


@app.get("/")
def beranda():
    return halaman_input(session.get("isian", {}))


@app.get("/reset")
def reset():
    session.clear()
    return redirect(url_for("beranda"))


@app.post("/klasifikasi")
def klasifikasi():
    nilai, salah = validasi(request.form)
    if salah:
        return halaman_input(request.form, salah), 400

    X = pd.DataFrame([nilai], columns=KOLOM)
    prediksi = {n: int(m.predict(X)[0]) for n, m in MODEL.items()}

    with db():  # satu transaksi
        cur = db().execute(
            f"INSERT INTO data_air ({','.join(KOLOM_DB)}) VALUES ({','.join('?' * 9)})",
            [nilai[k] for k in KOLOM])
        id_data = cur.lastrowid
        for n, y in prediksi.items():
            db().execute(
                "INSERT INTO hasil_klasifikasi (id_data, id_model, hasil_prediksi, tanggal_prediksi)"
                " VALUES (?,?,?,?)",
                (id_data, id_model(n), "Layak Minum" if y else "Tidak Layak",
                 datetime.now().isoformat(timespec="seconds")))

    session["isian"] = {k: request.form[k].strip() for k in KOLOM}
    session["hasil"] = {"nilai": nilai, "prediksi": prediksi}
    return redirect(url_for("hasil"))


@app.get("/hasil")
def hasil():
    h = session.get("hasil")
    di_luar, alasan = [], None
    if h:
        X = pd.DataFrame([h["nilai"]], columns=KOLOM)
        label = {p["kolom"]: p["label"] for p in PARAMETER}
        persen, kontribusi = kontribusi_forest(MODEL["random_forest"], X, label)
        alasan = dict(aturan=jalur_pohon(MODEL["decision_tree"], X, label),
                      persen=persen, kontribusi=kontribusi[:4])
        for p in PARAMETER:
            bawah, atas = INFO["rentang"][p["kolom"]]
            if not bawah <= h["nilai"][p["kolom"]] <= atas:
                di_luar.append(f'{p["label"]} (data latih: {bawah:.2f} sampai {atas:.2f})')
    return render_template("hasil.html", aktif="hasil", h=h, parameter=PARAMETER,
                           nama=NAMA, di_luar=di_luar, alasan=alasan)


@app.get("/informasi")
def informasi():
    urut = sorted(INFO["importance"].items(), key=lambda x: -x[1])
    label = {p["kolom"]: p["nama_id"] for p in PARAMETER}
    penting = [(label[k], v, v / urut[0][1] * 100) for k, v in urut]
    return render_template("informasi.html", aktif="informasi", info=INFO, nama=NAMA,
                           penting=penting, standar=STANDAR,
                           dt=MODEL["decision_tree"], rf=MODEL["random_forest"])


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
