"""Map TOC/figure/table entries to printed page labels. Usage: python3 pages.py doc.pdf entries.json pages.json"""
import json, re, subprocess, sys
pdf, entries_f, out_f = sys.argv[1:4]
txt = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout
norm = lambda s: re.sub(r"\s+", " ", s.replace("­", "")).strip()
pages = [norm(p) for p in txt.split("\f")]
E = json.load(open(entries_f))
def roman(n):
    vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]; s = ""
    for v, r in vals:
        while n >= v: s += r; n -= v
    return s
body = next(i for i, p in enumerate(pages) if i > 1 and p.startswith("BAB I PENDAHULUAN"))
res, missing = {}, []
for t in ("DAFTAR GAMBAR", "DAFTAR TABEL"):
    i = next(i for i in range(1, body) if pages[i].startswith(t)); res[t] = roman(i)  # page index 1 -> i
# body entries in document order: merge toc (excluding front) with captions by their position in the text
order = [e["text"] for e in E["toc"] if e["text"] not in ("DAFTAR GAMBAR", "DAFTAR TABEL")]
caps = [c["text"] for c in E["fig"] + E["tab"]]
cur = body
def find(text, start, heading1=False):
    key = norm(text)[:70]
    for i in range(start, len(pages)):
        if (pages[i].startswith(key) if heading1 else key in pages[i]): return i
    return None
for t in order:
    i = find(t, cur, heading1=t.startswith("BAB") or t == "DAFTAR PUSTAKA")
    if i is None: missing.append(t); continue
    res[t] = str(i - body + 1); cur = i
for t in caps:
    i = find(t, body)
    if i is None: missing.append(t); continue
    res[t] = str(i - body + 1)
json.dump(res, open(out_f, "w"), indent=1, ensure_ascii=False)
print("body starts at pdf page", body + 1, "| mapped", len(res), "| missing", missing)
