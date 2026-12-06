# TURNAMEN — Lane 3 (Meguri): pabrik kandidat Undervisited Radar

Slug: `u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4` · $500 · gratis
Serah: 6 Des 2026, rolling flow (selesai sebelum 11:00 WIB).
Semua skor dari CHECKER RESMI via harness Hana (`harness.py`), 13 contoh dev
(ex1 bar 1,0; p01–p12 bar 0,4). Determinisme = 2× byte-identik per contoh.
Wall = maks wall per contoh (cap 2000 ms, flag >1000 ms: tidak ada satu pun).

## Tabel turnamen (varian × agregat)

mean12 = rata-rata skor p01–p12; pass = lulus bar 0,4; len = panjang list
rata-rata; wall = maks ms; det = deterministik 2×. Kolom minggu memakai
p05 sebagai QUIET (versi p05 sebagai NORMAL ada di §3 — kesimpulan sama).

| var | desain singkat | mean12 | pass | ex1 | len | wall | det | quiet | normal | viral | none |
|-----|------------------|-------:|-----:|----:|----:|-----:|:---:|------:|-------:|------:|-----:|
| v01 | A-rank + gate + k 4/6/10 | 0,3628 | 4/12 | 1,0 | 4,69 | 59,1 | ✓ | 0,0420 | 0,1279 | 0,3099 | 1,0 |
| v02 | B-rank + gate + k 4/6/10 | 0,3551 | 3/12 | 1,0 | 4,69 | 49,1 | ✓ | 0,0000 | 0,1459 | 0,3230 | 1,0 |
| v03 | C-rank + gate + k 4/6/10 | 0,3525 | 3/12 | 1,0 | 4,69 | 68,2 | ✓ | 0,0420 | 0,1279 | 0,2686 | 1,0 |
| v04 | E-rank + gate + k 4/6/10 | 0,3411 | 3/12 | 1,0 | 4,69 | 58,8 | ✓ | 0,0000 | 0,1459 | 0,2673 | 1,0 |
| v05 | F-rank + gate + k 4/6/10 | 0,3511 | 3/12 | 1,0 | 4,69 | 46,3 | ✓ | 0,0000 | 0,1555 | 0,3007 | 1,0 |
| v06 | D-rank + gate + k 4/6/10 | 0,3755 | 3/12 | 1,0 | 4,69 | 49,9 | ✓ | 0,0908 | 0,1279 | 0,2956 | 1,0 |
| v07 | B-rank + gate + k PENDEK 3/5/10 | 0,3551 | 3/12 | 1,0 | 4,23 | 67,9 | ✓ | 0,0000 | 0,1459 | 0,3230 | 1,0 |
| v08 | B-rank + gate + k PANJANG 6/8/10 | 0,3726 | 3/12 | 1,0 | 5,62 | 43,3 | ✓ | 0,0585 | 0,1343 | 0,3230 | 1,0 |
| v09 | B-rank, TANPA gate, k 10 (ablasi) | 0,1308 | 0/12 | 1,0 | 9,31 | 52,4 | ✓ | 0,0750 | 0,1500 | 0,3230 | 0,0 |
| v10 | B-rank + gate, spike PENALTI (bukan drop) | 0,3498 | 3/12 | 1,0 | 4,69 | 51,6 | ✓ | 0,0000 | 0,1459 | 0,3018 | 1,0 |
| v11 | B-rank + days, gate, k 4/6/10 | 0,3816 | 5/12 | 1,0 | 4,69 | 50,2 | ✓ | 0,0420 | 0,1555 | 0,3666 | 1,0 |
| v12 | B-rank + dead filter, gate, k 4/6/10 | 0,3615 | 3/12 | 1,0 | 4,69 | 52,5 | ✓ | 0,0420 | 0,1459 | 0,2927 | 1,0 |
| v13 | two-track pct, gate, k 4/6/10 | 0,3344 | 4/12 | 1,0 | 4,69 | 53,6 | ✓ | 0,0420 | 0,0532 | 0,2461 | 1,0 |
| v14 | two-track + fav/sess↑ + days, gate, k 4/6/10 | 0,4146 | 4/12 | 1,0 | 4,69 | 46,2 | ✓ | 0,1302 | 0,1775 | 0,3665 | 1,0 |
| v15 | two-track v13, gate, k PENDEK 3/5/10 | 0,3204 | 4/12 | 1,0 | 4,23 | 69,2 | ✓ | 0,0000 | 0,0532 | 0,2461 | 1,0 |
| v16 | two-track v13, gate, k PANJANG 6/8/10 | 0,3630 | 4/12 | 1,0 | 5,62 | 53,0 | ✓ | 0,1087 | 0,0911 | 0,2461 | 1,0 |
| v17 | two-track v13, TANPA gate, k 10 (ablasi) | 0,1076 | 1/12 | 1,0 | 9,31 | 53,0 | ✓ | 0,0985 | 0,0793 | 0,2461 | 0,0 |
| v18 | two-track v13 + peak_iso soft +0,25 (thr 3,0), gate, k 4/6/10 | 0,4684 | 5/12 | 1,0 | 4,69 | 44,6 | ✓ | 0,2607 | 0,1942 | 0,3965 | 1,0 |
| v19 | two-track v14 + peak soft +0,25 (thr 3,0), gate, k 4/6/10 | 0,4806 | 6/12 | 1,0 | 4,69 | 61,3 | ✓ | 0,2294 | 0,1930 | 0,4880 | 1,0 |
| v20 | two-track v14 + peak soft +0,25 (thr 3,0), gate, k PANJANG 6/8/10 | 0,4836 | 6/12 | 1,0 | 5,62 | 57,2 | ✓ | 0,2287 | 0,2120 | 0,4880 | 1,0 |
| v21 | two-track v14 + peak soft +0,50 (thr 3,0), gate, k 4/6/10 | 0,4806 | 6/12 | 1,0 | 4,69 | 47,8 | ✓ | 0,2294 | 0,1930 | 0,4880 | 1,0 |
| v22 | two-track v14 + peak soft +0,25 (thr 2,0), gate, k 4/6/10 | 0,4941 | 7/12 | 1,0 | 4,69 | 66,2 | ✓ | 0,2234 | 0,2036 | 0,5427 | 1,0 |
| v23 | two-track v14 + peak soft +0,25 (thr 2,0), gate, k PANJANG 6/8/10 | 0,4978 | 7/12 | 1,0 | 5,62 | 47,8 | ✓ | 0,2048 | 0,2630 | 0,5427 | 1,0 |
| v24 | two-track v14 + peak soft +0,25 (thr 1,5), gate, k 4/6/10 | 0,4757 | 6/12 | 1,0 | 4,69 | 109,8 | ✓ | 0,2234 | 0,1982 | 0,4728 | 1,0 |
| **v25** | **two-track v14 + peak soft +0,25 (thr 2,5), gate, k 4/6/10** | **0,5017** | **7/12** | **1,0** | **4,69** | **52,5** | ✓ | **0,2563** | **0,1930** | **0,5362** | **1,0** |
| baseline A (Hana) | rank-sum growth+fav+sess, tanpa gate | 0,1201 | 1/12 | 1,0 | 9,31 | 199,5 | ✓ | 0,0792 | 0,0914 | 0,3099 | 0,0 |
| baseline B (Hana) | list kosong selalu | 0,2500 | 3/12 | 0,0 | 0,00 | 71,1 | ✓ | 0,0000 | 0,0000 | 0,0000 | 1,0 |

