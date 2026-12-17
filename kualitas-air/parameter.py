def _p(kolom, label, satuan, nama_id, petunjuk=None, contoh=""):
    return dict(kolom=kolom, label=label, satuan=satuan, nama_id=nama_id,
                petunjuk=petunjuk or satuan, contoh=contoh)

# Urutan harus sama dengan kolom dataset
PARAMETER = [
    _p("ph", "pH Air", "pH", "Derajat Keasaman (pH)", "0 - 14", "7.20"),
    _p("Hardness", "Hardness", "mg/L", "Kesadahan (Hardness)", contoh="196.3"),
    _p("Solids", "Solids (TDS)", "ppm", "Zat Padat Terlarut (Solids / TDS)", contoh="14250.0"),
    _p("Chloramines", "Chloramines", "ppm", "Kloramina (Chloramines)", contoh="3.85"),
    _p("Sulfate", "Sulfate", "mg/L", "Sulfat (Sulfate)", contoh="230.4"),
    _p("Conductivity", "Conductivity", "µS/cm", "Daya Hantar Listrik (Conductivity)", contoh="420.5"),
    _p("Organic_carbon", "Organic Carbon", "ppm", "Karbon Organik (TOC)", contoh="8.42"),
    _p("Trihalomethanes", "Trihalomethanes", "µg/L", "Trihalometana (THMs)", contoh="54.2"),
    _p("Turbidity", "Turbidity", "NTU", "Kekeruhan (Turbidity)", contoh="2.85"),
]

# (parameter, satuan, batas, kategori, rujukan)
# Hanya informasi pendukung; tidak dipakai oleh model.
STANDAR = [
    ("Derajat Keasaman (pH)", "pH Unit", "6.5 - 8.5", "Fisiko-Kimia", "Permenkes No. 2/2023"),
    ("Kesadahan Total (Hardness)", "mg/L (CaCO₃)", "Maks. 500", "Kimia Anorganik", "Permenkes No. 492/2010"),
    ("Zat Padat Terlarut (TDS)", "mg/L", "< 300", "Fisik & Mineral", "Permenkes No. 2/2023"),
    ("Kloramina (Chloramines)", "mg/L", "Maks. 3", "Disinfektan", "WHO (monokloramin)"),
    ("Sulfat (SO₄²⁻)", "mg/L", "Maks. 250", "Kimia Anorganik", "Permenkes No. 492/2010"),
    ("Daya Hantar Listrik", "µS/cm", "-", "Fisik", "Belum ditetapkan di sini"),
    ("Karbon Organik Total (TOC)", "mg/L", "-", "Organik", "Belum ditetapkan di sini"),
    ("Trihalometana (THMs)", "µg/L", "Maks. 80", "Produk Sampingan", "US EPA (total THM)"),
    ("Kekeruhan (Turbidity)", "NTU", "< 3", "Fisik Visual", "Permenkes No. 2/2023"),
]
