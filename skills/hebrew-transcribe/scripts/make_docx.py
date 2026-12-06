#!/usr/bin/env python3
"""Turn a merged transcript.txt into a right-to-left Word document.

Usage:
    python make_docx.py WORK/transcript.txt OUTPUT.docx --title "כותרת"
    python make_docx.py ... --no-timestamps     # drop the [HH:MM:SS] marks
"""
import argparse
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

LINE = re.compile(r"^\[(\d\d:\d\d:\d\d)\]\s*(.*)$")


def rtl_paragraph(p):
    ppr = p._p.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    bidi.set(qn("w:val"), "1")
    ppr.append(bidi)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def rtl_run(run, size=None, bold=False):
    rpr = run._r.get_or_add_rPr()
    rtl = OxmlElement("w:rtl")
    rtl.set(qn("w:val"), "1")
    rpr.append(rtl)
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        fonts.set(qn(attr), "Arial")
    if size:
        run.font.size = Pt(size)
        szcs = OxmlElement("w:szCs")
        szcs.set(qn("w:val"), str(int(size * 2)))
        rpr.append(szcs)
    if bold:
        run.bold = True
        bcs = OxmlElement("w:bCs")
        rpr.append(bcs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("output")
    ap.add_argument("--title", default="תמלול")
    ap.add_argument("--no-timestamps", action="store_true")
    args = ap.parse_args()

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(11)

    h = doc.add_heading(level=1)
    rtl_paragraph(h)
    rtl_run(h.add_run(args.title))

    with open(args.transcript, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            m = LINE.match(line)
            stamp, text = (m.group(1), m.group(2)) if m else (None, line)
            p = doc.add_paragraph()
            rtl_paragraph(p)
            p.paragraph_format.space_after = Pt(2)
            if stamp and not args.no_timestamps:
                rtl_run(p.add_run(stamp + "  "), size=9, bold=True)
            rtl_run(p.add_run(text), size=11)

    doc.save(args.output)
    print(f"saved {args.output}")


if __name__ == "__main__":
    main()
