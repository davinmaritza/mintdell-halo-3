# ARCHITECTURE: MintDell Halo 3

Status: draft v0.1
Terakhir diubah: 2026-12-13
Dokumen terkait: PRD.md, TECH_SPEC.md, TDD_PLAN.md, TODO.md

## Ringkasan

Halo 3 adalah satu model LLM teks hasil fine-tune dari Qwen2.5-Coder-7B-Instruct. Satu checkpoint melayani lima domain: Code, Analyst, Design, Science, dan Chat. Training dilakukan di Google Colab (Tesla T4). Hasil akhirnya di-quantize ke GGUF supaya bisa jalan di laptop 8 sampai 16 GB RAM tanpa GPU khusus.

Dokumen ini menjelaskan bagaimana bagian-bagiannya tersambung dan kenapa dipilih begitu. Angka dan konfigurasi detail ada di TECH_SPEC.md.

## Batasan yang membentuk arsitektur

| Batasan | Dampaknya |
|---|---|
| VRAM T4 sekitar 15 GB yang bisa dipakai | Training pakai QLoRA 4-bit, panjang sekuens 2048, batch kecil |
| T4 tidak mendukung bf16 dan FlashAttention 2 | Pakai fp16 dan Unsloth (atau PEFT + bitsandbytes) |
| Sesi Colab bisa putus kapan saja | Checkpoint adapter disimpan ke Google Drive secara berkala |
| RAM Colab gratis sekitar 12 GB | Merge ke fp16 harus per shard, bukan load model penuh sekaligus |
| Laptop target 8 sampai 16 GB RAM, tanpa GPU NVIDIA | Inference CPU lewat GGUF (llama.cpp / Ollama), konteks dibatasi |
| Dikerjakan satu orang | Pipeline sederhana, bisa diulang, tiap langkah punya test |

## Alur sistem

```mermaid
flowchart LR
    A[Sumber data] --> B[Build dan bersihkan dataset]
    B --> C[Validasi data - pytest]
    C --> D[Train QLoRA di Colab T4]
    D --> E[Adapter di Google Drive]
    E --> F[Merge ke fp16]
    F --> G[Quantize ke GGUF]
    G --> H[Eval dan benchmark laptop]
    H -->|lolos gate| I[Release ke Hugging Face]
    H -->|gagal| B
    I --> J[Ollama / llama.cpp di laptop]
```

Kalau eval gagal, yang diperbaiki biasanya datanya (bukan hyperparameter), makanya panah gagal balik ke tahap build dataset.

## Komponen

### 1. Data pipeline
Mengumpulkan, menormalkan, dan memfilter data ke satu format JSONL (ChatML). Setiap baris punya tag domain, sumber, dan lisensi. Contoh kode di data harus sudah dijalankan dan lulus test sebelum masuk. Detail skema ada di TECH_SPEC.md.

### 2. Training (Colab T4)
Notebook yang meload Qwen2.5-Coder-7B-Instruct dalam 4-bit, memasang LoRA, lalu melatih di dataset campuran. Output: adapter LoRA, log training, dan config yang dipakai. Semuanya disimpan ke Drive.

### 3. Merge dan quantize
Adapter digabung ke base dalam fp16, lalu dikonversi ke GGUF dengan llama.cpp. Varian yang dihasilkan: Q4_K_M (default), Q5_K_M (laptop 16 GB yang longgar), dan Q3_K_M (mode darurat 8 GB).

### 4. Evaluation harness
Skrip yang menjalankan suite tes per domain terhadap base model dan Halo 3, lalu menghasilkan tabel skor. Ini juga tempat gate rilis dicek. Spesifikasinya ada di TDD_PLAN.md.

### 5. Release
Upload model dan GGUF ke Hugging Face, lengkap dengan model card, lisensi, dan atribusi ke Qwen.

### 6. Runtime lokal
Pengguna menjalankan GGUF lewat Ollama, llama.cpp, atau LM Studio. Tidak ada server khusus. Semua jalan offline.

## Layout Google Drive

```
MyDrive/halo-3/
  data/            # dataset yang diunggah ke Colab
  adapters/        # checkpoint adapter per step dan per run
    run-001/
    run-002/
  merged/          # hasil merge fp16 (sementara)
  gguf/            # file GGUF final
  logs/            # log training dan eval
```

ID folder Drive (dibuat 2026-12-13, akun `alfarrezald@gmail.com`):

