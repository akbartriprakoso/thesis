"""Tiny SVG drawing helper for proposal figures (all coordinates in CSS px at final print size)."""
import re, html
FONT = "Liberation Sans, Arial, Helvetica, sans-serif"
INK = "#1F2937"; LINE = "#475569"

class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []
    def add(self, s): self.items.append(s); return self
    def render(self):
        defs = ('<defs>'
                '<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker>'
                '<marker id="arrP" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                '<path d="M0,0 L10,5 L0,10 z" fill="#6A4C93"/></marker>'
                '<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                '<rect width="5" height="5" fill="#D7DEE7"/><line x1="0" y1="0" x2="0" y2="5" stroke="#B4BFCC" stroke-width="1.6"/></pattern>'
                '</defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">'
                f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="white"/>{defs}' + "".join(self.items) + "</svg>")

TOK = re.compile(r"(\*\*.+?\*\*|~.+?~|\[\[sub:.+?\]\]|\[\[sup:.+?\]\])")
def _spans(line, size):
    out = []
    for part in TOK.split(line):
        if not part: continue
        if part.startswith("**"):
            out.append(f'<tspan font-weight="bold">{html.escape(part[2:-2])}</tspan>')
        elif part.startswith("~"):
            out.append(f'<tspan font-style="italic">{html.escape(part[1:-1])}</tspan>')
        elif part.startswith("[[sub:"):
            out.append(f'<tspan baseline-shift="sub" font-size="{size*0.72:.1f}">{html.escape(part[6:-2])}</tspan>')
        elif part.startswith("[[sup:"):
            out.append(f'<tspan baseline-shift="super" font-size="{size*0.72:.1f}">{html.escape(part[6:-2])}</tspan>')
        else:
            out.append(html.escape(part))
    return "".join(out)

def text(svg, x, y, lines, size=10.5, anchor="middle", fill=INK, weight="normal", lh=1.22, valign="middle"):
    """(x,y) = anchor point; valign middle -> y is the vertical centre of the text block, top -> y is top."""
    if isinstance(lines, str): lines = [lines]
    n = len(lines); step = size * lh
    if valign == "middle":
        y0 = y - (n - 1) * step / 2 + size * 0.35
    else:
        y0 = y + size * 0.85
    for i, ln in enumerate(lines):
        svg.add(f'<text x="{x:.1f}" y="{y0 + i*step:.1f}" font-size="{size}" text-anchor="{anchor}" '
                f'fill="{fill}" font-weight="{weight}">{_spans(ln, size)}</text>')

def rect(svg, x, y, w, h, fill="white", stroke="#64748B", sw=1.1, rx=6, dash=None, lines=None, size=10.5, tfill=INK, weight="normal", opacity=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{opacity}"' if opacity else ""
    svg.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}"{d}/>')
    if lines: text(svg, x + w/2, y + h/2, lines, size=size, fill=tfill, weight=weight)

def band(svg, x, y, w, h, title, fill, stroke, size=10.5):
    svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.1"/>')
    text(svg, x + 10, y + 5, [title], size=size, anchor="start", weight="bold", valign="top", fill="#334155")

def diamond(svg, cx, cy, w, h, lines, size=10, fill="#FFF7E6", stroke="#B7791F"):
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    svg.add(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.1"/>')
    text(svg, cx, cy, lines, size=size)

def para(svg, x, y, w, h, lines, size=10, skew=10, fill="#EEF6FF", stroke="#3B82C4"):
    pts = f"{x+skew},{y} {x+w},{y} {x+w-skew},{y+h} {x},{y+h}"
    svg.add(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.1"/>')
    text(svg, x + w/2, y + h/2, lines, size=size)

def hexa(svg, x, y, w, h, lines, size=10, inset=12, fill="#F3EEFA", stroke="#6A4C93"):
    pts = f"{x+inset},{y} {x+w-inset},{y} {x+w},{y+h/2} {x+w-inset},{y+h} {x+inset},{y+h} {x},{y+h/2}"
    svg.add(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.1"/>')
    text(svg, x + w/2, y + h/2, lines, size=size)

def term(svg, cx, y, w, h, label, size=10.5):
    svg.add(f'<rect x="{cx-w/2}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="#1F2937" stroke="#1F2937"/>')
    text(svg, cx, y + h/2, [label], size=size, fill="white", weight="bold")

def arrow(svg, pts, color=LINE, sw=1.2, dash=None, head=True, purple=False):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    mk = (' marker-end="url(#arrP)"' if purple else ' marker-end="url(#arr)"') if head else ""
    p = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    svg.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}"{d}{mk} stroke-linejoin="round"/>')

def line(svg, pts, color=LINE, sw=1.2, dash=None):
    arrow(svg, pts, color=color, sw=sw, dash=dash, head=False)
