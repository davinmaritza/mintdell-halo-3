# CHANGELOG: MintDell Halo 3

File ini dibuat 2026-12-18 untuk memenuhi TODO Fase 5 ("Ulangi eval setiap run, catat di CHANGELOG"). Hasil run sebelumnya sudah tercatat di `docs/TODO.md` dan diringkas ulang di bawah.

## 2026-12-19 - Run-006 (RL-1): 15 contoh tertarget, eval 89/180

- Akar masalah dari 11 kegagalan code run-002: 4 tugas butuh file eksternal (dataset tidak punya contoh `open()`/`sys.argv`), 2 `Counter` tanpa import, 4 bug logika/edge, 1 kata kunci prompt. Ditutup dengan 15 contoh code baru di `seed_dataset.py` (semua kode diverifikasi sandbox).
- Dataset 3.015 baris (code 1.065); build 0 dibuang, validator 0 pelanggaran.
- Kaggle `02-train-qlora-kaggle` v14 COMPLETE: 189 step = 1 epoch, loss 1,840 -> 0,178, 4.538 dtk (183,2 token/dtk), VRAM 2,66 GB; adapter `davinmaritza/halo3-run006-adapter` (7 berkas).
- Eval `04-eval-run006-kaggle` v2 COMPLETE: **89/180** (run-002/003 92/180, baseline 35/180). Per domain: analyst 2/30, antihalu 16/20, chat 25/30, code **27/40 = 67,5%**, design 4/30, science 15/30 (`logs/eval-run006.json`).
- Kesimpulan: hipotesis data tertarget TIDAK menaikkan skor code (29 -> 27, dalam derau); gate RL-1 tetap MERAH. Tidak ada siklus ulang dengan hipotesis yang sama; opsi berikutnya (oversample code, epoch/LoRA lain, atau v1 pra-rilis) menunggu keputusan dj.
- Catatan: label di kernel eval masih `run-005`/`run005` di sebagian teks (penggantian string hanya mencakup bentuk ber-strip); adapter yang dimuat terverifikasi `halo3-run006-adapter`, jadi murni penamaan.


## 2026-12-18 — Fase 7 artefak rilis lokal + README running (pra-rilis)

- `release/MODEL_CARD.md` diperbarui dari angka nyata run-002 (eval 92/180, PF-05, laptop Fase 6); `LICENSE` (Apache-2.0) dan `NOTICE` (atribusi Qwen, pernyataan modifikasi, bukan alat medis) ditambahkan. Status tetap pra-rilis: RL-1 (Code 72,5% < syarat ≥90%) dan RL-5 (PF-02 laptop warm 3,91 < 4,0 tok/dtk) merah, nama "Halo 3" belum aman untuk publik — upload Hugging Face ditahan.
- `release/Modelfile` FROM diperbaiki ke nama file rilis `halo3-run002-q4_k_m.gguf`; README kini punya bagian "Running the model (pre-release)": tabel Q4/Q5/Q3 + sha256 terverifikasi, langkah Ollama, catatan llama.cpp. Langkah Ollama diuji di VM (21:22 WIB): `ollama create` dari Modelfile rilis berhasil, generate contoh non-kosong; model uji dihapus setelahnya. Tidak ada test di laptop.
- Hash dataset tercatat: run-002 1.648 baris `69ca32be39401de236179537781e3faf4b6f32541b187f94521a52131f0dd303`; 3.000 baris `8f596150a95eee3592bcbfef195fa4e617bf4d51dcfc27ce8d55a5e0b310fe00` (dihitung ulang 2026-12-18, cocok).

## 2026-12-18 — PF-05 Q5_K_M selesai di VM (Fase 6)

- Suite Code 40 tugas di VM via Ollama (bukan laptop), parameter identik: temperatur 0,2, seed 3407, maks. 1.024 token.
- Hasil Q5_K_M **26/40 = 0,650** (lost 5 vs fp16: `code-001`, `code-002`, `code-005`, `code-014`, `code-033`; gained 2: `code-016`, `code-030`); penurunan −0,075 dari fp16 29/40 = 0,725 (`logs/eval-run002.json`).
- Tabel PF-05 lengkap: fp16 29/40, Q3_K_M 28/40 = 0,700, Q5_K_M 26/40 = 0,650, Q4_K_M 25/40 = 0,625. Urutan tidak monotonik terhadap bit-width — satu kali jalan per varian pada 40 tugas, selisihnya di dalam derau sampel; keputusan 8 GB tetap Q3_K_M (lihat entri PF-05 di bawah).
- Berkas: `logs/eval-pf05-q5k_m.json` sha256 `d405e741fe8d729cc14f026a6be2d3ad4f71a2a93ecedb32574332e5cb44f020`.

## 2026-12-18 — PF-05 kualitas quantize di VM (Fase 6)

