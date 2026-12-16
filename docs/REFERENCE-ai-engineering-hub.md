# Referensi: AI Engineering Hub (patchy631) untuk Halo 3

Status: catatan referensi, dibuat 2026-12-16
Sumber utama: https://github.com/patchy631/ai-engineering-hub (MIT, branch `main`, tree SHA `042aeb5` terverifikasi via GitHub API 2026-12-16)

Dokumen ini memetakan repo katalog `ai-engineering-hub` ke fase Halo 3 supaya agent automation tidak bekerja dari tebakan. Tiap klaim folder di bawah ditelusuri ke README/notebook folder itu di repo sumber (URL per klaim).

## Repo sumbernya apa

Katalog 93+ project AI siap produksi per tingkat kesulitan (README repo sumber):

- Beginner 22: OCR/vision lokal, chat UI lokal (Llama/DeepSeek/Qwen/Gemma), RAG dasar, multimodal/media.
- Intermediate 48: agent & workflow (CrewAI/AutoGen), Agentic RAG, voice/audio agent, MCP server, model comparison & evaluation.
- Advanced 23: fine-tuning & model development, advanced agent systems, MCP & infrastructure, production systems, learning resources.

Struktur pohon `main` terverifikasi berisi 117 folder top-level (GitHub API, dihitung 2026-12-16: 117 entri `type: tree` pada tree `042aeb5`), termasuk non-project seperti `assets/`, `courses/`, `resources/`, `hugging-face-skills/` — jadi repo ini katalog pola, bukan satu aplikasi.

## Peta ke fase Halo 3

Halo 3 = fine-tune `Qwen2.5-Coder-7B-Instruct`. Fase berjalan: Fase 1 eval terkunci (`eval-set-v1`, 2026-12-16), Fase 2 dataset pilot (270 baris, target ±1.500), Fase 3 smoke QLoRA belum jalan.

### 1. Template training langsung (Fase 3 smoke + Fase 6 GGUF)

Prioritas tertinggi. `DeepSeek-finetuning` adalah satu-satunya folder di repo ini yang menunjukkan ujung-ke-ujung QLoRA → GGUF → Ollama:

- Stack: Unsloth QLoRA SFT (`unsloth/DeepSeek-R1-Distill-Llama-8B-unsloth-bnb-4bit`), dataset `vicgalle/alpaca-gpt4` distandardisasi ke ShareGPT (`to_sharegpt`/`standardize_sharegpt` + chat template Alpaca), TRL `SFTTrainer` (`max_steps=60, lr=2e-4, bs2×gradaccum4, adamw_8bit`), LoRA r4/α16 di q/k/v/o, lalu `save_pretrained_gguf()` + Modelfile Ollama.
- Pakai untuk Halo: salin kerangka itu ke notebook Fase 3, ganti base ke Qwen2.5-Coder-7B dan dataset ke pilot — pertahankan 4-bit/checkpoint/export GGUF-nya.
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/DeepSeek-finetuning/README.md · https://github.com/patchy631/ai-engineering-hub/blob/main/DeepSeek-finetuning/Fine_tune_DeepSeek.ipynb

`finetune-studio-mcp-app` — varian orchestration (hosted):

- MCP app TypeScript di Claude via Manufact MCP Cloud; training oleh HF AutoTrain Advanced, deploy otomatis ke Gradio Space privat. Wizard: model → dataset → configure → train → chat. SFT/DPO/ORPO, default LoRA r16/α32, quant int4/int8, hardware T4 16GB (~$0.40/jam)/A10G/A100.
- Pakai untuk Halo: pola wrapping MCP (`start_training`, `check_training_status`, `chat_with_model`), tabel biaya T4, dan peringatan chat-template mismatch. Bukan jalur kita (HF GPU berbayar, bukan Kaggle/Unsloth lokal).
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/finetune-studio-mcp-app/README.md

### 2. Disiplin baseline + desain reward (Fase 1 eval, fase GRPO sesudah SFT)

`grpo-finetuning-qwen3`:

- GRPO Qwen3-8B di GPU remote Fireworks (200 prompt latih, 4 completion/prompt, 1 epoch) untuk ekstraksi JSON invoice; reward = skema JSON valid. Hasil: base 62% → fine-tuned 82% (held-out 50 prompt), GPT-4.1 58%. Ada `agent-skill/grpo-finetune/run_pipeline.py` + `generate_reward.py` yang memvalidasi reward sebelum belanja GPU.
- Pakai untuk Halo: pola persis Fase 1 kita (baseline dengan scorer yang sama sebelum training) dan validasi kontrak reward sebelum spend GPU T4. Pindahkan loop/scorer-nya, bukan infra Fireworks-nya.
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/grpo-finetuning-qwen3/README.md

`Build-reasoning-model`:

- Unsloth `PatchFastRL("GRPO")` + TRL `GRPOTrainer` (`use_vllm=True`), Llama-3.1-8B-Instruct 4-bit LoRA r8 pada GSM8K, reward terurai (correctness 2.0 / format ketat / format lunak + hitung tag XML / int).
- Pakai untuk Halo: dekomposisi reward + `num_generations=6` sebagai rancangan fase GRPO setelah QLoRA SFT (mis. correctness = test lulus, format = diff/skema ketat). Format `<reasoning>/<answer>` sendiri tidak relevan untuk model coder. Fault: hanya simpan LoRA, tanpa GGUF.
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/Build-reasoning-model/README.md · https://github.com/patchy631/ai-engineering-hub/blob/main/Build-reasoning-model/Own_reasoning_model_with_GRPO.ipynb

`art_mcp_rl` — konstrain T4 kalau Halo menambah tool-use:

