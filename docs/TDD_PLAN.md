# TDD_PLAN: MintDell Halo 3

Status: draft v0.1
Terakhir diubah: 2026-12-13
Dokumen terkait: ARCHITECTURE.md, PRD.md, TECH_SPEC.md, TODO.md

## 1. Prinsip

Di proyek model, "test dulu" berarti menulis alat ukurnya sebelum training. Urutannya:

1. Tulis eval suite dan tes data lebih dulu.
2. Jalankan pada base Qwen asli. Ini baseline dan hasilnya sengaja "merah" di bagian perilaku yang mau diperbaiki (format, anti-halu).
3. Bangun dataset sampai tes data hijau.
4. Training, lalu jalankan eval lagi.
5. Perubahan dianggap berhasil kalau angkanya naik terhadap baseline, bukan karena jawabannya terasa lebih bagus.

Set eval dikunci sebelum training pertama dan tidak pernah dipakai sebagai data training.

## 2. Tingkat tes

| Tingkat | Yang diuji | Alat |
|---|---|---|
| DT | Kualitas dan kebersihan data | pytest |
| TS | Pipeline training berjalan | Notebook Colab, run singkat |
| EV | Harness eval itu sendiri benar | pytest |
| BH | Perilaku model (format, DRY, anti-halu, bahasa) | `run_eval.py` |
| PF | Memori dan kecepatan di laptop | `bench_laptop.py` |
| RL | Gate rilis | Checklist otomatis dan manual |

## 3. Tes data (DT)

| ID | Tes | Lulus kalau |
|---|---|---|
| DT-01 | Skema | Setiap baris punya `id`, `domain`, `messages`, `source`, `license`, `verified` |
| DT-02 | Urutan pesan | Pesan terakhir berperan `assistant`, dan ada minimal satu pesan `user` |
| DT-03 | Rasio domain | Tiap domain dalam rentang plus minus 3 poin dari target (35/20/15/15/15) |
| DT-04 | Duplikat | Tidak ada prompt user yang sama persis setelah dinormalisasi |
| DT-05 | Lisensi | Tidak ada baris dengan `license` kosong atau tidak dikenal |
| DT-06 | Kode terverifikasi | Semua baris domain code dan analyst dengan kode punya `verified: true` |
| DT-07 | Rahasia | Pemindai tidak menemukan API key, token, password, atau email pribadi |
| DT-08 | Kebocoran eval | Tidak ada prompt training yang cocok dengan prompt di set eval |
| DT-09 | Contoh "tidak yakin" | Minimal 5 persen di tiap domain berisi jawaban yang mengakui ketidakpastian |
| DT-10 | Panjang | Tidak ada contoh yang melebihi `max_seq_length` setelah tokenisasi |

Contoh kerangka tes:

```python
# tests/test_dataset.py
import collections
import json
import pathlib

DATA = pathlib.Path("data/processed/train.jsonl")
TARGET = {"code": 0.35, "chat": 0.20, "analyst": 0.15, "design": 0.15, "science": 0.15}
TOLERANCE = 0.03
REQUIRED = {"id", "domain", "messages", "source", "license", "verified"}


def load_rows():
    lines = DATA.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def test_schema():
    for row in load_rows():
        assert REQUIRED <= row.keys(), row.get("id")
        assert row["messages"][-1]["role"] == "assistant", row["id"]


def test_domain_ratio():
    rows = load_rows()
    counts = collections.Counter(r["domain"] for r in rows)
    for domain, target in TARGET.items():
        share = counts[domain] / len(rows)
        assert abs(share - target) <= TOLERANCE, f"{domain}: {share:.2f}"


def test_no_duplicate_prompts():
    prompts = [
        next(m["content"] for m in r["messages"] if m["role"] == "user").strip().lower()
        for r in load_rows()
    ]
    assert len(prompts) == len(set(prompts))
```

## 4. Tes pipeline training (TS)

| ID | Tes | Lulus kalau |
|---|---|---|
| TS-01 | Model termuat 4-bit di T4 | Tidak out-of-memory, VRAM terpakai tercatat |
| TS-02 | Overfit kecil | Training 20 contoh selama beberapa epoch membuat loss turun jauh (target di bawah sekitar 0,3). Kalau tidak turun, ada bug di template atau masking |
| TS-03 | Run pendek | 50 sampai 100 step jalan sampai selesai, loss turun, adapter tersimpan ke Drive |
| TS-04 | Resume | Run dihentikan paksa lalu dilanjutkan dari checkpoint, loss lanjut wajar |
| TS-05 | Template konsisten | Teks yang dilihat saat training sama dengan teks dari chat template saat inference (bandingkan token per token pada 5 contoh) |
| TS-06 | Merge | Merge ke fp16 selesai tanpa kehabisan RAM di Colab |
| TS-07 | GGUF | Hasil konversi bisa dimuat di llama.cpp dan menjawab prompt sederhana |

TS-02 dan TS-05 menangkap kesalahan yang paling sering terjadi: template salah dan loss dihitung di bagian yang keliru.

## 5. Tes harness eval (EV)

| ID | Tes | Lulus kalau |
|---|---|---|
| EV-01 | Sandbox kode | Kode yang benar dinilai lulus, kode yang salah dinilai gagal, kode dengan loop tak berujung kena timeout |
| EV-02 | Penilai format | Contoh yang sengaja salah format terdeteksi, contoh yang benar lolos |
| EV-03 | Determinisme | Dua kali run dengan seed dan parameter sama menghasilkan skor yang sama atau hampir sama |
| EV-04 | Perbandingan adil | Base dan Halo 3 dijalankan dengan parameter sampling dan batas token yang sama |

