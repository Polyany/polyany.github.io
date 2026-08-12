#!/usr/bin/env python3
"""Render the myoem.de SEO audit markdown into a styled DOCX."""
import re, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

AUDIT = "/Users/macuser/Documents/webdev/myOEM/myoem.de-audit"
OUT = os.path.join(AUDIT, "myOEM-SEO-Audit-Report.docx")

BODY_FONT = "Calibri"
CODE_FONT = "Consolas"
ACCENT = RGBColor(0x0B, 0x63, 0xA8)      # myOEM blue
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x5A, 0x5A, 0x5A)
RED = RGBColor(0xB3, 0x26, 0x1E)
AMBER = RGBColor(0xA3, 0x6A, 0x00)
GREEN = RGBColor(0x1E, 0x7A, 0x3C)

GLYPH = {"✅": "OK", "❌": "FAIL", "⚠️": "WARN", "⚠": "WARN", "✓": "yes", "✗": "no"}
SEV_COLOR = {"Critical": RED, "High": RED, "Medium": AMBER, "Low": MUTED, "Info": MUTED,
             "FAIL": RED, "WARN": AMBER, "OK": GREEN}


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:fill"), hexcolor)
    tcPr.append(el)


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def demote(text):
    for k, v in GLYPH.items():
        text = text.replace(k, v)
    return text


# ---------- inline formatting ----------
CODE_COLOR = RGBColor(0x8A, 0x2B, 0x2B)
# order matters: code, then bold (non-greedy, may contain *), then a strict italic
# that will not fire on paths like /*de/ or a bare "User-agent: *"
INLINE = re.compile(
    r"`([^`]+)`"
    r"|\*\*(.+?)\*\*"
    r"|(?:(?<=^)|(?<=[\s(\[]))\*([^\s*][^*\n]*?[^\s*]|[^\s*])\*(?=$|[\s.,;:!?)\]])"
)


def _run(par, text, size, bold, italic, color):
    if not text:
        return
    r = par.add_run(text)
    r.bold = bold
    r.italic = italic
    r.font.size = Pt(size)
    r.font.name = BODY_FONT
    r.font.color.rgb = color or INK


def add_inline(par, text, base_size=10.5, base_bold=False, base_italic=False, color=None):
    text = demote(text)
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() < pos:
            continue
        _run(par, text[pos:m.start()], base_size, base_bold, base_italic, color)
        if m.group(1) is not None:                      # inline code
            r = par.add_run(m.group(1))
            r.font.name = CODE_FONT
            r.font.size = Pt(base_size - 1)
            r.font.color.rgb = CODE_COLOR
            r.bold = base_bold
            r.italic = base_italic
        elif m.group(2) is not None:                    # bold — recurse for nesting
            add_inline(par, m.group(2), base_size, True, base_italic, color)
        else:                                           # italic — recurse for nesting
            add_inline(par, m.group(3), base_size, base_bold, True, color)
        pos = m.end()
    _run(par, text[pos:], base_size, base_bold, base_italic, color)


def split_row(line):
    line = line.strip().strip("|")
    line = line.replace(r"\|", "\x00")
    return [c.strip().replace("\x00", "|") for c in line.split("|")]


# ---------- document ----------
doc = Document()
st = doc.styles["Normal"]
st.font.name = BODY_FONT
st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15

for s in doc.sections:
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.0)
    s.top_margin = Cm(2.0)
    s.bottom_margin = Cm(1.8)

for lvl, size, col in ((1, 20, ACCENT), (2, 15, ACCENT), (3, 12.5, INK), (4, 11, INK)):
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = BODY_FONT
    h.font.size = Pt(size)
    h.font.color.rgb = col
    h.font.bold = True
    h.paragraph_format.space_before = Pt(14 if lvl <= 2 else 10)
    h.paragraph_format.space_after = Pt(5)
    h.paragraph_format.keep_with_next = True


def footer_pagenum():
    for s in doc.sections:
        p = s.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("myoem.de — SEO Audit, 31 July 2026 · Page ")
        r.font.size = Pt(8)
        r.font.color.rgb = MUTED
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        p._p.append(fld)


