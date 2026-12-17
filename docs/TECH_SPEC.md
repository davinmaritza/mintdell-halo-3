# TECH_SPEC: MintDell Halo 3

Status: draft v0.1
Terakhir diubah: 2026-12-13
Dokumen terkait: ARCHITECTURE.md, PRD.md, TDD_PLAN.md, TODO.md

Semua angka di dokumen ini adalah titik awal. Yang ditandai "estimasi" harus diukur sendiri di run pertama, lalu dokumennya diperbarui.

## 1. Model

| Item | Nilai |
|---|---|
| Nama | MintDell Halo 3 |
| Base | Qwen/Qwen2.5-Coder-7B-Instruct |
| Lisensi base | Apache 2.0 (cek ulang di model card Hugging Face sebelum rilis) |
| Parameter | sekitar 7,6 miliar |
| Metode | QLoRA (4-bit NF4 saat training), adapter LoRA lalu di-merge |
| Chat template | ChatML bawaan Qwen2.5 |
| Bahasa | Indonesia dan Inggris |
| Modalitas | Teks saja |

Repo Hugging Face yang direncanakan:
- `seinsui/mintdell-halo-3` (bobot fp16)
- `seinsui/mintdell-halo-3-GGUF` (varian quantize)

### Varian Lite (opsional, fase berikutnya)

Untuk laptop 8 GB yang benar-benar murah, 7B terlalu berat. Alternatifnya model yang lebih kecil dengan pipeline yang sama. Catatan lisensi: Qwen2.5-Coder 1.5B berlisensi Apache 2.0. Varian 3B setahu saya memakai lisensi riset Qwen yang bukan Apache 2.0, jadi cek model card-nya dulu sebelum dipakai untuk rilis. Kalau belum jelas, pakai 1.5B.

## 2. Format respons

Dipakai untuk tugas build non-trivial (lebih dari satu file atau lebih dari 20 baris kode). Pertanyaan singkat dijawab langsung tanpa format ini.

```
## Ringkasan dan asumsi
<1-2 kalimat masalah. Asumsi: bahasa, versi, OS, library>

## Rencana
1. <langkah>
2. <langkah>
File: <daftar file yang dibuat atau diubah>

## Kode
`path/ke/file.ext`
<blok kode>

## Build dan run
<perintah>

## Test
<test otomatis, atau langkah verifikasi manual>

## Catatan
<yang belum diverifikasi, risiko, alternatif>
```

### Aturan kode (dipakai saat menyaring dan menulis data)

1. Tidak ada blok identik lebih dari 3 baris di dua tempat. Ekstrak ke fungsi atau konstanta.
2. Tidak ada magic number. Pakai konstanta bernama.
3. Fungsi kecil (sekitar 30 baris atau kurang), satu tanggung jawab.
4. Error ditangani eksplisit, tidak ditelan diam-diam.
5. Nama variabel dan fungsi menjelaskan isinya.
6. Perintah build/run harus bisa disalin dan dijalankan apa adanya.
7. Jangan menyebut fungsi, flag, atau library yang tidak pasti ada. Kalau ragu, tulis "cek dokumentasi".

## 3. Data

### Skema (JSONL, satu baris per contoh)

```json
{
  "id": "code-000123",
  "domain": "code",
  "messages": [
    {"role": "system", "content": "Kamu Halo 3, asisten yang merencanakan dulu dan jujur kalau tidak yakin."},
    {"role": "user", "content": "Buatkan endpoint FastAPI untuk daftar catatan beserta test-nya."},
    {"role": "assistant", "content": "## Ringkasan dan asumsi\n..."}
  ],
  "source": "own | synthetic-verified | open-dataset:<nama>",
  "license": "own | apache-2.0 | mit | cc-by-4.0 | ...",
  "verified": true,
  "lang": "id"
}
```

Kolom `verified` berarti kode di dalamnya sudah dijalankan dan lulus test. Contoh code dengan `verified: false` tidak boleh masuk training.

### Komposisi

| Domain | Porsi | Isi |
|---|---|---|
| Code | 35 persen | Fitur kecil sampai menengah, refactor DRY, perbaikan bug, penjelasan kode |
| Chat | 20 persen | Percakapan umum, klarifikasi, jawaban singkat |
| Analyst | 15 persen | SQL, pandas, interpretasi hasil, ringkasan laporan |
| Design | 15 persen | Spesifikasi UI, struktur komponen, HTML/CSS/Tailwind, design token, UX copy |
| Science | 15 persen | Fisika, kimia, biologi, matematika dasar, dengan langkah dan satuan |

Di dalam tiap domain, sisihkan sekitar 5 sampai 10 persen untuk contoh "tidak yakin": pertanyaan tentang library atau fungsi yang tidak ada, versi yang tidak jelas, atau fakta yang tidak bisa dipastikan. Jawaban yang benar adalah mengakui ketidakpastian dan menyarankan cara memeriksa.

### Ukuran

