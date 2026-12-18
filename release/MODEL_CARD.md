# MintDell Halo 3 — Model Card

Status: **pra-rilis.** Model terpilih: fine-tune **run-002** (1 epoch, data 1.648 baris). Gate rilis RL-1 dan RL-5 masih merah per 2026-12-18 (lihat `docs/TODO.md` Fase 7), jadi bobot **belum dipublikasikan** ke Hugging Face. Angka di bawah dari pengukuran nyata di Kaggle T4 dan VM (bukan laptop, kecuali PF-01–PF-03/PF-06 Fase 6).

## Base model

- `Qwen/Qwen2.5-Coder-7B-Instruct` — 7B, Apache 2.0, tidak gated, teks saja (bukan model multimodal).
- Halo 3 = fine-tune QLoRA 4-bit NF4 dari base itu (`configs/train_t4.yaml`: LoRA r16/alpha32, `max_seq_length` 2048, loss hanya di jawaban assistant), bukan model yang dilatih dari nol.
- Konteks native base 32.768 token (dapat ditarik ke 131.072 dengan YaRN); perilaku khusus Halo 3 hanya dilatih sampai 2.048 token. Inference laptop: `num_ctx` 4096, mode 8 GB memakai 2048.

## Data

- Format JSONL: `id, domain, messages, source, license, verified, lang`, lima domain — Code 35%, Chat 20%, Analyst/Design/Science masing-masing 15%.
- Pipeline: `scripts/build_dataset.py` menjalankan blok Python terakhir tiap contoh di sandbox (gagal = dibuang), membuang yang bocor ke set eval, duplikat, atau memuat rahasia; lalu `scripts/validate_dataset.py` memeriksa DT-01..DT-10.
- Keadaan sekarang: run-002 (model terpilih) dilatih dari dataset pilot 1.648 baris (1.600 pilot + 48 batch analyst `label=value`); validator 0 pelanggaran (DT-01..DT-10, termasuk DT-05 lisensi dan DT-07 rahasia). Perluasan ke 3.000 baris dilatih sebagai run-005, tetapi skornya lebih rendah (78/180 vs 92/180 run-002) dan tidak dipakai — `data/processed/train.jsonl` di repo saat ini adalah versi 3.000 baris itu. Keputusan satu-perubahan-per-run dan alasan pemilihan tercatat di `docs/TODO.md` Fase 5 dan `CHANGELOG.md`.
- Set eval 180 tugas (Code 40, Analyst/Design/Science/Chat @30, anti-halu 20) tidak pernah dipakai untuk training.

## Hasil baseline (base Qwen, bukan Halo 3)

Diukur di Kaggle T4 (`logs/baseline-qwen.json`, 180 records, parameter sampling sama dengan yang akan dipakai Halo 3):

| Domain | Lulus | Skor |
|---|---|---|
| code | 7/40 | 0.175 |
| chat | 23/30 | 0.767 |
| analyst | 0/30 | 0.000 |
| design | 1/30 | 0.033 |
| science | 0/30 | 0.000 |
| anti-halu | 4/20 | 0.200 |

HumanEval/MBPP pada base sudah selesai di Kaggle dan terarsip di `logs/humaneval-mbpp-baseline.json` (SHA256 `ef8246d4bb896999a9951cdbf2c8147fa1d5bcea89aca46595c03c0c41a2afc0`, terverifikasi setelah ekstraksi dari kernel): HumanEval 146/164 = 0.8902, MBPP 770/974 = 0.7906. Set eval 180 tugas dikunci pada tag `eval-set-v1` (2026-12-16).

Angka merah di atas memang titik awal: base menjawab gaya bebas (bukan format 6 blok Halo), dan pada prompt anti-halu ia mengarang fungsi fiktif alih-alih mengaku tidak yakin. Target gate rilis membalik keadaan itu (format Code ≥90%, anti-halu ≥80%).

