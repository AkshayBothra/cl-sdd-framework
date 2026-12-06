#!/usr/bin/env python3
"""Rebuild docs/framework/*.docx from the Markdown master (the .md is the source of truth).

Usage (from the repo root, needs: pip install python-docx):
    python scripts/build-docx.py

The existing .docx is used as the style template (fonts, colours, headers, column widths).
"""
import copy
import re
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

NAVY, TEAL, GREY = RGBColor(0x1B, 0x2A, 0x4E), RGBColor(0x0E, 0x7C, 0x7B), RGBColor(0x4A, 0x55, 0x68)
CALLOUT_FILL, HEADER_FILL, FULL_WIDTH = "E6F4F4", "1B2A4E", 9936

ESC = {"\\*": "", "\\_": "", "\\[": "", "\\]": "", "\\|": "",
       "\\\\": "", "\\.": "", "\\<": "", "\\>": "", "\\`": ""}
UNESC = {v: k[1] for k, v in ESC.items()}


def protect(s):
    for k, v in ESC.items():
        s = s.replace(k, v)
    return s


def restore(s):
    for k, v in UNESC.items():
        s = s.replace(k, v)
    return s


def segments(md):
    """Split inline Markdown into (text, bold, italic) segments."""
    s = protect(md)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)  # links -> their text
    s = re.sub(r"`([^`]+)`", r"\1", s)  # inline code -> plain text
    out = []
    for m in re.finditer(r"\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|\*(.+?)\*|([^*]+|\*)", s):
        if m.group(1) is not None:
            out.append((m.group(1), True, True))
        elif m.group(2) is not None:
            out.append((m.group(2), True, False))
        elif m.group(3) is not None:
            out.append((m.group(3), False, True))
        else:
            out.append((m.group(4), False, False))
    return [(restore(t), b, i) for t, b, i in out]


def add_runs(p, md, size=None, bold_color=None):
    for text, b, i in segments(md):
        r = p.add_run(text)
        r.bold, r.italic = b, i
        if size:
            r.font.size = Pt(size)
        if b and bold_color:
            r.font.color.rgb = bold_color


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_width(cell, w):
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.insert(0, tcW)
    tcW.set(qn("w:type"), "dxa")
    tcW.set(qn("w:w"), str(w))


def fix_table(t, widths):
    tblPr = t._tbl.tblPr
    # Schema order: tblStyle, tblW, jc, ..., tblLayout, tblCellMar, tblLook - Word ignores out-of-order items.
    look = tblPr.find(qn("w:tblLook"))
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is not None:
        tblW.set(qn("w:type"), "dxa"); tblW.set(qn("w:w"), str(sum(widths)))
    jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "center")
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed")
    if tblW is not None:
        tblW.addnext(jc)
    else:
        tblPr.append(jc)
    if look is not None:
        look.addprevious(lay)
    else:
        tblPr.append(lay)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(w))
    for row in t.rows:
        for c, w in zip(row.cells, widths):
            set_width(c, w)


def split_row(line):
    line = protect(line.strip())
    cells = [restore(c.strip()) for c in line.strip("|").split("|")]
    return cells


