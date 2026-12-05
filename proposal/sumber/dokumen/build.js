// Build the proposal .docx. Usage: node build.js <out.docx> [pages.json]
const fs = require("fs");
const path = require("path");
const h = require("./lib");
const { D, FONT, TEXT_W, refs, citeCount, tocEntries, figEntries, tabEntries, setPageMap, tocLine } = h;
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, ImageRun, Footer, PageNumber, NumberFormat,
  LevelFormat, TabStopType, SectionType,
} = D;

const out = process.argv[2];
const pagesFile = process.argv[3];
if (pagesFile && fs.existsSync(pagesFile)) setPageMap(JSON.parse(fs.readFileSync(pagesFile, "utf8")));

const C = AlignmentType.CENTER;
const line = (text, o = {}) => new Paragraph({
  alignment: C, spacing: { before: o.before || 0, after: o.after || 0, line: o.line || 276 },
  children: (Array.isArray(text) ? text : [text]).map((t) => (typeof t === "string" ? new TextRun({ text: t, font: FONT, bold: o.bold, size: o.size || 24, italics: o.italics }) : t)),
});

// ---------- cover ----------
const logo = fs.readFileSync(path.join(h.FIG, "logo.jpg"));
const T = (text, o = {}) => new TextRun({ text, font: FONT, bold: true, size: 28, ...o });
const cover = [
  new Paragraph({ alignment: C, spacing: { before: 240, after: 600, line: 240 }, children: [new ImageRun({ type: "jpg", data: logo, transformation: { width: 150, height: 147 }, altText: { title: "Logo", description: "Logo UPN Veteran Jawa Timur", name: "logo" } })] }),
  line("PROPOSAL TESIS", { bold: true, size: 28, after: 480 }),
  new Paragraph({ alignment: C, spacing: { after: 1100, line: 300 }, children: [
    T("PENGARUH KEBOCORAN DATA DAN STRATEGI "), T("TRANSFER LEARNING", { italics: true }),
    T(" TERHADAP KINERJA EFFICIENTNET PADA KLASIFIKASI CITRA DAUN KELAPA SAWIT SEHAT DAN SAKIT")] }),
  line("Disusun oleh:", { after: 120 }),
  line("AKBAR TRI PRAKOSO", { bold: true }),
  line("NPM 24066020003", { after: 1100 }),
  line("DOSEN PEMBIMBING", { bold: true, after: 120 }),
  line("Dr. Ir. I Gede Susrama Masdiyasa, S.T., M.Kom.", { bold: true }),
  line("Dr. Eng Agussalim, S.Pd., MT", { bold: true, after: 1300 }),
  line("KEMENTERIAN PENDIDIKAN TINGGI, SAINS, DAN TEKNOLOGI", { bold: true }),
  line("UNIVERSITAS PEMBANGUNAN NASIONAL VETERAN JAWA TIMUR", { bold: true }),
  line("FAKULTAS ILMU KOMPUTER", { bold: true }),
  line("PROGRAM STUDI TEKNOLOGI INFORMASI", { bold: true }),
  line("SURABAYA", { bold: true }),
  line("2026", { bold: true }),
];

// ---------- body (built first so that list registries are filled) ----------
const hFig = h.H1("", "DAFTAR GAMBAR");
const hTab = h.H1("", "DAFTAR TABEL");
const body = [...require("./bab1")(h), ...require("./bab2")(h), ...require("./bab3")(h)];

// ---------- references ----------
const sortKey = (s) => s.toLowerCase().replace(/[^a-z ,.]/g, "");
const dataset = { au: "Rahmanto, O., Julianto, V., & Arrahimi, A. R.", y: "2025", dataset: true };
const allRefs = [...refs, dataset].sort((a, b) => sortKey(a.au).localeCompare(sortKey(b.au)));
const refParas = allRefs.map((r) => {
  const kids = [];
  const R = (text, o = {}) => kids.push(new TextRun({ text, font: FONT, ...o }));
  if (r.dataset) {
    R(`${r.au} (${r.y}). `); R("Image dataset of oil palm leaf diseases", { italics: true });
    R(" (Version 1) [Data set]. Mendeley Data. https://doi.org/10.17632/cp65skff89.1");
  } else {
    const title = /[.?!]$/.test(r.t) ? r.t : r.t + ".";
    R(`${r.au} (${r.y}). ${title} `); R(`${r.j}, ${r.v}`, { italics: true });
    R(`(${r.i}), ${r.p}. https://doi.org/${r.doi}`);
  }
  return new Paragraph({ indent: { left: 720, hanging: 720 }, spacing: { line: 240, after: 200 }, children: kids });
});
const pustaka = [h.H1("", "DAFTAR PUSTAKA"), ...refParas];

