// Helpers for building the proposal with docx-js.
const fs = require("fs");
const path = require("path");
const D = require("docx");
const {
  Paragraph, TextRun, AlignmentType, HeadingLevel, Table, TableRow, TableCell, WidthType,
  BorderStyle, ShadingType, ImageRun, TabStopType, VerticalAlign, Tab,
  Math: OMath, MathRun, MathFraction, MathSubScript, MathSum, MathSuperScript,
} = D;

const FONT = "Times New Roman";
const TEXT_W = 7937; // A4 width 11906 - left 2268 - right 1701
const FIG = path.join(__dirname, "..", "gambar");

const refs = JSON.parse(fs.readFileSync(path.join(__dirname, "refs.json"), "utf8"));
const DATASET_KEY = "Rahmanto dkk., 2025";
const refKeys = new Set(refs.map((r) => r.k).concat([DATASET_KEY]));
const citeCount = new Map();

// registries for lists (filled in document order)
const tocEntries = []; // {level, text}
const figEntries = []; // text
const tabEntries = []; // text
let pageMap = {}; // text -> page label (from previous pass)
function setPageMap(m) { pageMap = m || {}; }

function checkKey(k) {
  if (!refKeys.has(k)) throw new Error("Unknown citation key: " + k);
  citeCount.set(k, (citeCount.get(k) || 0) + 1);
}

// [[Key; Key2]] -> (Key; Key2) ; [[n:Key]] -> narrative "A dan B (2026)"
function expandCites(s) {
  return s.replace(/\[\[(.+?)\]\]/g, (_, inner) => {
    if (inner.startsWith("n:")) {
      const key = inner.slice(2).trim();
      checkKey(key);
      const m = key.match(/^(.*), (\d{4})$/);
      return m[1].replace(" & ", " dan ") + " (" + m[2] + ")";
    }
    const keys = inner.split(";").map((x) => x.trim());
    keys.forEach(checkKey);
    return "(" + keys.join("; ") + ")";
  });
}

// inline markup: **bold**, *italic*, _{sub}, ^{sup}
function runs(text, base = {}) {
  text = expandCites(text);
  const out = [];
  let bold = false, italics = false;
  const parts = text.split(/(\*\*|\*|_\{[^}]*\}|\^\{[^}]*\})/);
  for (const p of parts) {
    if (!p) continue;
    if (p === "**") { bold = !bold; continue; }
    if (p === "*") { italics = !italics; continue; }
    const o = { font: FONT, ...base };
    if (bold) o.bold = true;
    if (italics) o.italics = !base.italics;
    if (p.startsWith("_{")) { o.text = p.slice(2, -1); o.subScript = true; }
    else if (p.startsWith("^{")) { o.text = p.slice(2, -1); o.superScript = true; }
    else o.text = p;
    out.push(new TextRun(o));
  }
  return out;
}
function plain(text) { return expandCites(text).replace(/\*\*|\*/g, "").replace(/_\{([^}]*)\}|\^\{([^}]*)\}/g, "$1$2"); }

const LINE = 360; // 1.5 lines

function P(text, opt = {}) {
  return new Paragraph({
    alignment: opt.align || AlignmentType.JUSTIFIED,
    indent: opt.noIndent ? undefined : { firstLine: 709 },
    spacing: { line: LINE, before: 0, after: opt.after ?? 120 },
    keepNext: opt.keepNext,
    children: runs(text, opt.run || {}),
  });
}
const PN = (text, opt = {}) => P(text, { ...opt, noIndent: true });

