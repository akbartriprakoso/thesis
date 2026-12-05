import sys; sys.path.insert(0, '.')
from svgkit import *
W, H = 530, 420
s = SVG(W, H)
FZ, TR, HD = "url(#hatch)", "#F08A4B", "#2A9D8F"
cols = ["Stem", "T1", "T2", "T3", "T4", "T5", "T6", "T7", "Top", "GAP", "Drop", "Dense"]
X0, CWD, GAP = 86, 33, 4
cx = lambda i: X0 + i * (CWD + GAP)
text(s, 8, 6, ["Citra masukan RGB: 224 × 224 × 3 (EfficientNet-B0) atau 260 × 260 × 3 (EfficientNet-B2)"], size=10, anchor="start", valign="top", weight="bold")
# bracket labels
def brace(i0, i1, y, label, color="#334155"):
    xa, xb = cx(i0), cx(i1) + CWD
    s.add(f'<path d="M{xa},{y+6} L{xa},{y} L{xb},{y} L{xb},{y+6}" fill="none" stroke="{color}" stroke-width="1"/>')
    text(s, (xa + xb) / 2, y - 7, [label], size=9.2, fill=color)
brace(0, 8, 38, "Backbone EfficientNet pra-latih ImageNet (tanpa lapisan klasifikasi asli)")
brace(9, 11, 38, "Head baru")
# header blocks
for i, c in enumerate(cols):
    fill = "#E2E8F0" if i < 9 else "#D1FAE5"
    rect(s, cx(i), 48, CWD, 30, fill=fill, stroke="#64748B", rx=4, lines=[f"**{c}**"], size=9.2)
for i in range(len(cols) - 1):
    pass
# spec rows
spec = [("Operasi", ["Conv", "MB1", "MB6", "MB6", "MB6", "MB6", "MB6", "MB6", "Conv", "Pool", "0,3", "2·sm"]),
        ("Kernel", ["3×3", "3×3", "3×3", "5×5", "3×3", "5×5", "5×5", "3×3", "1×1", "–", "–", "–"]),
        ("Blok B0", ["1", "1", "2", "2", "3", "3", "4", "1", "1", "–", "–", "–"]),
        ("Blok B2", ["1", "2", "3", "3", "4", "4", "5", "2", "1", "–", "–", "–"]),
        ("Kanal B0", ["32", "16", "24", "40", "80", "112", "192", "320", "1280", "1280", "–", "2"]),
        ("Kanal B2", ["32", "16", "24", "48", "88", "120", "208", "352", "1408", "1408", "–", "2"])]
for r, (lab, vals) in enumerate(spec):
    y = 84 + r * 15
    if r % 2 == 0: s.add(f'<rect x="6" y="{y-1}" width="518" height="15" fill="#F8FAFC"/>')
    text(s, 10, y + 6.5, [lab], size=9, anchor="start", fill="#475569", weight="bold")
    for i, v in enumerate(vals):
        text(s, cx(i) + CWD / 2, y + 6.5, [v], size=8.8, fill="#334155")
# strategy rows
strat = [("FE", "feature extraction", "lr 1×10[[sup:−3]]", ["F"] * 9 + ["N", "N", "H"]),
         ("PFT", "partial fine-tuning", "lr 1×10[[sup:−5]]", ["F"] * 6 + ["T"] * 3 + ["N", "N", "H"]),
         ("FFT", "full fine-tuning", "lr 1×10[[sup:−5]]", ["T"] * 9 + ["N", "N", "H"])]
y0 = 204
text(s, 8, y0 - 10, ["Bagian yang diperbarui bobotnya pada setiap strategi transfer learning"], size=10, anchor="start", weight="bold", valign="middle")
for r, (code, name, lr, states) in enumerate(strat):
    y = y0 + r * 46
    s.add(f'<rect x="6" y="{y-4}" width="518" height="40" rx="6" fill="{"#FAFAFA" if r % 2 == 0 else "white"}" stroke="#E2E8F0"/>')
    text(s, 44, y + 16, [f"**{code}**", name, lr], size=8.8)
    for i, st in enumerate(states):
        fill = {"F": FZ, "T": TR, "H": HD, "N": "white"}[st]
        stroke = {"F": "#94A3B8", "T": "#C2410C", "H": "#1F7A6F", "N": "#94A3B8"}[st]
        dash = ' stroke-dasharray="3,2"' if st == "N" else ""
        s.add(f'<rect x="{cx(i)}" y="{y+2}" width="{CWD}" height="28" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1"{dash}/>')
        lab = {"F": "beku", "T": "latih", "H": "latih", "N": "–"}[st]
        dark = st in ("F", "N")
        text(s, cx(i) + CWD / 2, y + 16, [lab], size=8.2, fill="#1F2937" if dark else "white", weight="normal" if dark else "bold")
# notes
yN = y0 + 3 * 46 + 4
for k, (fill, stroke, lab) in enumerate([(FZ, "#94A3B8", "Beku (bobot ImageNet tetap)"), (TR, "#C2410C", "Dilatih ulang (BN tetap beku)"), (HD, "#1F7A6F", "Dense baru (selalu dilatih)"), ("white", "#94A3B8", "Tanpa bobot")]):
    x = 10 + [0, 150, 296, 438][k]
    d = ' stroke-dasharray="3,2"' if fill == "white" else ""
    s.add(f'<rect x="{x}" y="{yN}" width="16" height="12" rx="2" fill="{fill}" stroke="{stroke}"{d}/>')
    text(s, x + 21, yN + 6, [lab], size=9, anchor="start")
text(s, 10, yN + 22, ["MB1/MB6 = blok MBConv (inverted residual + squeeze-and-excitation), ekspansi 1 atau 6; T1–T7 = tahap 1–7;",
                      "Top = konvolusi 1×1 akhir; 2·sm = Dense dua neuron softmax; GAP dan Dropout tidak memiliki bobot.",
                      "PFT membuka T6, T7, dan Top (lapisan Keras block6a_* hingga top_*). PFT dan FFT dilanjutkan dari",
                      "checkpoint FE pada skenario, backbone, dan seed yang sama."], size=8.8, anchor="start", valign="top", fill="#334155")
open('arsitektur.svg', 'w').write(s.render())