// ---------- citation checks ----------
const uncited = refs.filter((r) => !citeCount.get(r.k)).map((r) => r.k);
if (uncited.length) throw new Error("Uncited references: " + uncited.join(" | "));
if (!citeCount.get(h.DATASET_KEY)) throw new Error("dataset not cited");
console.error(`citations ok: ${refs.length} journal refs cited; total citation instances ${[...citeCount.values()].reduce((a, b) => a + b, 0)}`);

// ---------- front matter lists ----------
function list(entries, mark, style, levelOf) {
  return entries.map((e, i) => tocLine(e, style(e),
    { begin: i === 0 ? mark : null, end: i === entries.length - 1 }));
}
const tocStyle = (e) => `TOC${e.level}`;
const front = [
  h.FrontTitle("DAFTAR ISI", { noBreak: true }),
  ...list(tocEntries, "main", tocStyle),
  hFig, ...list(figEntries, "fig", () => "TOC1"),
  hTab, ...list(tabEntries, "tab", () => "TOC1"),
];

// entries in document order for page lookup
fs.writeFileSync(out.replace(/\.docx$/, ".entries.json"), JSON.stringify({ toc: tocEntries, fig: figEntries, tab: tabEntries }, null, 1));

// ---------- styles ----------
const tocTabs = [{ type: TabStopType.RIGHT, position: TEXT_W, leader: "dot" }];
const tocStyleDef = (n, left, hanging) => ({
  id: `TOC${n}`, name: `toc ${n}`, basedOn: "Normal", next: "Normal", uiPriority: 39,
  run: { font: FONT, size: 24 },
  paragraph: { tabStops: tocTabs, indent: { left, hanging }, spacing: { before: 0, after: 80, line: 276 } },
});
const footer = () => new Footer({ children: [new Paragraph({ alignment: C, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 24 })] })] });
const margins = { top: 1701, right: 1701, bottom: 1701, left: 2268, header: 709, footer: 851 };

const doc = new Document({
  creator: "Akbar Tri Prakoso",
  title: "Pengaruh Kebocoran Data dan Strategi Transfer Learning terhadap Kinerja EfficientNet pada Klasifikasi Citra Daun Kelapa Sawit Sehat dan Sakit",
  description: "Proposal Tesis",
  styles: {
    default: { document: { run: { font: FONT, size: 24 }, paragraph: { spacing: { line: 360 } } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: "000000" },
        paragraph: { alignment: C, spacing: { before: 0, after: 480, line: 360 }, keepNext: true, keepLines: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: "000000" },
        paragraph: { spacing: { before: 240, after: 120, line: 360 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: "000000" },
        paragraph: { spacing: { before: 200, after: 100, line: 360 }, keepNext: true, keepLines: true, outlineLevel: 2 } },
      { id: "JudulDepan", name: "Judul Depan", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 28, bold: true },
        paragraph: { alignment: C, spacing: { before: 0, after: 480, line: 360 }, keepNext: true } },
      { id: "KeteranganTabel", name: "Keterangan Tabel", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 24 },
        paragraph: { alignment: C, spacing: { before: 200, after: 120, line: 276 }, keepNext: true, keepLines: true } },
      { id: "KeteranganGambar", name: "Keterangan Gambar", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 24 },
        paragraph: { alignment: C, spacing: { before: 60, after: 240, line: 276 }, keepLines: true } },
      tocStyleDef(1, 1191, 1191), tocStyleDef(2, 851, 567), tocStyleDef(3, 1418, 709),
    ],
  },
  numbering: {
    config: [
      { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } }, run: { font: FONT } } }] },
      { reference: "alpha", levels: [{ level: 0, format: LevelFormat.LOWER_LETTER, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } }, run: { font: FONT } } }] },
      { reference: "bullet", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } }, run: { font: FONT } } }] },
    ],
  },
  sections: [
    { properties: { page: { margin: margins } }, children: cover },
    { properties: { type: SectionType.NEXT_PAGE, page: { margin: margins, pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } },
      footers: { default: footer() }, children: front },
    { properties: { type: SectionType.NEXT_PAGE, page: { margin: margins, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } },
      footers: { default: footer() }, children: [...body, ...pustaka] },
  ],
});

// ---------- write raw docx (TOC field markers are resolved by post.py) ----------
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(out, buf); console.error("wrote", out, buf.length, "bytes"); });