## Hasil Halo 3 run-002 (fp16, Kaggle T4)

Set eval v1 yang sama (180 tugas; `logs/eval-run002.json`):

| Domain | Base | Halo 3 run-002 |
|---|---|---|
| code | 7/40 | 29/40 |
| analyst | 0/30 | 2/30 |
| design | 1/30 | 7/30 |
| science | 0/30 | 14/30 |
| chat | 23/30 | 24/30 |
| anti-halu | 4/20 | 16/20 |
| **Total** | **35/180** | **92/180** |

Catatan jujur: BH-01 (≥90% format build pada 40 tugas Code) belum terpenuhi — proksi skor Code run terbaik 29/40 = 72,5%. Keputusan berikut dari Fase 5: 2 epoch (run-003) memberi 92/180 yang sama, perluasan data 3.000 (run-005) turun ke 78/180; keduanya tidak dipakai.

### Kualitas setelah quantize (PF-05, suite Code 40 tugas, di VM)

| Varian | Skor Code | vs fp16 29/40 |
|---|---|---|
| Q3_K_M | 28/40 = 0,700 | −0,025 |
| Q5_K_M | 26/40 = 0,650 | −0,075 |
| Q4_K_M | 25/40 = 0,625 | −0,100 |

Satu kali jalan per varian pada 40 tugas — selisih antar-varian di dalam derau sampel, bukan bukti urutan kualitas yang stabil (`logs/eval-pf05-{q3,q4,q5}k_m.json`).

Performa laptop nyata (Fase 6, `logs/bench-run002-laptop-*.json`): RAM Q4_K_M 5,1 GB (PF-01 lolos); kecepatan warm 3,91 tok/dtk — tipis di bawah gate PF-02 ≥4,0 (PF-02 belum lolos di laptop; di VM warm 4,23 tok/dtk); stabilitas 30 menit 408 iterasi 0 crash (PF-06). Mode 8 GB (Q3_K_M, konteks 2048) lolos sebagai simulasi VM terbatas 8 GiB swap 0 (PF-04), bukan laptop fisik 8 GB.

## Batasan dan penggunaan yang tidak disarankan

- Input/output teks saja. Gambar, audio, dan PDF harus diubah jadi teks (OCR/transkripsi/ekstraksi) di luar model.
- Tidak ada parameter effort/thinking; "usaha" model dibentuk dari format rencana-dulu dan batas panjang output.
- **Bukan alat medis** dan bukan alat untuk keputusan berisiko tinggi; jawaban kode/fakta tetap harus diverifikasi dengan menjalankan dan memeriksa sumber resmi.
- Perilaku pada konteks di atas 2.048 token tidak dilatih khusus; jawaban panjang di rentang itu memakai kemampuan bawaan base.

## Distribusi yang direncanakan

- GGUF hasil quantize llama.cpp sudah dihasilkan dari run-002 dan terverifikasi sha256: Q4_K_M 4.683.080.192 byte (default laptop 16 GB, `num_ctx` 4096), Q5_K_M 5.444.837.888 byte, Q3_K_M 3.808.397.824 byte (mode 8 GB, `num_ctx` 2048). Lihat `release/Modelfile`.
- Repo Hugging Face: `seinsui/mintdell-halo-3` dan `seinsui/mintdell-halo-3-GGUF` (masih private; belum dipublikasikan karena gate RL-1 dan RL-5 masih merah, dan pemeriksaan nama "Halo 3" di DJKI menyimpulkan nama belum aman untuk rilis publik sebagai merek software AI — lihat `docs/TODO.md` Fase 0).
- Lisensi: Apache 2.0 dengan atribusi ke Qwen. `LICENSE` dan `NOTICE` (modifikasi dari base Qwen2.5-Coder-7B-Instruct) disertakan di repo sejak 2026-12-18 dan wajib ikut pada repo Hugging Face saat publikasi.
