# Rencana analisis — E1 bingkai ulang: keterbatasan waktu belajar, segmen hari dan jenis kelamin

**DIKUNCI: 17 Des 2026, sebelum analisis dijalankan** (aturan riset §1.7; commit ini adalah penguncian). Lembar Konsep
(Gate K) disetujui penulis 17 Des 2026 (hub `adiarthagriadhi/Article-Preparation`,
`articles/2026-tbd-adolescent-pa-study-time-gender/review/lembar-konsep.md`). Data sudah pernah dilihat; naskah akan
menulis "analysis plan fixed after data inspection, before re-analysis" dan tidak menyebut studi ini *preregistered*.
Perubahan sesudah penguncian hanya lewat commit baru yang menyebut alasan dan tanggal, dan dilaporkan di naskah.

## 1. Apa yang sudah dilihat sebelum rencana ini

Jujur dicatat supaya pembaca dapat menilai risiko analisis yang dipandu data:

- Seluruh dataset sudah dianalisis untuk naskah E1 sebelumnya. Yang sudah diketahui: rerata per item PAQ-A per wilayah
  (rural lebih rendah di "di sekolah selain PJOK" dan "malam"); prevalensi hambatan per wilayah dan jenis kelamin
  ("tidak ada waktu" 66,9% perempuan vs 45,8% laki-laki); kaitan hambatan dengan **skor total** PAQ-A ("tidak ada waktu"
  −0,07; 95% CI −0,12 s.d. −0,02); selisih jenis kelamin pada skor total (−0,25) tanpa interaksi wilayah.
- **Belum** dihitung: kaitan hambatan dengan **masing-masing segmen hari**, interaksi hambatan × segmen, interaksi jenis
  kelamin × segmen, dekomposisi selisih jenis kelamin, profil kelas laten aktivitas, pengelompokan aktivitas–pola makan.

## 2. Data

- Dataset publik ter-de-identifikasi E2 (Mendeley Data, doi:10.17632/f2mvjrf32w.1, `e2_dataset.csv`; n = 1.898;
  kamus `hasil/e2/e2_data_dictionary.csv`). Disimpan di `data/` (di-.gitignore); **tidak** di-commit ke GitHub mana pun.
- Nama variabel: paparan `barrier_no_time`; segmen `pa_school_outside_pe` (di sekolah), `pa_after_school`,
  `pa_evenings`, `pa_weekend` (luar sekolah); `sex` (boy/girl); `grade`; `area`; hambatan lain `barrier_no_facilities`,
  `barrier_illness_injury`, `barrier_dislike_sport`; aktivitas waktu luang `pa1_*` (10 jenis); makanan `ffq_*`.
- Analisis sensitivitas per sekolah (kode sekolah tidak ada di dataset publik) hanya dengan data lengkap penulis di repo
  riset, bila penulis menyediakannya.

## 3. Variabel

| Peran | Variabel | Pengodean |
|---|---|---|
| Paparan H1 | Hambatan "tidak ada waktu (belajar, les, PR)" | 1 = dicentang, 0 = tidak |
| Luaran H1/H2 | Item 3 di sekolah selain PJOK; item 4 sepulang sekolah; item 5 malam; item 6 akhir pekan | Skor 1–5 seperti di PAQ-A |
| Faktor segmen | Di sekolah (item 3) vs luar sekolah (item 4–6) | Dua tingkat; analisis sekunder per item |
| Paparan H2 | Jenis kelamin | Perempuan vs laki-laki |
| Kovariat | Kelas (7, 8, 9); wilayah (urban, suburban, rural) | Efek tetap |
| Sensitivitas | Hambatan lain (fasilitas, sakit/cedera, tidak suka olahraga) | 0/1 |

Item PJOK (item 2, frekuensi pelajaran) **tidak** dipakai sebagai segmen karena mengukur jadwal, bukan aktivitas.

## 4. Hipotesis dan estimand

**H1 (primer).** Selisih aktivitas antara siswa yang melaporkan dan tidak melaporkan "tidak ada waktu" lebih besar di
luar sekolah daripada di sekolah.
- Estimand utama: kontras interaksi = (selisih luar sekolah) − (selisih di sekolah), disesuaikan jenis kelamin, kelas,
  wilayah.
- Model: model campuran linear format panjang (empat segmen per siswa), efek tetap hambatan × segmen (di sekolah/luar
  sekolah) + kovariat, intersep acak siswa; galat baku robust.
