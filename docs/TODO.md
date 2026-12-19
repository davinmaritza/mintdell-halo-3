# TODO: MintDell Halo 3

Status: draft v0.1
Terakhir diubah: 2026-12-13
Dokumen terkait: PRD.md, TECH_SPEC.md, TDD_PLAN.md, ARCHITECTURE.md

Kerjakan berurutan. Tiap fase punya "selesai kalau" supaya jelas kapan boleh lanjut.

## Fase 0: Persiapan

- [x] Buat repo `halo-3` dengan struktur dari ARCHITECTURE.md (2026-12-13)
- [x] Buat folder `MyDrive/halo-3/` (data, adapters, merged, gguf, logs) - dibuat 2026-12-13, ID folder di ARCHITECTURE.md
- [x] Siapkan `requirements.txt` dengan versi library dikunci (2026-12-13)
- [x] Buat repo Hugging Face private: `seinsui/mintdell-halo-3` dan `seinsui/mintdell-halo-3-GGUF` (2026-12-13). Catatan: akun HF aktif adalah `seinsui`, bukan `davinmaritza`
- [x] Cek model card Qwen2.5-Coder-7B-Instruct: lisensi dan syarat atribusi - Apache 2.0, tidak gated (2026-12-13)
- [x] Cek ketersediaan nama "Halo" di Hugging Face dan DJKI (2026-12-17, PDKI pdki-indonesia.dgip.go.id, tab Normal/Merek) - HF: nama `halo-3` bebas, tapi "Halo 3" merek Microsoft/Xbox. DJKI: pencarian persis "HALO 3" dan "MINTDELL HALO 3" tidak ada data; tetapi "HALO" saja 328 data (185 berstatus Didaftar/Dalam Proses bila disaring), termasuk "Halo+" Telkomsel (kelas 35/38) dan yang paling relevan "Halo AI" DID2025081583, TM Didaftar, kelas 9, "perangkat lunak kecerdasan buatan", pemilik PT AFG VENTURA TEKNOLOGI. Kesimpulan: nama BELUM aman untuk rilis publik sebagai merek software AI — unsur dominan HALO ramai dan ada kemiripan kelas 9 yang persis. Sebelum rilis: penelusuran PDKI lanjutan (fonetik + kelas 9/42) lewat konsultan KI terdaftar; Disclaimer PDKI sendiri menyatakan hasil ini bukan jaminan.

Selesai kalau: repo dan Drive siap, lisensi base sudah dibaca.

## Fase 1: Alat ukur dulu (TDD)

- [x] Tulis set eval: 40 Code, 30 Analyst, 30 Design, 30 Science, 30 Chat (2026-12-14)
- [x] Tulis 20 prompt anti-halu (2026-12-14)
- [x] Tulis sandbox untuk menjalankan kode eval (dengan timeout)
- [x] Tulis `run_eval.py` dan tes harness (EV-01 sampai EV-04)
- [x] Jalankan eval pada Qwen2.5-Coder-7B-Instruct asli, simpan sebagai baseline (2026-12-15, Kaggle T4 karena kuota GPU Colab habis; `baseline-qwen.json` 180 records)
- [x] Jalankan HumanEval dan MBPP pada base sebagai pembanding regresi (2026-12-16, Kaggle T4 x2; HumanEval 146/164 = 0.8902, MBPP 770/974 = 0.7906; `logs/humaneval-mbpp-baseline.json`, SHA256 `ef8246d4...afc0` terverifikasi setelah ekstraksi dari kernel)
- [x] Kunci set eval (jangan diubah setelah ini tanpa alasan dan catatan) (2026-12-16; tag `eval-set-v1` pada commit ini — 180 tugas: code 40, analyst/design/science/chat @30, antihalu 20)

Selesai kalau: ada tabel baseline per domain.

## Fase 2: Dataset pilot (sekitar 1.500 contoh)