- OpenPipe ART GRPO + RULER LLM-as-judge (tanpa label manual), Qwen2.5-3B-Instruct, server FastMCP+SQLite (`list_tables/describe_table/run_query`), Colab T4 16GB.
- Pakai untuk Halo: tip T4 yang langsung pindah ke Kaggle smoke — fp16 bukan bf16, `max_seq_length` 4096–8192, rollout 6–8 saat variasi reward kolaps, perkaya deskripsi tool untuk menghentikan halusinasi skema.
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/art_mcp_rl/README.md · https://github.com/patchy631/ai-engineering-hub/blob/main/art_mcp_rl/mcp_server.py

### 3. Eval dan harness (Fase 1 terkunci, Fase 4 perbandingan)

`eval-and-observability` (pattern only):

- Tracing/eval Comet Opik untuk aplikasi RAG LlamaIndex (`demo.ipynb`, `data_gen.ipynb`, `data/`).
- Pakai untuk Halo: disiplin baseline-terkunci + trace/compare untuk eval. Bagian RAG-spesifik tidak pindah ke scoring code-generation (kita butuh metrik test-pass/format), jadi pola saja.
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/eval-and-observability/README.md

`build-code-harness` — analog harness eval terkuat:

- Agent coding hierarkis CrewAI (Claude via OpenRouter) + shell/Python tersandbox E2B, `code_harness.py`, `human_input=True`, `checkpoint=True` → `.checkpoints/`, memori via embedder OpenAI. Demo: workspace bug banking, pytest 3 gagal/2 lulus → 5 lulus.
- Pakai untuk Halo: eksekusi tersandbox + checkpoint + loop perbaikan ter-gate manusia meniru cara menjalankan eval kode terkunci kita dengan aman di checkpoint mana pun. Ini agent, bukan infra fine-tune.
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/build-code-harness/README.md

`chat-with-code` (MEDIUM, pola validasi):

- Streamlit Qwen3-Coder (OpenRouter) di atas repo GitHub, LlamaIndex + Milvus self-hosted (Docker), validasi respons Cleanlab Codex (`app.py`, `validation.py`).
- Pakai untuk Halo: tetangga model/task terdekat (Qwen-Coder atas kode) — berguna sebagai pembanding baseline dan langkah validasi respons di eval. RAG/Milvus tidak dibutuhkan untuk fase fine-tune.
- Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/chat-with-code/README.md

### 4. Konteks & memori (wrapper agent, rendah untuk fase training)

- `context-engineering-workflow` (LOW-MEDIUM): CrewAI Flows research assistant, RAG paralel (TensorLake+Voyage Context 3+Milvus) + memori Zep + Firecrawl, agent Evaluator menyaring konteks sebelum Synthesizer menjawab berkutip. Pola evaluator-sebelum-generasi pindah ke QA/filter dataset pilot; stack multi-service-nya berlebihan untuk training. Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/context-engineering-workflow/README.md
- `context-engineering-pipeline` (LOW): notebook Pixeltable + Pixelagent — chunk → embed → RAG/MCP → memori jangka pendek/panjang → ringkas ke budget token → jawab. Ringkasan ke budget token hanya pertimbangan kecil dataset pilot. Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/context-engineering-pipeline/README.md
- `agent-with-mcp-memory` (LOW, wrapper sesudah rilis): CrewAI + server pencarian MCP Linkup + memori Graphiti (Zep) via MCP + tracing Opik, Ollama `llama3.2`. Pola memory-MCP + observability kalau Halo dikirim sebagai agent sesudah rilis. Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/agent-with-mcp-memory/README.md
- `graphiti-mcp` (LOW): folder ini hanya README yang menginstruksikan clone upstream `getzep/graphiti` `mcp_server` (Neo4j+Graphiti via Docker Compose, SSE/stdio untuk Cursor/Claude). Isi training/GGUF: tidak ada. Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/graphiti-mcp/README.md
- `acp-code` (LOW): demo Agent Communication Protocol — server CrewAI + server Smolagents + `acp_client.py` (Ollama `qwen2.5:14b`, DuckDuckGo), generate → fact-check lintas framework. Handoff verifier bisa jadi pola QA generasi dataset; relevansi training nol. Sumber: https://raw.githubusercontent.com/patchy631/ai-engineering-hub/main/acp-code/README.md

## Urutan adopsi untuk Halo 3

1. `DeepSeek-finetuning` — kerangka QLoRA + GGUF untuk smoke Fase 3 dan Fase 6.
2. `grpo-finetuning-qwen3` + `Build-reasoning-model` — baseline-first dan desain reward, kalau GRPO ditambah sesudah SFT.
3. `build-code-harness` / `eval-and-observability` — disiplin eval terkunci (Fase 1 sudah kita kunci di `eval-set-v1`; pakai polanya untuk perbandingan Fase 4).
4. `finetune-studio-mcp-app` / `art_mcp_rl` — varian orchestration hosted dan konstrain T4.
5. Sisanya (`context-engineering-*`, `agent-with-mcp-memory`, `graphiti-mcp`, `acp-code`) — wrapper agent/memori untuk sesudah rilis (Fase 8 opsional/tool-use di PRD).

## Batasan catatan ini

- Klaim `DeepSeek-finetuning`, `Build-reasoning-model`, dan `grpo-finetuning-qwen3` terverifikasi sampai isi notebook/cell-nya; folder lain level README saja, tanpa audit cell-per-cell atau file dependensi.
- Listing GitHub API untuk `acp-code`, `agent-with-mcp-memory`, `graphiti-mcp`, `art_mcp_rl` kena 403 (rate limit unauthenticated); daftar file keempatnya diambil dari halaman tree/README.
- Tidak ada clone lokal repo ini (100+ folder): pola diambil per folder dari GitHub sesuai kebutuhan fase.