Skor per contoh (top-3 + pembanding):

| case | v25 | v23 | v11 | v18 | v14 | v01 | A |
|------|----:|----:|----:|----:|----:|----:|----:|
| ex1 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 |
| p01 | 0,0000 | 0,1078 | 0,1681 | 0,1681 | 0,0000 | 0,0000 | 0,0694 |
| p02 | 0,1681 | 0,0000 | 0,0000 | 0,1952 | 0,0000 | 0,0000 | 0,0734 |
| p03 | 0,5585 | 0,4539 | 0,0000 | 0,4415 | 0,3904 | 0,1681 | 0,0948 |
| p04 | 0,1303 | 0,2108 | 0,0000 | 0,1171 | 0,1303 | 0,0000 | 0,0000 |
| p05 | 0,2987 | 0,2574 | 0,0000 | 0,2381 | 0,1303 | 0,0000 | 0,0694 |
| p06 | 0,2558 | 0,3152 | 0,3109 | 0,2713 | 0,2247 | 0,2558 | 0,2048 |
| p07 | 0,4233 | 0,4427 | 0,4346 | 0,3597 | 0,2122 | 0,2462 | 0,2462 |
| p08 | 0,6333 | 0,6333 | 0,2330 | 0,5685 | 0,5442 | 0,1884 | 0,1884 |
| p09 | 0,5520 | 0,5520 | 0,4323 | 0,2614 | 0,3430 | 0,4951 | 0,4951 |
| p10 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 0,0000 |
| p11 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 0,0000 |
| p12 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 0,0000 |