function H1(label, title, opt = {}) {
  const text = label ? `${label} ${title}` : title;
  tocEntries.push({ level: 1, text, md: text });
  const children = [new TextRun({ text: `\u27E6TC:${text}\u27E7`, font: FONT })]; // TC field (post.py) keeps TOC entry on one line
  if (label) {
    children.push(new TextRun({ text: label, font: FONT, bold: true, size: 28 }));
    children.push(new TextRun({ text: title, font: FONT, bold: true, size: 28, break: 1 }));
  } else children.push(new TextRun({ text: title, font: FONT, bold: true, size: 28 }));
  return new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: opt.noBreak ? false : true, children });
}
function H2(text) {
  tocEntries.push({ level: 2, text: plain(text), md: text });
  return new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(text, { bold: true, size: 24 }) });
}
function H3(text) {
  tocEntries.push({ level: 3, text: plain(text), md: text });
  return new Paragraph({ heading: HeadingLevel.HEADING_3, children: runs(text, { bold: true, size: 24 }) });
}
// front-matter title (not part of TOC)
function FrontTitle(text, opt = {}) {
  return new Paragraph({
    style: "JudulDepan", pageBreakBefore: opt.noBreak ? false : true,
    children: [new TextRun({ text, font: FONT, bold: true, size: 28 })],
  });
}

// numbered / bulleted lists. type: "num" | "alpha" | "bullet"
let listInstance = 0;
function List(items, type = "num", opt = {}) {
  const inst = ++listInstance;
  return items.map((t) => new Paragraph({
    numbering: { reference: type, level: 0, instance: inst },
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: opt.line || LINE, before: 0, after: opt.after ?? 60 },
    children: runs(t),
  }));
}

function capPara(style, label, text, entries) {
  const full = `${label} ${plain(text)}`;
  entries.push({ text: full, md: `${label} ${text}` });
  return new Paragraph({
    style, keepNext: style === "KeteranganTabel",
    children: [new TextRun({ text: label + " ", font: FONT, bold: true }), ...runs(text)],
  });
}
const CapT = (label, text) => capPara("KeteranganTabel", label, text, tabEntries);
const CapG = (label, text) => capPara("KeteranganGambar", label, text, figEntries);
function Source(text) {
  return new Paragraph({
    alignment: AlignmentType.LEFT, spacing: { line: 240, before: 40, after: 200 },
    children: runs(text, { size: 20 }),
  });
}

function Fig(file, widthPx, label, caption, source) {
  const buf = fs.readFileSync(path.join(FIG, file));
  const type = file.endsWith(".png") ? "png" : "jpg";
  const dims = imgSize(buf, type);
  const h = Math.round((widthPx * dims.h) / dims.w);
  const out = [
    new Paragraph({
      alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60, line: 240 },
      children: [new ImageRun({ type, data: buf, transformation: { width: widthPx, height: h },
        altText: { title: label, description: plain(caption), name: label } })],
    }),
    CapG(label, caption),
  ];
  if (source) out.push(Source(source));
  return out;
}
function imgSize(buf, type) {
  if (type === "png") return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  let i = 2; // JPEG SOF scan
  while (i < buf.length) {
    if (buf[i] !== 0xff) { i++; continue; }
    const m = buf[i + 1];
    if (m >= 0xc0 && m <= 0xc3) return { h: buf.readUInt16BE(i + 5), w: buf.readUInt16BE(i + 7) };
    i += 2 + buf.readUInt16BE(i + 2);
  }
  throw new Error("jpeg size");
}