| Folder | ID |
|---|---|
| `halo-3` | `1_Zovw8ssBv29fFz32l5oBvguiXrtNKAx` |
| `data` | `19mzM7f2OBlVfKvVHCwbMGrJeNFgoBJZD` |
| `adapters` | `1QrYcBvhCcnMwlZg56yivjtj1836jcx5p` |
| `merged` | `1ZC2Epc-_y1hGzOJzb7xBAGME07Fqjb_k` |
| `gguf` | `1FFlLw9ALQyK5JOm2fmE-gvxtBDg5NDNy` |
| `logs` | `1ZdaCneB3msB9q5bFcTN5WpWP1S0xHeW5` |

## Layout repo

```
halo-3/
  README.md
  docs/                 # dokumen ini
  data/
    raw/
    processed/
    eval/               # set tes tetap, tidak pernah dipakai untuk training
  configs/
    train_t4.yaml
  notebooks/
    01_data_check.ipynb
    02_train_qlora_t4.ipynb
    03_merge_quantize.ipynb
  scripts/
    build_dataset.py
    validate_dataset.py
    run_eval.py
    bench_laptop.py
  tests/
  release/
    Modelfile
    MODEL_CARD.md
```

## Keputusan arsitektur

### ADR-1: Satu model, bukan lima model terpisah
Alasan: target pengguna punya RAM terbatas, jadi memuat lima model tidak realistis. Satu model juga lebih mudah dirilis dan dirawat.
Konsekuensi: ada risiko catastrophic forgetting dan kualitas per domain sedikit di bawah model spesialis. Kontrolnya: evaluasi per domain dan batas regresi terhadap base.

### ADR-2: Base Instruct, bukan base mentah
Alasan: Qwen2.5-Coder-7B-Instruct sudah paham format chat dan mengikuti instruksi. Dataset kecil cukup untuk membentuk gaya jawaban, tidak perlu mengajari model ngobrol dari nol.
Konsekuensi: perilaku bawaan Qwen ikut terbawa. Kalau ada yang tidak diinginkan, harus dikoreksi lewat data.

### ADR-3: QLoRA, bukan full fine-tune
Alasan: full fine-tune 7B tidak muat di T4. QLoRA muat dan hasilnya cukup baik untuk mengubah gaya dan perilaku.
Konsekuensi: kemampuan baru yang benar-benar berbeda dari pretraining sulit ditambah. Fokusnya perilaku, struktur jawaban, dan kejujuran.

### ADR-4: Q4_K_M sebagai default distribusi
Alasan: ukuran file sekitar 4,7 GB, kualitasnya masih dekat dengan fp16 untuk kebanyakan tugas.
Konsekuensi: di laptop 8 GB tetap sangat ketat. Lihat bagian Risiko.

### ADR-5: Format ChatML
Alasan: itu template asli Qwen2.5. Memakai format yang sama menghindari mismatch antara training dan inference.

### ADR-6: Teks saja
Halo 3 tidak membuat gambar, suara, atau video. Domain Design berarti spesifikasi UI, struktur komponen, kode HTML/CSS/Tailwind, design token, dan UX copy.

### ADR-7: Tanpa router, RAG, atau tool-use di v1
Alasan: menambah komponen berarti menambah RAM dan kerumitan. Versi pertama fokus pada model itu sendiri. Verifikasi kode (jalankan test) dilakukan di pipeline data, bukan oleh model saat inference.

## Risiko arsitektur

| Risiko | Peluang | Mitigasi |
|---|---|---|
| 7B Q4 terlalu berat untuk laptop 8 GB | Tinggi | Mode darurat Q3_K_M dengan konteks 2048, atau varian Lite (lihat TECH_SPEC.md) |
| Merge fp16 kehabisan RAM di Colab | Sedang | Merge per shard dengan Unsloth; uji langkah ini lebih awal, bukan di akhir |
| Satu domain mendominasi dan merusak yang lain | Sedang | Rasio domain dikunci dan dites; eval per domain di setiap run |
| Model tetap halu meski sudah di-fine-tune | Tinggi | Data contoh "tidak yakin", suhu rendah untuk kode, dan test anti-halu sebagai gate rilis. Fine-tune kecil tidak menjamin nol halu |
| Lisensi data tidak jelas | Sedang | Kolom lisensi wajib di tiap baris; tes yang menolak data tanpa lisensi |

## Belum diputuskan

- Apakah varian Lite (model lebih kecil untuk laptop 8 GB) dibuat di fase yang sama atau setelah v1.
- Sumber utama data Design dan Science yang lisensinya aman.
- Apakah perlu sistem prompt per domain atau cukup satu sistem prompt umum.
