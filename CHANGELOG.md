# CHANGELOG: MintDell Halo 3

File ini dibuat 2026-12-18 untuk memenuhi TODO Fase 5 ("Ulangi eval setiap run, catat di CHANGELOG"). Hasil run sebelumnya sudah tercatat di `docs/TODO.md` dan diringkas ulang di bawah.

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