// Tables
const border = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const borders = { top: border, bottom: border, left: border, right: border };
function cell(content, width, o = {}) {
  const paras = (Array.isArray(content) ? content : [content]).map((t) => new Paragraph({
    alignment: o.align || AlignmentType.LEFT, keepNext: o.keepNext,
    spacing: { line: 240, before: 0, after: 0 },
    children: runs(String(t), { size: o.size || 20, ...(o.bold ? { bold: true } : {}) }),
  }));
  return new TableCell({
    borders, width: { size: width, type: WidthType.DXA },
    margins: { top: 50, bottom: 50, left: 80, right: 80 },
    verticalAlign: o.vAlign || VerticalAlign.TOP,
    columnSpan: o.span, rowSpan: o.rowSpan,
    shading: o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: "auto" } : undefined,
    children: paras,
  });
}
// spec: {widths, header:[...], rows:[[...]], align:[...], size, headFill, rowFills}
function Tbl(spec) {
  const total = spec.widths.reduce((a, b) => a + b, 0);
  if (total !== TEXT_W && !spec.free) throw new Error(`table width ${total} != ${TEXT_W}`);
  const size = spec.size || 20;
  const keep = spec.keep !== false;
  const W = (c, span) => spec.widths.slice(c, c + span).reduce((a, b) => a + b, 0);
  const norm = (x) => (typeof x === "object" && x !== null && !Array.isArray(x) ? x : { t: x });
  const headRows = (spec.headerRows || [spec.header]).map((hr) => {
    let col = 0;
    return new TableRow({
      tableHeader: true, cantSplit: true,
      children: hr.map((h) => {
        const o = norm(h); const c = o.col ?? col; const span = o.span || 1; col = c + span;
        return cell(o.t, W(c, span), { bold: true, align: AlignmentType.CENTER, fill: spec.headFill || "D9E2F3", size, span: o.span, rowSpan: o.rowSpan, vAlign: VerticalAlign.CENTER, keepNext: keep });
      }),
    });
  });
  const bodyRows = spec.rows.map((r, ri) => {
    let col = 0;
    return new TableRow({
      cantSplit: spec.cantSplit !== false,
      children: r.map((x) => {
        const o = norm(x); const c = o.col ?? col; const span = o.span || 1; col = c + span;
        return cell(o.t, W(c, span), { size, align: o.align || (spec.align && spec.align[c]) || AlignmentType.LEFT,
          bold: o.bold, fill: o.fill || (spec.rowFills && spec.rowFills[ri]), span: o.span, keepNext: keep && ri < spec.rows.length - 1 });
      }),
    });
  });
  return new Table({
    width: { size: total, type: WidthType.DXA }, columnWidths: spec.widths,
    alignment: AlignmentType.CENTER,
    rows: [...headRows, ...bodyRows],
  });
}
const AfterTable = () => new Paragraph({ spacing: { before: 0, after: 120, line: 240 }, children: [] });

// Equations: centered OMML with right-aligned number
const M = (t) => new MathRun(t);
const N = (t) => new MathRun("\u2060" + t); // upright normal-text run (resolved in post.py)
const frac = (n, d) => new MathFraction({ numerator: n, denominator: d });
const sub = (b, s) => new MathSubScript({ children: b, subScript: s });
const sup = (b, s) => new MathSuperScript({ children: b, superScript: s });
const sum = (body, lo, hi) => new MathSum({ children: body, subScript: lo, superScript: hi });
function Eq(children, num) {
  return new Paragraph({
    tabStops: [{ type: TabStopType.CENTER, position: Math.round(TEXT_W / 2) }, { type: TabStopType.RIGHT, position: TEXT_W }],
    spacing: { before: 120, after: 120, line: 276 },
    keepLines: true,
    children: [new TextRun({ children: [new Tab()] }), new OMath({ children }),
      new TextRun({ children: [new Tab(), `(${num})`], font: FONT })],
  });
}

// List-of-contents entries (static cached results; wrapped into a TOC field later)
function tocLine(entry, style, mark) {
  const pg = pageMap[entry.text] || "0";
  const kids = [];
  if (mark && mark.begin) kids.push(new TextRun({ text: `⟦FLD:${mark.begin}⟧`, font: FONT }));
  kids.push(...runs(entry.md));
  kids.push(new TextRun({ children: [new Tab(), pg], font: FONT }));
  if (mark && mark.end) kids.push(new TextRun({ text: "⟦FLDEND⟧", font: FONT }));
  return new Paragraph({ style, children: kids });
}

module.exports = {
  D, FONT, TEXT_W, FIG, refs, DATASET_KEY, citeCount, tocEntries, figEntries, tabEntries, setPageMap,
  runs, plain, P, PN, H1, H2, H3, FrontTitle, List, CapT, CapG, Source, Fig, Tbl, AfterTable, cell,
  M, N, frac, sub, sup, sum, Eq, tocLine, expandCites, LINE,
};
