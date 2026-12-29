# auto-matkul

Agent Skill untuk mengenali mata kuliah secara otomatis, memahami konteks materi/tugas yang sudah ada di `~/Documents/Kuliah`, dan menempatkan (*settle*) output langsung ke subfolder dan file mata kuliah yang sesuai (`01-Materi`, `02-Tugas`, `03-Ujian`).

## Struktur

```text
auto-matkul/
├── SKILL.md                  # Definisi skill dan alur kerja agen
├── references/
│   └── matkul-map.md         # Pemetaan alias & kata kunci mata kuliah
└── scripts/
    └── scan_kuliah.py        # Pemindai dinamis direktori ~/Documents/Kuliah
```

## Instalasi

Salin folder `auto-matkul` ke direktori skill global Anda:

```bash
# Antigravity Global
cp -r auto-matkul ~/.gemini/config/skills/auto-matkul

# atau Codex / Shared Global
cp -r auto-matkul ~/.agents/skills/auto-matkul
```

## Penggunaan

- **Pahami konteks dulu:** kirim materi/tugas atau sebut mata kuliahnya agar agen memindai dan membaca isi `01-Materi/` dan `02-Tugas/` terlebih dahulu.
- **Langsung settle output:** panggil `/auto-matkul` saat meminta ringkasan materi, pengerjaan tugas, atau persiapan ujian agar hasilnya langsung tersimpan di folder mata kuliah terkait.