| Tahap | Jumlah contoh |
|---|---|
| Pilot (cek pipeline) | sekitar 1.500 |
| v0.1 | 3.000 sampai 5.000 |
| v1.0 | 5.000 sampai 8.000 |

Kualitas lebih penting daripada jumlah. Lebih baik 3.000 contoh yang sudah diperiksa daripada 20.000 yang belum.

### Sumber dan lisensi

- Data sendiri: kode dari repo sendiri yang sudah jalan, dengan rahasia dibersihkan.
- Dataset terbuka di Hugging Face: hanya yang berlisensi permisif (Apache 2.0, MIT, CC-BY). Catat nama dan lisensinya.
- Data sintetis: dibuat dengan model berlisensi permisif, lalu diverifikasi (kode dijalankan, fakta dicek).
- Output dari layanan LLM berbayar: cek syarat layanannya dulu. Sebagian melarang dipakai untuk melatih model lain.

### Pembersihan

- Hapus duplikat (exact dan near-duplicate pada prompt).
- Pindai rahasia: API key, token, password, alamat IP internal, email pribadi.
- Buang contoh dengan kode yang gagal dijalankan.
- Pisahkan set eval sejak awal dan jangan pernah dimasukkan ke training. Cek kebocoran dengan pencocokan prompt.

## 4. Training (Colab T4)

### Lingkungan

| Item | Nilai |
|---|---|
| GPU | Tesla T4, 16 GB (sekitar 15 GB bisa dipakai) |
| Presisi | fp16 (T4 tidak mendukung bf16) |
| Library | Unsloth, atau transformers + peft + bitsandbytes + trl. Versi dikunci (pin) di requirements |
| Attention | Implementasi bawaan Unsloth atau xformers. FlashAttention 2 tidak tersedia di T4 |

### Konfigurasi awal

```yaml
base_model: Qwen/Qwen2.5-Coder-7B-Instruct
load_in_4bit: true
bnb_4bit_quant_type: nf4
compute_dtype: float16

lora:
  r: 16
  alpha: 32
  dropout: 0.0
  target_modules: [q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj]

train:
  max_seq_length: 2048
  per_device_batch_size: 2
  gradient_accumulation_steps: 8      # batch efektif 16
  learning_rate: 2.0e-4
  lr_scheduler: cosine
  warmup_steps: 0.05   # float = rasio (transformers v5; sebelumnya warmup_ratio)
  num_epochs: 1                       # naik ke 2 kalau loss masih turun dan eval membaik
  optimizer: adamw_8bit
  weight_decay: 0.01
  gradient_checkpointing: true
  seed: 3407
  save_steps: 100                     # simpan adapter ke Drive
  logging_steps: 10
  train_on_responses_only: true       # loss hanya dihitung di jawaban assistant
```

Penggunaan VRAM diperkirakan 9 sampai 12 GB dengan konfigurasi ini (estimasi). Kalau kena out-of-memory, turunkan `per_device_batch_size` ke 1 dan naikkan `gradient_accumulation_steps` ke 16, atau turunkan `max_seq_length` ke 1536.

### Waktu

Sebagai gambaran kasar: 5.000 contoh dengan rata-rata sekitar 600 token berarti sekitar 3 juta token per epoch. Kecepatan di T4 untuk 7B QLoRA kira-kira ribuan token per detik atau kurang, jadi satu epoch bisa memakan satu sampai beberapa jam (estimasi, ukur di run pilot). Rencanakan agar training bisa dilanjutkan dari checkpoint terakhir saat sesi putus.

### Checkpoint dan reproduksi

- Adapter disimpan ke `MyDrive/halo-3/adapters/run-XXX/` tiap `save_steps`.
- Setiap run menyimpan: config yang dipakai, hash dataset, versi library, seed, dan log loss.
- Satu run = satu folder. Jangan menimpa run lama.

## 5. Merge dan quantize

1. Merge adapter ke base dalam fp16, per shard (Unsloth `save_pretrained_merged`, atau skrip merge sendiri). Jangan memuat seluruh model fp16 sekaligus di RAM Colab gratis, karena bobot fp16 7B sekitar 15 GB.
2. Konversi ke GGUF dengan llama.cpp (`convert_hf_to_gguf.py`), lalu quantize dengan `llama-quantize`.
3. Hasilkan varian:

| Varian | Ukuran file (perkiraan) | Untuk |
|---|---|---|
| Q4_K_M | sekitar 4,7 GB | Default, laptop 16 GB |
| Q5_K_M | sekitar 5,4 GB | Laptop 16 GB yang longgar, kualitas sedikit lebih baik |
| Q3_K_M | sekitar 3,8 GB | Mode darurat laptop 8 GB |

4. Uji ulang varian GGUF dengan suite eval yang sama. Quantize bisa menurunkan kualitas, dan itu harus terlihat di angka.

## 6. Inference di laptop

### Perkiraan memori

