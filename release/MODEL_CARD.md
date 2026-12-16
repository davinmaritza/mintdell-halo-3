# MintDell Halo 3 — Model Card

Status: **draft, model belum dilatih.** Kartu ini diisi dari pengukuran baseline base model; angka Halo 3 menyusul setelah run v0.1 dan gate rilis (RL-1..RL-8 di `docs/TDD_PLAN.md`) hijau.

## Base model

- `Qwen/Qwen2.5-Coder-7B-Instruct` — 7B, Apache 2.0, tidak gated, teks saja (bukan model multimodal).
- Halo 3 = fine-tune QLoRA 4-bit NF4 dari base itu (`configs/train_t4.yaml`: LoRA r16/alpha32, `max_seq_length` 2048, loss hanya di jawaban assistant), bukan model yang dilatih dari nol.
- Konteks native base 32.768 token (dapat ditarik ke 131.072 dengan YaRN); perilaku khusus Halo 3 hanya dilatih sampai 2.048 token. Inference laptop: `num_ctx` 4096, mode 8 GB memakai 2048.

## Data

- Format JSONL: `id, domain, messages, source, license, verified, lang`, lima domain — Code 35%, Chat 20%, Analyst/Design/Science masing-masing 15%.
- Pipeline: `scripts/build_dataset.py` menjalankan blok Python terakhir tiap contoh di sandbox (gagal = dibuang), membuang yang bocor ke set eval, duplikat, atau memuat rahasia; lalu `scripts/validate_dataset.py` memeriksa DT-01..DT-10.
- Keadaan sekarang: seed 110 contoh buatan sendiri (code 37, chat 22, analyst 17, design 17, science 17), validator hijau. Ini skala bukti pipeline, **belum** pilot ±1.500 dan belum layak dipakai training.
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

## Batasan dan penggunaan yang tidak disarankan

- Input/output teks saja. Gambar, audio, dan PDF harus diubah jadi teks (OCR/transkripsi/ekstraksi) di luar model.
- Tidak ada parameter effort/thinking; "usaha" model dibentuk dari format rencana-dulu dan batas panjang output.
- **Bukan alat medis** dan bukan alat untuk keputusan berisiko tinggi; jawaban kode/fakta tetap harus diverifikasi dengan menjalankan dan memeriksa sumber resmi.
- Perilaku pada konteks di atas 2.048 token tidak dilatih khusus; jawaban panjang di rentang itu memakai kemampuan bawaan base.

## Distribusi yang direncanakan

- GGUF hasil quantize llama.cpp: Q4_K_M ±4,7 GB (default laptop 16 GB, `num_ctx` 4096), Q5_K_M ±5,4 GB, Q3_K_M ±3,8 GB (mode 8 GB, `num_ctx` 2048). Lihat `release/Modelfile`.
- Repo Hugging Face: `seinsui/mintdell-halo-3` dan `seinsui/mintdell-halo-3-GGUF` (masih private; baru dipublikkan setelah gate hijau dan token pemilik tersedia).
- Lisensi: Apache 2.0 dengan atribusi ke Qwen. Teks LICENSE/NOTICE final disertakan pada rilis — kartu draft ini belum mengklaimnya lengkap.
