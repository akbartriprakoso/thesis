# PRD — Proyek Penelitian Tesis MTI: Klasifikasi Daun Kelapa Sawit dengan EfficientNet

> **Jenis dokumen:** Product Requirements Document (PRD) yang diadaptasi menjadi spesifikasi pelaksanaan penelitian dan pipeline eksperimen, **bukan** persyaratan untuk aplikasi diagnosis siap produksi.  
> **Versi:** 1.2  
> **Tanggal:** 22 November 2026  
> **Status:** Draft operasional — belum disetujui pembimbing  
> **Judul sementara:** *Klasifikasi Penyakit Daun Kelapa Sawit Berbasis Citra Menggunakan Transfer Learning EfficientNet*  
> **Dokumen acuan:** [Salinan Draft Proposal Tesis, revisi 18 November 2026](https://docs.google.com/document/d/1x39pONmEXRXmdhUTwJk6Nb7pdiei7TYc/edit)

## 1. Ringkasan Eksekutif

Proyek ini meneliti klasifikasi **biner** kondisi daun kelapa sawit (*Elaeis guineensis*) dari citra RGB, menggunakan label **Sehat (Healthy)** dan **Sakit (Diseased)** sesuai dataset sumber. Arsitektur utama adalah **EfficientNet-B0** dan **EfficientNet-B2**, dibandingkan dengan **MobileNetV2** sebagai baseline internal. Penelitian menguji dua strategi transfer learning (*feature extraction* dan *fine-tuning*) serta dua pengaturan loss (*categorical cross-entropy* biasa dan berbobot kelas).

Penelitian berorientasi pada **perbandingan terkontrol yang dapat direproduksi**, dengan audit dataset, pencegahan kebocoran data, pemilihan model berdasarkan data validation, serta pelaporan evaluasi per kelas. Penelitian **bukan** diagnosis patogen spesifik dan tidak mengklaim superioritas EfficientNet sebelum eksperimen.

### Konvensi status

- **TERDOKUMENTASI:** tertulis pada proposal, tetapi belum tentu dilaksanakan atau disetujui.
- **TERVERIFIKASI:** ada bukti yang dapat diaudit (berkas, log, hasil, atau konfirmasi resmi).
- **BELUM TERVERIFIKASI:** belum tersedia bukti yang cukup.
- **USULAN:** tambahan operasional dari PRD yang membutuhkan penilaian peneliti/pembimbing.
- **MENUNGGU PERSETUJUAN:** perlu keputusan pembimbing/prodi.

**Status per 22 November 2026:** Bab I–III dan rancangan eksperimen **TERDOKUMENTASI**; arsip dataset V1, jumlah file aktual, integritas file, manifest, audit duplikasi, split berbasis grup, contoh citra beratribusi, dan pipeline pelatihan/evaluasi **TERVERIFIKASI** melalui pengujian terbatas; review label biologis independen, hasil eksperimen penuh, dan metrik penelitian **BELUM TERVERIFIKASI**; persetujuan judul, kelayakan sempro, dan jadwal akademik **MENUNGGU PERSETUJUAN**.

## 2. Pernyataan Masalah

Penilaian kinerja klasifikasi citra daun dapat bias karena citra duplikat, foto sumber yang berkorelasi, mutu label, perbedaan split, ketidaksesuaian preprocessing, dan pemakaian data uji untuk memilih model. Penelitian ini merancang pengujian pada satu rilis dataset dengan protokol audit, pelatihan, dan evaluasi yang konsisten.

**Batas klaim:** label *Sakit* adalah label dataset; bukan diagnosis jenis penyakit, penyebab biologis, atau rekomendasi agronomi. Klaim bahwa penelitian merupakan yang pertama menggunakan EfficientNet untuk sawit **tidak dibuat**.

## 3. Tujuan dan Pertanyaan Penelitian

### Tujuan

1. Membangun pipeline klasifikasi dua kelas dengan EfficientNet-B0 dan EfficientNet-B2.
2. Membandingkan keduanya dengan MobileNetV2 pada data dan aturan evaluasi yang sama.
3. Mengevaluasi feature extraction versus fine-tuning dan tanpa versus dengan class weighting.
4. Melaporkan macro-F1, recall kelas Sakit, precision, F1 per kelas, accuracy, weighted-F1, confusion matrix, dan analisis kesalahan.
5. Menyimpan manifest, konfigurasi, log, checkpoint, dan kode agar eksperimen dapat diulang.

### Research Questions

- **RQ1:** Bagaimana perbedaan macro-F1, recall kelas Sakit, dan accuracy pada EfficientNet-B0, EfficientNet-B2, serta MobileNetV2 menggunakan dataset dan split yang sama?
- **RQ2:** Bagaimana perubahan kinerja EfficientNet dari feature extraction ke fine-tuning?
- **RQ3:** Bagaimana dampak penggunaan class weighting dibandingkan tanpa pembobotan?

## 4. Stakeholder dan Kebutuhan Keputusan

| Pihak | Peran |
|---|---|
| Mahasiswa/peneliti | Audit dataset, mengimplementasikan eksperimen, menganalisis hasil, menulis tesis, mempertanggungjawabkan data |
| Dosen pembimbing | Memberi keputusan tentang judul, kontribusi, metode, revisi, dan kesiapan seminar |
| Penguji | Menilai argumentasi ilmiah, validitas, dan keterlacakan eksperimen |
| Program studi | Menentukan pedoman, persyaratan, dan jadwal akademik resmi |
| Pemilik dataset/publikasi | Sumber data dan karya yang harus diatribusikan |

## 5. Lingkup

### In Scope

- Dataset citra daun kelapa sawit berlabel Sehat/Sakit; klasifikasi **dua kelas**.
- Audit file, label, duplikasi, kedekatan visual, dan kelompok foto asal.
- Split train/validation/test dengan perhatian pada independensi sumber citra.
- Preprocessing, augmentasi train, transfer learning, evaluasi komparatif, dan analisis kesalahan.
- Penyusunan Bab I–V berdasarkan bukti nyata dan penyiapan artefak akademik.

### Out of Scope

- Identifikasi spesies patogen atau jenis penyakit spesifik; segmentasi, tingkat keparahan, diagnosis agronomi.
- Generalisasi lintas kebun, musim, perangkat tanpa pengujian eksternal.
- Aplikasi web/mobile, deployment API, dan sistem IoT siap produksi.
- Mengarang angka dataset, akurasi, sitasi, atau bukti penelitian.

## 6. Spesifikasi Dataset dan Status

| Atribut | Nilai dari proposal | Status |
|---|---|---|
| Nama | *Image Dataset of Oil Palm Leaf Diseases* | TERDOKUMENTASI |
| Sumber | Mendeley Data, versi 1, Rahmanto, Julianto, Arrahimi (2025) | TERDOKUMENTASI |
| DOI | https://doi.org/10.17632/cp65skff89.1 | TERDOKUMENTASI |
| Lisensi | CC BY 4.0 (sesuai proposal) | TERDOKUMENTASI |
| Healthy/Sehat | 684 citra | TERVERIFIKASI pada audit 22 Nov 2026 |
| Diseased/Sakit | 899 citra | TERVERIFIKASI pada audit 22 Nov 2026 |
| Total | 1.583 citra JPG | TERVERIFIKASI pada audit 22 Nov 2026 |
| Asal | Citra potongan daun kelapa sawit dari Kabupaten Tanah Laut (menurut deskripsi yang dikutip proposal) | TERDOKUMENTASI |

**Identitas artefak audit:** arsip V1 `cp65skff89_v1.zip` berukuran **137.334.296 byte**, SHA-256 **`60255F274E1A6663FEC698599CB580B2C6EF4186D9F0A68A5085EF0D7B6E806B`**. Seluruh 1.583 file dapat dibaca oleh Pillow; tidak ada duplikat persis berdasarkan SHA-256. Audit pHash menghasilkan tiga pasangan kandidat yang telah direview visual dan dipertahankan dalam grup sumber yang sama, bukan dieksklusi otomatis. Bukti tersedia di `data/audit/`, sedangkan split final dan metadatanya tersedia di `data/manifest_final.csv` dan `data/manifest_final.csv.meta.json`.

**Penting:** Proposal mengutip artikel Rahmanto dkk. (2024) yang memakai **1.119 citra (631 Sehat, 488 Sakit)**. Angka artikel ini **tidak sama** dengan angka rilis repositori 2025 dan **tidak boleh digabungkan**.

### Kebutuhan audit data

| ID | P | Requirement | Acceptance evidence |
|---|---|---|---|
| DATA-01 | P0 | Unduh rilis dataset versi 1 dan catat identitas sumber | Arsip asli, URL/DOI, tanggal akses dan checksum jika dapat dicatat |
| DATA-02 | P0 | Inventarisasi semua file dan label sumber | `manifest_raw.csv` berisi path, kelas, format, ukuran, hash |
| DATA-03 | P0 | Periksa file rusak dan duplikat persis | `audit_report.md` dan daftar file yang bermasalah |
| DATA-04 | P0 | Temukan kandidat duplikat dekat dengan perceptual hash dan review visual | Laporan pasangan mirip serta keputusan review |
| DATA-05 | P0 | Periksa kemungkinan citra berasal dari foto/daun/tanaman yang sama | `group_id` atau catatan keterbatasan jika identitas asal tidak tersedia |
| DATA-06 | P0 | Dokumentasikan pengecualian dan alasan tiap file | `exclusions.csv`, jumlah sebelum dan setelah audit |
| DATA-07 | P0 | Simpan manifest final dan split yang dibekukan | `manifest_final.csv` berisi label, hash, `group_id`, split |
| DATA-08 | P1 | Siapkan contoh visual kelas asli berikut atribusi | Gambar dari dataset yang benar-benar diperoleh, bukan ilustrasi acak |

**Kebijakan label:** Tidak mengubah kategori berdasarkan dugaan pribadi. Label meragukan ditandai untuk review dan dapat dikeluarkan dengan alasan terdokumentasi; jangan mengasumsikan jenis patogen dari tampilan citra.

## 7. Metodologi dan Kebutuhan Eksperimen

### 7.1 Split dan pencegahan data leakage

- Target **train 70% / validation 15% / test 15%**; seed awal **42**.
- Pembagian dilakukan **setelah audit** dan sebisa mungkin mempertahankan proporsi kelas tanpa memecah kelompok foto sumber.
- Jika ada banyak crop/foto dari satu daun/tanaman/foto asal, seluruhnya ditempatkan pada subset yang sama.
- Jika proporsi aktual bergeser akibat pengelompokan, laporkan komposisi final.
- Test set dibekukan sebelum pelatihan; jangan dipakai untuk memilih epoch, hyperparameter, threshold, atau arsitektur.
- Angka split pada tabel proposal adalah **ilustrasi**, bukan hasil pembagian yang sudah dijalankan.
- Augmentasi diterapkan **setelah split**, hanya pada train.

### 7.2 Preprocessing

| Model | Ukuran input | Bobot awal |
|---|---|---|
| EfficientNet-B0 | 224 × 224 | ImageNet |
| EfficientNet-B2 | 260 × 260 | ImageNet |
| MobileNetV2 | 224 × 224 | ImageNet |

- Konversi RGB, resize dengan metode interpolasi/penanganan rasio aspek yang dicatat.
- Sesuaikan skala piksel dengan kontrak TensorFlow/Keras per backbone.
- **Hindari normalisasi/rescaling ganda** pada implementasi EfficientNet Keras yang telah menormalisasi internal.
- Validation dan test hanya resize serta preprocessing, **tanpa augmentasi**.

**Augmentasi train yang direncanakan:** horizontal flip probabilitas **0,5**, rotasi maksimum **±15°**, zoom maksimum **±10%**, dan perubahan kecerahan maksimum **±15%**. Tinjau sampel hasil augmentasi sebelum eksperimen final.

### 7.3 Arsitektur dan pelatihan

**Classifier head:** Global Average Pooling → Dropout **0,3** → Dense(2, softmax).

**Feature extraction (tahap A):** backbone dibekukan; Adam, learning rate awal **1×10⁻³**; maksimum **30 epoch**, *early stopping patience* **5**; checkpoint terbaik menurut **validation macro-F1**.

**Fine-tuning (tahap B):** mulai dari checkpoint terbaik tahap A dengan backbone dan loss yang sama, buka blok akhir dengan nama layer yang terdokumentasi; Batch Normalization tetap dibekukan/mode inferensi; Adam **1×10⁻⁵**, maksimum **30 epoch**, *early stopping patience* **5**; gunakan validation macro-F1 untuk checkpoint. Tahap B adalah **kelanjutan tahap A**, bukan eksperimen sepenuhnya independen.

**Pengaturan bersama:** batch size awal **16**, seed **42**. Replikasi seed **123** dan **2026** adalah rencana bersyarat kapasitas; jumlah pengulangan **hanya dilaporkan jika benar-benar dijalankan**.

### 7.4 Loss

- **CE:** categorical cross-entropy biasa.
- **Weighted CE:** categorical cross-entropy dengan bobot berdasarkan **train saja**:

  `w_c = N_train / (2 × n_c)`

  dengan `N_train` total data latih dan `n_c` jumlah data latih kelas `c`.

Tidak ada oversampling/focal loss pada ruang eksperimen utama.

### 7.5 Matriks 12 konfigurasi

| Kode | Backbone | Strategi | Loss |
|---|---|---|---|
| E01 | EfficientNet-B0 | Feature extraction | CE |
| E02 | EfficientNet-B0 | Feature extraction | Weighted CE |
| E03 | EfficientNet-B0 | Fine-tuning | CE |
| E04 | EfficientNet-B0 | Fine-tuning | Weighted CE |
| E05 | EfficientNet-B2 | Feature extraction | CE |
| E06 | EfficientNet-B2 | Feature extraction | Weighted CE |
| E07 | EfficientNet-B2 | Fine-tuning | CE |
| E08 | EfficientNet-B2 | Fine-tuning | Weighted CE |
| M01 | MobileNetV2 | Feature extraction | CE |
| M02 | MobileNetV2 | Feature extraction | Weighted CE |
| M03 | MobileNetV2 | Fine-tuning | CE |
| M04 | MobileNetV2 | Fine-tuning | Weighted CE |

Fine-tuning setiap pasangan model–loss **harus** menggunakan checkpoint feature extraction pasangannya, bukan checkpoint lain.

### 7.6 Aturan seleksi model dan evaluasi

1. Pilih checkpoint dan konfigurasi terbaik berdasarkan **validation macro-F1**.
2. Jika skor sama, gunakan **recall kelas Sakit** sebagai kriteria pembeda sesuai proposal.
3. Pilih kandidat terbaik untuk **masing-masing** backbone: B0, B2, MobileNetV2.
4. Bekukan semua keputusan, kemudian lakukan evaluasi pada **test set yang sama** untuk tiga kandidat terpilih.
5. Dilarang melakukan tuning ulang berdasarkan hasil test; jangan menggunakan test sebagai validation kedua.
6. Laporkan accuracy, precision, recall, F1 tiap kelas, macro-F1, weighted-F1, confusion matrix, serta *support* kelas.
7. Analisis salah prediksi: *false negative* (Sakit diprediksi Sehat) dan *false positive*, berikut kemungkinan kaitannya dengan kualitas citra.
8. Jangan menyatakan perbedaan signifikan secara statistik tanpa prosedur uji yang sah.

## 8. Kebutuhan Pipeline

| ID | P | Kebutuhan | Acceptance criteria |
|---|---|---|---|
| SYS-01 | P0 | Loader dataset berbasis manifest | Semua sampel dilacak ke file sumber dan split yang benar |
| SYS-02 | P0 | Pemeriksaan group leakage | Tidak ada `group_id` yang muncul di beberapa subset berdasarkan informasi tersedia |
| SYS-03 | P0 | Config eksperimen terpusat | Run merekam backbone, seed, loss, strategi, preprocessing |
| SYS-04 | P0 | Training dua tahap | Checkpoint tahap B berasal dari tahap A yang tepat |
| SYS-05 | P0 | Log dan checkpoint | History, epoch terpilih, metrik validation, dan checkpoint tersimpan |
| SYS-06 | P0 | Isolasi test set | Model terpilih sebelum evaluasi test; tidak ada tuning pada test |
| SYS-07 | P0 | Evaluator | Confusion matrix dan metrik per kelas dihitung dari label/prediksi nyata |
| SYS-08 | P1 | Error analysis | Daftar file false negative/positive beserta penjelasan batasan |
| SYS-09 | P1 | Reprodusibilitas | Versi pustaka, environment, perangkat, konfigurasi, hash manifest tercatat |
| SYS-10 | P1 | Ekspor artefak tesis | Hasil evaluasi dapat ditelusuri ke run dan checkpoint tertentu |

### Struktur direktori implementasi

```text
thesis-efficientnet/
├── PRD_Tesis_EfficientNet.md
├── README.md
├── requirements.txt
├── configs/
│   ├── data.yaml
│   └── experiments.yaml
├── data/
│   ├── raw/
│   ├── audit/
│   ├── extracted/
│   └── manifest_final.csv
├── src/
│   ├── audit_dataset.py
│   ├── freeze_split.py
│   ├── prepare_proposal_examples.py
│   ├── config.py
│   ├── data_pipeline.py
│   ├── models.py
│   ├── train.py
│   ├── run_matrix.py
│   ├── evaluate.py
│   ├── select_models.py
│   └── smoke_test.py
├── tests/
│   └── test_pipeline_contract.py
├── runs/
├── reports/
│   ├── audit_report.md
│   ├── results_summary.csv
│   └── figures/
└── thesis/
    ├── proposal/
    ├── bab4/
    └── bab5/
```

## 9. Persyaratan Nonfungsional

| ID | Persyaratan | Bukti |
|---|---|---|
| NFR-01 | Reprodusibilitas | Konfigurasi, kode, seed, manifest, versi library, dan command terdokumentasi |
| NFR-02 | Integritas akademik | Tidak ada fabrikasi data, hasil, jurnal, maupun sitasi |
| NFR-03 | Traceability | Tiap metrik terhubung ke manifest, run, dan checkpoint |
| NFR-04 | Data isolation | Tidak ada group leakage yang teridentifikasi; keterbatasan dicatat |
| NFR-05 | Validitas interpretasi | Klaim hanya untuk label sehat–sakit, bukan diagnosis patogen |
| NFR-06 | Lisensi | Penggunaan citra dan kutipan menyebut sumber serta atribusi CC BY 4.0 |
| NFR-07 | Kegagalan terpantau | Run gagal ditandai, tidak ditulis sebagai eksperimen berhasil |

## 10. Kriteria Penerimaan / Definition of Done

### Gate G0 — Proposal
- [x] Bab I–III tersusun sebagai draf.
- [x] RQ, dataset sumber, model, dan skenario eksperimen tercantum.
- [ ] Judul dan klasifikasi biner mendapat keputusan pembimbing.
- [ ] Research gap diperkuat dari literatur yang diverifikasi.
- [ ] Kesesuaian format dengan pedoman resmi UPN diperiksa.
- [ ] Syarat administratif sempro dikonfirmasi.

### Gate G1 — Dataset (*blocking* sebelum pelatihan final)
- [x] File dataset berhasil diunduh dan diinventarisasi.
- [x] Jumlah file aktual per kelas tersedia: 684 Sehat dan 899 Sakit.
- [x] Berkas rusak dan duplikat diperiksa; tidak ditemukan berkas rusak atau duplikat SHA-256. Tiga kandidat pHash telah direview. Label biologis independen tetap di luar cakupan audit teknis.
- [x] Manifest final dan catatan pengecualian tersedia.
- [x] Split dibekukan dengan pemeriksaan tidak ada group leakage berdasarkan 18 folder sumber yang tersedia. Keterbatasan identitas daun/foto asal tetap dicatat.
- [x] Contoh citra asli dengan atribusi CC BY 4.0 dapat digunakan dalam proposal; tersedia contact sheet, caption, dan jejak `image_id`/SHA-256 di `reports/figures/proposal_samples/`.

### Gate G2 — Implementasi
- [x] Loader, preprocessing, dan augmentasi diverifikasi pada file nyata dengan smoke test TensorFlow/Keras; ketiga backbone dan skenario fine-tuning berhasil menjalankan satu langkah gradient.
- [ ] MobileNetV2 dapat menghasilkan training run dengan log.
- [ ] EfficientNet-B0 dan B2 dapat menghasilkan training run dengan log.
- [ ] Konfigurasi, checkpoint, dan perangkat aktual tercatat.

### Gate G3 — Evaluasi
- [ ] Konfigurasi yang benar-benar dieksekusi terdokumentasi.
- [ ] Model dipilih berdasarkan validation sebelum test.
- [ ] Evaluasi test dan confusion matrix tersedia untuk tiga kandidat terpilih.
- [ ] Analisis kesalahan dan keterbatasan dikerjakan.
- [ ] Tidak ada metrik rekaan atau klaim signifikansi tanpa pengujian.

### Gate G4 — Penyelesaian akademik
- [ ] Bab IV–V berdasarkan eksperimen nyata.
- [ ] Semua referensi penting dapat ditelusuri dan mendukung klaim.
- [ ] Revisi pembimbing diselesaikan dan didokumentasikan.
- [ ] Syarat dan jadwal resmi seminar/sidang dipenuhi.

**Tidak menetapkan target akurasi minimum fiktif.** Syarat utama hasil adalah validitas metode, transparansi, reproducibility, dan analisis yang jujur.

## 11. Timeline Kerja Internal (USULAN)

| Target | Luaran | Dependensi |
|---|---|---|
| 22–24 Nov 2026 | Keputusan awal judul/cakupan, mulai inventaris dataset | Akses dataset dan konsultasi pembimbing |
| 24–30 Nov 2026 | Audit data, manifest, dan revisi proposal | Gate G1 |
| 1–7 Des 2026 | Pipeline, baseline MobileNetV2, dan validasi kode | Manifest dan split terkunci |
| 8–14 Des 2026 | Pelatihan EfficientNet-B0/B2 dan logging | Komputasi tersedia |
| 15–21 Des 2026 | Evaluasi, analisis kesalahan, Bab IV–V | Run selesai dan keputusan validation terkunci |
| 22–31 Des 2026 | Revisi dan tindak lanjut akademik | Jadwal resmi, konsultasi, persetujuan |

> Ini **target internal** yang diusulkan per 22 November, bukan jadwal resmi sempro/sidang atau jaminan kelulusan Desember 2026. Bila gate belum selesai, jadwal harus disesuaikan; jangan menghilangkan audit atau mengarang hasil untuk mengejar tenggat.

## 12. Risiko Utama

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Duplikasi atau crop dari foto asal tersebar antar-split | Performa terlihat terlalu tinggi | Hash/pHash, pemeriksaan visual, dan group-based split |
| Metadata 1.583 berbeda dari berkas aktual | Perencanaan pembagian salah | Hitung berkas, tulis distribusi akhir secara transparan |
| Label hanya sehat/sakit, judul terdengar seperti diagnosis spesifik | Klaim keliru | Konfirmasi judul dengan pembimbing; batasi kesimpulan |
| Research gap kurang kuat untuk tingkat S2 | Persyaratan kontribusi dipertanyakan | Matriks studi terbaru, kontribusi eksperimen terukur |
| GPU/waktu tidak mencukupi untuk semua run | Keterlambatan | Catat kapasitas; prioritaskan run utama, laporkan cakupan aktual |
| Preprocessing berbeda tidak semestinya | Perbandingan tidak valid | Uji input tensor dan dokumentasikan kebijakan per backbone |
| Model dipilih memakai hasil test | Bias seleksi | Freeze test; seluruh pemilihan berdasarkan validation |
| Jadwal resmi tidak sesuai target internal | Penundaan administrasi | Periksa kalender akademik dan persyaratan prodi |

## 13. Matriks Traceability

| RQ | Eksperimen | Indikator | Artefak bukti |
|---|---|---|---|
| RQ1 | Kandidat terbaik B0 vs B2 vs MobileNetV2 | Macro-F1, recall Sakit, accuracy | Tabel test, confusion matrix, checkpoint dan manifest |
| RQ2 | E01–E03; E02–E04; E05–E07; E06–E08 | Selisih validation macro-F1 dan recall | Log checkpoint feature extraction dan fine-tuning |
| RQ3 | CE vs Weighted CE pada backbone/strategi yang sama | Macro-F1, recall Sakit | Log, rumus bobot kelas dari train, hasil validation |

**Catatan:** Semua 12 konfigurasi menghasilkan bukti perbandingan melalui validation. Hanya kandidat terbaik dari tiap backbone yang masuk evaluasi test final sesuai rancangan, sehingga klaim yang memerlukan test untuk semua konfigurasi tidak boleh dibuat.

## 14. Keputusan Terbuka

| ID | Pertanyaan | Status |
|---|---|---|
| DEC-01 | Apakah judul “Penyakit Daun” tetap atau diperjelas sebagai “Kondisi Kesehatan Daun”? | MENUNGGU PERSETUJUAN pembimbing |
| DEC-02 | Apakah kontribusi eksperimen biner memadai untuk tesis MTI? | MENUNGGU PERSETUJUAN pembimbing |
| DEC-03 | Apa format dan jumlah minimal referensi menurut pedoman resmi? | BELUM TERVERIFIKASI |
| DEC-04 | Apakah metadata foto asal tersedia untuk group-based split? | BELUM TERVERIFIKASI |
| DEC-05 | Apa spesifikasi GPU dan batas durasi run? | BELUM TERVERIFIKASI |
| DEC-06 | Apa tanggal dan persyaratan resmi sempro/sidang? | BELUM TERVERIFIKASI |
| DEC-07 | Berapa seed yang benar-benar akan dijalankan? | USULAN tergantung sumber daya |

## 15. Backlog Prioritas

### P0 — Harus selesai lebih dahulu
- [x] Unduh dataset versi 1.
- [x] Buat manifest mentah, audit file, dan dokumentasi eksklusi.
- [x] Tentukan kelompok sumber folder dan split final tanpa kebocoran berdasarkan informasi yang tersedia.
- [ ] Konsultasikan judul dan kelayakan kontribusi kepada pembimbing.

### P1 — Implementasi dan penelitian
- [x] Implementasi dan uji loader, preprocessing, augmentasi, serta koneksi model pada file nyata.
- [ ] Jalankan baseline dan EfficientNet, simpan log/checkpoint.
- [ ] Seleksi konfigurasi melalui validation, evaluasi test hanya setelah keputusan terkunci.
- [ ] Analisis kesalahan, susun Bab IV–V.

### P2 — Penyempurnaan
- [ ] Verifikasi metadata dan dukungan seluruh referensi utama.
- [ ] Sesuaikan format dengan pedoman resmi UPN.
- [ ] Siapkan presentasi sempro/sidang berdasarkan ketentuan.
- [ ] Rapikan README, dokumentasi reproduksi, dan pengarsipan.

## 16. Referensi Kerja

- [Salinan Draft Proposal Tesis](https://docs.google.com/document/d/1x39pONmEXRXmdhUTwJk6Nb7pdiei7TYc/edit)
- [Folder referensi jurnal](https://drive.google.com/drive/folders/1t6gM_u_-Irr70m6Ru9S8mbMSNrquty-o?usp=drive_link)
- Rahmanto, Julianto, dan Arrahimi (2025). *Image Dataset of Oil Palm Leaf Diseases*, Mendeley Data v1. https://doi.org/10.17632/cp65skff89.1
- Tan dan Le (2019). *EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks*. https://proceedings.mlr.press/v97/tan19a.html
- Atila dkk. (2021). *Plant leaf disease classification using EfficientNet deep learning model*. https://doi.org/10.1016/j.ecoinf.2020.101182
- Ong, Ong, dan Lee (2022). *Image-based oil palm leaves disease detection using convolutional neural network*. https://doi.org/10.32890/jict2022.21.3.4
- Arianda dan Hadiwandra (2025). Studi klasifikasi daun sawit dengan MobileNetV2. https://doi.org/10.37859/coscitech.v6i3.10306

> Referensi di atas adalah **referensi yang dicantumkan dalam proposal**; PRD ini bukan audit bibliografi primer yang lengkap. Jangan menganggap metadata atau isi semua publikasi telah diverifikasi mandiri hanya karena tercantum di sini.

## 17. Riwayat Perubahan

| Versi | Tanggal | Perubahan |
|---|---|---|
| 1.0 | 22 Nov 2026 | PRD operasional diturunkan dari proposal terbaru; menetapkan requirement, gate, artefak, backlog, risiko, dan traceability tanpa menambahkan hasil eksperimen yang belum ada. |
| 1.1 | 22 Nov 2026 | Menambahkan bukti audit dataset V1 aktual, identitas arsip, hasil validasi 1.583 citra, review kandidat duplikat, manifest final, dan split berbasis 18 folder sumber. |
| 1.2 | 22 Nov 2026 | Menambahkan contoh citra proposal beratribusi, konfigurasi 12 eksperimen, pipeline TensorFlow/Keras, runner matriks, seleksi validation, evaluasi test, dan smoke test enam skenario backbone/strategi. |

---

**Tindakan berikutnya:** Masukkan [contact sheet](reports/figures/proposal_samples/proposal_samples_healthy_diseased.jpg) dan atribusi [attribution.md](reports/figures/proposal_samples/attribution.md) ke proposal, kemudian minta keputusan pembimbing untuk **DEC-01/DEC-02**. Pipeline sudah lolos smoke test; training final baru dijalankan setelah kapasitas komputasi dan keputusan metodologi tersedia.