- [x] Tulis `build_dataset.py` dan `validate_dataset.py`
- [x] Tulis tes data DT-01 sampai DT-10
- [x] Kumpulkan data Code dari repo sendiri (kode yang sudah jalan, rahasia dibersihkan) (2026-12-16; 6 contoh code diadaptasi dari scripts/sandbox.py, eval_harness.py, validate_dataset.py, model_client.py repo ini + 1 contoh tidak-yakin tentang fungsi yang tidak ada di eval_harness.py; semua lolos eksekusi build_dataset, DT-07 hijau)
- [x] Tulis contoh format build lengkap (rencana, kode, run, test, catatan), mulai dari 50 contoh buatan tangan (2026-12-16; code format-build 86 baris di seed 250 — pilot 1.500 tercapai 2026-12-17)
- [x] Tulis contoh refactor DRY (sebelum dan sesudah) (2026-12-16; 4 contoh di seed)
- [x] Tulis contoh "tidak yakin" di tiap domain (minimal 5 persen) (2026-12-16; DT-09 hijau di validator)
- [x] Kumpulkan data Analyst, Design, Science, Chat dari sumber berlisensi permisif atau buatan sendiri (2026-12-16; buatan sendiri — pilot 1.500 tercapai 2026-12-17: code 525, chat 300, analyst/design/science @225, validator 0 pelanggaran)
- [x] Verifikasi semua kode di data dengan menjalankannya, isi kolom `verified` (2026-12-16; `build_dataset.py` sandbox, 250 lolos 0 dibuang)
- [x] Pindai rahasia dan data pribadi (2026-12-16; DT-07 + validator 0 pelanggaran)
- [x] Cek kebocoran terhadap set eval (2026-12-16; `validate_dataset.py --eval data/eval` 0 pelanggaran)
- [x] Semua tes data hijau (2026-12-16; runner manual 19/19 PASS — pytest tidak terpasang di python lokal)

Selesai kalau: `train.jsonl` pilot lolos DT-01 sampai DT-10. (2026-12-17: 1.500 baris, 0 dibuang, 0 pelanggaran.)

## Fase 3: Smoke test training di Colab T4

- [x] Buat notebook `02_train_qlora_t4.ipynb` (mount Drive, load 4-bit, pasang LoRA) (2026-12-16; versi Kaggle `02_train_qlora_kaggle.ipynb` juga dibuat, TS-01..07 belum dijalankan)
- [x] TS-01: model termuat tanpa out-of-memory, catat VRAM (2026-12-17, Kaggle T4 x2: VRAM terpakai 2.66 GB)
- [x] TS-05: bandingkan template training dan inference (2026-12-17: log "template konsisten")
- [x] TS-02: overfit 20 contoh, loss harus turun jauh (2026-12-17: loss 1.8706 -> 0.0007 di log_history)
- [x] TS-03: run 50 sampai 100 step, adapter tersimpan ke Drive (2026-12-17; 60 step sesuai `max_steps=60` — tiga loss terakhir di log berurutan sampai akhir run — dan `adapter-final` tersimpan di Kaggle working `/kaggle/working/halo3-adapters/run-smoke`, status COMPLETE; belum dipindah ke Drive)
- [x] TS-04: hentikan paksa lalu resume dari checkpoint (2026-12-17, Kaggle 02 v7 COMPLETE: fase A berhenti paksa di step 30 via callback, Trainer baru resume dari checkpoint-20 -> step 60, runtime fase B 449,9 detik)
- [x] Catat throughput token per detik dan perkiraan waktu per epoch (2026-12-17, Kaggle 02 v7: 251.272 token nominal / 776,0 detik = 323,8 token/detik; 1,44 samples/detik; token subset 4.487, full 1.600 baris = 378.543 token; estimasi 1 epoch full 100 step ≈ 19,5 menit via token / 18,5 menit via step)
- [x] TS-06 dan TS-07 lebih awal: coba merge dan konversi GGUF pada adapter percobaan, supaya masalah RAM ketahuan sekarang (2026-12-17, notebook Kaggle 03 COMPLETE: merge FP16 di CPU dari adapter smoke v3 -> merged-fp16; GGUF F16 15.237.853.280 byte -> Q4_K_M 4.683.080.192 byte, sha256 `45f129cedb3272fc962abd14f1add12b0b04872ebedc9209758071bc150ab03c`; output versi hanya GGUF final)