- Suite Code 40 tugas di VM Halo-3 via Ollama (bukan laptop), parameter identik eval fp16 run-002: temperatur 0,2, seed 3407, maks. 1.024 token.
- Hasil: fp16 29/40 = 0,725 (`logs/eval-run002.json`); Q4_K_M **25/40 = 0,625** (lost 6: `code-001`, `code-002`, `code-005`, `code-010`, `code-014`, `code-033`; gained 2: `code-026`, `code-030`); Q3_K_M **28/40 = 0,700** (lost 3: `code-001`, `code-010`, `code-014`; gained 2: `code-023`, `code-030`).
- Inkonsistensi Q3 > Q4 = varians satu kali jalan (sampling + runtime CPU VM vs GPU Kaggle) sekurang-kurangnya sebesar efek quantize; penurunan dicatat apa adanya, bukan bukti Q3 lebih baik.
- Keputusan 8 GB (TODO item PF-04/PF-05): cukup dengan Q3_K_M konteks 2048 (cap 8 GiB swap 0 lolos, kualitas turun 0,025 dari fp16); tidak perlu varian Lite — dengan catatan simulasi VM, bukan laptop fisik 8 GB.
- Berkas: `logs/eval-pf05-q4k_m.json` sha256 `477a14d03861e0b116c12137ab2c7210e263d8ace5c43da7c6bf7a87655c67c6`; `logs/eval-pf05-q3k_m.json` sha256 `028c0f779e38bb2d1c74962a91e4f6f6f25d62aca02a50701fb33db27354650e`; Q5_K_M **26/40 = 0,650** (selesai 19:54 WIB di VM; lost vs fp16 5: `code-001`, `code-002`, `code-005`, `code-014`, `code-033`; gained 2: `code-016`, `code-030`) di `logs/eval-pf05-q5k_m.json` sha256 `d405e741fe8d729cc14f026a6be2d3ad4f71a2a93ecedb32574332e5cb44f020`.

## 2026-12-18 — PF-05 kualitas quantize + keputusan 8 GB — Fase 6 (VM)

- PF-05 di VM Halo-3 via SSH (suite Code 40 tugas, temperature 0,2, max_tokens 1.024, seed 3407, `scripts/pf05_vm_run.py`): Q4_K_M **25/40 = 0,625**, Q3_K_M **28/40 = 0,700**, dibandingkan fp16 run-002 **29/40 = 0,725** (`logs/eval-run002.json`) — penurunan Q4 −0,100, Q3 −0,025; selisih Q3 di atas Q4 hanya 3 tugas, di dalam derau sampel. Berkas: `logs/eval-pf05-q4k_m.json`, `logs/eval-pf05-q3k_m.json`. Skor Code Q5_K_M selesai belakangan: 26/40 = 0,650 (lihat entri PF-05 Q5_K_M di atas).
- Keputusan 8 GB: cukup dengan Q3_K_M, tidak perlu varian Lite baru — PF-04 simulasi VM 8 GiB lolos (puncak 4,04 GB, swap 0) dan penurunan PF-05 Q3 terkecil. Batas: simulasi VM yang dibatasi + suite Code 40 tugas, bukan laptop fisik 8 GB.
- GGUF lengkap terverifikasi: Q4_K_M `3ca05fc4...5190`, Q3_K_M `20e48107...ba5aa6`, Q5_K_M 5.444.837.888 byte sha256 `1f76225f653a622f3dc16a23bd820a6236ff48c9562403707fdc7eef4eae17b4` (di VM).

## 2026-12-18 — Eval run-005, data final 3.000 — Fase 5 selesai

- Training run-005: Kaggle 02 v13 COMPLETE, 1 epoch, 188 step, 3.000 baris / 822.504 token, loss 1,844 -> 0,244, train_runtime 4.582 detik; adapter dataset `davinmaritza/halo3-run005-adapter` ready.
- Eval: Kaggle `04-eval-run005-kaggle` COMPLETE, parameter identik (temperatur 0,2, maks. 1.024 token, set eval v1 180 tugas).
- Hasil: **78/180 (43,3%)** — analyst 2/30, antihalu 14/20, chat 25/30, code 26/40, design 7/30, science 4/30.
- Vs run-004 (89/180): gained 8, lost 19. Vs terbaik run-002/run-003 (92/180): turun 14. Penurunan terbesar science 10 -> 4 (didominasi "blok Rencana tidak ada") dan code 31 -> 26.
- Kesimpulan: perluasan data 1.884 -> 3.000 baris tidak memberi keuntungan bersih terukur; skor terbaik tetap run-002/run-003 (92/180, data 1.648 baris), dan run-002 yang 1 epoch lebih murah. Adapter untuk Fase 6 (GGUF): run-002.
- Berkas: `logs/eval-run005.json`, sha256 `155fbd4101e057335a1bb5704e845745853afb11154461fb6b94e040acaf7b4f`.

## 2026-12-18 — Dataset perluasan Fase 5b mencapai 3.000 baris (Fase 5)

