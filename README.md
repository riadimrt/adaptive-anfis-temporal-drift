# Adaptive GA-ANFIS, paket kode final (v2)

Isi paket
- `src/` : kode (config, data, models, drift, engine, stats, experiments, ablation, tables, real_cli, wdi_fetch)
- `tests/test_core.py` : 9 uji otomatis (tanpa kebocoran masa depan, determinisme, statistik, panel WDI, jalur data nyata)
- `NASKAH_vs_KODE.md` : daftar bagian naskah yang harus diselaraskan dengan kode
- `*.bat` : jalan pintas Windows
- `app.py` dan GUI lama tetap dapat dipakai (antarmuka `run_experiment`, `demo_json`, `ExperimentConfig` dipertahankan)

## 1. Pemasangan (Windows)

1. Pasang Python 3.10 atau lebih baru.
2. Ekstrak folder ini, klik dua kali `setup_windows.bat`. Skrip membuat `.venv`, memasang paket, lalu menjalankan 9 uji. Semua uji harus `OK`.

Tanpa .bat: `python -m venv .venv`, `.venv\Scripts\activate`, `pip install -r requirements.txt`, `python -m unittest tests.test_core`.

## 2. Studi sintetik (satu run, satu sumber angka)

```
python -m src.cli --preset research --out results\research_run
python -m src.tables --results results\research_run --out article_tables\research_run --decimal-comma
```

Atau klik `run_research_windows.bat`. Preset `research`: 300 alternatif, 20 periode, 10 replikasi, populasi 30, 40 generasi, kebijakan `detector`, fitness `manuscript`. Preset lain: `demo` (cepat) dan `legacy_v1` (perilaku v1 untuk pembanding). Semua parameter dapat ditimpa: `--reps --entities --periods --population --generations --policy --fitness --scenarios`.

Keluaran di `results\research_run`: `metrics_long.csv`, `trace.csv`, `aggregate.csv`, `comparisons.csv` (selisih, CI t, p eksak, Holm, menang/seri/kalah), `adaptation_gain.csv`, `recovery_summary.csv`, `recovery_by_rep.csv`, `config.json`, `manifest.json`.
Keluaran `article_tables\research_run`: `T1_konfigurasi` sampai `T7_biaya_komputasi` (CSV, desimal koma bila `--decimal-comma`, plus `tables.md`). Seluruh tabel artikel harus diambil dari folder ini saja.

Grafik: `figure_temporal_trace.py` yang lama tetap bekerja karena format `trace.csv` sama (`python figure_temporal_trace.py results\research_run\trace.csv`).

## 3. Ablation

```
python -m src.ablation --out results\ablation --reps 5 --entities 200 --periods 12
```

Membandingkan enam varian kebijakan adaptasi dan fitness pada aliran data yang sama, dengan Adaptive ANFIS (tanpa GA) sebagai acuan. Keluaran: `ablation_summary.csv`, `ablation_vs_adaptive_anfis.csv`.

## 4. Studi data nyata (satu studi kasus)

### 4a. Panel World Bank WDI (otomatis, tanpa registrasi)

```
python -m src.wdi_fetch --start 2000 --end 2022 --out data\wdi_panel.csv
python -m src.real_cli --csv data\wdi_panel.csv --out results\real_wdi --cost-cols c3 --shift-time 2019
```

atau `run_wdi_windows.bat`. Rancangan: entitas = negara (agregat dibuang), c1 log PDB per kapita PPP, c2 harapan hidup, c3 pengangguran (kriteria cost), c4 perdagangan % PDB, c5 pengguna internet; target = pertumbuhan PDB per kapita tahun berikutnya. Guncangan COVID-19 jatuh pada baris tahun 2019 (target 2020) dan 2020 (target 2021), sehingga `--shift-time 2019` dipakai untuk RecoveryTime. Pilihan itu harus ditetapkan sebelum melihat hasil dan ditulis di naskah.

Skrip pengambil data diuji dengan data tiruan; pemanggilan API langsung belum dapat diuji dari lingkungan saya karena api.worldbank.org diblokir di sana. Bila ada kode indikator yang berubah atau tidak tersedia, ubah kamus `INDICATORS` di `src/wdi_fetch.py`. Simpan berkas `data\wdi_panel_datacard.json` yang dihasilkan (tanggal akses dan kode indikator) sebagai bukti provenance.

### 4b. Data BPS atau data Bapak sendiri

Format CSV (lihat `data\TEMPLATE_data_nyata.csv`): `entity_id,time,c1,c2,c3,c4,c5,target_score`. Tepat lima kriteria. Baris dengan nilai kosong dibuang otomatis. Jalankan: `run_real_windows.bat data\data_saya.csv c3 2020` (argumen kedua: kolom cost, ketiga: tahun shift; keduanya opsional).

Aturan rancangan yang perlu dipatuhi supaya hasilnya sah:
- Target tidak boleh dihitung dari kelima kriteria (jika target = rumus kriteria, hasilnya tautologi).
- Target periode t boleh baru diketahui setelah periode t. Jika target adalah hasil tahun berikutnya, geser satu tahun seperti pada `wdi_fetch.py`.
- Normalisasi min-max hanya dari jendela latih (otomatis), kriteria cost dibalik dengan `--cost-cols`.
- `top_k` jangan lebih dari sekitar 15% jumlah entitas (default data nyata: 15; ubah dengan `--top-k`).

Keluaran `results\real_wdi`: `real_aggregate.csv`, `real_comparisons.csv` (Wilcoxon berpasangan dan CI moving-block bootstrap antarperiode, Holm), `real_trace.csv`, `real_recovery.csv`, `config.json`, `manifest.json`. Karena hanya ada satu panel, inferensinya eksploratori: sebutkan hal ini di naskah. Model tambahan `Persistence` (target periode lalu entitas yang sama) dimasukkan sebagai pembanding naif yang wajib dikalahkan.

## 5. Keputusan desain yang perlu ditulis di naskah

Lihat `NASKAH_vs_KODE.md` (definisi fitness, penalti, detektor Page-Hinkley, kebijakan adaptasi).

## 6. Estimasi waktu

Diukur di lingkungan saya (2 inti CPU): preset `research` (kebijakan `detector`) selesai dalam sekitar 4 menit (237 detik) untuk 4 skenario x 10 replikasi. Kebijakan `always_warm` atau `always_cold` menjalankan GA pada setiap periode sehingga jauh lebih lama (pada ablation ukuran kecil, total waktu latih sekitar 15 kali lipat). Preset `legacy_v1` (500 alternatif, populasi 40, 80 generasi, GA tiap periode) belum saya ukur; perkirakan beberapa jam.

## 7. Hasil run saya (pembanding silang)

Folder `results_saya_research_run` pada paket hasil berisi keluaran run preset `research` dari lingkungan saya. Dengan seed yang sama, run di komputer Bapak seharusnya memberi angka yang sama kecuali kolom waktu (detik); selisih kecil di angka terakhir dapat muncul karena perbedaan pustaka numerik.