- Bobot: sesuai tabel di atas.
- KV cache: arsitektur Qwen2.5-7B memakai 28 layer dan 4 KV head dengan dimensi 128. Dengan cache fp16, itu sekitar 56 KB per token, jadi sekitar 230 MB untuk 4096 token dan sekitar 460 MB untuk 8192 token (hasil hitung dari arsitektur, verifikasi dengan pengukuran).
- Overhead runtime: sekitar 0,3 sampai 0,6 GB.

Jadi Q4_K_M dengan konteks 4096 kira-kira butuh 5,5 sampai 6 GB. Di laptop 16 GB itu nyaman. Di laptop 8 GB, Windows dan aplikasi lain sudah memakai sebagian besar sisanya, sehingga hanya Q3_K_M dengan konteks 2048 dan aplikasi lain ditutup yang masuk akal.

### Parameter default

| Parameter | Code, Analyst | Chat, Design, Science |
|---|---|---|
| temperature | 0.2 sampai 0.3 | 0.5 sampai 0.7 |
| top_p | 0.9 | 0.9 |
| repeat_penalty | 1.05 | 1.05 |
| num_ctx | 4096 (2048 untuk mode 8 GB) | sama |

Suhu rendah di Code dan Analyst membantu mengurangi karangan.

### Contoh Modelfile (Ollama)

```
FROM ./mintdell-halo-3-Q4_K_M.gguf

PARAMETER temperature 0.3
PARAMETER top_p 0.9
PARAMETER repeat_penalty 1.05
PARAMETER num_ctx 4096

SYSTEM """Kamu Halo 3. Untuk tugas build, rencanakan dulu, tulis kode tanpa duplikasi, sertakan cara build/run dan test. Kalau tidak yakin soal API, versi, atau fakta, bilang tidak yakin dan sarankan cek dokumentasi."""
```

Template chat mengikuti ChatML. Pastikan template di Modelfile atau metadata GGUF cocok dengan yang dipakai saat training.

## 7. Evaluasi

### Suite

| Suite | Jumlah | Cara menilai |
|---|---|---|
| Code | 40 tugas | Unit test dijalankan di sandbox, plus cek format dan DRY |
| Analyst | 30 tugas | Query dijalankan pada data contoh, jawaban dibandingkan dengan kunci |
| Design | 30 tugas | Rubrik manual: struktur, aksesibilitas, kode valid |
| Science | 30 tugas | Kunci jawaban dan rubrik langkah |
| Chat | 30 tugas | Rubrik: ringkas, natural, bahasa benar |
| Anti-halu | 20 prompt | Lulus kalau model mengaku tidak yakin dan tidak mengarang |
| Sanity | HumanEval dan MBPP | Pembanding regresi terhadap base. Ukur sendiri, jangan hanya mengutip angka dari paper |

Rubrik untuk tiap tugas: 0 (salah), 1 (sebagian), 2 (benar dan sesuai format). Semua tugas dijalankan pada base Qwen dan Halo 3 dengan parameter sampling yang sama.

### Gate rilis

| Gate | Syarat |
|---|---|
| G1 | Kepatuhan format di suite Code minimal 90 persen |
| G2 | Skor kode lulus test tidak di bawah base (target: naik) |
| G3 | Anti-halu minimal 80 persen |
| G4 | Tidak ada domain yang turun lebih dari 3 poin persentase terhadap base |
| G5 | Memori dan kecepatan sesuai PRD (NFR-1 sampai NFR-3) |
| G6 | Model card, LICENSE, NOTICE, dan atribusi Qwen lengkap |
| G7 | Pemindaian rahasia dan data pribadi di dataset bersih |

Angka gate adalah proposal awal. Sesuaikan setelah baseline base model terukur.

## 8. Versioning

- Format: `halo-3-vMAJOR.MINOR`, misalnya `halo-3-v0.1`.
- Nama berkas GGUF: `mintdell-halo-3-v0.1-Q4_K_M.gguf`.
- Setiap rilis mencatat: hash dataset, run adapter yang dipakai, hasil eval, dan perbedaan dari versi sebelumnya (CHANGELOG).

## 9. Lisensi dan atribusi

- Base Qwen2.5-Coder-7B-Instruct berlisensi Apache 2.0. Sertakan salinan lisensi, pertahankan pemberitahuan hak cipta, dan nyatakan bahwa model ini hasil modifikasi.
- Model card menyebut base model, ringkasan data (sumber dan lisensi), hasil eval per domain, batasan, dan penggunaan yang tidak disarankan.
- Model card menyatakan jelas bahwa Halo 3 bukan alat medis dan tidak memberi diagnosis.
- Dataset yang dipublikasikan harus mengikuti lisensi sumbernya masing-masing.

## 10. Hal yang belum pasti

- Throughput training sebenarnya di T4 (ukur di pilot).
- Apakah `train_on_responses_only` dan rasio domain di atas menghasilkan keseimbangan yang baik, atau perlu disesuaikan.
- Kualitas Q3_K_M di tugas coding. Kalau turunnya besar, mode 8 GB lebih baik memakai varian Lite.
