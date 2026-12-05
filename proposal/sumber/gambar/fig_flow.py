import sys; sys.path.insert(0, '.')
from svgkit import *
W = 530
CX, BW, GAPY = 200, 260, 10
nodes = [
 ("term", 24, "Mulai"),
 ("para", 28, ["Masukan: arsip dataset V1 dan manifest audit"]),
 ("proc", 34, ["Audit integritas dan pengelompokan:", "SHA-256, pHash, foto asal, karton → komponen"]),
 ("proc", 34, ["Bekukan holdout H (212 citra);", "bentuk pool pengembangan (1.371 citra)"]),
 ("hexa", 26, ["Ulangan r ∈ {42, 123, 2026}"]),
 ("proc", 34, ["Bentuk split S1, S2, S3 dari pool", "(stratifikasi kelas; ukuran latih disamakan)"]),
 ("dia", 52, ["Split sesuai definisi", "dan H terisolasi?"]),
 ("hexa", 34, ["Untuk setiap skenario s ∈ {S1, S2, S3}", "dan backbone b ∈ {B0, B2}"]),
 ("proc", 34, ["Tahap 1 – FE: latih head, backbone beku", "Adam 1×10[[sup:−3]], ≤ 30 epoch, early stopping 5"]),
 ("proc", 46, ["Tahap 2 – lanjut dari checkpoint FE:", "PFT (buka T6–Top) dan FFT (buka semua; BN beku)", "Adam 1×10[[sup:−5]], ≤ 30 epoch, early stopping 5"]),
 ("proc", 34, ["Pilih checkpoint terbaik setiap strategi", "berdasarkan macro-F1 validation"]),
 ("proc", 34, ["Prediksi uji internal (s) dan holdout H;", "simpan log, prediksi, confusion matrix"]),
 ("dia", 46, ["Semua s dan b", "selesai?"]),
 ("dia", 46, ["Semua ulangan r", "selesai?"]),
 ("proc", 34, ["Hitung macro-F1, recall Sakit, Δ, LE-foto, LE-karton;", "bootstrap klaster, Friedman/Wilcoxon-Holm, McNemar"]),
 ("para", 28, ["Keluaran: tabel, grafik, dan rekomendasi protokol"]),
 ("term", 24, "Selesai"),
]
y = 8; pos = []
for kind, h, _ in nodes:
    pos.append((y, h)); y += h + GAPY
H = y - GAPY + 8
s = SVG(W, H)
def mid(i): return pos[i][0] + pos[i][1] / 2
for i, (kind, h, lab) in enumerate(nodes):
    y0 = pos[i][0]
    if kind == "term": term(s, CX, y0, 110, h, lab)
    elif kind == "para": para(s, CX - BW/2, y0, BW, h, lab, size=10)
    elif kind == "proc": rect(s, CX - BW/2, y0, BW, h, fill="#F8FAFC", rx=3, lines=lab, size=9.8)
    elif kind == "hexa": hexa(s, CX - BW/2, y0, BW, h, lab, size=9.8)
    elif kind == "dia": diamond(s, CX, y0 + h/2, 190 if i == 6 else 160, h, lab, size=9.6)
    if i < len(nodes) - 1:
        arrow(s, [(CX, y0 + h), (CX, pos[i+1][0])])
for i in (6, 12, 13):
    text(s, CX - 6, pos[i][0] + pos[i][1] + 5, ["Ya"], size=9.4, anchor="end", weight="bold", fill="#166534")
# loop A: diamond 6 -> fix box -> node 5
yA = mid(6); rx_tip = CX + 95
rect(s, 352, yA - 15, 92, 30, fill="#FDECEC", stroke="#B91C1C", rx=3, lines=["Perbaiki", "pengelompokan"], size=9.4)
arrow(s, [(rx_tip, yA), (352, yA)])
text(s, (rx_tip + 352) / 2, yA - 7, ["Tidak"], size=9.4, weight="bold", fill="#B91C1C")
arrow(s, [(398, yA - 15), (398, mid(5)), (CX + BW/2, mid(5))])
# loop B: diamond 12 -> node 7
yB = mid(12)
arrow(s, [(CX + 80, yB), (468, yB), (468, mid(7)), (CX + BW/2, mid(7))])
text(s, CX + 80 + 30, yB - 7, ["Tidak"], size=9.4, weight="bold", fill="#B91C1C")
# loop C: diamond 13 -> node 4
yC = mid(13)
arrow(s, [(CX + 80, yC), (506, yC), (506, mid(4)), (CX + BW/2 - 0, mid(4))])
text(s, CX + 80 + 30, yC - 7, ["Tidak"], size=9.4, weight="bold", fill="#B91C1C")
# side annotation: loop counts
text(s, 399, mid(9) + 4, ["18 konfigurasi", "× 3 ulangan", "= 54 model"], size=9.2, fill="#334155", anchor="middle")
open('flow.svg', 'w').write(s.render())
print("H =", H)