- Batas efek terkecil yang bermakna (SESOI): **0,15 poin pada skala 1–5** (keputusan penulis 17 Des 2026; usulan Claude diterima). Alasan: sekitar
  0,15 SD item segmen (SD item 0,83–1,22 di data E1, `table2_paqc_items.csv`); dipakai juga sebagai batas uji ekuivalensi ±0,15.
- Kriteria: H1 didukung bila kontras interaksi < 0 dengan p < 0,05 (dua sisi) **dan** efek di sekolah ekuivalen dengan nol
  dalam ±SESOI (uji TOST, α = 0,05). Hasil lain dilaporkan apa adanya: (a) interaksi tidak bermakna; (b) interaksi
  bermakna tetapi efek di sekolah tidak ekuivalen nol (kaitan di kedua tempat).

**H2 (primer).** (a) Selisih perempuan–laki-laki lebih besar di luar sekolah daripada di sekolah (jenis kelamin × segmen,
model yang sama). (b) Koefisien jenis kelamin untuk segmen luar sekolah mengecil setelah hambatan "tidak ada waktu"
ditambahkan; besar pengecilan dilaporkan dengan CI bootstrap persentil (2.000 ulangan, seed dicatat), sebagai dekomposisi
statistik, **bukan** mediasi kausal.
**H2c (sekunder; ditambahkan atas keputusan penulis 17 Des 2026, diturunkan dari primer ke sekunder pada hari yang sama karena daya rendah, §8b).** Kaitan hambatan "tidak ada waktu" dengan aktivitas
**luar sekolah** berbeda antara laki-laki dan perempuan: interaksi hambatan × jenis kelamin dalam model campuran yang
dibatasi pada tiga segmen luar sekolah (item 4–6), disesuaikan kelas dan wilayah, intersep acak siswa. Dua sisi; besar
interaksi dibandingkan dengan SESOI 0,15 poin. Efek hambatan dilaporkan terpisah untuk laki-laki dan perempuan.

- Uji berganda primer (tiga uji: H1, H2a, H2b): Holm. H2c dilaporkan dengan estimasi, CI 95% dan p tanpa koreksi, berlabel sekunder, dengan pernyataan daya (§8b); hasil tidak bermakna tidak ditafsirkan sebagai tidak ada perbedaan.

**Penyajian hasil primer (keputusan penulis 17 Des 2026).** Hasil primer H1 dan H2 dilaporkan dalam dua lapis yang
sama-sama ditetapkan sekarang: (1) **keseluruhan** — model tanpa kovariat (hanya hambatan atau jenis kelamin, segmen dan
interaksinya); (2) **disesuaikan** — model yang sama dengan kovariat yang dikunci (jenis kelamin, kelas, wilayah; untuk
H2 tanpa jenis kelamin sebagai kovariat). Kriteria keputusan H1/H2 memakai model disesuaikan; bila kedua lapis tidak
sejalan, hasil ditulis sebagai bergantung pada model di Results dan Discussion (aturan riset §3 Gate 3).

## 5. Sensitivitas (dilaporkan semuanya, apa pun hasilnya)

1. Model ordinal kumulatif (logit) per item sebagai pengganti model linear.
2. Per item luar sekolah terpisah (sepulang sekolah, malam, akhir pekan), Holm dalam keluarga tiga item.
3. Menambah hambatan lain sebagai kovariat.
4. Mengeluarkan siswa yang mencentang keempat hambatan utama sekaligus (`barrier_no_time`, `barrier_no_facilities`,
   `barrier_illness_injury`, `barrier_dislike_sport` semuanya 1). (Item segmen 3–6 tidak memiliki centang ganda di
   dataset E2; centang ganda hanya ada pada item 1.)
5. Analisis per wilayah (apakah pola sama di ketiga wilayah); interaksi wilayah tidak diuji sebagai hipotesis.
6. Bila data lengkap penulis tersedia: intersep acak sekolah (dataset E2 tidak memuat kode sekolah).
7. Model H1/H2 dengan galat baku robust berklaster siswa (OLS format panjang) sebagai pengganti model campuran.

## 6. Analisis sekunder dan eksploratori (dilabeli demikian di Methods, Results, Abstract)