Selesai kalau: pipeline dari data sampai GGUF jalan, walaupun modelnya belum bagus.

## Fase 4: Run pertama (v0.1)

- [x] Latih pada dataset pilot, satu epoch penuh (run-001) (2026-12-17, Kaggle 02 v8 COMPLETE: MODE=full, 100 step = 1 epoch 1.600 baris / 378.543 token, loss 1,989 -> 0,443, train_runtime 2069 detik (183 token/detik nominal), adapter-final di `/kaggle/working/halo3-adapters/run-001/adapter-final`)
- [x] Jalankan eval, bandingkan dengan baseline (2026-12-17, Kaggle `04-eval-run001-kaggle` v1 COMPLETE: adapter run-001 dari dataset `davinmaritza/halo3-run001-adapter`, sha256 safetensors `808201e6...a90`; 180/180 tugas tergred `logs/eval-run001.json`, sha256 `a429c3da...689a`, parameter identik baseline)
- [x] Tulis catatan: domain mana yang naik, turun, atau tetap (base -> run-001: code 0,175 -> 0,675 (+20 tugas), science 0,000 -> 0,400 (+12), antihalu 0,200 -> 0,650 (+9), design 0,033 -> 0,200 (+5), chat 0,767 -> 0,800 (+1), analyst 0,000 -> 0,000 (tetap 0/30); total 35/180 -> 82/180, gained 50 tugas, lost 3 (`chat-006`, `chat-024`, `design-002`); kegagalan dominan analyst: semua 30 gagal `must_include` format `key=value` persis (mis. `sumatera=260000`) dan sebagian kode tidak self-contained (`no such table: sales`, assert nilai salah); science 6 tugas gagal blok 'Rencana'; code 6 tugas `AssertionError` pada kode jawaban)
- [x] Putuskan perbaikan data untuk iterasi berikutnya (satu hal per run) (run-002 satu perubahan: perbaiki data analyst saja — contoh training analyst wajib mencetak baris jawaban persis `label=value` huruf kecil tanpa pemisah ribuan/spasi, dan kode contoh selalu self-contained (CREATE TABLE + INSERT sendiri, assert cocok dengan nilai terhitung); domain lain tidak diubah supaya sebab-akibat jelas, perluasan dataset Fase 5 menyusul sebagai run terpisah)

Selesai kalau: ada tabel perbandingan base dan v0.1, dan daftar perbaikan data.

## Fase 5: Perluasan data dan iterasi (v0.5)

