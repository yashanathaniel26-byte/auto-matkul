---
name: auto-matkul
description: >-
  Automatically identifies the university course (mata kuliah), inspects
  existing course context under ~/Documents/Kuliah (materi, tugas, ujian), and
  settles generated deliverables directly into the matching course subfolder
  and file. Use whenever the user invokes /auto-matkul, sends course context or
  materials/assignments from ~/Documents/Kuliah, or asks to understand a course
  context first and place/save the final output into the corresponding matkul
  directory.
---

# Auto Matkul (`/auto-matkul`)

Mengenali konteks mata kuliah di direktori `~/Documents/Kuliah`, memahami materi/tugas yang sudah ada di dalamnya, lalu menempatkan (*settle*) hasil pekerjaan langsung ke subfolder dan file target pada mata kuliah tersebut.

## Lokasi Root & Struktur Standar

- **Root utama mata kuliah aktif:** `/Users/yasernurtaxiano/Documents/Kuliah/01-Active`
- **Root arsip/administrasi:** `/Users/yasernurtaxiano/Documents/Kuliah/00-Administrasi`, `/Users/yasernurtaxiano/Documents/Kuliah/02-Archive` (dan folder semester lama seperti `smt 5` bila diminta eksplisit).
- **Struktur standar per mata kuliah:**
  - `<KODE>-<Nama-Matkul>/01-Materi/` — slide, modul, catatan kuliah, rangkuman materi.
  - `<KODE>-<Nama-Matkul>/02-Tugas/` — tugas individu/kelompok, KAK, laporan, kode, notebook, atau subfolder proyek (mis. `tubes/`, `dokumentasi/`).
  - `<KODE>-<Nama-Matkul>/03-Ujian/` — kisi-kisi, latihan soal, persiapan UTS/UAS.

> [!NOTE]
> Jika workspace aktif bukan `~/Documents/Kuliah`, perintah shell yang mengakses `~/Documents/Kuliah` mungkin ditolak oleh sandbox (`Operation not permitted`). Jalankan ulang perintah pembacaan/penulisan di direktori tersebut dengan `BypassSandbox: true` bila perlu, atau gunakan `read_file` / `write_file` dengan path absolut.

## Alur Kerja Wajib

### Fase 1: Pindai & Pahami Konteks Terlebih Dahulu

1. **Pindai direktori mata kuliah secara dinamis** menggunakan skrip bawaan agar selalu akurat mengikuti perubahan semester:
   ```bash
   python3 /Users/yasernurtaxiano/.gemini/config/skills/auto-matkul/scripts/scan_kuliah.py
   ```
   Gunakan `--query "<kata kunci>"` bila ingin memfilter berdasarkan topik, kode matkul, atau nama file.
2. **Identifikasi mata kuliah (matkul):**
   - Cocokkan nama/kode matkul, singkatan umum (lihat [matkul-map.md](./references/matkul-map.md)), istilah teknis dalam konteks yang dikirim pengguna, atau file yang sudah ada di `01-Materi` / `02-Tugas`.
   - Jika terdapat beberapa kandidat yang sama kuat atau tidak ada yang cocok, tanyakan klarifikasi singkat kepada pengguna sebelum menulis file apa pun.
3. **Baca konteks yang sudah ada di folder matkul terkait:**
   - Periksa isi `01-Materi/` dan `02-Tugas/` (serta `03-Ujian/` bila relevan).
   - Baca file referensi utama (PDF, PPTX/DOCX, `.md`, `.tex`, `.ipynb`, atau kode sumber) dengan `read_file` untuk memahami:
     - Topik, kerangka teori, atau instruksi tugas/KAK.
     - Identitas, bahasa (Indonesia/Inggris), gaya format, dan konvensi penamaan file yang sudah dipakai di folder tersebut.
     - Apakah ada proyek berkelanjutan (mis. folder `tubes/` atau dokumen draft yang perlu dilanjutkan).
4. **Mode "Pahami Dulu" (Two-Step):**
   - Jika pengguna baru mengirim konteks untuk dipelajari/disimpan dalam pemahaman percakapan (belum meminta pembuatan file output), ringkas hasil pemahaman secara singkat:
     - Mata kuliah & path folder yang terdeteksi.
     - Daftar file konteks utama yang sudah dibaca dan intisarinya.
     - Konfirmasi kesiapan menerima instruksi tugas/output berikutnya.
   - Jangan membuat file baru sebelum ada permintaan output dari pengguna.

### Fase 2: Tentukan Subfolder & Nama File Target

1. **Pilih subfolder tujuan sesuai jenis output:**
   - **Materi / Ringkasan / Catatan / Referensi** -> `01-Materi/`
   - **Tugas / Laporan / Kode / Notebook / Presentasi Tugas** -> `02-Tugas/` (atau subfolder proyek yang sudah ada seperti `02-Tugas/tubes/` bila relevan)
   - **Persiapan / Latihan / Jawaban UTS & UAS** -> `03-Ujian/`
   - **Dokumen administratif umum** -> `/Users/yasernurtaxiano/Documents/Kuliah/00-Administrasi/`
2. **Tentukan nama & format file:**
   - Jika pengguna menyebut file tertentu atau meminta pembaruan dokumen yang sudah ada, edit/perbarui file tersebut (atau buat versi baru bila berisiko menimpa file final tanpa konfirmasi).
   - Jika membuat file baru, ikuti konvensi penamaan di folder target (mis. pola `JenisTugas_Nama_NIM.<ext>` atau pola lain yang tampak pada file sebelumnya di folder itu).
   - Jangan pernah membuang atau meninggalkan hasil akhir di workspace lain (seperti `~/Downloads` atau `/tmp`).

### Fase 3: Hasilkan, Settle, dan Verifikasi

1. **Komposisi skill lain bila relevan:**
   - Untuk laporan formal Telkom University (`.tex`/`.pdf`), ikuti standar skill `laporanKuliahTelyu`, namun simpan file `.tex`, `assets/`, dan hasil kompilasi PDF langsung di folder tugas matkul target.
   - Untuk konversi/penulisan notebook atau skrip Python, ikuti standar skill terkait sambil langsung menulis ke folder matkul target.
2. **Tulis dan kompilasi langsung di path target:**
   - Gunakan `write_file` / `edit_file` ke path absolut di `/Users/yasernurtaxiano/Documents/Kuliah/...`.
   - Jika menghasilkan PDF (mis. via `tectonic`), kompilasi di folder target dan periksa hasil PDF secara visual dengan `read_file`.
3. **Verifikasi akhir:**
   - Pastikan file benar-benar tersimpan di direktori matkul target (`ls -lh` pada folder tujuan).
   - Laporkan kepada pengguna:
     - Mata kuliah dan subfolder tujuan yang dipilih beserta alasannya.
     - File konteks referensi yang digunakan.
     - Tautan klikabel `file://` ke seluruh file output yang berhasil di-*settle*.
