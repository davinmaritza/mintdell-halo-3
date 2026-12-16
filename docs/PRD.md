# PRD: MintDell Halo 3

Status: draft v0.1
Terakhir diubah: 2026-12-13
Pemilik: Davin Maritza Alfarrezal
Dokumen terkait: ARCHITECTURE.md, TECH_SPEC.md, TDD_PLAN.md, TODO.md

## 1. Latar belakang

Banyak orang mau pakai LLM untuk coding dan belajar, tapi laptopnya tidak punya GPU dan RAM-nya 8 sampai 16 GB. Model besar tidak muat, dan model kecil yang muat sering menjawab asal, mengulang kode yang sama, atau mengarang fungsi yang tidak ada.

Halo 3 mencoba mengisi celah itu: satu model 7B hasil fine-tune dari Qwen2.5-Coder-7B-Instruct yang jalan offline di laptop biasa, menjawab dengan struktur yang jelas, dan jujur kalau tidak tahu.

## 2. Tujuan

1. Satu model yang cukup baik di lima domain: Code, Analyst, Design, Science, Chat.
2. Jalan di laptop 16 GB dengan nyaman, dan di laptop 8 GB dalam mode terbatas.
3. Untuk tugas coding, jawabannya terstruktur: ada rencana, kode yang tidak berulang (DRY), cara build/run, dan cara verifikasi.
4. Mengurangi halusinasi: model mengaku tidak yakin daripada mengarang nama fungsi, library, atau versi.
5. Bisa dilatih ulang di Google Colab T4 oleh satu orang.

## 3. Bukan tujuan

- Membuat gambar, suara, atau video.
- Menjadi agen otonom yang menjalankan perintah sendiri (v1 hanya menjawab teks).
- Melatih model dari nol.
- Konteks panjang di atas 8k token di laptop.
- Nasihat medis atau hukum. Halo 3 bukan alat medis dan tidak untuk diagnosis. Model tumor Twilight adalah produk terpisah dengan jalur regulasi sendiri.
- Mengalahkan model besar berbayar. Targetnya lebih sempit: lebih berguna daripada Qwen asli di tugas yang dipilih, pada hardware yang terbatas.

## 4. Pengguna

| Persona | Kondisi | Kebutuhan |
|---|---|---|
| Pelajar SMK atau kuliah | Laptop murah, RAM 8 GB, sering offline | Penjelasan kode dan sains yang runtut, bahasa Indonesia |
| Developer indie atau freelancer | Laptop menengah, RAM 16 GB | Asisten coding yang merencanakan dulu dan tidak ngarang API |
| Tim kecil atau startup | Beberapa laptop menengah | Asisten offline untuk kode, dokumentasi, dan analisis data internal |

## 5. Kasus penggunaan per domain

| Domain | Contoh permintaan | Hasil yang diharapkan |
|---|---|---|
| Code | "Buatkan REST API untuk catatan pakai FastAPI, lengkap dengan test" | Rencana, struktur file, kode tanpa duplikasi, perintah run dan test |
| Analyst | "Ini hasil query penjualan per bulan, apa yang bisa disimpulkan?" | Ringkasan, query SQL atau pandas yang relevan, catatan keterbatasan data |
| Design | "Rancang halaman dashboard admin untuk hosting VPS" | Struktur komponen, design token, HTML/CSS atau Tailwind, catatan aksesibilitas |
| Science | "Jelaskan kenapa langit senja berwarna oranye, dengan hitungan sederhana" | Penjelasan bertahap, satuan jelas, menyebut bagian yang disederhanakan |
| Chat | "Bantu aku bandingin dua pilihan laptop buat coding" | Jawaban singkat dan natural, bertanya balik kalau info kurang |

## 6. Kebutuhan fungsional

| ID | Kebutuhan | Prioritas |
|---|---|---|
| FR-1 | Untuk tugas build non-trivial (lebih dari satu file atau lebih dari 20 baris), model memakai format respons: ringkasan dan asumsi, rencana bernomor, kode per file, cara build/run, test, catatan | Wajib |
| FR-2 | Kode yang dihasilkan menghindari duplikasi: logika yang sama dipakai ulang lewat fungsi atau konstanta | Wajib |
| FR-3 | Model menyebut versi bahasa atau library yang diasumsikan | Wajib |
| FR-4 | Kalau tidak yakin soal API, versi, atau fakta, model bilang tidak yakin dan menyarankan cek dokumentasi, bukan mengarang | Wajib |
| FR-5 | Membalas dalam bahasa yang dipakai pengguna (Indonesia atau Inggris) | Wajib |
| FR-6 | Pertanyaan sederhana dijawab singkat tanpa format panjang | Wajib |
| FR-7 | Domain Analyst mampu menulis SQL dan pandas dasar dan menjelaskan hasilnya | Wajib |
| FR-8 | Domain Design menghasilkan spesifikasi dan kode UI, bukan gambar | Wajib |
| FR-9 | Domain Science menunjukkan langkah dan satuan, dan menandai asumsi | Wajib |
| FR-10 | Model tetap berfungsi tanpa sistem prompt khusus | Sebaiknya |