- **P3 (opsi A, sekunder):** analisis kelas laten 10 jenis aktivitas waktu luang (dikotomi ≥ 1–2 kali/minggu); 2–6
  kelas; pemilihan dengan BIC, entropi ≥ 0,7 dan ukuran kelas ≥ 5%; 50 titik awal acak, seed dicatat; hubungan kelas
  dengan jenis kelamin, hambatan, wilayah (pendekatan tiga langkah dengan koreksi galat klasifikasi). Tanpa uji hipotesis
  konfirmatori.
- **P4 (opsi C, eksploratori):** kelas laten pada indikator biner aktivitas (rerata segmen luar sekolah ≥ 3; ≥ 3 jenis
  aktivitas waktu luang ≥ 1–2 kali/minggu) dan makan (protein hewani ≥ 7×/minggu, minuman manis harian, buah-sayur
  ≥ 5 porsi/hari; definisi sama dengan analisis E1 sebelumnya di `kode/analysis.py`); 2–5 kelas, kriteria seperti P3;
  stabilitas dengan 200 bootstrap. FFQ 19 item belum divalidasi; hasil deskriptif saja.

## 7. Data hilang

Analisis kasus lengkap per model; jumlah yang dikeluarkan per variabel dilaporkan. Bila > 5% luaran H1 hilang:
sensitivitas dengan imputasi berganda (20 imputasi).

## 8. Perangkat lunak

Python, versi paket `requirements.txt` repo ini. Model campuran: `statsmodels` MixedLM (REML, intersep acak siswa);
ordinal: `statsmodels` OrderedModel (logit); TOST dengan CI 90% dari model disesuaikan; bootstrap H2b 2.000 ulangan
berstrata jenis kelamin, seed 20261217; kelas laten: model campuran Bernoulli dengan algoritme EM (implementasi dalam
`kode/`), 50 titik awal, seed 20261217; hubungan kelas dengan kovariat lewat kelas modal (keterbatasan: galat
klasifikasi tidak dikoreksi; dilaporkan bersama entropi). Kode baru: `kode/analisis_waktu_belajar.py`.

## 8b. Daya deteksi (dihitung 17 Des 2026 dari n dan prevalensi hambatan saja, tanpa melihat luaran segmen)

Pendekatan normal, dua kelompok hambatan (57,7% vs 42,3% dari 1.898), SD item 0,9–1,2 (rentang SD item PAQ-A di
`table2_paqc_items.csv`). Untuk perbandingan dalam-siswa (H1) SD selisih bergantung pada korelasi antar-segmen, yang
belum diketahui; baris SD 1,2 mendekati kasus korelasi ≈ 0,3.

| Kontras | α | Daya untuk SESOI 0,15 | Efek terkecil terdeteksi (daya 80%) |
|---|---|---|---|
| Selisih utama hambatan (H1, H2a) | 0,05 | 0,77–0,95 | 0,12–0,16 poin |
| Selisih utama, Holm terketat (0,0125) | 0,0125 | 0,58–0,86 | 0,14–0,19 poin |
| Interaksi hambatan × jenis kelamin (H2c) | 0,05 | 0,27–0,43 | 0,23–0,31 poin |
| Interaksi, Holm terketat | 0,0125 | 0,12–0,24 | 0,28–0,37 poin |

Kesimpulan: ukuran sampel cukup untuk selisih utama sebesar SESOI, tetapi **tidak** untuk interaksi H2c sebesar
SESOI. Keputusan penulis (17 Des 2026): H2c diturunkan menjadi **sekunder**.

## 9. Bila hipotesis tidak terbukti (keputusan penulis 17 Des 2026)

Kovariat (§3) dan sensitivitas (§5) di rencana ini adalah daftar lengkap yang ditetapkan sebelum analisis. Bila H1 atau
H2 tidak didukung, hasil itu dilaporkan sebagai hasil primer apa adanya. Variabel kontrol atau model tambahan yang
dipilih sesudah hasil terlihat hanya dilaporkan sebagai analisis eksploratori, diberi label demikian, dan tidak
menggantikan hasil primer di judul, abstrak, atau kesimpulan.

## 10. Yang tidak akan diklaim

Arah sebab (waktu belajar menyebabkan aktivitas rendah); menit aktivitas atau kepatuhan pada rekomendasi WHO;
perbedaan wilayah sebagai efek urbanisasi; hasil P3–P4 sebagai temuan utama.
