module.exports = (h) => {
  const { P, PN, H1, H2, H3, List, CapT, Tbl, AfterTable, Fig, Eq, M, N, frac, sub, sum, D } = h;
  const C = D.AlignmentType.CENTER;

  const related = [
    ["[[n:Julianto dkk., 2024]]", "Daun sawit sehat dan sakit; ekstraksi fitur dengan seleksi fitur PSO termodifikasi, regresi logistik, dan BIC; klasifikasi KNN", "Akurasi KNN naik dari 95,75% menjadi 97,85%", "Objek sejenis; berbasis fitur manual; skema pembagian tidak menjadi variabel"],
    ["[[n:Diyanto dkk., 2026]]", "4.000 citra primer, empat kelas penyakit daun sawit; SqueezeNet dengan *pruning* L2-norm 10–50%; pembagian 70/20/10", "Akurasi 97,50% (bawaan) dan 99,25% (*pruning* 10%)", "Objek sejenis; fokus efisiensi model, bukan validitas evaluasi"],
    ["[[n:Hartono & Ongko, 2025]]", "Empat dataset sawit (Ganoderma, Palm Oil Leaf Disease, defisiensi boron dan magnesium); MetaTMLDA", "Macro-F1 0,964 pada Palm Oil Leaf Disease", "Menyoroti ketidakseimbangan kelas dan *false negative* pada data sawit"],
    ["[[n:Lestandy & Nugraha, 2025]]", "7.348 citra UAV sawit sehat dan tidak sehat (BSR); ansambel DenseNet161, ResNet152, VGG19", "Akurasi validasi DenseNet161 91,75%", "Klasifikasi biner sawit; kinerja utama dilaporkan pada data validasi"],
    ["[[n:Pamungkas dkk., 2023]]", "Daun jagung empat kelas; EfficientNet-B0 dan ResNet-50; 70% latih, 30% validasi", "EfficientNet-B0 94%; ResNet-50 93%", "Tidak ada subset uji terpisah dari validasi"],
    ["[[n:Pramudhita dkk., 2023]]", "Daun stroberi sehat dan sakit; MobileNetV3-Large dan EfficientNet-B0", "Terbaik MobileNetV3-Large dengan akurasi 92,14%", "EfficientNet-B0 tidak selalu unggul pada tugas sehat/sakit"],
    ["[[n:Utami dkk., 2025]]", "6.889 citra daun padi, delapan kelas; CNN, EfficientNetB0, MobileNetV2, ResNet50; pembagian 70/15/15", "EfficientNetB0 58,41%; MobileNetV2 79,98%", "Keunggulan EfficientNet tidak konsisten antarstudi"],
    ["[[n:Guntur dkk., 2026]]", "Daun tomat sepuluh kelas; CNN kustom dan EfficientNet-B0 dengan *fine-tuning* dua tahap", "EfficientNet-B0 95,73%", "Pola dua tahap serupa dengan FE yang dilanjutkan PFT"],
    ["[[n:Abiyyu & Rahardi, 2026]]", "Daun padi; MobileNetV3-Large dan EfficientNet-B0; tahap beku lalu *fine-tuning* parsial; analisis *bootstrap*", "EfficientNet-B0 93,18%, macro-F1 93,02%", "Selisih antarmodel kurang konklusif setelah *fine-tuning* parsial"],
    ["[[n:Hajar dkk., 2025]]", "600 citra daun ecoprint, 15 spesies; MobileNetV2 dan ResNet50 dengan *fine-tuning*; 80/20", "94,12% dan 94,96%", "Strategi *transfer learning* pada data kecil; satu skema pembagian"],
    ["[[n:Demora & Muljono, 2026]]", "Citra sampah tidak seimbang; enam skenario (CNN, *class weight*, VGG16 dan MobileNetV2 beku dan *fine-tuning*)", "MobileNetV2 *fine-tuned* 96,49%, F1 0,92; CNN dasar F1 0,49", "*Fine-tuning* unggul; satu skema pembagian"],
    ["[[n:Rifai dkk., 2025]]", "4.217 citra fundus ODIR, empat kelas; EfficientNet-B5 dengan tahap dasar, augmentasi, dan *fine-tuning*", "60,43% → 63,03% → 93,23%", "*Fine-tuning* memberi kenaikan terbesar"],
    ["[[n:Kusumaningroem dkk., 2026]]", "1.964 citra batik, tujuh motif; EfficientNetB2 dengan *flip*, rotasi, dan kecerahan", "Akurasi validasi 99%", "Rujukan B2 dan augmentasi; kinerja dilaporkan pada data validasi"],
    ["[[n:Ichwani dkk., 2026]]", "Data tabular Titanic; *pipeline* yang mengisolasi praproses pada data latih; KNN dengan GridSearchCV", "72,62% (tanpa kontrol kebocoran) → 78,21%", "Isolasi praproses mencegah kebocoran"],
    ["[[n:Qohhar dkk., 2026]]", "Dua dataset sampah (9.421 dan 4.749 citra); MD5 dan pHash, EfficientNet-B4 *fine-tuned*", "Macro-F1 0,9768 dan 0,9379; duplikat dekat 0,06%", "Audit duplikat sebelum evaluasi"],
    ["[[n:Alkhazaleh dkk., 2026]]", "96.626 dokumen berita; audit artefak dan duplikat, pembagian per sumber; tujuh arsitektur, tiga *seed*", "Artefak pada 32,8% dokumen; selisih antararsitektur 2,16 poin < variasi *seed* 2,63 poin", "Kebocoran dan variasi *seed* dapat menutupi perbedaan arsitektur"],
    ["[[n:Alamro & Li, 2026]]", "Daun anggur (3.251 citra) dan validasi eksternal 9.027 citra; empat CNN; tiga rasio pembagian", "Rasio pembagian berpengaruh signifikan; DenseNet121 hingga 99,6% pada uji eksternal", "Pentingnya validasi eksternal"],
    ["[[n:Z. Kurniawan dkk., 2026]]", "1.150 citra daun padi dari Sleman, diperbanyak menjadi 2.000 dengan augmentasi; ResNet-50; *hold-out* dan 10-*fold*", "*Hold-out* 82,4% → 88,1%; 10-*fold* 99,6%", "Selisih *hold-out* dan validasi silang mengindikasikan estimasi optimistis"],
    ["[[n:Muslih & Krismawan, 2024]]", "Daun tomat; CNN dasar dan ResNet-50; rasio 90:10, 80:20, 70:30", "99,96%, 99,98%, dan 99,96%", "Akurasi hampir sempurna pada semua rasio pembagian"],
    ["[[n:Muzaki & Ifriza, 2026]]", "Daun tomat; ansambel EfficientNet-B0 dan MobileNetV2; macro-F1 dan uji McNemar", "EfficientNet-B0 macro-F1 0,9266; ansambel 0,9417", "Uji signifikansi untuk membandingkan model"],
  ].map((r, i) => [String(i + 1), ...r]);

  return [
    H1("BAB II", "TINJAUAN PUSTAKA"),
    H2("2.1 Landasan Teori"),
    H3("2.1.1 Kelapa Sawit dan Penyakit Daun"),
    P("Kelapa sawit merupakan komponen penting perekonomian Indonesia yang permintaannya terus meningkat di berbagai industri [[R. Kurniawan dkk., 2025]]. Produktivitas perkebunan sawit dapat turun akibat serangan hama dan penyakit [[Julianto dkk., 2024]]. Penyakit busuk pangkal batang yang disebabkan *Ganoderma boninense* merupakan ancaman serius bagi produktivitas dan keberlanjutan kebun, sehingga deteksi dini diperlukan untuk menekan kerugian ekonomi [[Hamdani dkk., 2026; Lestandy & Nugraha, 2025]]."),
    P("Daun menjadi objek pengamatan yang praktis karena perubahan warna, bercak, dan kerusakan jaringan tampak pada permukaannya. Penelitian terdahulu mengklasifikasikan empat kelas penyakit daun sawit [[Diyanto dkk., 2026]] dan mendeteksi penyakit serta defisiensi hara boron dan magnesium dari citra [[Hartono & Ongko, 2025]]. Gejala defisiensi hara yang juga tampak pada daun menunjukkan bahwa kelas “sakit” secara visual dapat beragam. Pemanfaatan visi komputer pada sawit juga mencakup kematangan tandan buah [[Shiddiq dkk., 2024; R. Kurniawan dkk., 2025]] dan segmentasi area kebun [[Priyambodo dkk., 2026]]."),
    P("Dalam penelitian ini, kelas Sehat dan Sakit mengikuti label sumber dataset yang ditetapkan oleh penyedia data. Label Sakit diperlakukan sebagai kategori citra daun bergejala, bukan diagnosis patogen atau tingkat keparahan. Batasan ini penting agar klaim hasil penelitian tidak melampaui informasi yang tersedia pada label."),

    H3("2.1.2 Citra Digital dan *Convolutional Neural Network*"),
    P("Citra digital berwarna direpresentasikan sebagai matriks piksel dengan tiga kanal warna merah, hijau, dan biru (RGB). Pendekatan klasik mengekstraksi ciri secara manual sebelum klasifikasi, misalnya momen warna pada ruang HSV dan tekstur *grey-level co-occurrence matrix* (GLCM) untuk penyakit batang sawit [[Hamdani dkk., 2026]] atau seleksi fitur dengan PSO untuk penyakit daun sawit [[Julianto dkk., 2024]]. Kualitas pendekatan ini sangat bergantung pada rancangan ciri yang dipilih peneliti."),
    P("*Convolutional neural network* (CNN) mempelajari ciri secara langsung dari piksel melalui susunan lapisan konvolusi, fungsi aktivasi nonlinier, dan *pooling*, kemudian meneruskannya ke lapisan klasifikasi. Lapisan klasifikasi umumnya terdiri atas *global average pooling* (GAP), *dropout*, dan lapisan *dense* [[Pamungkas dkk., 2023]]. CNN yang dilatih dari awal pada data terbatas sering kalah dari model *transfer learning*: CNN kustom kalah dari EfficientNet-B0 pada daun tomat [[Guntur dkk., 2026]], CNN dasar hanya mencapai akurasi uji 48,26% pada daun padi [[Utami dkk., 2025]], dan penambahan ResNet-50 meningkatkan kinerja CNN dasar pada daun tomat [[Muslih & Krismawan, 2024]]."),

    H3("2.1.3 *Transfer Learning* dan Strateginya"),
    P("*Transfer learning* memanfaatkan bobot model yang telah dilatih pada dataset besar, umumnya ImageNet, untuk tugas baru yang berkaitan. Pendekatan ini mengurangi kebutuhan sumber daya dan waktu dibandingkan melatih model dari awal [[Mansouri dkk., 2024]]. *Transfer learning* telah diterapkan luas pada citra tanaman, antara lain daun tomat [[Anton dkk., 2025; Lata dkk., 2025]], penyakit padi [[Muslikh dkk., 2023]], penyakit jagung [[Maulini dkk., 2026]], penyakit *Eucalyptus pellita* [[Wita & Subekti, 2023]], dan penyakit daun anggur [[Sholihin dkk., 2025]], serta pada citra medis [[Fitroh & 'Uyun, 2023]]."),
    P("Strategi *transfer learning* dibedakan berdasarkan bagian jaringan yang dilatih ulang. Tiga strategi yang digunakan dalam penelitian ini adalah sebagai berikut."),
    ...List([
      "***Feature extraction* (FE).** Seluruh *backbone* dibekukan dan hanya kepala klasifikasi baru yang dilatih. Model *pre-trained* seperti VGG-16 dan ResNet-50 telah digunakan sebagai ekstraktor fitur pada klasifikasi citra dermoskopi [[Fitroh & 'Uyun, 2023]]. Jumlah parameter yang dilatih kecil sehingga risiko *overfitting* rendah, tetapi fitur tidak disesuaikan dengan domain daun sawit.",
      "***Partial fine-tuning* (PFT).** Lapisan atas *backbone* dibuka untuk dilatih bersama kepala klasifikasi, sedangkan lapisan bawah yang menangkap ciri umum tetap dibekukan. Pembekuan diikuti *fine-tuning* parsial sekitar 30% lapisan akhir telah dibandingkan pada MobileNetV3-Large dan EfficientNet-B0 [[Abiyyu & Rahardi, 2026]], dan *fine-tuning* dua tahap digunakan pada EfficientNet-B0 [[Guntur dkk., 2026]].",
      "***Full fine-tuning* (FFT).** Seluruh lapisan *backbone* dilatih ulang sehingga kapasitas adaptasi paling besar, tetapi jumlah parameter yang diperbarui juga paling banyak dan risiko *overfitting* pada data kecil meningkat.",
    ], "alpha"),
    P("*Fine-tuning* umumnya dilakukan setelah kepala klasifikasi dilatih dengan *backbone* beku, menggunakan laju pembelajaran kecil agar bobot *pre-trained* tidak rusak. Laju pembelajaran 1,0 × 10^{−5} dengan *optimizer* Adam digunakan pada MobileNetV2 untuk menekan *overfitting* [[Prayogi dkk., 2025]]. Perbandingan strategi menunjukkan bahwa *fine-tuning* meningkatkan akurasi EfficientNet-B5 dari 63,03% menjadi 93,23% [[Rifai dkk., 2025]], *fine-tuning* MobileNetV2 mengungguli model beku pada data tidak seimbang [[Demora & Muljono, 2026]], dan MobileNetV2 serta ResNet50 dengan *fine-tuning* mencapai akurasi di atas 94% pada 600 citra daun [[Hajar dkk., 2025]]. Dalam penelitian ini, lapisan *batch normalization* tetap dibekukan selama *fine-tuning* agar statistik rata-rata dan variansnya yang diestimasi dari ImageNet tidak berubah akibat ukuran *batch* yang kecil."),

    H3("2.1.4 EfficientNet"),
    P("EfficientNet adalah keluarga CNN (B0 hingga B7) yang memperbesar kedalaman, lebar, dan resolusi masukan jaringan dasar secara seimbang melalui *compound scaling* [[Risfendra dkk., 2024]]. Varian yang lebih besar tidak selalu lebih baik; pada klasifikasi kanker kulit, perbandingan B0 hingga B7 menghasilkan kinerja terbaik pada B4 dengan akurasi 79,69% [[Harahap dkk., 2024]]. EfficientNet juga efisien dalam ukuran model; EfficientNetB3 hanya memiliki sekitar 12 juta parameter dibandingkan 138 juta parameter pada VGG16 [[Paramita dkk., 2025]]."),
    P("Berdasarkan struktur lapisan pada implementasi Keras yang digunakan, EfficientNet terdiri atas lapisan *stem*, tujuh tahap blok MBConv, lapisan konvolusi *top*, dan kepala klasifikasi. Setiap blok MBConv memuat konvolusi ekspansi 1 × 1 (kecuali blok pertama), konvolusi *depthwise*, modul *squeeze-and-excitation*, dan konvolusi proyeksi 1 × 1. Implementasi Keras juga memuat lapisan *rescaling* dan normalisasi internal, sehingga citra masukan diberikan dalam rentang piksel 0–255. Tabel 2.1 merangkum perbedaan EfficientNet-B0 dan EfficientNet-B2 yang diuji."),
    CapT("Tabel 2.1", "Perbandingan EfficientNet-B0 dan EfficientNet-B2 pada implementasi Keras"),
    Tbl({
      widths: [3437, 2250, 2250], align: [undefined, C, C],
      header: ["Komponen", "EfficientNet-B0", "EfficientNet-B2"],
      rows: [
        ["Resolusi masukan", "224 × 224 piksel", "260 × 260 piksel"],
        ["Jumlah blok MBConv tahap 1–7", "1, 2, 2, 3, 3, 4, 1 (16 blok)", "2, 3, 3, 4, 4, 5, 2 (23 blok)"],
        ["Ukuran kernel tahap 1–7", "3, 3, 5, 3, 5, 5, 3", "3, 3, 5, 3, 5, 5, 3"],
        ["Kanal keluaran tahap 1–7", "16, 24, 40, 80, 112, 192, 320", "16, 24, 48, 88, 120, 208, 352"],
        ["Kanal lapisan *top*", "1.280", "1.408"],
        ["Jumlah lapisan Keras tanpa kepala", "237", "339"],
        ["Parameter *backbone*", "4.049.571", "7.768.569"],
        ["Parameter dengan kepala dua kelas", "4.052.133", "7.771.387"],
      ],
    }),
    h.Source("Sumber: hasil inspeksi model *keras.applications* pada TensorFlow 2.20 tanpa lapisan klasifikasi ImageNet."),
    P("EfficientNet-B0 dilaporkan berkinerja baik pada klasifikasi sampah dengan akurasi 91,94% [[Risfendra dkk., 2024]], dan varian lain digunakan pada berbagai domain: EfficientNetB2 untuk motif batik [[Kusumaningroem dkk., 2026]], EfficientNetB3 untuk penyakit mata dengan akurasi 95,66% [[Jatmoko dkk., 2024]], pneumonia dengan akurasi 99,04% [[Sandag dkk., 2025]], dan daun paprika [[Nugraha dkk., 2026]], EfficientNet-B4 untuk citra sampah [[Qohhar dkk., 2026]], serta EfficientNetV2B0 untuk daun herbal dengan akurasi 99,14% [[Putra dkk., 2024]]. EfficientNet juga digunakan untuk penyakit singkong dengan data tidak seimbang [[Ngesthi & Wulandhari, 2024]]. EfficientNet-B0 dan B2 dipilih karena ukurannya sesuai untuk dataset sekitar seribu lima ratus citra dan perbedaan kapasitas keduanya memungkinkan pengujian apakah pengaruh kebocoran dan strategi *transfer learning* konsisten pada dua skala model."),

    H3("2.1.5 Kebocoran Data dan Bias Optimistis"),
    P("Kebocoran data terjadi ketika informasi yang seharusnya tidak tersedia saat pelatihan ikut memengaruhi model atau pemilihan model. Akibatnya, kinerja pada data evaluasi lebih tinggi daripada kinerja pada data yang benar-benar baru. Kebocoran menyebabkan *overfitting*, estimasi kinerja yang menggelembung, dan reprodusibilitas yang buruk [[Ichwani dkk., 2026]]. Selisih antara kinerja yang terukur dan kinerja pada data baru disebut bias optimistis. Berdasarkan tahap terjadinya, kebocoran dapat dikelompokkan sebagai berikut."),
    ...List([
      "**Kebocoran pembagian data.** Sampel yang identik atau berkaitan tersebar di subset latih dan uji. Contohnya duplikat persis dan duplikat dekat yang dapat dideteksi dengan MD5 dan pHash [[Qohhar dkk., 2026]], serta sampel dari sumber yang sama yang perlu dipisahkan dengan pembagian berbasis sumber [[Alkhazaleh dkk., 2026]]. Pada dataset penelitian ini, bentuknya adalah potongan saudara dari foto yang sama dan citra dari karton yang sama.",
      "**Kebocoran praproses.** Statistik praproses, seperti imputasi atau penskalaan, dihitung dari seluruh data sebelum dibagi. Pencegahannya adalah menerapkan praproses hanya pada data latih di dalam *pipeline* [[Ichwani dkk., 2026]] dan menempatkan *oversampling* serta optimasi *hyperparameter* di dalam validasi silang [[Rosadi & Rakasiwi, 2026]].",
      "**Kebocoran augmentasi.** Augmentasi dilakukan sebelum pembagian data sehingga salinan teraugmentasi dari citra yang sama dapat berada di subset latih dan uji.",
      "**Kebocoran seleksi.** Data uji ikut dipakai untuk memilih *hyperparameter*, *epoch*, atau model. Validasi silang bersarang (*nested cross-validation*) digunakan untuk mencegah *overfitting* selama penyetelan [[Budiman dkk., 2025]].",
    ], "alpha"),
    P("Dataset yang dibentuk dari potongan foto sangat rentan terhadap kebocoran pembagian. Potongan dari foto yang sama berbagi daun, pencahayaan, latar belakang, dan kamera, sedangkan karton yang sama cenderung berasal dari sesi pengambilan gambar yang sama. Jika potongan saudara tersebar di subset latih dan uji, evaluasi lebih banyak mengukur kemampuan mengenali foto yang sudah pernah dilihat daripada kemampuan menggeneralisasi ke foto baru."),
    P("Bias optimistis dapat diukur dengan membandingkan kinerja internal dengan kinerja pada data yang terisolasi. Validasi eksternal dengan dataset independen digunakan untuk menilai generalisasi yang sebenarnya [[Alamro & Li, 2026]]. Ulangan dengan beberapa *seed* juga diperlukan, karena selisih kinerja antararsitektur dapat lebih kecil daripada variasi akibat *seed*; selisih 2,16 poin antararsitektur lebih kecil daripada variasi *seed* yang diharapkan sebesar 2,63 poin [[Alkhazaleh dkk., 2026]]. Penelitian ini menggunakan *holdout* tingkat karton yang dibekukan sebagai pembanding dan tiga ulangan *seed* pada setiap konfigurasi."),

    H3("2.1.6 Augmentasi, Regularisasi, dan *Early Stopping*"),
    P("Augmentasi data menambah variasi citra latih melalui transformasi geometris, seperti *flip*, rotasi, *zoom*, dan pergeseran, serta transformasi fotometrik, seperti perubahan kecerahan. Augmentasi meningkatkan akurasi CNN pada tanaman herbal dari 75% menjadi 88% [[Roslan dkk., 2023]], memungkinkan model mengenali citra aksara Komering yang dimodifikasi dengan rotasi dan pergeseran [[Sapitri dkk., 2023]], serta meningkatkan akurasi InceptionV3 dari 0,595 menjadi 0,762 melalui augmentasi bertahap [[Yasin & Siallagan, 2026]]. Augmentasi *flip*, rotasi, dan kecerahan digunakan pada EfficientNetB2 [[Kusumaningroem dkk., 2026]], sedangkan rotasi, *flip*, *zoom*, dan kecerahan digunakan pada daun padi [[Z. Kurniawan dkk., 2026]]. Pada EfficientNet-B5, augmentasi menaikkan akurasi sebesar 2,6 poin persentase [[Rifai dkk., 2025]]. Agar tidak menimbulkan kebocoran, augmentasi dalam penelitian ini hanya diterapkan pada data latih setelah pembagian."),
    P("Regularisasi digunakan untuk menekan *overfitting*. *Dropout* menambah akurasi validasi ResNet sebesar 1,80% [[Ermatita dkk., 2024]], dan kombinasi augmentasi, *early stopping*, *dropout*, serta pembekuan lapisan digunakan untuk mengatasi *overfitting* pada klasifikasi spesies anjing [[Ong dkk., 2025]]. *Early stopping* menghentikan pelatihan ketika metrik validasi tidak lagi membaik. Teknik ini meningkatkan efisiensi pelatihan dan membantu mencegah *overfitting* [[Yunidar dkk., 2025]], menghasilkan selisih generalisasi 1,33% ketika dikombinasikan dengan *ModelCheckpoint* [[Prayogi dkk., 2025]], serta menghemat sumber daya komputasi [[Paramita dkk., 2025]]. Pemilihan *checkpoint* dalam penelitian ini hanya didasarkan pada data validasi."),
    P("Ketidakseimbangan kelas dapat membuat model bias terhadap kelas mayoritas dan meningkatkan *false negative* [[Hartono & Ongko, 2025]]. SMOTE meningkatkan F1 EfficientNet pada penyakit singkong dari 78% menjadi 82% [[Ngesthi & Wulandhari, 2024]], dan *class weight* merupakan salah satu skenario pembanding pada data sampah yang tidak seimbang [[Demora & Muljono, 2026]]. Rasio Sakit terhadap Sehat pada dataset penelitian ini sekitar 1,31:1. Agar efek kebocoran dan strategi tidak tercampur dengan efek teknik penyeimbangan, penelitian ini tidak menggunakan *class weight* maupun *oversampling*, tetapi menggunakan macro-F1 sebagai metrik utama."),

    H3("2.1.7 Metrik Evaluasi dan Uji Statistik"),
    P("Evaluasi klasifikasi biner menggunakan *confusion matrix* dengan kelas Sakit sebagai kelas positif. *True positive* (TP) adalah citra Sakit yang diprediksi Sakit, *false positive* (FP) adalah citra Sehat yang diprediksi Sakit, *false negative* (FN) adalah citra Sakit yang diprediksi Sehat, dan *true negative* (TN) adalah citra Sehat yang diprediksi Sehat. *Precision*, *recall*, F1, dan akurasi dihitung dengan Persamaan (2.1) sampai (2.4).", { keepNext: true }),
    Eq([N("Precision"), M("="), frac([N("TP")], [N("TP"), M("+"), N("FP")])], "2.1"),
    Eq([N("Recall"), M("="), frac([N("TP")], [N("TP"), M("+"), N("FN")])], "2.2"),
    Eq([sub([N("F1")], [M("k")]), M("="), frac([M("2·"), sub([M("P")], [M("k")]), M("·"), sub([M("R")], [M("k")])], [sub([M("P")], [M("k")]), M("+"), sub([M("R")], [M("k")])])], "2.3"),
    Eq([N("Akurasi"), M("="), frac([N("TP"), M("+"), N("TN")], [N("TP"), M("+"), N("TN"), M("+"), N("FP"), M("+"), N("FN")])], "2.4"),
    PN("dengan P_{k} dan R_{k} adalah *precision* dan *recall* kelas k. Macro-F1 adalah rata-rata F1 seluruh kelas dengan bobot yang sama sebagaimana Persamaan (2.5), dengan K = 2.", { keepNext: true }),
    Eq([N("Macro-F1"), M("="), frac([M("1")], [M("K")]), sum([sub([N("F1")], [M("k")])], [M("k=1")], [M("K")])], "2.5"),
    P("Macro-F1 tidak didominasi kelas mayoritas sehingga sesuai untuk data yang tidak seimbang. Metrik ini digunakan bersama uji McNemar untuk membandingkan strategi ansambel [[Muzaki & Ifriza, 2026]] dan dilaporkan pada evaluasi EfficientNet-B4 [[Qohhar dkk., 2026]] serta EfficientNet-B0 [[Abiyyu & Rahardi, 2026]]. *Recall* kelas Sakit dilaporkan secara terpisah karena kesalahan melewatkan daun sakit lebih merugikan dalam pemantauan kebun."),
    P("Ketidakpastian estimasi dapat dinyatakan dengan selang kepercayaan *bootstrap*. *Bootstrap* BCa dengan 2.000 iterasi digunakan untuk menilai stabilitas model [[Rosadi & Rakasiwi, 2026]], dan analisis *bootstrap* digunakan untuk menilai kejelasan selisih kinerja antararsitektur [[Abiyyu & Rahardi, 2026]]. Pada data yang berkelompok, seperti potongan dari foto yang sama, pengambilan sampel ulang harus dilakukan per kelompok (*cluster bootstrap*), karena potongan dari foto yang sama tidak saling independen."),
    P("Perbandingan model pada data uji yang sama dapat diuji dengan uji McNemar [[Muzaki & Ifriza, 2026]]. Perbandingan lebih dari dua kondisi yang berpasangan diuji dengan uji Friedman, yaitu uji nonparametrik untuk ukuran berulang, dan dilanjutkan dengan uji peringkat bertanda Wilcoxon untuk setiap pasangan kondisi dengan koreksi Holm terhadap perbandingan berganda. Validasi silang *k-fold* [[Paramita dkk., 2025; Hamdani dkk., 2026]] dan validasi silang bersarang [[Budiman dkk., 2025]] merupakan alternatif evaluasi. Karena biaya komputasi 54 model, penelitian ini menggunakan pembagian berulang dengan tiga *seed* dan satu *holdout* yang dibekukan."),

    H2("2.2 Penelitian Terkait"),
    P("Tabel 2.2 merangkum dua puluh penelitian yang paling relevan, yang dikelompokkan menjadi penelitian citra kelapa sawit, penelitian EfficientNet dan strategi *transfer learning* pada citra tanaman, serta penelitian tentang kebocoran data dan validitas evaluasi. Seluruh penelitian terbit pada jurnal terakreditasi SINTA 1–3 pada tahun 2023–2026."),
    CapT("Tabel 2.2", "Ringkasan penelitian terkait"),
    Tbl({
      widths: [420, 1500, 2617, 1650, 1750], align: [C],
      header: ["No", "Peneliti", "Objek, data, dan metode", "Hasil utama", "Relevansi"],
      rows: related, size: 18, cantSplit: true, keep: false,
    }),
    AfterTable(),
    P("Tabel 2.2 menunjukkan tiga pola. Pertama, penelitian citra sawit melaporkan akurasi tinggi, tetapi struktur foto asal dan kelompok sumber belum menjadi variabel evaluasi. Kedua, strategi *transfer learning* biasanya dibandingkan pada satu skema pembagian, sehingga tidak diketahui apakah peringkat strategi bertahan ketika kebocoran dihilangkan. Ketiga, studi kebocoran berasal dari data tabular, teks, dan citra sampah, sedangkan pengukuran kebocoran akibat potongan saudara pada citra daun belum ditemukan pada literatur yang dikaji."),

    H2("2.3 Posisi Penelitian"),
    P("Tabel 2.3 memetakan celah penelitian berdasarkan aspek evaluasi dan menunjukkan kontribusi penelitian ini pada setiap aspek."),
    CapT("Tabel 2.3", "Celah penelitian dan posisi penelitian ini"),
    Tbl({
      widths: [1600, 3437, 2900], keep: false,
      header: ["Aspek", "Temuan literatur", "Posisi penelitian ini"],
      rows: [
        ["Unit pembagian data", "Rasio 70:30, 80:20, 70:20:10, atau 70:15:15 tanpa memperhatikan kelompok sumber [[Pamungkas dkk., 2023; Hajar dkk., 2025; Diyanto dkk., 2026; Utami dkk., 2025]]", "Membandingkan pembagian per citra, per foto asal, dan per komponen karton"],
        ["Pengukuran kebocoran", "Audit duplikat dengan MD5 dan pHash [[Qohhar dkk., 2026]]; pembagian berbasis sumber [[Alkhazaleh dkk., 2026]]", "Mengukur paparan kebocoran tingkat foto dan karton pada setiap pembagian serta selisih kinerja internal dan *holdout*"],
        ["Strategi *transfer learning*", "Beku dan *fine-tuning* dibandingkan pada satu skema pembagian [[Demora & Muljono, 2026; Abiyyu & Rahardi, 2026; Rifai dkk., 2025]]", "FE, PFT, dan FFT disilangkan dengan tiga skenario kebocoran"],
        ["Data evaluasi", "Sebagian hasil dilaporkan pada data validasi [[Lestandy & Nugraha, 2025; Kusumaningroem dkk., 2026]]; validasi eksternal dianjurkan [[Alamro & Li, 2026]]", "*Holdout* karton terisolasi yang dievaluasi satu kali setelah seluruh pemilihan model selesai"],
        ["Ketidakpastian", "Ulangan tiga *seed* [[Alkhazaleh dkk., 2026]]; *bootstrap* BCa [[Rosadi & Rakasiwi, 2026]]", "Tiga ulangan, *bootstrap* klaster per foto, uji Friedman dan Wilcoxon dengan koreksi Holm"],
        ["Objek kelapa sawit", "Fitur manual dan PSO [[Julianto dkk., 2024]], SqueezeNet [[Diyanto dkk., 2026]], *meta-learning* [[Hartono & Ongko, 2025]]", "EfficientNet-B0 dan B2 pada potongan citra daun sawit dengan struktur foto asal yang diaudit"],
      ],
    }),
    AfterTable(),
    P("Dengan posisi tersebut, kebaruan penelitian ini terletak pada pengujian faktorial kebocoran pembagian dan strategi *transfer learning* pada dataset potongan citra daun kelapa sawit, dengan *holdout* karton sebagai acuan bersama dan paparan kebocoran yang diukur secara eksplisit."),

    H2("2.4 Kerangka Pemikiran"),
    P("Kerangka pemikiran pada Gambar 2.1 berangkat dari dua kondisi: dataset sawit dibentuk dari potongan foto dalam karton, dan literatur melaporkan akurasi tinggi dengan pembagian acak. Kondisi ini menimbulkan celah, yaitu besarnya bias optimistis akibat potongan saudara belum diukur dan interaksinya dengan strategi *transfer learning* belum diketahui. Rancangan penelitian memanipulasi skenario pembagian (X1) dan strategi *transfer learning* (X2) pada dua *backbone* (Z), dengan variabel kontrol yang dijaga sama. Variabel terikatnya adalah macro-F1 internal, macro-F1 *holdout*, dan bias optimistis Δ, yang menjadi dasar pengujian hipotesis H1 sampai H3."),
    ...Fig("kerangka.png", 520, "Gambar 2.1", "Kerangka pemikiran penelitian"),

    H2("2.5 Hipotesis"),
    P("Berdasarkan landasan teori dan kerangka pemikiran, hipotesis penelitian dirumuskan sebagai berikut."),
    ...List([
      "**H1 (pengaruh kebocoran).** Skenario S1 menghasilkan macro-F1 internal yang lebih tinggi dan bias optimistis Δ yang lebih besar daripada S2 dan S3. H1_{0}: tidak ada perbedaan macro-F1 internal maupun Δ antarskenario.",
      "**H2 (pengaruh strategi *transfer learning*).** Strategi FE, PFT, dan FFT menghasilkan macro-F1 *holdout* yang berbeda pada EfficientNet-B0 dan EfficientNet-B2. H2_{0}: tidak ada perbedaan macro-F1 *holdout* antarstrategi.",
      "**H3 (interaksi).** Selisih Δ antara S1 dan S3 berbeda antarstrategi *transfer learning*. H3_{0}: selisih Δ antara S1 dan S3 sama pada semua strategi.",
    ], "bullet"),
    P("Hipotesis diuji pada taraf signifikansi α = 0,05. Uji yang digunakan untuk setiap hipotesis dijelaskan pada Subbab 3.9."),
  ];
};