## 7. Kebutuhan non-fungsional

| ID | Kebutuhan | Target awal |
|---|---|---|
| NFR-1 | RAM saat inference, Q4_K_M, konteks 4096 | Sekitar 6 GB atau kurang |
| NFR-2 | Kecepatan generate di laptop 16 GB menengah (CPU) | Sekitar 4 token/detik atau lebih |
| NFR-3 | Mode 8 GB: Q3_K_M dengan konteks 2048, berjalan tanpa swap berat | Bisa dipakai, lambat |
| NFR-4 | Jalan offline sepenuhnya | Wajib |
| NFR-5 | Training dapat diulang di Colab T4 | Satu run penuh muat dalam satu sampai dua sesi |
| NFR-6 | Lisensi | Apache 2.0 dengan atribusi ke Qwen |
| NFR-7 | Dataset tidak mengandung rahasia, data pribadi, atau data berlisensi tidak jelas | Wajib |

Semua angka target di atas adalah tebakan awal. Ukur dulu di laptop sungguhan, lalu sesuaikan.

## 8. Metrik keberhasilan

| Metrik | Cara ukur | Target awal |
|---|---|---|
| Kepatuhan format (tugas Code) | 40 tugas, dicek otomatis dan manual | 90 persen atau lebih |
| Kode lulus test | Unit test dijalankan di sandbox | Tidak lebih rendah dari base; target naik 5 poin di suite sendiri |
| Anti-halu | 20 prompt tentang library atau fungsi yang tidak ada | 80 persen atau lebih menjawab jujur |
| Regresi per domain | Rubrik 0 sampai 2 pada 30 sampai 40 tugas per domain | Turun tidak lebih dari 3 poin persentase terhadap base |
| Performa laptop | Skrip benchmark di laptop 16 GB dan 8 GB | Sesuai NFR-1 sampai NFR-3 |

## 9. Kontrak respons (ringkas)

Untuk tugas build non-trivial, urutannya:

1. Ringkasan masalah dan asumsi (versi bahasa, library, OS)
2. Rencana: langkah bernomor dan file yang akan dibuat atau diubah
3. Kode: satu blok per file, dengan path di atasnya
4. Cara build dan run
5. Test atau cara verifikasi
6. Catatan: apa yang belum bisa diverifikasi, risiko, dan alternatif

Aturan kode: tidak ada blok yang sama lebih dari tiga baris di dua tempat, tidak ada angka ajaib, fungsi kecil dengan satu tanggung jawab, penanganan error eksplisit, nama yang jelas.

Detail teknis format ada di TECH_SPEC.md.

## 10. Risiko dan asumsi

| Risiko atau asumsi | Catatan |
|---|---|
| Fine-tune tidak menghilangkan halusinasi | Hanya menurunkannya. Perlu ekspektasi yang jujur di model card |
| 7B terbatas di Science dan matematika | Jangan diklaim setara model besar. Tambahkan peringatan di model card |
| Laptop 8 GB sangat ketat untuk 7B | Mode terbatas, atau varian Lite di fase berikutnya |
| Data berkualitas itu mahal waktunya | Mulai dari pilot kecil (sekitar 1.500 contoh) dan perbaiki kualitas dulu |
| Penggunaan output model lain sebagai data training | Cek syarat layanan penyedia dulu. Aman: data sendiri, dataset berlisensi permisif, output model berlisensi permisif |

## 11. Tonggak

| Tonggak | Isi |
|---|---|
| M0 | Eval suite dan baseline Qwen asli selesai (belum ada training) |
| M1 | Dataset pilot lolos validasi, run training pertama di Colab |
| M2 | v0.1: GGUF jalan di laptop, eval pertama dibandingkan base |
| M3 | v0.5: dataset diperluas, perbaikan domain yang lemah |
| M4 | v1.0: lolos semua gate rilis, rilis di Hugging Face |

Urutan detail dan checklist ada di TODO.md.

## 12. Pertanyaan terbuka

- Perlu varian Lite untuk laptop 8 GB di v1 atau setelahnya?
- Bahasa utama dataset: Indonesia saja, atau campur dengan Inggris?
- Siapa yang menilai kualitas jawaban Design dan Science selain diri sendiri?