## TOP-3 (dengan alasan juri — bukan cuma skor)

### #1 — v25 (repo `main.py` saat ini)
- Definisi persis: eligible visits < 25.000; gerbang minggu mati
  (platform g3 < 1,08 DAN g77 < 0,07 → list kosong); panjang list ikut
  minggu (quiet g3 < 1,28 → 4; normal g3 < 1,48 → 6; viral → 10);
  ranking dua jalur (percentile-merge): jalur BARU (first3 == 0,
  rilis di dalam jendela) rank-sum 2·need + 1·l3 + 2·favshare + 2·session;
  jalur MATANG (first3 > 0) rank-sum 2·g77 + 2·need + 1·favshare +
  1·session + 1·(muda = −days_since_release); spike klasik yang sudah
  padam (peak > 3× median hari lain DAN last3 < 50% peak) DIBUANG;
  isolated peak (peak day > 2,5× median tetangga langsung) didorong
  +0,25 percentile (bukan dibuang — segelintir breakout asli juga
  isolated peak).
- Angka: mean 0,5017 · 7/12 lulus (p03, p07, p08, p09, p10, p11, p12) ·
  viral 3/3 (0,5362) · none 3/3 (1,0) · quiet 1/4 (0,2563) · normal 0/2
  (0,1930) · ex1 1,0 · wall maks 52,5 ms (cap 2000 ms, margin ~38×) ·
  deterministik 2× byte-identik · 340-game sintetis: 44–47 ms.
- Alasan pilih: skor tertinggi DAN ambang peak 2,5 duduk di tengah
  plateau (thr 2,0 → 0,4941; 2,5 → 0,5017; 3,0 → 0,4806; 1,5 →
  0,4757) — paling tahan terhadap geseran ambang di data tersembunyi.
  Satu-satunya varian yang lulus 3/3 viral dan tetap 3/3 none.

### #2 — v23 (kembaran v25, list lebih panjang)
- Definisi persis: sama dengan v25 kecuali peak_iso thr 2,0 dan
  panjang list quiet/normal/viral = 6/8/10.
- Angka: mean 0,4978 · 7/12 lulus (kasus sama dengan v25) · viral 3/3
  (0,5427) · none 3/3 · quiet 1/4 (0,2048) · normal 0/2 (0,2630) ·
  ex1 1,0 · wall maks 47,8 ms · deterministik.
- Alasan pilih: selisih mean dengan v25 hanya 0,004 (noise pada 12
  contoh) — pasangan ini menguji SATU variabel saja (panjang list).
  List lebih panjang menangkap breakout di peringkat 5–6 pada minggu
  quiet (p01: 0,1078 vs 0,0000 v25) dan normal lebih kuat (0,2630 vs
  0,1930); di final ada 6 minggu viral (11–18 breakout) yang
  menghargai list penuh. Bila validasi Yuko menunjukkan list pendek
  terlalu berisiko di minggu viral, v23 adalah penggantinya.

### #3 — v11 (fallback satu jalur, tanpa mesin dua jalur/peak)
- Definisi persis: rank-sum SATU jalur 2·g77 + 2·need + 1·favshare +
  1·session + 1·(muda); spike klasik dibuang; gerbang minggu mati
  sama; panjang list 4/6/10. TANPA two-track, TANPA peak_iso.
- Angka: mean 0,3816 · 5/12 lulus (p07, p09, p10, p11, p12) · viral
  2/3 (0,3666) · none 3/3 · ex1 1,0 · wall maks 50,2 ms · deterministik.
- Alasan pilih: cadangan struktural — bila validasi Yuko menemukan
  mesin two-track/peak_iso rapuh pada kasus adversarial (mis. minggu
  dengan sedikit game baru, atau peak_iso salah sasaran), v11 adalah
  desain paling sederhana yang tetap lulus 5/12. Skornya memang lebih
  rendah, tapi ia tidak bergantung pada satu pun asumsi tambahan.

