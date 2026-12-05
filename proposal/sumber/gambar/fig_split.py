import sys; sys.path.insert(0, '.')
from svgkit import *
W, H = 530, 494
s = SVG(W, H)
C = {"T": "#3B82C4", "V": "#E8A317", "U": "#D9534F", "H": "#7B5EA7"}
# ---------- panel (a): hierarchy
text(s, 8, 6, ["(a) Struktur hierarkis data sumber"], size=10.5, anchor="start", weight="bold", valign="top")
bx = [(10, "Kelas label", "Sehat · Sakit"), (138, "Karton sumber", "18 (8 Sehat, 10 Sakit)"), (266, "Foto asal", "535 foto"), (394, "Potongan citra", "1.583 citra")]
for x, a, b in bx:
    rect(s, x, 24, 118, 36, fill="#F8FAFC", lines=[f"**{a}**", b], size=9.8)
for x, _, _ in bx[:-1]:
    arrow(s, [(x + 118, 42), (x + 128, 42)])
text(s, 10, 66, ["Setiap foto asal menghasilkan 2–7 potongan. Sebanyak 11 foto asal tercatat pada dua karton (karton 4–karton3",
                  "dan karton1–karton2), sehingga kedua pasangan karton tersebut diperlakukan sebagai satu komponen sumber."],
     size=9.4, anchor="start", valign="top", fill="#334155")
# ---------- panel (b): scenarios
text(s, 8, 104, ["(b) Ilustrasi penempatan potongan citra pada setiap skenario pembagian"], size=10.5, anchor="start", weight="bold", valign="top")
SQ, G, PAD = 11, 3, 3
def photo(x, y, cols):
    w = len(cols) * SQ + (len(cols) - 1) * G + 2 * PAD
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{SQ + 2*PAD}" rx="3" fill="white" stroke="#94A3B8" stroke-width="0.9"/>')
    for i, c in enumerate(cols):
        s.add(f'<rect x="{x + PAD + i*(SQ+G)}" y="{y + PAD}" width="{SQ}" height="{SQ}" rx="1.5" fill="{C[c]}"/>')
    return w
CW, CH = 57, 58
def carton(x, y, name, photos, fill="#F1F5F9", stroke="#94A3B8"):
    s.add(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
    text(s, x + CW/2, y + 8, [name], size=9, weight="bold", fill="#475569")
    pos = []
    for j, cols in enumerate(photos):
        py = y + 17 + j * (SQ + 2*PAD + 4)
        w = len(cols) * SQ + (len(cols) - 1) * G + 2 * PAD
        px = x + (CW - w) / 2
        photo(px, py, cols); pos.append((px, py, w))
    return pos
ROW = {
 "S1": [["TTU", "TV"], ["UT", "TTV"], ["TU", "VTT"], ["TTU", "TV"], ["UT", "TTT"]],
 "S2": [["TTT", "VV"], ["VV", "TTT"], ["UU", "TTT"], ["TTT", "UU"], ["TT", "VVV"]],
 "S3": [["TTT", "TT"], ["TT", "TTT"], ["TT", "TTT"], ["VVV", "VV"], ["UU", "UUU"]],
}
LBL = {"S1": ["**S1**", "acak", "tingkat citra"], "S2": ["**S2**", "tingkat", "foto asal"], "S3": ["**S3**", "tingkat", "komponen"]}
LE = {"S1": ("86,3%", "100%"), "S2": ("0%", "100%"), "S3": ("0%", "0%")}
names = ["Ka", "Kb", "Kc", "Kd", "Ke"]
x0, gap = 84, 9
text(s, 470, 128, ["Paparan kebocoran", "(rerata 1.000 simulasi)"], size=8.8, fill="#475569")
for r, key in enumerate(["S1", "S2", "S3"]):
    y = 148 + r * 82
    s.add(f'<rect x="6" y="{y-6}" width="518" height="{CH+18}" rx="7" fill="{"#FAFAFA" if r % 2 == 0 else "white"}" stroke="#E2E8F0"/>')
    text(s, 44, y + CH/2, LBL[key], size=9.8)
    pos_all = []
    for i, ph in enumerate(ROW[key]):
        cx = x0 + i * (CW + gap)
        pos_all.append(carton(cx, y, names[i], [list(p) for p in ph]))
    # shared photo link Ka.p2 <-> Kb.p1
    (ax, ay, aw) = pos_all[0][1]; (bx_, by, bw) = pos_all[1][0]
    s.add(f'<path d="M{ax+aw},{ay+8} C{ax+aw+8},{ay+8} {bx_-8},{by+8} {bx_},{by+8}" fill="none" stroke="#111827" stroke-width="1" stroke-dasharray="2.5,2"/>')
    if key == "S3":
        s.add(f'<path d="M{x0},{y+CH+1} L{x0},{y+CH+4} L{x0+2*CW+gap},{y+CH+4} L{x0+2*CW+gap},{y+CH+1}" fill="none" stroke="#111827" stroke-width="1"/>')
        text(s, x0 + CW + gap/2, y + CH + 10, ["satu komponen sumber"], size=8.3, fill="#111827")
    le_f, le_k = LE[key]
    text(s, 470, y + CH/2, [f"LE-foto **{le_f}**", f"LE-karton **{le_k}**"], size=9.8)
# ---------- holdout
yH = 148 + 3 * 82 + 2
s.add(f'<rect x="6" y="{yH}" width="518" height="74" rx="7" fill="#F5F0FB" stroke="#B9A5D6"/>')
text(s, 44, yH + 37, ["**Holdout H**", "dipisahkan", "sebelum split"], size=9.8, fill="#4C1D95")
carton(x0, yH + 8, "karton7", [list("HHH"), list("HH")], fill="#EDE7F6", stroke="#7B5EA7")
carton(x0 + CW + gap, yH + 8, "Karton 15", [list("HH"), list("HHH")], fill="#EDE7F6", stroke="#7B5EA7")
text(s, x0 + 2*(CW+gap) + 4, yH + 37, ["Sama untuk S1, S2, dan S3; tidak pernah dipakai untuk", "pelatihan maupun seleksi model; dievaluasi sekali di akhir",
                                       "(212 citra; 108 Sakit, 104 Sehat; 56 foto asal)."], size=9.4, anchor="start", fill="#4C1D95")
# ---------- legend
yL = yH + 82
items = [("T", "Latih"), ("V", "Validasi"), ("U", "Uji internal"), ("H", "Holdout H")]
x = 12
for k, lab in items:
    s.add(f'<rect x="{x}" y="{yL}" width="11" height="11" rx="1.5" fill="{C[k]}"/>'); text(s, x + 16, yL + 5.5, [lab], size=9.6, anchor="start"); x += 80
s.add(f'<path d="M{x+2},{yL+5.5} L{x+26},{yL+5.5}" stroke="#111827" stroke-width="1" stroke-dasharray="2.5,2"/>')
text(s, x + 31, yL + 5.5, ["foto asal sama (lintas karton)"], size=9.6, anchor="start")
open('split.svg', 'w').write(s.render())
