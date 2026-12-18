# MintDell Halo 3

A 7B language model project designed to run **offline on ordinary laptops without a GPU**.

> **Status: pre-release.** Training, evaluation, quantization, and the laptop phase (Phase 6) are complete; the selected model is run-002. No weights have been published yet — release gates RL-1 and RL-5 are still red (see `docs/TODO.md` Phase 7), so this stays a pre-release until every gate is green.

## Overview

Halo 3 targets five everyday domains:

- **Code** — writing, explaining, and refactoring code
- **Chat** — general conversation and questions
- **Analyst** — structured analysis and reasoning over data
- **Design** — interface and product design advice
- **Science** — explanations and problem-solving

The project is built around a fixed evaluation set and a verified dataset pipeline, so every release candidate can be compared against a locked baseline instead of impressions.

## Current status

- A fixed evaluation set is locked (`eval-set-v1`, tagged in git): 180 tasks across code, analyst, design, science, and chat, plus 20 anti-hallucination prompts. It must not be changed without a documented reason.
- Five training runs are recorded in `CHANGELOG.md`. Best score: run-002, 92/180 vs the Qwen2.5-Coder-7B-Instruct baseline at 35/180. Run-002 (1 epoch, 1,648 rows) is the selected adapter; the 3,000-row expansion (run-005, 78/180) measured worse and is not used.
- `data/processed/train.jsonl` currently holds the 3,000-row expansion build. The 1,648-row dataset run-002 trained on was an earlier build of the same pipeline (validator: 0 violations).
- Phase 6 (real laptop) is done: GGUF Q4_K_M / Q5_K_M / Q3_K_M produced and hash-verified; PF-05 quantize quality on the 40-task Code suite — fp16 29/40, Q3_K_M 28/40, Q5_K_M 26/40, Q4_K_M 25/40. Laptop PF-02 measured 3.91 tok/s warm, just under the 4.0 gate. See `docs/TODO.md` Phase 6.
- No public weights are available yet. Hugging Face repos stay private until all release gates are green and the "Halo 3" name check (Phase 0) is resolved.

## Documentation

| File | Contents |
|---|---|
| `docs/PRD.md` | Why this project exists, audience, scope, and success metrics |
| `docs/ARCHITECTURE.md` | System flow, components, decisions, and risks |
| `docs/TECH_SPEC.md` | Model, data, training, quantization, inference, evaluation, and release gates |
| `docs/TDD_PLAN.md` | Test levels: DT / TS / EV / BH / PF / RL |
| `docs/TODO.md` | Work order by phase — the source of truth for current progress |

All documents are `draft v0.1`. Numbers inside them are initial targets, not measured results.

## Repository structure

```
data/raw/        # raw sources (not committed)
data/processed/  # train.jsonl, built by scripts/build_dataset.py
data/eval/       # fixed evaluation set — never used for training
configs/         # training configuration
notebooks/       # baseline and GPU experiment notebooks
scripts/         # build_dataset.py, validate_dataset.py, run_eval.py,
                 # humaneval_eval.py, bench_laptop.py, seed_dataset.py
tests/           # tests for the data pipeline and evaluation harness
release/         # MODEL_CARD.md and Ollama Modelfile
logs/            # evaluation outputs
docs/            # PRD, architecture, tech spec, test plan, TODO
```

## Getting started

The local checks below run from the repository root and need only Python:

```bash
# Build the training file from data/raw/ (examples whose code fails
# execution, duplicates, secrets, or eval leakage are dropped)
python scripts/build_dataset.py

# Validate the processed dataset (expects: "... rows, 0 violations")
python scripts/validate_dataset.py data/processed/train.jsonl --eval data/eval

# Exercise the evaluation harness with mock answers (no model needed)
python scripts/run_eval.py --mock
```

GPU-related dependencies in `requirements.txt` are intended for a cloud GPU environment, not for the target laptop.

## Running the model (pre-release)

No weights are published yet (see Status above), so this section is for running a locally produced GGUF of the selected run-002 adapter. The tested path is Ollama — every Phase 6 laptop/VM measurement used it.

| Variant | File | Size | SHA-256 |
|---|---|---:|---|
| Q4_K_M (default, 16 GB) | `halo3-run002-q4_k_m.gguf` | 4,683,080,192 B | `3ca05fc4a2c504bbf0a964dd74024bf8c369de3ceb1a6850aad05ef2f11a5190` |
| Q5_K_M | `halo3-run002-q5_k_m.gguf` | 5,444,837,888 B | `1f76225f653a622f3dc16a23bd820a6236ff48c9562403707fdc7eef4eae17b4` |
| Q3_K_M (8 GB mode) | `halo3-run002-q3_k_m.gguf` | 3,808,397,824 B | `20e48107c67c71276ab7ec40e7f4a940b3450c66521c2ffa3128daf735ba5aa6` |

Verify a downloaded file, e.g. on Linux/macOS: `sha256sum halo3-run002-q4_k_m.gguf` (Windows PowerShell: `Get-FileHash halo3-run002-q4_k_m.gguf -Algorithm SHA256`).

With Ollama installed, put the GGUF and `release/Modelfile` in the same folder, then:

```bash
ollama create halo-3-run002 -f Modelfile
ollama run halo-3-run002
```

`release/Modelfile` sets `num_ctx 4096` for the Q4_K_M default. For the 8 GB Q3_K_M variant, change `FROM` to `./halo3-run002-q3_k_m.gguf` and `num_ctx` to `2048` in your copy of the Modelfile (the configuration measured in PF-04), then run the same two `ollama` commands.

With llama.cpp instead, run the GGUF directly, e.g.:

```bash
./llama-cli -m halo3-run002-q4_k_m.gguf -c 4096
```

Measured on the Phase 6 target laptop (Axioo HYPE 5, 16 GB): Q4_K_M used 5.1 GB RAM and ran at 3.91 tok/s warm — just under the 4.0 tok/s PF-02 gate (see `docs/TODO.md` Phase 6). The llama.cpp invocation above is the standard CLI path for the same GGUF files; it was not part of the Phase 6 measurements.

## Planned release

- `seinsui/mintdell-halo-3` — full-precision weights
- `seinsui/mintdell-halo-3-GGUF` — quantized builds: Q4_K_M (default), Q5_K_M, and Q3_K_M for 8 GB machines

These are targets, not published artifacts. Release gates and the current phase order are tracked in `docs/TODO.md`.

## License and disclaimer

License: Apache 2.0 — see `LICENSE` and `NOTICE` (Qwen attribution, modification statement). Halo 3 is not a medical tool and its output is not medical advice.