def main(template, src, dst):
    d = docx.Document(template)
    orig_widths = []  # (header cell texts, column widths) per template table, in order
    for t in d.tables:
        if not (len(t.rows) == 1 and len(t.columns) == 1):
            orig_widths.append((tuple(c.text for c in t.rows[0].cells),
                                [int(gc.get(qn("w:w"))) for gc in t._tbl.tblGrid.findall(qn("w:gridCol"))]))
    used = set()

    def widths_for(header, ncol):
        """Widths of the first unused template table with the same header row, else equal widths.
        Matching by header, not position, keeps widths right when tables are added or removed."""
        for i, (h, w) in enumerate(orig_widths):
            if i not in used and h == header and len(w) == ncol:
                used.add(i)
                return w
        return [FULL_WIDTH // ncol] * ncol
    body = d.element.body
    for el in list(body):
        if el.tag != qn("w:sectPr"):
            body.remove(el)

    lines = open(src, encoding="utf-8").read().split("\n")
    blocks, cur = [], []
    in_code = False
    for ln in lines:
        if ln.startswith("```"):
            cur.append(ln)
            if in_code:
                blocks.append(cur); cur = []
            in_code = not in_code
            continue
        if in_code:
            cur.append(ln); continue
        if ln.strip() == "":
            if cur:
                blocks.append(cur); cur = []
        else:
            cur.append(ln)
    if cur:
        blocks.append(cur)

    table_no = 0
    headings1 = [b[0][3:] for b in blocks if b[0].startswith("## ") and b[0][3:] != "Contents"]
    skip_toc = False
    cover_done = False

    def para(style=None):
        return d.add_paragraph(style=style)

    for b in blocks:
        first = b[0]
        # ---- cover ----
        if first.startswith("# "):
            for _ in range(3):
                para().paragraph_format.space_after = Pt(6)
            title = first[2:]
            main_t, _, abbr = title.partition(" (")
            p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
            r = p.add_run(main_t); r.bold = True; r.font.color.rgb = NAVY; r.font.size = Pt(30)
            if abbr:
                p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(10)
                r = p.add_run("(" + abbr); r.bold = True; r.font.color.rgb = TEAL; r.font.size = Pt(22)
            continue
        if not cover_done and first.startswith("**") and first.endswith("**") and len(b) == 1:
            p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(18)
            r = p.add_run(restore(protect(first)[2:-2])); r.font.color.rgb = GREY; r.font.size = Pt(15)
            continue
        if not cover_done and first.startswith("*") and not first.startswith("**"):
            p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(12)
            r = p.add_run(restore(protect(first)[1:-1])); r.italic = True; r.font.size = Pt(11.5)
            continue
        if not cover_done and first.startswith("By "):
            p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(24)
            add_runs(p, first, size=9.5)
            continue

        # ---- headings ----
        if first.startswith("## "):
            text = first[3:]
            if text == "Contents":
                cover_done = True
                para().add_run().add_break(WD_BREAK.PAGE)
                d.add_paragraph(text, style="Heading 1")
                for h in headings1:
                    if re.match(r"^\d+\s", h) or h.startswith("Appendices"):
                        p = para(); p.paragraph_format.space_after = Pt(2); p.add_run(h)
                skip_toc = True
                continue
            skip_toc = False
            if text.startswith("6  "):
                para().add_run().add_break(WD_BREAK.PAGE)
            d.add_paragraph(text, style="Heading 1")
            continue
        if first.startswith("### "):
            d.add_paragraph(first[4:], style="Heading 2")
            continue
        if skip_toc and first.startswith("- ["):
            continue

        # ---- code block (the loop diagram) ----
        if first.startswith("```"):
            for ln in b[1:-1]:
                p = para(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(ln); r.bold = True; r.font.color.rgb = NAVY; r.font.size = Pt(11)
            continue

        # ---- callout ----
        if first.startswith("> "):
            t = d.add_table(rows=1, cols=1); t.style = "Table Grid"
            c = t.rows[0].cells[0]; shade(c, CALLOUT_FILL)
            fix_table(t, [FULL_WIDTH])
            add_runs(c.paragraphs[0], " ".join(x[2:] for x in b), bold_color=NAVY)
            para()
            continue

        # ---- table ----
        if first.startswith("|"):
            rows = [split_row(x) for x in b if not re.match(r"^\|(-+\|)+$", x.strip())]
            ncol = len(rows[0])
            t = d.add_table(rows=len(rows), cols=ncol); t.style = "Table Grid"
            for ri, row in enumerate(rows):
                for ci, val in enumerate(row):
                    c = t.rows[ri].cells[ci]
                    p = c.paragraphs[0]
                    for k, piece in enumerate(val.split(" <br> ")):
                        if k:
                            p = c.add_paragraph()
                        if ri == 0:
                            r = p.add_run(restore(protect(piece).replace("*", "").replace("`", "")))
                            r.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); r.font.size = Pt(9.5)
                        else:
                            add_runs(p, piece, size=9.5)
                    if ri == 0:
                        shade(c, HEADER_FILL)
            widths = widths_for(tuple(c.text for c in t.rows[0].cells), ncol)
            fix_table(t, widths)
            table_no += 1
            para()
            continue

        # ---- bullets ----
        if first.startswith("- "):
            for ln in b:
                add_runs(d.add_paragraph(style="List Bullet"), ln[2:])
            continue

        # ---- normal paragraph ----
        add_runs(para(), " ".join(b))

    d.core_properties.creator = "Akshay Bothra"
    d.core_properties.title = "Closed-Loop Spec-Driven Development (CL-SDD) — An Agent-Native Development and Release Framework"
    d.core_properties.description = "Generated from closed-loop-spec-driven-development-framework-v1.4.md"
    d.core_properties.last_modified_by = ""
    d.save(dst)
    print("tables", table_no, "of", len(orig_widths), "original")


FW = "docs/framework/closed-loop-spec-driven-development-framework-v1.4"

if __name__ == "__main__":
    args = sys.argv[1:4] or [FW + ".docx", FW + ".md", FW + ".docx"]
    main(*args)