# ---------- cover ----------
def cover():
    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("SEO AUDIT REPORT"); r.font.size = Pt(11); r.bold = True
    r.font.color.rgb = MUTED; r.font.name = BODY_FONT

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("myoem.de"); r.font.size = Pt(40); r.bold = True
    r.font.color.rgb = ACCENT; r.font.name = BODY_FONT

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Software licence e-commerce · PrestaShop 9.0.3 · German market")
    r.font.size = Pt(11); r.font.color.rgb = MUTED; r.font.name = BODY_FONT

    doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("61"); r.font.size = Pt(64); r.bold = True; r.font.color.rgb = AMBER
    r.font.name = BODY_FONT
    r2 = p.add_run(" / 100"); r2.font.size = Pt(22); r2.font.color.rgb = MUTED
    r2.font.name = BODY_FONT

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("SEO Health Score"); r.font.size = Pt(11); r.font.color.rgb = MUTED
    r.font.name = BODY_FONT

    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("31 July 2026  ·  500 pages crawled")
    r.font.size = Pt(10); r.font.color.rgb = MUTED; r.font.name = BODY_FONT
    doc.add_page_break()


# ---------- markdown renderer ----------
def render(md, h_offset=0, skip_first_h1=False):
    lines = md.split("\n")
    i = 0
    seen_h1 = False
    while i < len(lines):
        line = lines[i]
        s = line.strip()

        # fenced code
        if s.startswith("```"):
            lang = s[3:].strip()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            for n, cl in enumerate(buf):
                r = p.add_run(cl + ("\n" if n < len(buf) - 1 else ""))
                r.font.name = CODE_FONT
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0x22, 0x38, 0x4A)
            continue

        # table
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|?$", lines[i + 1].strip()):
            header = split_row(s)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i])); i += 1
            ncol = len(header)
            t = doc.add_table(rows=1, cols=ncol)
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            hdr = t.rows[0]
            set_repeat_header(hdr)
            for c, txt in enumerate(header):
                cell = hdr.cells[c]
                cell.text = ""
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(2)
                add_inline(par, txt, base_size=9.5, base_bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
                for run in par.runs:
                    run.bold = True
                    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                shade(cell, "0B63A8")
            for ri, row in enumerate(rows):
                cells = t.add_row().cells
                for c in range(ncol):
                    val = row[c] if c < len(row) else ""
                    cell = cells[c]
                    cell.text = ""
                    par = cell.paragraphs[0]
                    par.paragraph_format.space_after = Pt(2)
                    plain = demote(val).strip()
                    col = SEV_COLOR.get(plain.strip("* "), None)
                    add_inline(par, val, base_size=9, color=col)
                    if col:
                        for run in par.runs:
                            run.bold = True
                if ri % 2 == 1:
                    for c in range(ncol):
                        shade(cells[c], "F2F6FA")
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # headings
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            lvl = len(m.group(1))
            txt = m.group(2).strip()
            if lvl == 1:
                if skip_first_h1 and not seen_h1:
                    seen_h1 = True; i += 1; continue
                seen_h1 = True
            lvl = min(lvl + h_offset, 4)
            p = doc.add_paragraph(style=f"Heading {max(lvl,1)}")
            add_inline(p, txt, base_size={1: 20, 2: 15, 3: 12.5, 4: 11}[max(lvl, 1)],
                       color=ACCENT if lvl <= 2 else INK)
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = ACCENT if lvl <= 2 else INK
            i += 1
            continue

        # blockquote
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip()); i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            add_inline(p, " ".join(x for x in buf if x), base_size=9.5, color=MUTED)
            for r in p.runs:
                r.italic = True
            continue

        # horizontal rule
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            pPr = p._p.get_or_add_pPr()
            bd = OxmlElement("w:pBdr")
            bot = OxmlElement("w:bottom")
            bot.set(qn("w:val"), "single"); bot.set(qn("w:sz"), "6")
            bot.set(qn("w:space"), "1"); bot.set(qn("w:color"), "C8D4E0")
            bd.append(bot); pPr.append(bd)
            i += 1
            continue

        # lists
        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if m:
            indent = len(m.group(1))
            ordered = bool(re.match(r"\d+\.", m.group(2)))
            style = "List Number" if ordered else "List Bullet"
            p = doc.add_paragraph(style=style)
            p.paragraph_format.left_indent = Cm(0.7 + 0.5 * (indent // 2))
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, m.group(3), base_size=10.5)
            i += 1
            continue

        # blank
        if not s:
            i += 1
            continue

        # paragraph
        buf = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#{1,6}\s|\||>|```|\s*([-*+]|\d+\.)\s|(-{3,}|\*{3,}|_{3,})$)", lines[i].strip()):
            buf.append(lines[i].strip()); i += 1
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(7)
        add_inline(p, " ".join(buf), base_size=10.5)


def add_toc_note():
    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run("Contents")
    r.bold = True; r.font.size = Pt(15); r.font.color.rgb = ACCENT; r.font.name = BODY_FONT
    items = [
        ("Part I — Full Audit Report", ""),
        ("   Executive summary, score breakdown", ""),
        ("   Technical SEO · Content Quality · On-Page SEO", ""),
        ("   Schema · Performance (Core Web Vitals) · Images", ""),
        ("   AI Search Readiness · Visual & Above-the-Fold", ""),
        ("   Data & coverage notes", ""),
        ("Part II — Prioritised Action Plan", ""),
        ("   Phase 1 Critical · Phase 2 High-Impact", ""),
        ("   Phase 3 Content & Authority · Phase 4 Monitoring", ""),
        ("Appendix — Supplementary artifacts", ""),
    ]
    for label, _ in items:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(label)
        r.font.size = Pt(10.5)
        r.font.name = BODY_FONT
        r.bold = not label.startswith("   ")
        r.font.color.rgb = INK if r.bold else MUTED
    doc.add_page_break()


def part_title(text, subtitle=""):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.bold = True; r.font.size = Pt(24); r.font.color.rgb = ACCENT; r.font.name = BODY_FONT
    if subtitle:
        p = doc.add_paragraph()
        r = p.add_run(subtitle)
        r.font.size = Pt(11); r.font.color.rgb = MUTED; r.font.name = BODY_FONT
    doc.add_paragraph()


# ---------- build ----------
cover()
add_toc_note()

part_title("Part I", "Full Audit Report")
render(open(os.path.join(AUDIT, "FULL-AUDIT-REPORT.md")).read(), skip_first_h1=True)

# screenshots appendix inside part I
doc.add_page_break()
p = doc.add_paragraph(style="Heading 2")
r = p.add_run("Screenshots"); r.bold = True; r.font.size = Pt(15); r.font.color.rgb = ACCENT
for label, fn in (("Mobile — 412 px viewport", "myoem_de_mobile.png"),
                  ("Desktop — 1920 px viewport", "myoem_de_desktop.png")):
    path = os.path.join(AUDIT, "screenshots", fn)
    if not os.path.exists(path):
        continue
    p = doc.add_paragraph()
    r = p.add_run(label); r.bold = True; r.font.size = Pt(10.5); r.font.name = BODY_FONT
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(9.5 if "mobile" in fn else 15.5))
    doc.add_paragraph()

