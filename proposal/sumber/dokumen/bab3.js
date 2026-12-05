module.exports = (h) => {
  const { P, PN, H1, H2, H3, List, CapT, Tbl, AfterTable, Fig, Eq, M, N, frac, sub, Source, D } = h;
  const C = D.AlignmentType.CENTER;
  const R = D.AlignmentType.RIGHT;
  const GRAY = "F2F2F2";

  // carton table rows: kelas, karton, citra, foto, komponen, peran
  const cartons = [
    ["Sakit", "karton1", "81", "41", "SK1 (karton1 + karton2)", "Pengembangan"],
    ["Sakit", "karton2", "75", "35", "SK1", "Pengembangan"],
    ["Sakit", "karton3", "96", "46", "SK2 (karton3 + karton 4)", "Pengembangan"],
    ["Sakit", "karton 4", "75", "35", "SK2", "Pengembangan"],
    ["Sakit", "karton5", "92", "44", "SK3", "Pengembangan"],
    ["Sakit", "karton6", "100", "35", "SK4", "Pengembangan"],
    ["Sakit", "karton7", "108", "36", "–", "**Holdout H**"],
    ["Sakit", "karton8", "106", "36", "SK5", "Pengembangan"],
    ["Sakit", "karton9", "86", "41", "SK6", "Pengembangan"],
    ["Sakit", "karton10", "80", "41", "SK7", "Pengembangan"],
    ["Sehat", "Karton 11", "75", "20", "SH1", "Pengembangan"],
    ["Sehat", "Karton 12", "75", "20", "SH2", "Pengembangan"],
    ["Sehat", "Karton 13", "80", "20", "SH3", "Pengembangan"],
    ["Sehat", "Karton 14", "102", "21", "SH4", "Pengembangan"],
    ["Sehat", "Karton 15", "104", "20", "–", "**Holdout H**"],
    ["Sehat", "Karton 16", "86", "19", "SH5", "Pengembangan"],
    ["Sehat", "Karton 17", "87", "21", "SH6", "Pengembangan"],
    ["Sehat", "Karton 18", "75", "15", "SH7", "Pengembangan"],
  ];
  const cartonRows = cartons.map((r) => r.map((c, i) => (i === 5 && c.includes("Holdout") ? { t: c, fill: "EDE7F6" } : c)));

  const months = ["Des 2026", "Jan 2027", "Feb 2027", "Mar 2027", "Apr 2027", "Mei 2027", "Jun 2027"];
  const plan = [
    ["Seminar dan revisi proposal", [0]],
    ["Verifikasi visual foto lintas karton dan finalisasi manifest", [0, 1]],
    ["Implementasi skenario S1–S3, *holdout* H, serta strategi FE, PFT, dan FFT", [1]],
    ["Uji *pipeline* (*smoke test*) dan cek manipulasi kebocoran", [1, 2]],
    ["Pelatihan dan evaluasi 54 model", [2, 3]],
    ["Analisis statistik dan interpretasi hasil", [4]],
    ["Penulisan BAB IV dan BAB V", [4, 5]],
    ["Seminar hasil, revisi, dan sidang tesis", [6]],
  ];
  const ganttRows = plan.map(([act, on], i) => [
    { t: String(i + 1), align: C }, act,
    ...months.map((_, m) => ({ t: "", fill: on.includes(m) ? "5B7DB1" : undefined })),
  ]);

  return [
    H1("BAB III", "METODOLOGI PENELITIAN"),
    H2("3.1 Jenis dan Rancangan Penelitian"),
    P("Penelitian ini merupakan penelitian kuantitatif eksperimental dengan rancangan faktorial 3 × 3 × 2, yaitu tiga skenario pembagian data (X1), tiga strategi *transfer learning* (X2), dan dua *backbone* (Z). Setiap kombinasi diulang tiga kali dengan *seed* berbeda sehingga diperoleh 18 konfigurasi dan 54 model. Setiap model dievaluasi pada data uji internal skenarionya dan pada *holdout* H yang sama untuk seluruh model. Variabel penelitian dijabarkan pada Tabel 3.1."),
    CapT("Tabel 3.1", "Variabel penelitian dan definisi operasional"),
    Tbl({
      widths: [1900, 1150, 3387, 1500],
      header: ["Variabel", "Jenis", "Definisi operasional dan level", "Skala atau ukuran"],
      rows: [
        ["X1 Skenario pembagian data", "Bebas", "S1 acak per citra; S2 per foto asal; S3 per komponen karton", "Nominal, 3 level"],
        ["X2 Strategi *transfer learning*", "Bebas", "FE (kepala saja); PFT (blok 6 hingga *top*); FFT (seluruh *backbone*)", "Nominal, 3 level"],
        ["Z *Backbone*", "Moderator", "EfficientNet-B0 (224 piksel); EfficientNet-B2 (260 piksel)", "Nominal, 2 level"],
        ["Y1 Macro-F1 internal", "Terikat", "Macro-F1 pada data uji internal skenario", "Rasio, 0–1"],
        ["Y2 Macro-F1 *holdout*", "Terikat", "Macro-F1 pada *holdout* H", "Rasio, 0–1"],
        ["Y3 Bias optimistis (Δ)", "Terikat", "Y1 dikurangi Y2", "Selisih poin"],
        ["Metrik pendukung", "Terikat", "*Recall* dan *precision* Sakit, F1 per kelas, akurasi, *confusion matrix*", "Rasio"],
        ["Cek manipulasi", "–", "LE-foto dan LE-karton pada data uji internal", "Persentase"],
        ["Variabel kontrol", "Kontrol", "*Holdout* H, praproses, augmentasi, *hyperparameter*, ukuran dan komposisi kelas data latih, *seed*", "Dijaga sama"],
      ],
    }),
    AfterTable(),

    H2("3.2 Tahapan Penelitian"),
    P("Tahapan penelitian digambarkan dalam blok diagram pada Gambar 3.1. Blok diagram terdiri atas enam tahap yang dijalankan berurutan, dengan jalur *holdout* H yang dipisahkan sejak tahap audit dan baru digunakan pada tahap evaluasi."),
    ...Fig("blok.png", 520, "Gambar 3.1", "Blok diagram penelitian"),
    ...List([
      "**Masukan.** Arsip dataset publik versi 1 berisi 1.583 citra JPG pada dua kelas dan 18 karton sumber.",
      "**Audit data.** Pemeriksaan integritas dengan SHA-256 dan pHash, pemetaan foto asal dan karton, penggabungan karton yang berbagi foto menjadi komponen, serta pemisahan *holdout* H dan *pool* pengembangan.",
      "**Skenario pembagian data.** *Pool* pengembangan dibagi menjadi data latih, validasi, dan uji internal menurut skenario S1, S2, dan S3, dengan kontrol stratifikasi kelas, penyamaan ukuran data latih, dan tiga ulangan *seed*.",
      "**Pelatihan.** Praproses dan augmentasi data latih, *backbone* EfficientNet-B0 atau B2 dengan bobot ImageNet, strategi FE, PFT, dan FFT, serta kepala klasifikasi dua kelas.",
      "**Evaluasi.** Pemilihan *checkpoint* berdasarkan data validasi, uji internal, uji *holdout* H, serta analisis metrik dan statistik.",
      "**Keluaran.** Besaran bias optimistis, pengaruh strategi *transfer learning* pada *holdout*, interaksi kebocoran dan strategi, serta artefak yang dapat direproduksi.",
    ]),

    H2("3.3 Dataset dan Audit Data"),
    H3("3.3.1 Sumber dan Distribusi Data"),
    P("Dataset yang digunakan adalah *Image Dataset of Oil Palm Leaf Diseases* versi 1 [[Rahmanto dkk., 2025]] dari Mendeley Data (DOI 10.17632/cp65skff89.1) dengan lisensi CC BY 4.0. Deskripsi repositori menyatakan bahwa citra merupakan potongan dari foto daun kelapa sawit di Kabupaten Tanah Laut yang diklasifikasikan oleh ahli ke dalam kelas *healthy* dan *diseased*. Arsip yang digunakan berukuran 137.334.296 *byte* dengan nilai SHA-256 sebagai berikut.", { after: 60 }),
    new D.Paragraph({ alignment: C, spacing: { after: 160, line: 240 }, children: [new D.TextRun({ text: "60255F274E1A6663FEC698599CB580B2C6EF4186D9F0A68A5085EF0D7B6E806B", font: "Courier New", size: 18 })] }),
    P("Audit arsip menemukan 1.583 berkas JPG yang dapat dibaca, terdiri atas 684 citra Sehat dan 899 citra Sakit. Tidak ditemukan berkas rusak maupun duplikat persis berdasarkan SHA-256. Pemeriksaan pHash menghasilkan tiga pasangan kandidat duplikat dekat yang telah ditinjau secara visual dan seluruhnya dipertahankan. Sebanyak 1.580 citra memiliki rasio aspek 2:1, dengan ukuran median 953 × 476 piksel. Tabel 3.2 menyajikan distribusi data beserta pemisahan *pool* pengembangan dan *holdout* H, sedangkan Gambar 3.2 menampilkan contoh citra dari kedua kelas."),
    CapT("Tabel 3.2", "Distribusi data hasil audit"),
    Tbl({
      widths: [1137, 900, 1000, 1000, 1000, 1000, 950, 950], align: [undefined, C, C, C, C, C, C, C],
      headerRows: [
        [{ t: "Kelas", rowSpan: 2 }, { t: "Karton", rowSpan: 2 }, { t: "Foto asal", rowSpan: 2 }, { t: "Total citra", rowSpan: 2 }, { t: "*Pool* pengembangan", span: 2 }, { t: "*Holdout* H", span: 2 }],
        [{ t: "Citra", col: 4 }, { t: "Foto" }, { t: "Citra" }, { t: "Foto" }],
      ],
      rows: [
        ["Sehat", "8", "156", "684", "580", "136", "104", "20"],
        ["Sakit", "10", "379", "899", "791", "343", "108", "36"],
        ["**Total**", "**18**", "**535**", "**1.583**", "**1.371**", "**479**", "**212**", "**56**"],
      ],
    }),
    AfterTable(),
    ...Fig("contoh_citra.jpg", 520, "Gambar 3.2", "Contoh citra kelas Sehat dan Sakit dari dataset sumber",
      "Sumber: Rahmanto, Julianto, dan Arrahimi (2025), *Image Dataset of Oil Palm Leaf Diseases*, Mendeley Data V1, DOI 10.17632/cp65skff89.1, lisensi CC BY 4.0. Contoh disusun dari citra sumber tanpa perubahan piksel pada sampel individual."),

    H3("3.3.2 Struktur Foto Asal dan Komponen Karton"),
    P("Nama berkas setiap citra memuat penanda waktu pengambilan foto (misalnya IMG_20240328_164939_325) yang diikuti huruf potongan (A, B, dan seterusnya). Penanda tersebut digunakan sebagai *photo_group_id*, yaitu identitas foto asal, sedangkan nama folder sumber digunakan sebagai *source_group_id* atau karton. Dari 535 foto asal, hanya 10 foto yang menghasilkan satu potongan; sisanya menghasilkan dua hingga tujuh potongan, sebagaimana ditunjukkan Tabel 3.3."),
    CapT("Tabel 3.3", "Distribusi jumlah potongan per foto asal"),
    Tbl({
      widths: [2645, 2646, 2646], align: [C, C, C],
      header: ["Potongan per foto", "Jumlah foto asal", "Jumlah citra"],
      rows: [["1", "10", "10"], ["2", "239", "478"], ["3", "141", "423"], ["4", "79", "316"], ["5", "46", "230"], ["6", "14", "84"], ["7", "6", "42"],
        ["**Total**", "**535**", "**1.583**"]],
    }),
    AfterTable(),
    P("Audit juga menemukan 11 *photo_group_id* yang muncul pada dua karton berbeda dan mencakup 43 citra. Sepuluh di antaranya muncul pada karton 4 dan karton3, sedangkan satu muncul pada karton1 dan karton2. Potongan-potongan tersebut berbeda menurut SHA-256 dan pHash tetapi memiliki nama foto asal yang identik, sehingga diduga berasal dari foto yang sama. Dugaan ini didasarkan pada nama berkas dan akan diverifikasi secara visual sebelum eksperimen. Untuk mencegah kebocoran, karton yang berbagi foto asal digabungkan menjadi satu komponen dengan algoritma *union-find*. Hasilnya adalah 16 komponen: dua komponen gabungan (karton1 dengan karton2, serta karton3 dengan karton 4) dan 14 karton tunggal. Penggabungan ini tetap aman walaupun verifikasi visual kelak menunjukkan foto yang berbeda, karena penggabungan hanya membuat pembagian lebih konservatif. Tabel 3.4 merinci setiap karton, komponennya, dan perannya dalam penelitian."),
    CapT("Tabel 3.4", "Rincian karton, komponen, dan peran data"),
    Tbl({
      widths: [900, 1200, 900, 1000, 2337, 1600], align: [C, undefined, C, C, undefined, undefined],
      header: ["Kelas", "Karton", "Citra", "Foto asal", "Komponen", "Peran"],
      rows: cartonRows,
    }),
    Source("Catatan: jumlah foto asal per karton menghitung foto lintas karton pada kedua kartonnya, sehingga jumlah per kelas Sakit (390) lebih besar daripada jumlah foto unik (379)."),

    H2("3.4 Analisis Kebocoran Pra-eksperimen"),
    P("Sebelum pelatihan, besarnya kebocoran pada setiap skema pembagian disimulasikan langsung dari manifest tanpa melatih model. Setiap skema dijalankan dengan 1.000 *seed* acak. Dua indeks paparan kebocoran dihitung pada data uji internal terhadap data latih, yaitu LE-foto (Persamaan 3.1) dan LE-karton (Persamaan 3.2).", { keepNext: true }),
    Eq([N("LE-foto"), M("="), frac([sub([M("n")], [N("foto")])], [sub([M("n")], [M("T")])]), M("×"), N("100%")], "3.1"),
    Eq([N("LE-karton"), M("="), frac([sub([M("n")], [N("karton")])], [sub([M("n")], [M("T")])]), M("×"), N("100%")], "3.2"),
    PN("dengan n_{T} adalah jumlah citra uji internal, n_{foto} adalah jumlah citra uji yang foto asalnya juga muncul di data latih, dan n_{karton} adalah jumlah citra uji yang kartonnya juga muncul di data latih. Hasil simulasi disajikan pada Tabel 3.5."),
    CapT("Tabel 3.5", "Hasil simulasi paparan kebocoran pada data uji internal"),
    Tbl({
      widths: [2237, 1600, 1700, 1000, 1400], align: [undefined, undefined, C, C, undefined],
      header: ["Skema pembagian", "Data", "LE-foto, rata-rata (min–maks)", "LE-karton", "Catatan"],
      rows: [
        ["Acak per citra 70/15/15", "Seluruh dataset", "87,3% (80,2–93,7)", "100%", "–"],
        ["S1: acak per citra 70/15/15", "*Pool* pengembangan", "86,3% (77,1–93,7)", "100%", "Validasi juga 86,4%"],
        ["S2: per foto asal", "*Pool* pengembangan", "0%", "100%", "–"],
        ["Per karton tanpa penggabungan", "*Pool* pengembangan", "2,8% (0–26,7)", "0%", "Bocor melalui foto lintas karton"],
        ["S3: per komponen karton", "*Pool* pengembangan", "0%", "0%", "Uji 155–273 citra"],
        ["Pembagian beku proposal sebelumnya (per karton)", "Seluruh dataset", "Uji 0%; validasi 8,7% (22 dari 252 citra)", "0%", "Kebocoran ke data validasi"],
      ],
    }),
    AfterTable(),
    P("Simulasi menunjukkan bahwa pembagian acak per citra menempatkan potongan saudara di data latih untuk sekitar 86% citra uji, sehingga S1 merepresentasikan kebocoran berat. Pembagian per foto asal menghilangkan kebocoran tingkat foto, tetapi seluruh citra uji tetap berasal dari karton yang juga ada di data latih. Pembagian per karton tanpa penggabungan masih bocor hingga 26,7% karena foto lintas karton, sedangkan pembagian per komponen menghilangkan kedua jenis paparan. Simulasi juga menunjukkan bahwa pembagian beku pada proposal sebelumnya menyisakan 22 dari 252 citra validasi (8,7%) yang memiliki potongan saudara di data latih. Temuan ini menjadi dasar penggunaan komponen karton pada S3 dan *holdout* H."),

    H2("3.5 Skenario Pembagian Data"),
    H3("3.5.1 *Holdout* H"),
    P("*Holdout* H terdiri atas karton7 (108 citra Sakit, 36 foto asal) dan Karton 15 (104 citra Sehat, 20 foto asal), sehingga berjumlah 212 citra dari 56 foto asal. Kedua karton ini merupakan subset uji pada pembagian beku sebelumnya dan termasuk karton tunggal yang tidak berbagi foto dengan karton lain, sehingga H terisolasi dari *pool* pengembangan pada tingkat foto maupun karton. H dibekukan sebelum skenario apa pun dibentuk, tidak digunakan untuk pelatihan, pemilihan *checkpoint*, atau penyetelan, dan prediksinya baru dianalisis setelah seluruh 54 model selesai dilatih."),
    H3("3.5.2 Skenario S1, S2, dan S3"),
    P("Ketiga skenario dibentuk dari *pool* pengembangan berisi 1.371 citra, 479 foto asal, dan 14 komponen (tujuh komponen per kelas). Skema pembagian didefinisikan pada Tabel 3.6 dan diilustrasikan pada Gambar 3.3."),
    CapT("Tabel 3.6", "Definisi skenario pembagian data"),
    Tbl({
      widths: [950, 1250, 2337, 1600, 1800], align: [C],
      header: ["Skenario", "Unit pembagian", "Aturan pembagian", "Kebocoran yang tersisa", "Latih / validasi / uji (*seed* 42)"],
      rows: [
        ["S1", "Citra", "Acak terstratifikasi per kelas dengan proporsi 70/15/15", "Tingkat foto dan karton", { t: "960 / 206 / 205", align: C }],
        ["S2", "Foto asal", "Foto asal diacak per kelas dan diisikan ke subset hingga mendekati 70/15/15", "Tingkat karton", { t: "963 / 205 / 203", align: C }],
        ["S3", "Komponen karton", "Per kelas, satu komponen acak untuk validasi, satu komponen acak untuk uji, dan sisanya untuk latih", "Tidak ada", { t: "946 / 258 / 167", align: C }],
      ],
    }),
    AfterTable(),
    P("Agar perbedaan antarskenario hanya disebabkan oleh tingkat kebocoran, empat kontrol diterapkan sebagai berikut."),
    ...List([
      "**Stratifikasi kelas.** Pembagian dilakukan terpisah untuk setiap kelas sehingga kedua kelas selalu muncul pada data latih, validasi, dan uji.",
      "**Penyamaan ukuran data latih.** Pada setiap ulangan, jumlah citra latih per kelas disamakan dengan nilai minimum di antara ketiga skenario dengan membuang citra latih secara acak. Pembuangan ini tidak menambah kebocoran karena tidak memindahkan citra antarsubset. Dengan *seed* rancangan, ukuran data latih setelah penyamaan adalah 946 citra (*seed* 42), 960 citra (*seed* 123), dan 935 citra (*seed* 2026).",
      "**Ulangan *seed*.** Setiap *seed* (42, 123, dan 2026) mengacak ulang pembagian data, inisialisasi kepala klasifikasi, *dropout*, dan urutan augmentasi. *Seed* yang sama digunakan untuk seluruh skenario, strategi, dan *backbone* dalam satu ulangan.",
      "**Cek manipulasi.** LE-foto dan LE-karton dihitung pada setiap pembagian yang terbentuk. Pembagian diterima jika S1 memiliki LE-foto lebih dari nol, S2 memiliki LE-foto nol, dan S3 memiliki LE-foto serta LE-karton nol, dengan H tidak beririsan dengan *pool* pengembangan. Jika syarat tidak terpenuhi, pengelompokan diperbaiki sebelum pelatihan.",
    ]),

    ...Fig("split.png", 520, "Gambar 3.3", "Skema pembagian data: (a) hierarki data dan (b) skenario S1, S2, S3 serta *holdout* H"),
    H2("3.6 Praproses dan Augmentasi"),
    P("Setiap citra didekode menjadi RGB tiga kanal, kemudian diubah ukurannya dengan interpolasi bikubik menjadi 224 × 224 piksel untuk EfficientNet-B0 atau 260 × 260 piksel untuk EfficientNet-B2, sesuai *pipeline* data yang telah disiapkan. Karena hampir seluruh potongan memiliki rasio aspek 2:1, pengubahan ukuran ke bentuk persegi memampatkan dimensi horizontal. Distorsi ini diterapkan sama pada seluruh skenario, strategi, dan *holdout*, sehingga tidak memengaruhi perbandingan, tetapi dicatat sebagai keterbatasan. Nilai piksel diberikan dalam rentang 0–255 karena normalisasi dilakukan di dalam model Keras, sehingga tidak ada statistik praproses yang dihitung dari data validasi atau uji."),
    P("Augmentasi dilakukan secara daring (*online*) pada setiap *epoch* dan hanya pada data latih setelah pembagian. Data validasi, uji internal, dan *holdout* H tidak diaugmentasi. Citra hasil augmentasi tidak disimpan ke disk sehingga tidak mungkin berpindah antarsubset. Rincian praproses dan augmentasi disajikan pada Tabel 3.7."),
    CapT("Tabel 3.7", "Praproses dan augmentasi"),
    Tbl({
      widths: [2400, 3537, 2000],
      header: ["Tahap", "Parameter", "Diterapkan pada"],
      rows: [
        ["Konversi warna", "RGB tiga kanal", "Semua subset"],
        ["Ubah ukuran", "Bikubik, 224 × 224 (B0) atau 260 × 260 (B2)", "Semua subset"],
        ["Skala piksel", "0–255; normalisasi di dalam model", "Semua subset"],
        ["*Flip* horizontal acak", "Peluang 0,5", "Data latih"],
        ["Rotasi acak", "±15°", "Data latih"],
        ["*Zoom* acak", "±10%", "Data latih"],
        ["Kecerahan acak", "±15%", "Data latih"],
      ],
    }),
    AfterTable(),

    H2("3.7 Arsitektur Model dan Strategi *Transfer Learning*"),
    P("Model terdiri atas *backbone* EfficientNet-B0 atau EfficientNet-B2 tanpa lapisan klasifikasi ImageNet, diikuti kepala klasifikasi berupa *global average pooling*, *dropout* 0,3, dan lapisan *dense* dua neuron dengan aktivasi *softmax* untuk kelas Sehat dan Sakit. Gambar 3.4 menunjukkan arsitektur tersebut beserta bagian yang dibekukan dan dilatih pada setiap strategi."),
    P("Strategi FE melatih kepala klasifikasi saja dengan *backbone* beku. Strategi PFT membuka lapisan mulai *block6a_expand_conv* hingga *top_conv*, yaitu tahap 6, tahap 7, dan lapisan *top*. Bagian ini mencakup sekitar 31% lapisan Keras, tetapi 77–80% parameter karena tahap atas memiliki kanal yang paling lebar. Strategi FFT membuka seluruh *backbone*. Pada PFT dan FFT, lapisan *batch normalization* tetap beku dan pelatihan dilanjutkan dari *checkpoint* FE terbaik dengan *seed* yang sama. Jumlah parameter yang dilatih pada setiap strategi ditunjukkan pada Tabel 3.8, sedangkan *hyperparameter* pelatihan disajikan pada Tabel 3.9."),
    ...Fig("arsitektur.png", 520, "Gambar 3.4", "Arsitektur EfficientNet-B0/B2 dan bagian yang dilatih pada strategi FE, PFT, dan FFT"),
    CapT("Tabel 3.8", "Jumlah parameter yang dilatih pada setiap strategi"),
    Tbl({
      widths: [1000, 2937, 2000, 2000], align: [C, undefined, R, R],
      header: ["Strategi", "Bagian yang dilatih", "EfficientNet-B0", "EfficientNet-B2"],
      rows: [
        ["FE", "Kepala klasifikasi", "2.562 (0,06%)", "2.818 (0,04%)"],
        ["PFT", "*block6a_expand_conv* hingga *top_conv* dan kepala; *batch normalization* beku", "3.132.446 (77,30%)", "6.243.356 (80,34%)"],
        ["FFT", "Seluruh *backbone* dan kepala; *batch normalization* beku", "3.968.094 (97,93%)", "7.636.244 (98,26%)"],
        [{ t: "Total parameter model", span: 2 }, "4.052.133", "7.771.387"],
      ],
    }),
    Source("Catatan: persentase terhadap total parameter model; dihitung dari implementasi Keras pada TensorFlow 2.20."),
    CapT("Tabel 3.9", "*Hyperparameter* pelatihan"),
    Tbl({
      widths: [2537, 1800, 1800, 1800], align: [undefined, C, C, C],
      header: ["Parameter", "FE", "PFT", "FFT"],
      rows: [
        ["Bobot awal", "ImageNet", "*Checkpoint* FE", "*Checkpoint* FE"],
        ["*Optimizer*", "Adam", "Adam", "Adam"],
        ["Laju pembelajaran", "1 × 10^{−3}", "1 × 10^{−5}", "1 × 10^{−5}"],
        ["*Epoch* maksimum", "30", "30", "30"],
        ["*Early stopping*", { t: "*Patience* 5 pada macro-F1 validasi; bobot terbaik dipulihkan", span: 3 }],
        ["Ukuran *batch*", { t: "16", span: 3 }],
        ["Fungsi *loss*", { t: "*Categorical cross-entropy* tanpa *class weight*", span: 3 }],
        ["*Dropout* kepala", { t: "0,3", span: 3 }],
        ["*Batch normalization*", { t: "Beku (mode inferensi)", span: 3 }],
        ["*Seed*", { t: "42, 123, dan 2026", span: 3 }],
      ],
    }),
    AfterTable(),

    H2("3.8 Rancangan Eksperimen"),
    P("Kombinasi tiga skenario, dua *backbone*, dan tiga strategi menghasilkan 18 konfigurasi (Tabel 3.10). Setiap konfigurasi diulang dengan tiga *seed* sehingga terdapat 54 model. Untuk setiap kombinasi skenario, *backbone*, dan *seed*, model FE dilatih lebih dahulu, kemudian PFT dan FFT dilanjutkan dari *checkpoint* FE tersebut. Dengan demikian, ketiga strategi dalam satu kombinasi berbagi pembagian data dan kepala awal yang sama."),
    CapT("Tabel 3.10", "Matriks konfigurasi eksperimen"),
    Tbl({
      widths: [1937, 1900, 1366, 1367, 1367], align: [C, C, C, C, C],
      header: ["Skenario", "*Backbone*", "FE", "PFT", "FFT"],
      rows: [
        ["S1 (per citra)", "EfficientNet-B0", "E01", "E02", "E03"],
        ["S1 (per citra)", "EfficientNet-B2", "E04", "E05", "E06"],
        ["S2 (per foto)", "EfficientNet-B0", "E07", "E08", "E09"],
        ["S2 (per foto)", "EfficientNet-B2", "E10", "E11", "E12"],
        ["S3 (per komponen)", "EfficientNet-B0", "E13", "E14", "E15"],
        ["S3 (per komponen)", "EfficientNet-B2", "E16", "E17", "E18"],
        [{ t: "18 konfigurasi × 3 ulangan *seed* = 54 model", span: 5 }],
      ],
    }),
    AfterTable(),
    P("Alur implementasi eksperimen ditunjukkan pada *flowchart* Gambar 3.5. Setelah audit dan pembekuan H, setiap ulangan membentuk pembagian S1, S2, dan S3, lalu memeriksa kesesuaian pembagian dengan definisinya. Untuk setiap skenario dan *backbone*, tahap 1 melatih FE dan tahap 2 melanjutkan PFT serta FFT dari *checkpoint* FE. *Checkpoint* terbaik setiap strategi dipilih berdasarkan macro-F1 validasi, kemudian model memprediksi data uji internal dan *holdout* H. Prediksi, *log*, dan *confusion matrix* disimpan, dan analisis statistik baru dilakukan setelah seluruh ulangan selesai."),
    P("Seluruh keputusan pelatihan, termasuk penghentian dini dan pemilihan *checkpoint*, hanya menggunakan data validasi skenario yang bersangkutan. Data uji internal dan *holdout* H tidak digunakan untuk keputusan apa pun. Prediksi pada H disimpan per model dan baru dianalisis setelah ke-54 model selesai, sehingga tidak ada kebocoran seleksi dari H."),

    ...Fig("flow.png", 470, "Gambar 3.5", "*Flowchart* implementasi eksperimen"),
    H2("3.9 Evaluasi dan Analisis Statistik"),
    P("Setiap model dievaluasi pada data uji internal dan *holdout* H menggunakan macro-F1 sebagai metrik utama, serta *recall* dan *precision* kelas Sakit, F1 per kelas, akurasi, dan *confusion matrix* sebagaimana Persamaan (2.1) sampai (2.5). Prediksi kelas ditentukan dari probabilitas *softmax* tertinggi. Bias optimistis setiap model dihitung dengan Persamaan (3.3).", { keepNext: true }),
    Eq([M("Δ="), sub([N("Macro-F1")], [N("internal")]), M("−"), sub([N("Macro-F1")], [M("H")])], "3.3"),
    PN("Nilai Δ positif berarti kinerja internal lebih tinggi daripada kinerja pada *holdout*. Interaksi kebocoran dan strategi untuk pasangan strategi a dan b diukur dengan selisih ganda (*difference-in-differences*) pada Persamaan (3.4).", { keepNext: true }),
    Eq([sub([M("I")], [M("a,b")]), M("=("), sub([M("Δ")], [N("S1"), M(",a")]), M("−"), sub([M("Δ")], [N("S3"), M(",a")]), M(")−("), sub([M("Δ")], [N("S1"), M(",b")]), M("−"), sub([M("Δ")], [N("S3"), M(",b")]), M(")")], "3.4"),
    P("Nilai setiap konfigurasi dilaporkan sebagai rata-rata ± simpangan baku dari tiga ulangan. Selang kepercayaan 95% pada *holdout* H dihitung dengan *bootstrap* klaster per foto asal sebanyak 2.000 replikasi, karena potongan dari foto yang sama saling berkorelasi. Pengujian hipotesis dirangkum pada Tabel 3.11."),
    CapT("Tabel 3.11", "Rancangan uji hipotesis"),
    Tbl({
      widths: [1150, 1987, 2650, 2150],
      header: ["Hipotesis", "Variabel yang dibandingkan", "Uji statistik", "Unit pasangan"],
      rows: [
        ["H1", "Macro-F1 internal dan Δ antara S1, S2, dan S3", "Friedman, dilanjutkan Wilcoxon *signed-rank* dengan koreksi Holm", "18 blok (*backbone*, strategi, *seed*)"],
        ["H2", "Macro-F1 *holdout* antara FE, PFT, dan FFT", "Friedman, dilanjutkan Wilcoxon *signed-rank* dengan koreksi Holm; dilaporkan juga per *backbone*", "18 blok (skenario, *backbone*, *seed*); 9 blok per *backbone*"],
        ["H3", "Interaksi I_{a,b} untuk setiap pasangan strategi", "Selang kepercayaan 95% *bootstrap* klaster per foto (2.000 replikasi) pada data uji internal dan H", "Rata-rata atas *backbone* dan *seed*"],
        ["Pendukung", "Prediksi dua model pada H dengan *seed* yang sama", "McNemar, ditafsirkan hati-hati karena potongan saling berkorelasi", "Citra pada H"],
      ],
    }),
    AfterTable(),
    P("Hipotesis nol ditolak jika nilai *p* setelah koreksi kurang dari 0,05, atau untuk H3 jika selang kepercayaan 95% tidak memuat nol. Selain nilai *p*, ukuran efek dilaporkan sebagai median selisih berpasangan. Hasil yang tidak signifikan ditafsirkan sebagai tidak terdeteksinya perbedaan, bukan bukti kesetaraan."),

    H2("3.10 Perangkat dan Reprodusibilitas"),
    P("Implementasi menggunakan Python 3.13, TensorFlow dan Keras 2.20, Pillow, ImageHash, PyYAML, dan Matplotlib sesuai berkas *requirements* proyek, ditambah pustaka analisis statistik seperti SciPy. Pelatihan dijalankan pada GPU jika tersedia, dan spesifikasi perangkat keras dicatat pada setiap *run*. Repositori proyek telah memuat modul audit dataset, pembekuan *split*, *pipeline* data, pembangun model, pelatihan, pemilihan model, evaluasi, dan pengatur matriks eksperimen, beserta uji *smoke test* yang telah lulus. Modul tersebut akan disesuaikan untuk skenario S1–S3, *holdout* H, strategi PFT mulai *block6a_expand_conv*, FFT, indeks LE, dan analisis statistik."),
    P("Reprodusibilitas dijaga melalui artefak berikut."),
    ...List([
      "Manifest final berisi SHA-256, *photo_group_id*, *source_group_id*, dan komponen setiap citra.",
      "Berkas pembagian data per skenario dan *seed* beserta nilai LE-foto dan LE-karton.",
      "Konfigurasi ter-resolusi, versi *environment*, *seed*, dan *hash* manifest pada setiap *run*.",
      "Riwayat pelatihan, *checkpoint*, serta prediksi per citra pada data uji internal dan *holdout* H.",
      "Skrip simulasi kebocoran dan skrip analisis statistik yang menghasilkan seluruh tabel dan grafik.",
    ], "bullet"),

    H2("3.11 Jadwal Penelitian"),
    P("Rencana jadwal penelitian disajikan pada Tabel 3.12. Jadwal ini bersifat rencana dan akan disesuaikan dengan kesepakatan dosen pembimbing."),
    CapT("Tabel 3.12", "Jadwal penelitian"),
    Tbl({
      widths: [437, 3300, 600, 600, 600, 600, 600, 600, 600], align: [C],
      header: ["No", "Kegiatan", ...months.map((m) => m.split(" "))],
      rows: ganttRows, size: 18,
    }),
    AfterTable(),

    H2("3.12 Ancaman Validitas dan Etika Penelitian"),
    P("Ancaman validitas yang telah diidentifikasi beserta upaya pengendaliannya adalah sebagai berikut."),
    ...List([
      "**Validitas internal.** Ukuran dan komposisi kelas data latih berbeda antarskenario; hal ini dikendalikan dengan penyamaan jumlah citra latih per kelas. *Hyperparameter* yang ditetapkan sama dapat lebih menguntungkan strategi tertentu; karena itu, anggaran pelatihan (*epoch* maksimum dan *early stopping*) dibuat sama dan laju pembelajaran mengikuti praktik umum. Variasi acak dikendalikan dengan tiga *seed* dan *bootstrap*.",
      "**Validitas konstruk.** Label Sakit mencakup berbagai gejala tanpa informasi patogen. Pengelompokan foto lintas karton disimpulkan dari nama berkas dan perlu diverifikasi secara visual. Pengubahan ukuran dari rasio 2:1 ke persegi menimbulkan distorsi yang sama pada semua kondisi.",
      "**Validitas kesimpulan statistik.** Tiga ulangan menghasilkan daya uji yang terbatas, dan potongan dari foto yang sama tidak independen. Karena itu, *bootstrap* dilakukan per foto, perbandingan berganda dikoreksi dengan metode Holm, dan uji McNemar hanya menjadi analisis pendukung.",
      "**Validitas eksternal.** Seluruh data berasal dari satu dataset dan satu wilayah, dan H bukan data eksternal. Hasil penelitian karena itu dinyatakan sebagai estimasi pada dataset ini, bukan kinerja pada perangkat atau lokasi lain.",
    ], "alpha"),
    P("Dari sisi etika, dataset digunakan sesuai lisensi CC BY 4.0 dengan atribusi kepada penyusunnya. Data tidak memuat informasi pribadi. Klaim penelitian dibatasi pada klasifikasi label sumber dan tidak digunakan sebagai dasar keputusan agronomi tanpa validasi lapangan. Manifest, konfigurasi, dan skrip akan disediakan untuk mendukung transparansi."),
  ];
};
