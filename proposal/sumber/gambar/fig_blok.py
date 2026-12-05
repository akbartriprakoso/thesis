import sys; sys.path.insert(0, '.')
from svgkit import *
W, H = 530, 640
s = SVG(W, H)
BX, BW = 4, 506            # band x / width (H-path runs outside at x=520)
PUR = "#6A4C93"
# 1. Masukan
band(s, BX, 4, BW, 64, "1. MASUKAN", "#EEF3F8", "#9FB3C8")
rect(s, 40, 24, 434, 36, lines=["Dataset publik ~Image Dataset of Oil Palm Leaf Diseases~ (Mendeley Data, V1)",
                                 "1.583 citra JPG · 2 kelas (Sehat 684; Sakit 899) · 18 karton sumber"])
# 2. Audit
band(s, BX, 78, BW, 96, "2. AUDIT DATA", "#EFF6EC", "#A9C29A")
rect(s, 14, 100, 142, 62, lines=["**Audit integritas**", "SHA-256 (duplikat persis)", "pHash + tinjauan visual", "0 rusak · 0 duplikat persis"], size=10)
rect(s, 172, 100, 150, 62, lines=["**Pemetaan kelompok**", "535 foto asal", "18 karton sumber", "16 komponen karton–foto"], size=10)
rect(s, 338, 100, 162, 28, fill="#EDE7F6", stroke=PUR, lines=["**Holdout H**: karton7 + Karton 15", "212 citra · 56 foto asal"], size=9.5)
rect(s, 338, 134, 162, 28, lines=["**Pool pengembangan**: 16 karton", "1.371 citra · 479 foto asal"], size=9.5)
arrow(s, [(130, 60), (130, 100)])
arrow(s, [(156, 131), (172, 131)])
line(s, [(322, 131), (330, 131), (330, 114)]); arrow(s, [(330, 114), (338, 114)])
arrow(s, [(330, 131), (330, 148), (338, 148)])
# 3. Split scenarios
band(s, BX, 184, BW, 128, "3. SKENARIO PEMBAGIAN DATA", "#FFF5E1", "#E3B566")
line(s, [(419, 162), (419, 206)])
line(s, [(91, 206), (423, 206)])
for cx in (91, 257, 423): arrow(s, [(cx, 206), (cx, 214)])
rect(s, 14, 214, 154, 56, lines=["**S1** · Acak tingkat citra", "potongan saudara dari foto", "yang sama dapat tersebar", "lintas subset (bocor)"], size=10)
rect(s, 180, 214, 154, 56, lines=["**S2** · Tingkat foto asal", "satu foto utuh dalam satu", "subset; karton tetap dapat", "bersilang (bocor parsial)"], size=10)
rect(s, 346, 214, 154, 56, lines=["**S3** · Tingkat komponen", "karton yang berbagi foto", "digabung; tanpa tumpang-", "tindih foto/karton"], size=10)
rect(s, 14, 278, 486, 24, fill="#FFFDF7", dash="4,3", lines=["Kontrol: stratifikasi kelas · ukuran data latih disamakan · ulangan seed 42, 123, 2026"], size=10)
# 4. Training
band(s, BX, 322, BW, 96, "4. PELATIHAN", "#FCEDEC", "#D99A9A")
arrow(s, [(110, 302), (110, 346)])
xs = [14, 139, 264, 389]
rect(s, xs[0], 346, 110, 60, lines=["**Pra-pemrosesan**", "resize 224 (B0) /", "260 (B2) piksel", "augmentasi: latih saja"], size=10)
rect(s, xs[1], 346, 110, 60, lines=["**Backbone**", "EfficientNet-B0", "EfficientNet-B2", "bobot ImageNet"], size=10)
rect(s, xs[2], 346, 110, 60, lines=["**Strategi TL**", "FE · PFT · FFT", "PFT/FFT dilanjutkan", "dari checkpoint FE"], size=10)
rect(s, xs[3], 346, 110, 60, lines=["**Head klasifikasi**", "GAP → Dropout 0,3", "→ Dense 2 (softmax)", "Sehat / Sakit"], size=10)
for a in xs[:3]: arrow(s, [(a + 110, 376), (a + 125, 376)])
# 5. Evaluation
band(s, BX, 428, BW, 134, "5. EVALUASI", "#EEF3F8", "#9FB3C8")
line(s, [(444, 406), (444, 422), (120, 422)]); arrow(s, [(120, 422), (120, 452)])
rect(s, 14, 452, 140, 46, lines=["**Seleksi checkpoint**", "macro-F1 validation", "(data uji tidak dilihat)"], size=10)
rect(s, 184, 452, 158, 46, lines=["**Uji internal**", "subset uji milik", "skenario S1/S2/S3"], size=10)
rect(s, 342, 452, 158, 46, fill="#EDE7F6", stroke=PUR, lines=["**Uji holdout H**", "sama untuk semua model;", "dievaluasi sekali di akhir"], size=10)
arrow(s, [(154, 475), (184, 475)])
rect(s, 14, 510, 486, 44, lines=["**Analisis**: macro-F1 · recall Sakit · akurasi · confusion matrix · optimism gap Δ = F1[[sub:internal]] − F1[[sub:H]]",
                                  "indeks paparan kebocoran (LE-foto, LE-karton) · bootstrap klaster per foto · Friedman/Wilcoxon-Holm · McNemar"], size=9.6)
arrow(s, [(342, 498), (342, 510)])
# holdout path (dashed purple, outside the bands)
arrow(s, [(500, 114), (520, 114), (520, 475), (500, 475)], color=PUR, dash="5,3", purple=True)
# 6. Output
band(s, BX, 572, BW, 62, "6. KELUARAN", "#EFF6EC", "#A9C29A")
arrow(s, [(257, 554), (257, 596)])
rect(s, 82, 596, 350, 32, lines=["Besaran bias optimistis · pengaruh strategi TL pada holdout · interaksi", "kebocoran × strategi · manifest, konfigurasi, dan skrip yang reproduksibel"], size=9.6)
open('blok.svg', 'w').write(s.render())
