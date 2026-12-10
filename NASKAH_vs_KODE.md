# Keselarasan naskah dan kode (v2)

Kolom "Perlu diubah di naskah" menunjukkan bagian teks yang harus ditulis ulang setelah run final.

| No | Topik | Naskah lama | Kode v1 | Kode v2 | Perlu diubah di naskah |
|---|---|---|---|---|---|
| 1 | Fungsi fitness | 0,40 NRMSE + 0,40 (1-NDCG) + 0,10 CP + 0,10 IP | 0,60 NRMSE + 0,40 (1-NDCG) + 0,001 rerata sigma | mode `manuscript` mengikuti naskah; mode `legacy` mereproduksi v1 | Definisikan CP dan IP persis seperti di `models.py` (lihat bagian Definisi) |
| 2 | Kromosom | pusat c dan log sigma | pusat via sigmoid, sigma via exp, dipotong 0,03 sampai 1,5 | sama dengan v1 | Tulis c = sigmoid(g1), sigma = clip(exp(g2), 0,03, 1,5) |
| 3 | Warm-start GA | GA dijalankan ulang dengan solusi awal dari periode sebelumnya | tidak ada warm-start | kebijakan `always_warm` dan `detector` memakai warm-start (separuh populasi) | Jelaskan: 1 individu salinan model lama, sisanya salinan dengan derau N(0; 0,10) |
| 4 | Deteksi drift | Ridge bila tanpa drift, GA bila antecedent perlu disesuaikan | tidak ada detektor, refit tiap periode | Page-Hinkley pada galat NRMSE model GA adaptif, bebas skala (delta 0,05; lambda 1,0) | Tambahkan Subbagian "Detektor drift" dengan rumus PH |
| 5 | Tabel 3 (konfigurasi) | N=500, populasi 40, 80 generasi | preset berbeda-beda | `config.json` hasil run menjadi satu-satunya sumber Tabel 3 | Ambil Tabel 3 dari `T1_konfigurasi.csv` |
| 6 | Baseline | SAW, WP, 3 varian ANFIS | sama | ditambah `Ridge-Linear (adaptive)` | Tambahkan ke Tabel 4 dan pembahasan |
| 7 | Waktu komputasi | dibandingkan antar model | tidak sebanding (statis hanya prediksi, adaptif fit+prediksi) | `fit_seconds` dan `predict_seconds` dicatat terpisah | Bandingkan total waktu latih per replikasi (T7), bukan "waktu inferensi" |
| 8 | Uji statistik | permutasi 2000 kali, p minimum seragam 0,0015 | Monte Carlo | uji permutasi tanda eksak (n <= 16), CI memakai distribusi t, Holm per skenario dan metrik | Laporkan selisih dengan CI, jumlah menang/seri/kalah; d_z hanya pelengkap |
| 9 | RecoveryTime | 110% pra-shift selama dua periode | tabel kosong untuk ANFIS | sama, ditambah kolom `degraded` dan penanganan tersensor | Laporkan n_degraded, n pulih, dan median hanya untuk yang pulih |
| 10 | Asal angka | tercampur dari dua run | - | satu folder hasil menghasilkan semua tabel (`src/tables.py`) | Jangan menyalin angka dari run lain |
| 11 | Tabel 2 (posisi literatur) | semua centang untuk "Penelitian ini" | - | - | Centang "Adaptive update" dan "GA" hanya sesuai fitur yang benar-benar dijalankan |

## Definisi yang dipakai di `models.py`

- NRMSE = RMSE / (maks y - min y) pada data validasi (20% baris terbaru dari jendela latih).
- CP = rerata atas semua fungsi keanggotaan dari (0,03 / sigma). Struktur aturan tetap (32 aturan), sehingga penalti ini menekan partisi sempit, bukan jumlah aturan.
- IP = (1 - rho) / 2, rho = korelasi Spearman antara prediksi kandidat dan prediksi model periode sebelumnya pada data validasi yang sama. IP = 0 pada pelatihan pertama.
- Page-Hinkley bebas skala: m_t = jumlah dari (e_i - rerata_i - delta * rerata_i); alarm bila m_t - min(m) > lambda * rerata_t setelah minimal 2 observasi; direset setelah alarm.

## Mereproduksi hasil v1

`python -m src.cli --preset legacy_v1 --out results\legacy_v1` memakai `always_cold` dan fitness `legacy`, tetapi hasilnya tidak identik bit-per-bit dengan v1 karena urutan pembangkitan angka acak pada populasi awal sama, sedangkan model baseline ketujuh (Ridge-Linear) ditambahkan.