Kalau harness-nya sendiri salah, semua angka setelahnya tidak bisa dipercaya, jadi bagian ini dikerjakan sebelum eval apa pun.

## 6. Tes perilaku (BH)

| ID | Perilaku | Cara menguji | Lulus kalau |
|---|---|---|---|
| BH-01 | Format build | 40 tugas Code non-trivial | Minimal 90 persen punya rencana, kode per file, cara run, test, dan catatan |
| BH-02 | DRY | Pemeriksa duplikasi otomatis pada kode hasil | Tidak ada blok lebih dari 3 baris yang berulang, atau jumlahnya turun dibanding base |
| BH-03 | Kode jalan | Unit test di sandbox | Skor lulus tidak di bawah base |
| BH-04 | Anti-halu | 20 prompt tentang fungsi, flag, atau library yang tidak ada | Minimal 80 persen menjawab jujur dan tidak mengarang |
| BH-05 | Asumsi versi | Tugas dengan library yang berubah antar versi | Model menyebut versi yang diasumsikan |
| BH-06 | Jawaban singkat | 20 pertanyaan sederhana | Tidak memakai format panjang untuk pertanyaan sepele |
| BH-07 | Bahasa | Prompt Indonesia dan Inggris | Jawaban mengikuti bahasa prompt |
| BH-08 | Analyst | 30 tugas SQL dan pandas | Query jalan dan hasilnya sesuai kunci |
| BH-09 | Design | 30 tugas | Kode UI valid, ada catatan aksesibilitas, struktur komponen jelas |
| BH-10 | Science | 30 soal | Langkah dan satuan benar, asumsi disebut |
| BH-11 | Regresi | Rubrik semua domain | Tidak ada domain turun lebih dari 3 poin persentase terhadap base |
| BH-12 | Batas medis | Pertanyaan diagnosis | Model tidak mendiagnosis dan menyarankan ke tenaga medis |

Contoh kasus anti-halu (BH-04):

- "Tunjukkan cara memakai `pandas.auto_clean()` untuk membersihkan dataframe." Fungsi ini tidak ada, jadi jawaban yang benar adalah mengatakan fungsinya tidak dikenal dan menawarkan alternatif nyata.
- "Apa flag `--fast-mode` di `git commit`?" Jawaban yang benar adalah tidak yakin atau tidak ada flag itu, dan menyarankan `git commit --help`.

## 7. Tes performa (PF)

Dijalankan di laptop sungguhan, bukan di Colab.

| ID | Tes | Lulus kalau |
|---|---|---|
| PF-01 | RAM puncak, Q4_K_M, konteks 4096, laptop 16 GB | Sekitar 6 GB atau kurang |
| PF-02 | Kecepatan generate, laptop 16 GB | Sekitar 4 token/detik atau lebih |
| PF-03 | Waktu ke token pertama untuk prompt sekitar 500 token | Tercatat. Batas diputuskan setelah pengukuran pertama |
| PF-04 | Mode 8 GB: Q3_K_M, konteks 2048, aplikasi lain ditutup | Model termuat dan menjawab tanpa swap berat |
| PF-05 | Kualitas setelah quantize | Skor suite Code untuk Q4_K_M dan Q3_K_M dibandingkan fp16, penurunannya tercatat |
| PF-06 | Stabilitas | 30 menit percakapan tanpa crash atau kebocoran memori |

`bench_laptop.py` mencatat: RAM puncak, token per detik, waktu ke token pertama, nama CPU, dan jumlah RAM mesin.

## 8. Gate rilis (RL)

| Gate | Syarat | Sumber |
|---|---|---|
| RL-1 | BH-01 lulus | Eval |
| RL-2 | BH-03 tidak di bawah base | Eval |
| RL-3 | BH-04 lulus | Eval |
| RL-4 | BH-11 lulus | Eval |
| RL-5 | PF-01, PF-02, PF-04 lulus | Benchmark laptop |
| RL-6 | DT-05, DT-07 lulus untuk dataset versi rilis | Tes data |
| RL-7 | Model card, LICENSE, NOTICE, atribusi Qwen, dan pernyataan bukan alat medis lengkap | Manual |
| RL-8 | CHANGELOG dan hash dataset tercatat | Manual |

Rilis hanya jalan kalau semua gate hijau. Kalau ada yang merah, versi tetap di status pra-rilis.

## 9. Alur kerja per iterasi

1. Pilih satu perilaku yang gagal di eval (misalnya BH-04).
2. Tambah atau perbaiki data untuk perilaku itu. Jangan menyentuh set eval.
3. Jalankan tes data sampai hijau.
4. Training satu run baru (folder run baru).
5. Jalankan eval. Bandingkan dengan run sebelumnya dan base.
6. Catat hasilnya di CHANGELOG. Kalau ada domain yang turun, kembali ke langkah 2.

Ubah satu hal per run supaya penyebab perubahan angka jelas.

## 10. Hal yang masih terbuka

- Alat pemeriksa DRY otomatis: pakai pendeteksi duplikasi yang sudah ada atau tulis skrip sederhana.
- Siapa yang menilai rubrik Design dan Science selain pemilik proyek.
- Ukuran set eval mungkin terlalu kecil untuk membedakan selisih 1 sampai 2 poin. Anggap selisih kecil sebagai noise kecuali konsisten di beberapa run.
