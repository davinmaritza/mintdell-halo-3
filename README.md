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
release/         # draft MODEL_CARD.md and Ollama Modelfile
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

## Planned release

- `seinsui/mintdell-halo-3` — full-precision weights
- `seinsui/mintdell-halo-3-GGUF` — quantized builds: Q4_K_M (default), Q5_K_M, and Q3_K_M for 8 GB machines

These are targets, not published artifacts. Release gates and the current phase order are tracked in `docs/TODO.md`.

## License and disclaimer

Planned license: Apache 2.0. Halo 3 is not a medical tool and its output is not medical advice.
