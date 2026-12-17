# Sistem Klasifikasi Kualitas Air (Decision Tree & Random Forest)

## Cara menjalankan (Python 3.11 atau lebih baru)
    python -m venv venv
    venv\Scripts\activate          (Windows)   |   source venv/bin/activate   (Mac/Linux)
    pip install -r requirements.txt
    python app.py
Buka http://127.0.0.1:5000

## Melatih ulang model (Pengelola Sistem)
    jupyter notebook training.ipynb      lalu Run All (tuning memakan waktu beberapa menit), kemudian jalankan ulang app.py

## Pengujian
    pytest

## Struktur
- training.ipynb : dataset, preprocessing, hyperparameter tuning, training, evaluasi, simpan joblib
- model/         : model .joblib dan info.json (metrik)
- app.py         : aplikasi Flask; parameter.py : label input dan tabel standar
- penjelasan.py : alasan prediksi tiap model
- templates/, static/ : antarmuka
- data/          : water_potability.csv
- kualitas_air.db: dibuat otomatis (data_air, model, hasil_klasifikasi)

Hanya muat file .joblib buatan sendiri, karena file joblib dapat menjalankan kode.

Dataset: salinan dari github.com/MainakRepositor/Datasets. Jumlah baris, missing value, dan
distribusi kelas cocok dengan BAB III. Sebaiknya unduh ulang dari Kaggle untuk sitasi resmi.