doc.add_page_break()
part_title("Part II", "Prioritised Action Plan")
render(open(os.path.join(AUDIT, "ACTION-PLAN.md")).read(), skip_first_h1=True)

doc.add_page_break()
part_title("Appendix", "Supplementary artifacts")
render("""
All files below sit alongside this document in the `myoem.de-audit/` folder.

| File | Contents |
|---|---|
| `findings/technical.md` | Crawl summary, redirects, security headers, sitemap, full list of all 212 noindex URLs |
| `findings/content.md` | Every polluted title, all duplicate meta descriptions, all 27 thin pages |
| `findings/onpage.md` | Title and description length distributions, all 87 over-long descriptions |
| `findings/schema.md` | Breadcrumb bug diagnosis with markup, Product schema sample, AggregateRating gap |
| `findings/performance.md` | Full Core Web Vitals tables, TTFB percentiles, resource breakdown |
| `findings/geo.md` | AI crawler access matrix, training vs user-initiated analysis, citability assessment |
| `findings/visual.md` | Above-the-fold analysis, viewport checks, typography |
| `audit-data.json` | Structured envelope — 7 categories, 31 findings, 4-phase plan |
| `crawl-results.json` | Raw crawl data for all 500 pages |
| `cwv-results.json` | Raw Core Web Vitals measurements |
| `cwv.py` | Re-runnable Core Web Vitals measurement script |
| `screenshots/` | Desktop, laptop, tablet and mobile captures |

## Reproducing the measurements

Core Web Vitals can be re-measured after each fix:

```
PLAYWRIGHT_BROWSERS_PATH="$HOME/Library/Application Support/claude-seo/ms-playwright" \\
  "$HOME/Library/Application Support/claude-seo/.venv/bin/python" cwv.py
```

## Coverage limits

Field data from CrUX, PageSpeed Insights scores, backlink profile and Search Console
metrics were not available for this audit — all require API credentials that are not
configured. Core Web Vitals reported here are lab measurements under Lighthouse-equivalent
mobile emulation. INP cannot be measured in a lab; Total Blocking Time is its standard proxy.
""")

footer_pagenum()
doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT) // 1024, "KB")