- Batch Fase 5b +1.116 dari 1.884: code +418 (10 keluarga fungsi parametrik), chat +248 (aritmetika generate, ibu kota, lawan kata, terjemahan), analyst +126 (6 dataset sales baru x 21 tugas `label=value`, kode self-contained), design +174 (ul, tombol CSS, kartu, section), science +150 (6 keluarga rumus parametrik).
- Build sandbox: 3.000/3.000 lolos, 0 dibuang, 0 prompt duplikat; validator 0 pelanggaran.
- Rasio domain persis target: code 1.050 (35%), chat 600 (20%), analyst/design/science @450 (15%).
- Dataset: `data/processed/train.jsonl` 3.000 baris, sha256 `8f596150a95eee3592bcbfef195fa4e617bf4d51dcfc27ce8d55a5e0b310fe00`.
- Berikutnya: training run-005 (1 epoch, data 3.000) + eval lawan baseline — belum dijalankan saat catatan ini ditulis.

## 2026-12-18 — Eval run-004, data perluasan 1.884 (Fase 5)

- Training run-004: 1 epoch, 118 step, 1.884 baris / 495.344 token, loss 1,789 -> 0,366 (satu perubahan vs run-002: batch perluasan Fase 5a +236 contoh parametrik science/code/analyst/design/chat).
- Eval: Kaggle `04-eval-run004-kaggle` COMPLETE, parameter identik (temperatur 0,2, maks. 1.024 token, set eval v1 180 tugas).
- Hasil: **89/180 (49,4%)** — analyst 2/30, antihalu 15/20, chat 24/30, code 31/40, design 7/30, science 10/30.
- Vs run-002 (92/180): gained 11, lost 14 — tidak ada keuntungan bersih terukur dari batch perluasan ini (code +2 ditutup science -4); konfigurasi terbaik tetap run-002/run-003 (92/180, 1 epoch).
- Berkas: `logs/eval-run004.json`, sha256 `2489653d4feb757e582c233b0a61ee7ec8aaaae450cd939ce610c5db419d019f`.

## 2026-12-18 — Eval run-003, 2 epoch (Fase 5)

- Training run-003: 2 epoch, 206 step, data identik run-002 (1.648 baris / 418.359 token x2), loss 1,946 -> 0,332 (satu perubahan vs run-002: `num_train_epochs` 1 -> 2).
- Eval: Kaggle `04-eval-run003-kaggle` COMPLETE, parameter identik run-002 (temperatur 0,2, maks. 1.024 token, set eval v1 180 tugas).
- Hasil: **92/180 (51,1%)** — analyst 2/30, antihalu 18/20, chat 23/30, code 29/40, design 6/30, science 14/30.
- Vs run-002 (92/180): gained 13, lost 13 — tidak ada keuntungan bersih dari epoch kedua; churn seimbang konsisten dengan noise sampling. Keputusan: tetap 1 epoch untuk run berikutnya (waktu training separuh).
- Berkas: `logs/eval-run003.json`, sha256 `5f0a6fd983cc20291f695a1b446ee76c03f0c9559fc8317121aa05904f3b2352`.
- Dataset run-003: sama dengan run-002, sha256 `69ca32be39401de236179537781e3faf4b6f32541b187f94521a52131f0dd303`.

## 2026-12-18 — Eval run-002 (Fase 5)

- Training run-002: 1 epoch, 103 step, 1.648 baris / 418.359 token, loss 1,926 -> 0,396 (satu perubahan vs run-001: batch analyst `label=value` +48, kode self-contained).
- Eval: Kaggle `04-eval-run002-kaggle` COMPLETE (mulai 2026-12-17 22:35 WIB, selesai ±00:14 WIB 18-12), set eval v1 yang sama (180 tugas, temperatur 0,2, maks. 1.024 token).
- Hasil: **92/180** — analyst 2/30 (0,067), antihalu 16/20 (0,800), chat 24/30 (0,800), code 29/40 (0,725), design 7/30 (0,233), science 14/30 (0,467).
- Vs run-001 (82/180): gained 14, lost 4 (`antihalu-012`, `code-023`, `code-030`, `design-016`).
- Vs baseline Qwen (35/180): gained 61, lost 4 (`antihalu-012`, `chat-006`, `chat-024`, `design-002`).
- Kegagalan dominan analyst (28/30): 47 string wajib `label=value` absen dan 11 `AssertionError` — kode sudah self-contained, nilai hitungnya yang masih salah.
- Berkas: `logs/eval-run002.json`, sha256 `c7447061add3d4ab818f9de325b3f30ec7b76ca9cf17ce77f0a6319ac29e1e17`.
- Dataset run-002: `data/processed/train.jsonl` 1.648 baris, sha256 `69ca32be39401de236179537781e3faf4b6f32541b187f94521a52131f0dd303`.

## 2026-12-17 — Eval run-001 (Fase 4)

- **82/180** vs baseline 35/180 — code 27/40, chat 24/30, analyst 0/30, design 6/30, science 12/30, antihalu 13/20; gained 50, lost 3.
- Berkas: `logs/eval-run001.json`.

## 2026-12-15 — Baseline Qwen2.5-Coder-7B-Instruct

- **35/180** — code 7/40, chat 23/30, analyst 0/30, design 1/30, science 0/30, antihalu 4/20.
- Berkas: `logs/baseline-qwen.json`.