- [x] Perluas dataset ke 3.000 sampai 5.000 contoh (2026-12-17: batch Fase 5 pertama +100 -> 1.600 baris; code 560, chat 320, analyst/design/science @240; build lolos 1.600, 0 dibuang, validator 0 pelanggaran. 2026-12-18: batch perluasan Fase 5a +236 -> 1.884 baris (analyst 324, chat 352, code 632, design 276, science 300; science/code parametrik +132, analyst task baru +36, design +36, chat +32 net; build 0 dibuang, validator 0 pelanggaran, rerun sandbox analyst label=value 84/84 ok). 2026-12-18 batch Fase 5b +1.116 -> 3.000 baris (code +418 parametrik 10 keluarga fungsi, chat +248, analyst +126 dari 6 dataset sales baru x 21 tugas `label=value`, design +174, science +150; code 1.050, chat 600, analyst/design/science @450; build sandbox 3.000 lolos 0 dibuang, validator 0 pelanggaran, prompt unik 3.000/3.000)
- [x] Tambah data untuk domain yang paling lemah (2026-12-17: batch analyst label=value run-002 +48 contoh dari 4 dataset sales baru — kode self-contained, assert nilai terhitung, cetak baris `label=value` dan kutip persis di blok Test; analyst 240 -> 288, total 1.648 baris, build 0 dibuang, validator 0 pelanggaran, rerun sandbox 48/48 ok; domain lain tidak diubah)
- [x] Cek rasio domain tetap sesuai target (2026-12-18, dataset 1.648: code 560 = 34,0% (target 35), chat 320 = 19,4% (20), analyst 288 = 17,5% (15 — sengaja di atas target karena batch run-002, satu perubahan), design/science @240 = 14,6% (15); rasio menyimpang hanya pada analyst sesuai keputusan satu perubahan; 2026-12-18 dataset 3.000: code 1.050 = 35,0% (target 35), chat 600 = 20,0% (20), analyst/design/science @450 = 15,0% (15) — rasio persis target)
- [x] Training run-002 dan seterusnya (satu perubahan per run) (2026-12-17, Kaggle 02 v10 COMPLETE: MODE=full hanya perubahan data analyst label=value, 103 step = 1 epoch 1.648 baris / 418.359 token, loss 1,926 -> 0,396, train_runtime 2178 detik (192,1 token/detik nominal), adapter-final di `/kaggle/working/halo3-adapters/run-002/adapter-final`, dataset `davinmaritza/halo3-run002-adapter` ready; 2026-12-18 run-004: Kaggle 02 v12 COMPLETE, MODE=full 1 epoch data perluasan 1.884 baris / 495.344 token, 118 step, loss 1,789 -> 0,366, train_runtime 2505 detik, adapter-final run-004, dataset `davinmaritza/halo3-run004-adapter` ready; 2026-12-18 run-005: Kaggle 02 v13 COMPLETE, MODE=full 1 epoch data 3.000 baris / 822.504 token, 188 step, loss 1,844 -> 0,244, train_runtime 4582 detik, adapter-final run-005, dataset `davinmaritza/halo3-run005-adapter` ready (versi lengkap 7 berkas) — eval run-005 menyusul)
- [x] Ulangi eval setiap run, catat di CHANGELOG (2026-12-18, Kaggle `04-eval-run002-kaggle` v1 COMPLETE: run-002 92/180 = 51,1% vs run-001 82/180 = 45,6% vs baseline 35/180 = 19,4% — analyst 0->2 (pertama lulus: analyst-022, analyst-029), code 27->29, science 12->14, antihalu 13->16, design 6->7, chat tetap 24; gained 14 tugas, lost 4 (`antihalu-012`, `code-023`, `code-030`, `design-016`) kemungkinan noise sampling; analyst tersisa didominasi assert nilai salah pada kode jawaban + kunci label region/bulan yang tidak ada di prompt (`sumatera=` vs data `utara`) - lihat `logs/eval-run002.json`; 2026-12-18 run-005 (Kaggle `04-eval-run005-kaggle` COMPLETE, data final 3.000): 78/180 = 43,3% - analyst 2/30, antihalu 14/20, chat 25/30, code 26/40, design 7/30, science 4/30; vs run-004 89/180 gained 8 lost 19, vs terbaik run-002/run-003 92/180 turun 14 - perluasan ke 3.000 tidak memberi keuntungan bersih, adapter terbaik tetap run-002 untuk Fase 6; lihat `logs/eval-run005.json`)
- [x] Tinjau apakah perlu dua epoch atau konfigurasi LoRA lain (2026-12-18: run-003 2 epoch data identik run-002 — Kaggle 02 v11 COMPLETE 206 step loss 1,946 -> 0,332 runtime 4097 detik; eval run-003 92/180 sama dengan run-002 92/180 (gained 13, lost 13, analyst tetap 2/30) — epoch kedua tidak memberi keuntungan bersih, keputusan: tetap 1 epoch, konfigurasi LoRA (r16/alpha32) tidak diubah)

Selesai kalau: BH-01 sampai BH-04 mendekati target dan tidak ada regresi besar di domain mana pun. (2026-12-18 penilaian: semua item kerja Fase 5 tercentang dan lima run terekam di CHANGELOG; BH-04 run-002 16/20 = 80% dan BH-11 (tidak ada domain di bawah base) terpenuhi, BH-03 skor code di atas base, tetapi BH-01 proksi eval code run terbaik 72,5% belum 90% dan BH-02 belum ada pemeriksa duplikasi otomatis di harness — Fase 5 ditutup sebagai iterasi data; run-004 89/180 dan run-005 (data 3.000) 78/180 tidak dipakai, science run-005 anjlok 14->4, model terpilih tetap run-002.)

## Fase 6: Laptop nyata

- [x] Hasilkan GGUF Q4_K_M, Q5_K_M, dan Q3_K_M (2026-12-18: Q4_K_M dari adapter run-002 selesai — Kaggle `03-merge-gguf-kaggle` v3 COMPLETE, merged-fp16 -> GGUF f16 15.237.853.280 byte -> Q4_K_M 4.683.080.192 byte, sha256 `3ca05fc4a2c504bbf0a964dd74024bf8c369de3ceb1a6850aad05ef2f11a5190`, tanpa traceback; Q5_K_M dan Q3_K_M: kernel baru `03-merge-gguf-q5q3-kaggle` v1 COMPLETE 2026-12-18 (notebook `notebooks/03_merge_gguf_q5q3_kaggle.ipynb`, dataset `davinmaritza/halo3-run002-adapter`, Q4 tidak dibuat ulang) — Q3_K_M 3.808.397.824 byte terverifikasi di VM (`20e48107...ba5aa6`); Q5_K_M 5.444.837.888 byte ditarik ke VM Halo-3 (`/root/pf05/q5dl/gguf/halo3-run002-q5_k_m.gguf`, sha256 `1f76225f653a622f3dc16a23bd820a6236ff48c9562403707fdc7eef4eae17b4`, terverifikasi 2026-12-18 19:20 WIB) — ketiga varian terverifikasi sha256, item ditick; skor Code Q5_K_M PF-05 selesai 26/40 = 0,650 di `logs/eval-pf05-q5k_m.json` (eval VM mulai 19:21, selesai 19:54 WIB, elapsed 2.012,2 dtk); 2026-12-18 GGUF yang sama diverifikasi di VM Halo-3 — sha256sum cocok `3ca05fc4...`, `ollama create halo-3-run002`, bench PF-02 VM: cold 3,36 tok/s approx (gagal gate), warm 4,23 tok/s approx (lolos ≥4,0) di `logs/bench-run002-vm-cold.json` + `logs/bench-run002-vm-warm.json`, sampel generasi enam blok benar 188 token/34,1 dtk = 5,5 tok/s aktual)
- [x] Tulis `bench_laptop.py` (2026-12-16; `scripts/bench_laptop.py`, run nyata menunggu GGUF)
- [x] Jalankan PF-01 sampai PF-03 di laptop 16 GB (Axioo HYPE 5) (2026-12-18 laptop nyata, bukan VM: PF-01 `ollama ps` SIZE 5,1 GB konteks 4096 100% CPU — lolos ≤±6 GB; PF-02 cold 1,62 tok/dtk approx GAGAL gate ≥4,0 dan warm 3,91 tok/dtk approx GAGAL tipis (VM warm 4,23 lolos) — `logs/bench-run002-laptop-cold.json` + `warm.json`, model-file sha256 `3ca05fc4...5190` terverifikasi; PF-03: TTFT sungguhan tidak terukur di endpoint non-streaming, latency penuh cold 77,8 dtk / warm 35,5 dtk tercatat di PF-02)
- [x] Jalankan PF-04 di laptop 8 GB (pinjam atau batasi RAM dengan cara lain) (2026-12-18: tidak ada laptop 8 GB, simulasi VM via SSH — Q3_K_M run-002 (3.808.397.824 byte, sha256 `20e48107...ba5aa6` dari kernel Kaggle `03-merge-gguf-q5q3-kaggle` yang COMPLETE), konteks 2048, ollama di bawah batas cgroup MemoryMax 8 GiB + swap 0 (`scripts/pf04_vm_test.sh`): termuat dan menjawab, latency 25,1 dtk, 143 token/20,7 dtk = 6,9 tok/dtk aktual di VM, RAM puncak cgroup 4.042.547.200 byte, swap 0 — pass, `logs/bench-run002-vm-pf04-q3.json`; run kedua via transient unit konsisten 6,4 tok/dtk; proxy Q4_K_M sebelumnya juga lolos di `logs/bench-run002-vm-pf04-proxy.json`. Catatan: simulasi VM i7-13700K 16 GB yang dibatasi, bukan laptop fisik 8 GB — kecepatan di laptop 8 GB belum terbukti)
- [x] PF-05: bandingkan kualitas fp16 dan tiap quantize (2026-12-18 di VM via SSH, bukan laptop — suite Code 40 tugas, temperature 0.2, max_tokens 1024, seed 3407, `scripts/pf05_vm_run.py`: Q4_K_M 25/40 = 0,625 di `logs/eval-pf05-q4k_m.json`, Q3_K_M 28/40 = 0,700 di `logs/eval-pf05-q3k_m.json`, Q5_K_M 26/40 = 0,650 di `logs/eval-pf05-q5k_m.json`, dibandingkan fp16 run-002 29/40 = 0,725 di `logs/eval-run002.json` — penurunan Q4 −0,100, Q3 −0,025, dan Q5 −0,075; selisih Q3 di atas Q4 hanya 3 tugas, jauh di dalam derau sampel 40 tugas, jadi bukan bukti Q3 lebih baik. Catatan: runner `pf05_vm_run.py` menulis partial per tugas dan harus diluncurkan sebagai transient systemd unit/setsid, karena run_eval dari SSH biasa dimatikan SIGTERM oleh pembersihan session scope logind saat sesi SSH putus)
- [x] PF-06: tes stabilitas 30 menit (2026-12-18 laptop nyata: 408 iterasi, 0 crash, pass — `logs/bench-run002-laptop-pf06.json`; sampel RSS null karena psutil tidak terpasang di venv, jadi bukti stabilitasnya 0 crash dari 408 iterasi, bukan kurva RSS; PF-02 di run yang sama 3,23 tok/dtk approx, konsisten gagal tipis)
- [x] Putuskan: apakah 8 GB cukup dengan Q3_K_M, atau perlu varian Lite (2026-12-18: cukup menurut bukti yang ada — PF-04 simulasi VM 8 GiB lolos dengan Q3_K_M (puncak 4,04 GB, swap 0) dan PF-05 Q3_K_M hanya turun 0,025 dari fp16, jadi tidak perlu varian Lite baru untuk 8 GB. Batas keputusan: ini simulasi VM yang dibatasi + skor suite Code 40 tugas, bukan laptop fisik 8 GB — kecepatan dan kualitas di laptop 8 GB nyata tetap belum terbukti; item GGUF ditick terpisah setelah Q5_K_M terverifikasi di VM, sha256 `1f76225f...e17b4`)

Selesai kalau: ada angka RAM, kecepatan, dan kualitas per varian, dan keputusan soal 8 GB.

## Fase 7: Rilis v1.0

- [ ] Semua gate RL-1 sampai RL-8 hijau (2026-12-18 penilaian pra-rilis untuk model terpilih run-002: RL-1 BH-01 MERAH — proksi Code 29/40 = 72,5% di bawah syarat format build ≥90%; RL-2 BH-03 HIJAU — code 29/40 tidak di bawah base 7/40; RL-3 BH-04 HIJAU pas — anti-halu 16/20 = 80%; RL-4 BH-11 HIJAU — tidak ada domain di bawah base; RL-5 MERAH — PF-01 lolos (5,1 GB) dan PF-04 simulasi VM 8 GiB lolos, tetapi PF-02 laptop warm 3,91 tok/dtk di bawah gate ≥4,0; RL-6 — DT-05/DT-07 lolos pada build dataset 1.648 (validator 0 pelanggaran), snapshot hash rilis 1.648 belum disimpan terpisah; RL-7 — MODEL_CARD diperbarui dan LICENSE/NOTICE ditambahkan 2026-12-18, sisa: pernyataan bukan alat medis sudah ada di kartu, checklist manual terakhir menunggu keputusan nama; RL-8 — CHANGELOG lengkap, hash dataset 3.000 tercatat, hash 1.648 menyusul. Sesuai TDD_PLAN §8, rilis tetap pra-rilis sampai RL-1 dan RL-5 hijau; nama "Halo 3" juga belum aman untuk publik (Fase 0) sehingga upload publik ditahan)
  - Siklus run-006 untuk RL-1 (2026-12-19): dataset 3.015 baris (+15 contoh menutup 4 kelas kegagalan run-002: file I/O self-contained 8, import Counter 2, edge case LRU/indeks/None 4, kata kunci prompt 1), Kaggle `02-train-qlora-kaggle` v14 COMPLETE 12:35 WIB: 189 step = 1 epoch, loss 1,840 → 0,178, 4.538 detik (183,2 token/dtk), adapter dipublikasikan notebook sebagai dataset `davinmaritza/halo3-run006-adapter` (7 berkas). Eval run-006 (`04-eval-run006-kaggle` v2) COMPLETE: **89/180**, per domain analyst 2/30, antihalu 16/20, chat 25/30, code **27/40 = 67,5%**, design 4/30, science 15/30 (`logs/eval-run006.json`) — vs run-002/run-003 92/180 dan baseline 35/180. Hasil: hipotesis "tambah contoh tertarget" TIDAK menaikkan skor code (29→27, dalam derau), RL-1 tetap MERAH. Keputusan: tidak mengulang siklus dengan hipotesis yang sama; opsi berikutnya butuh keputusan dj (mis. oversample domain code, epoch/LoRA lain, atau berhenti sebagai v1 pra-rilis dengan nama baru).
- [x] Tulis `MODEL_CARD.md`: base model, data, hasil eval per domain, batasan, penggunaan yang tidak disarankan (2026-12-18: `release/MODEL_CARD.md` diisi angka nyata run-002 — eval 92/180 per domain, tabel PF-05 quantize, performa laptop Fase 6; status pra-rilis karena RL-1/RL-5 merah)
- [x] Sertakan LICENSE, NOTICE, atribusi Qwen, dan pernyataan bahwa ini modifikasi (2026-12-18: `LICENSE` Apache-2.0 + `NOTICE` atribusi Qwen/Qwen Team dan pernyataan modifikasi)
- [x] Cantumkan bahwa Halo 3 bukan alat medis (2026-12-18: di `release/MODEL_CARD.md` bagian Batasan dan di `NOTICE`)
- [x] Tulis `Modelfile` untuk Ollama (2026-12-18: `release/Modelfile`, FROM `./halo3-run002-q4_k_m.gguf`, num_ctx 4096; varian Q3_K_M 8 GB num_ctx 2048 dicatat di README)
- [ ] Upload bobot dan GGUF ke Hugging Face, ubah dari private ke public
- [x] Tulis README dengan cara pakai di Ollama dan llama.cpp (2026-12-18: bagian "Running the model (pre-release)" — tabel varian GGUF + sha256, langkah Ollama terverifikasi smoke test di VM 21:22 WIB (create dari `release/Modelfile` + generate non-kosong), llama.cpp sebagai jalur alternatif yang belum termasuk pengukuran Fase 6)
- [x] Catat CHANGELOG dan hash dataset (hash run-002 1.648 baris `69ca32be39401de236179537781e3faf4b6f32541b187f94521a52131f0dd303` dan 3.000 baris `8f596150a95eee3592bcbfef195fa4e617bf4d51dcfc27ce8d55a5e0b310fe00` tercatat di `CHANGELOG.md`)

Selesai kalau: model bisa diunduh dan dijalankan orang lain mengikuti README saja.

## Fase 8: Opsional setelah v1

- [ ] Varian Lite untuk laptop 8 GB (cek lisensi ukuran modelnya dulu)
- [ ] Sistem prompt per domain, kalau ternyata membantu di eval
- [ ] Tambahan data bahasa Indonesia
- [ ] Pertimbangkan tool-use atau retrieval untuk versi berikutnya
- [ ] Evaluasi oleh orang lain untuk domain Design dan Science

## Risiko yang perlu dipantau

- [ ] Merge fp16 kehabisan RAM di Colab (diuji di Fase 3)
- [ ] Satu domain mendominasi dan merusak yang lain (dipantau lewat BH-11)
- [ ] Laptop 8 GB tidak kuat untuk 7B (diputuskan di Fase 6)
- [ ] Data berlisensi tidak jelas masuk ke training (dijaga DT-05)

## Catatan

- Satu perubahan per run, supaya sebab dan akibat jelas.
- Jangan menimpa folder run lama di Drive.
- Kalau Colab putus, lanjutkan dari checkpoint terakhir, jangan mulai ulang.
