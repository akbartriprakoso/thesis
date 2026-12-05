"""Wrap cached TOC/figure/table lists into real Word TOC fields. Usage: python3 post.py raw.docx out.docx"""
import re, sys, zipfile
src, dst = sys.argv[1], sys.argv[2]
INSTR = {
    # level 1 comes from TC fields (one-line chapter entries), levels 2-3 from heading styles
    "main": ' TOC \\o "2-3" \\h \\z \\f ',
    "fig": ' TOC \\h \\z \\t "Keterangan Gambar,1" ',
    "tab": ' TOC \\h \\z \\t "Keterangan Tabel,1" ',
}
zin = zipfile.ZipFile(src)
xml = zin.read("word/document.xml").decode("utf8")
nb = ne = 0
def begin(m):
    global nb; nb += 1
    instr = INSTR[m.group(1)].replace('"', "&quot;")
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve">' + instr +
            '</w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>')
def end(m):
    global ne; ne += 1
    return '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
xml = re.sub(r"<w:r>(?:(?!<w:r>).)*?⟦FLD:(\w+)⟧</w:t></w:r>", begin, xml, flags=re.S)
xml = re.sub(r"<w:r>(?:(?!<w:r>).)*?⟦FLDEND⟧</w:t></w:r>", end, xml, flags=re.S)
ntc = 0
def tc(m):
    global ntc; ntc += 1
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> TC &quot;' + m.group(1) +
            '&quot; \\l 1 </w:instrText></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>')
xml = re.sub(r"<w:r>(?:(?!<w:r>).)*?⟦TC:([^⟧]+)⟧</w:t></w:r>", tc, xml, flags=re.S)
assert nb == 3 and ne == 3 and ntc == 6 and "⟦" not in xml, (nb, ne, ntc)
# upright normal-text math runs marked with U+2060
xml = re.sub(r"<m:r><m:t>\u2060([^<]*)</m:t></m:r>",
             r'<m:r><m:rPr><m:nor/></m:rPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr><m:t xml:space="preserve">\1</m:t></m:r>', xml)
assert "\u2060" not in xml
# explicit lineRule="auto" (LibreOffice treats a missing lineRule like an exact height, clipping inline images)
add_rule = lambda x: re.sub(r'(<w:spacing\b[^>]*?w:line="\d+")(?![^>]*w:lineRule)', r'\1 w:lineRule="auto"', x)
xml = add_rule(xml)
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        if item.filename.endswith("/"):
            continue
        if item.filename == "word/document.xml":
            data = xml.encode("utf8")
        elif item.filename in ("word/styles.xml", "word/numbering.xml"):
            data = add_rule(zin.read(item.filename).decode("utf8")).encode("utf8")
        else:
            data = zin.read(item.filename)
        zout.writestr(item.filename, data)
print("fields wrapped:", nb, "->", dst)
