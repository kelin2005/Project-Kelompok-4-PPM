"""Black box testing sesuai Tabel skenario pengujian sistem."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from app import app  # noqa: E402

VALID = dict(ph="7.2", Hardness="196.3", Solids="14250", Chloramines="3.85", Sulfate="230.4",
             Conductivity="420.5", Organic_carbon="8.42", Trihalomethanes="54.2", Turbidity="2.85")


@pytest.fixture
def klien(tmp_path):
    app.config.update(TESTING=True, DATABASE=tmp_path / "uji.db")
    return app.test_client()


def test_input_valid_diproses_dan_ditampilkan(klien):
    r = klien.post("/klasifikasi", data=VALID, follow_redirects=True)
    teks = r.get_data(as_text=True)
    assert r.status_code == 200
    for bagian in ("HASIL KLASIFIKASI AKHIR", "Decision Tree", "Random Forest"):
        assert bagian in teks


@pytest.mark.parametrize("isi, pesan", [
    ("", "Data belum lengkap"), ("abc", "Harus berupa angka"), ("nan", "Harus berupa angka"),
    ("-1", "Tidak boleh negatif"), ("15", "di antara 0 dan 14")])
def test_input_salah_ditolak(klien, isi, pesan):
    r = klien.post("/klasifikasi", data={**VALID, "ph": isi})
    assert r.status_code == 400 and pesan in r.get_data(as_text=True)


@pytest.mark.parametrize("url", ["/", "/hasil", "/informasi"])
def test_halaman_terbuka(klien, url):
    assert klien.get(url).status_code == 200