Alternatif nyaris seri (bukan top-3, tapi tersedia): v22 (0,4941; 7/12;
thr 2,0, k 4/6/10), v20 (0,4836; 6/12; k panjang, thr 3,0), v19/v21
(0,4806; 6/12; thr 3,0).

## Yang ditemukan (jujur)

1. **Gerbang minggu mati adalah tuas terbesar.** Ablasi tanpa gate:
   v09 0,1308 (0/12) dan v17 0,1076 (1/12) vs 0,35–0,50 dengan gate.
   Gate (g3 < 1,08 DAN g77 < 0,07) lulus 3/3 none di SEMUA varian
   bergate, tanpa pernah menembak minggu breakout (minggu breakout
   terlemah di dev: g3 1,138 / g77 0,088 — p06 g77 0,088 adalah yang
   paling dekat dengan batas).
2. **Banjir first3==0 adalah penyebab baseline A lemah.** 38–52 game
   eligible per snapshot punya Σ hari 1–3 = 0; growth mereka astronomis
   dan menguasai puncak ranking. Tapi 23 dari 68 breakout JUGA first3==0
   — membuang mereka semua salah. Two-track percentile-merge menaikkan
   median peringkat breakout dari ~21–30 ke ~12,5–16,5 dan top-10 dari
   17–19/68 ke 27–28/62.
3. **Isolated peak (soft penalty) adalah tuas kedua terbesar.**
   v13 → v18 (tambah peak_iso +0,25): 0,3344 → 0,4684. Puncak yang
   terisolasi menandai artefak spike akhir jendela (contoh p01 g93847:
   ~130/hari lalu 4180, 2391 di 2 hari terakhir — bukan breakout).
   Sebagai HARD drop ia membunuh 6/68 breakout, jadi dipakai sebagai
   penalti lunak; thr 1,5 terlalu agresif (0,4757), plateau 2,0–3,0.
4. **Minggu quiet + normal tetap zona lemah SEMUA varian.**
   Quiet terbaik 0,2607 (v18); v25 quiet 0,2563 (1/4), normal 0/2.
   p04 gagal di semua 25 varian (terbaik 0,2108) — breakout-nya
   termasuk game growth 0,96 ("datar lalu naik", rules: tidak
   terdeteksi dari snapshot). Di final ada 6 minggu quiet + 3 normal
   dari 15 minggu breakout — di sinilah hadiah ditentukan, dan di
   sinilah semua desain kita masih di bawah bar 0,4 kecuali p03.
5. **Panjang list: k pendek vs panjang hampir seri.** k 3/5/10 vs
   4/6/10 vs 6/8/10 berbeda ≤0,02 mean pada ranking yang sama; yang
   membedakan adalah ranking-nya, bukan k-nya. v15 (k pendek) justru
   terburuk di keluarganya (0,3204) karena memotong breakout di
   peringkat 5–6 pada minggu quiet.
6. **p05 ambigu tidak mengubah kesimpulan.** Agregat p05 sebagai
   quiet vs normal: v25 quiet 0,2563/0,2422, normal 0,1930/0,2283,
   viral dan none identik. Tidak ada varian yang lulus p05.

## Repo entry (status)

- `~/workspace/makefun/undervisited-radar-meguri/repo/main.py` = desain
  v25, ditulis segar di sesi terekam ini (bukan salinan file varian).
  Diverifikasi ulang dengan harness: skor per contoh IDENTIK dengan
  v25 (mean 0,5017, 7/12, ex1 1,0, deterministik, wall maks 54,9 ms).
- `makefun init` sudah jalan sebagai command pertama: anchor
  `8b31ebf0ca161d40d7c5680435cf3cd21c275fab` round 34570994; LICENSE MIT
  (commit a57f6f2). Belum ada commit lain di repo.
- Recording `01a248a5-82cb-770b-b575-e9e81091fccf` MASIH JALAN (tidak
  di-seal — itu urusan lane 5/lead). TIDAK ADA submit dari lane ini.
- Akses harness Hana (lane 2, SEALED): repo
  https://github.com/adeqaila/makefun-undervisited-radar-harness
  @ commit 740ff703 — `harness.py`, `features.py`, `baseline_a.py`,
  `baseline_b.py`, `INVENTORY.md`, `SESSION.md`, `README.md`,
  `radar-spec-lane1.md`. Varian + laporan JSON turnamen tersimpan di
  `~/workspace/makefun/undervisited-radar-meguri/variants/` dan
  `results/` (bukan di repo entry).
