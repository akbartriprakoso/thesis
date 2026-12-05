import sys; sys.path.insert(0, '.')
from svgkit import *
W, H = 530, 612
s = SVG(W, H)
def head(y, t, color="#334155"):
    text(s, 14, y, [t], size=10.5, anchor="start", weight="bold", valign="top", fill=color)
# Tier 1: problems
band(s, 4, 4, 522, 112, "KONDISI DAN PERMASALAHAN", "#FCEDEC", "#D99A9A")
rect(s, 14, 28, 160, 78, lines=["Dataset daun sawit tersusun", "dari **potongan foto**: 535 foto", "asal → 1.583 citra (2–7", "potongan per foto); 11 foto", "tercatat pada dua karton"], size=9.8)
rect(s, 185, 28, 160, 78, lines=["Pembagian **acak tingkat citra**", "menempatkan rata-rata", "**87,3%** citra uji bersama", "potongan saudaranya di data", "latih (simulasi 1.000 kali)"], size=9.8)
rect(s, 356, 28, 160, 78, lines=["Perbandingan **strategi TL**", "(FE vs fine-tuning) umumnya", "dilaporkan pada satu split", "acak tanpa uji independen;", "akurasi sering > 95%"], size=9.8)
arrow(s, [(265, 116), (265, 128)])
# Tier 2: gap
band(s, 4, 128, 522, 62, "CELAH PENELITIAN", "#FFF5E1", "#E3B566")
rect(s, 14, 150, 502, 32, lines=["Belum ada uji terkendali tentang besar bias akibat kebocoran tingkat foto/karton pada EfficientNet",
                                  "dan tentang apakah peringkat strategi TL berubah ketika kebocoran dihilangkan (daun kelapa sawit)"], size=9.8)
arrow(s, [(265, 190), (265, 202)])
# Tier 3: design / variables
band(s, 4, 202, 522, 112, "RANCANGAN PENELITIAN (EKSPERIMEN FAKTORIAL 3 × 3 × 2, TIGA ULANGAN)", "#EEF3F8", "#9FB3C8")
rect(s, 14, 226, 118, 78, fill="#E8F1FB", stroke="#3B82C4", lines=["**X1 · Kebocoran**", "skenario split", "S1 acak citra", "S2 foto asal", "S3 komponen sumber"], size=9.6)
rect(s, 141, 226, 118, 78, fill="#E8F1FB", stroke="#3B82C4", lines=["**X2 · Strategi TL**", "FE (backbone beku)", "PFT (blok akhir)", "FFT (seluruh", "backbone, BN beku)"], size=9.6)
rect(s, 268, 226, 118, 78, fill="#F3EEFA", stroke="#6A4C93", lines=["**Z · Backbone**", "(faktor blok)", "EfficientNet-B0", "224 × 224", "EfficientNet-B2 260 × 260"], size=9.6)
rect(s, 395, 226, 121, 78, fill="#F5F5F4", stroke="#78716C", lines=["**Kontrol**", "holdout H tetap", "ukuran latih sama", "hiperparameter &", "augmentasi sama"], size=9.6)
arrow(s, [(265, 314), (265, 326)])
# Tier 4: dependent variables
band(s, 4, 326, 522, 76, "VARIABEL TERIKAT (INDIKATOR KINERJA)", "#EFF6EC", "#A9C29A")
rect(s, 14, 350, 120, 42, lines=["macro-F1", "uji internal"], size=9.8)
rect(s, 141, 350, 120, 42, lines=["macro-F1", "holdout H"], size=9.8)
rect(s, 268, 350, 120, 42, lines=["optimism gap", "Δ = F1[[sub:internal]] − F1[[sub:H]]"], size=9.8)
rect(s, 395, 350, 121, 42, lines=["recall & precision", "kelas Sakit, akurasi"], size=9.8)
arrow(s, [(265, 402), (265, 414)])
# Tier 5: hypotheses
band(s, 4, 414, 522, 112, "HIPOTESIS", "#FFF5E1", "#E3B566")
rect(s, 14, 438, 160, 78, lines=["**H1**: S1 menghasilkan", "macro-F1 uji internal dan", "Δ lebih tinggi daripada", "S2 dan S3 (bias", "optimistis kebocoran)"], size=9.6)
rect(s, 185, 438, 160, 78, lines=["**H2**: strategi TL", "berpengaruh terhadap", "macro-F1 holdout H", "EfficientNet-B0 dan", "EfficientNet-B2"], size=9.6)
rect(s, 356, 438, 160, 78, lines=["**H3**: terdapat interaksi", "kebocoran × strategi:", "selisih Δ antara S1 dan S3", "berbeda menurut strategi", "transfer learning"], size=9.6)
arrow(s, [(265, 526), (265, 538)])
# Tier 6: outputs
band(s, 4, 538, 522, 70, "LUARAN", "#EFF6EC", "#A9C29A")
rect(s, 14, 562, 502, 38, lines=["Ukuran empiris bias akibat kebocoran · strategi TL yang paling stabil pada data independen ·",
                                  "protokol evaluasi bebas kebocoran (manifest, split, skrip) untuk klasifikasi citra daun sawit"], size=9.8)
open('kerangka.svg', 'w').write(s.render())
