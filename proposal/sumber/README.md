# Sumber proposal tesis

File sumber untuk `proposal/Proposal Tesis - Kebocoran Data dan Strategi Transfer Learning EfficientNet.docx`.
File Word tersebut tetap versi utama. Kalau Anda mengeditnya langsung di Word, file di folder ini tidak ikut berubah.

| Folder | Isi |
|---|---|
| `gambar/` | Diagram dalam PNG (yang dipakai di Word) dan SVG (bisa diedit), skrip pembuatnya, contoh citra, dan logo sampul |
| `dokumen/` | Skrip penyusun file Word: teks BAB I–III (`bab1.js`–`bab3.js`) dan 50 referensi beserta peringkat SINTA (`refs.json`) |
| `analisis/` | Simulasi kebocoran data (`leak_sim.py`) dan penghitung parameter EfficientNet (`count_params.py`) |

| Gambar di proposal | File |
|---|---|
| Gambar 2.1 Kerangka pemikiran penelitian | `gambar/kerangka.png` |
| Gambar 3.1 Blok diagram penelitian | `gambar/blok.png` |
| Gambar 3.2 Contoh citra kelas Sehat dan Sakit | `gambar/contoh_citra.jpg` |
| Gambar 3.3 Skema pembagian data | `gambar/split.png` |
| Gambar 3.4 Arsitektur EfficientNet dan strategi FE, PFT, FFT | `gambar/arsitektur.png` |
| Gambar 3.5 Flowchart implementasi eksperimen | `gambar/flow.png` |

## Menjalankan ulang

Perintah di bawah dijalankan dari root repo.

**Diagram.** Ubah teks atau posisi kotak di `gambar/fig_<nama>.py`, lalu:

```bash
cd proposal/sumber/gambar
python fig_blok.py          # menulis blok.svg
node render.js blok.svg     # menulis blok.png (perlu Playwright dan Chromium)
```

Tanpa Playwright, buka file SVG di browser atau Inkscape, lalu ekspor ke PNG.

**Simulasi kebocoran** (angka pada Tabel 3.5):

```bash
python proposal/sumber/analisis/leak_sim.py data/manifest_final.csv
```

**Jumlah parameter** (Tabel 2.1 dan Tabel 3.8; perlu TensorFlow dari `requirements.txt`):

```bash
python proposal/sumber/analisis/count_params.py
```

**File Word.** Perlu Node.js, Python 3, LibreOffice, dan `pdftotext` (poppler). Jalankan di Linux, macOS, atau WSL:

```bash
cd proposal/sumber/dokumen
npm install
./make.sh                   # menulis proposal/sumber/dokumen/proposal.docx
```

`make.sh` menyusun dokumen, merendernya ke PDF untuk membaca nomor halaman daftar isi, lalu mengulang sampai nomor halaman stabil. Hasilnya tidak menimpa file Word di folder `proposal/`.
