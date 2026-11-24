# EfficientNet Oil-Palm Leaf Thesis

Penelitian ini membandingkan EfficientNet-B0, EfficientNet-B2, dan MobileNetV2 untuk klasifikasi biner daun kelapa sawit **Sehat** dan **Sakit**. Acuan operasional utama terdapat pada `PRD_Tesis_EfficientNet.md`.

## Dataset

- Dataset: *Image Dataset of Oil Palm Leaf Diseases*
- DOI: <https://doi.org/10.17632/cp65skff89.1>
- Versi: 1
- Lisensi: CC BY 4.0
- Arsip yang digunakan: `data/raw/cp65skff89_v1.zip`
- SHA-256 arsip: `60255F274E1A6663FEC698599CB580B2C6EF4186D9F0A68A5085EF0D7B6E806B`

## Audit dataset

Persiapkan environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Jalankan audit:

```powershell
python src/audit_dataset.py --input "data/extracted/Image Dataset of Oil Palm Leaf Diseases" --source-archive data/raw/cp65skff89_v1.zip --output data/audit
```

Audit menghasilkan:

- `data/audit/manifest_raw.csv`
- `data/audit/exact_duplicates.csv`
- `data/audit/near_duplicate_candidates.csv`
- `data/audit/exclusions.csv`
- `data/audit/audit_report.md`
- `data/audit/source_metadata.json`

Duplikat dekat wajib ditinjau secara visual. Skrip tidak mengecualikan pasangan hanya berdasarkan pHash.

## Freeze split

Setelah review manual, jalankan:

```powershell
python src/freeze_split.py --manifest data/audit/manifest_raw.csv --exclusions data/audit/exclusions.csv --output data/manifest_final.csv --seed 42
```

Manifest final mempertahankan seluruh folder sumber dalam satu subset. Test set harus dibekukan sebelum pemilihan model dan tidak boleh digunakan untuk tuning.

## Contoh citra proposal

```powershell
python src/prepare_proposal_examples.py
```

Perintah tersebut membuat dua berkas contoh, contact sheet, caption usulan, dan atribusi CC BY 4.0 di `reports/figures/proposal_samples/`.

## Training

TensorFlow hanya dijalankan dengan Python 3.13 atau versi yang lebih lama. Python 3.14 tidak didukung oleh dependensi TensorFlow saat proyek ini disiapkan.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Jalankan satu eksperimen feature extraction:

```powershell
python src/train.py --experiment E01
```

Fine-tuning harus menggunakan checkpoint feature extraction pasangannya:

```powershell
python src/train.py --experiment E01
python src/train.py --experiment E03
```

Pilih kandidat validation terbaik per backbone:

```powershell
python src/select_models.py
```

Evaluasi test hanya dilakukan setelah keputusan validation dibekukan:

```powershell
python src/evaluate.py --run-dir runs/E01
```

Setiap run menyimpan konfigurasi ter-resolusi, versi environment, hash manifest, history, checkpoint, dan keputusan pemilihan validation. Evaluasi menyimpan prediksi, confusion matrix, metrik per kelas, false negative, dan false positive.

Sebelum training penuh, validasi pipeline dengan satu batch tanpa bobot ImageNet:

```powershell
python src/smoke_test.py --experiment M01
```

Uji alur lengkap hingga checkpoint dan history tanpa menjalankan penelitian penuh:

```powershell
python src/train.py --experiment M01 --run-prefix smoke_ --max-epochs 1 --steps-per-epoch 2 --validation-steps 2
```

Tinjau urutan seluruh 12 eksperimen beserta dependensi fine-tuning:

```powershell
python src/run_matrix.py
```

Jalankan matriks secara berurutan setelah memastikan komputasi dan keputusan metodologi siap:

```powershell
python src/run_matrix.py --execute
```

## Revisi proposal dengan bukti audit

Dokumen sumber tidak ditimpa. Untuk menghasilkan versi proposal yang memuat hasil audit aktual dan contoh citra beratribusi:

```powershell
python src/update_proposal_audit.py
```

Hasil disimpan sebagai `proposal/Salinan DRAFT PROPOSAL TESIS - Audit 22 Nov 2026.docx`.

Tambahkan referensi terbaru yang telah diverifikasi SINTA 2/3 dan terbit 2026:

```powershell
python src/update_proposal_references.py
```

Hasil disimpan sebagai `proposal/Salinan DRAFT PROPOSAL TESIS - Audit + Referensi SINTA 22 Nov 2026.docx`.

## Batas klaim

Label `Sakit` adalah label sumber dataset. Hasil penelitian tidak mengidentifikasi jenis patogen, tingkat keparahan, atau diagnosis agronomi.
