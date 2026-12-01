# -*- coding: utf-8 -*-
"""md 报告 -> docx (标题/表格/图片/列表/引用)."""
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

SRC = "金价创新高_抢金首饰的人亏在哪_数据支撑报告.md"
OUT = "金价创新高_抢金首饰的人亏在哪_数据支撑报告.docx"

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Microsoft YaHei"
style.font.size = Pt(10.5)

def add_runs(p, text, bold_all=False):
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        else:
            r = p.add_run(part)
            r.bold = bold_all

lines = open(SRC, encoding="utf-8").read().splitlines()
i = 0
while i < len(lines):
    ln = lines[i]
    if not ln.strip():
        i += 1; continue
    if ln.startswith("# "):
        h = doc.add_heading(ln[2:].strip(), level=0)
    elif ln.startswith("## "):
        doc.add_heading(ln[3:].strip(), level=1)
    elif ln.startswith("### "):
        doc.add_heading(ln[4:].strip(), level=2)
    elif ln.strip() == "---":
        pass
    elif ln.lstrip().startswith("!["):
        m = re.search(r"\((.+?)\)", ln)
        if m:
            doc.add_picture(m.group(1), width=Inches(6.3))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif ln.lstrip().startswith("|"):
        rows = []
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                rows.append(cells)
            i += 1
        if rows:
            t = doc.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = "Light Grid Accent 1"
            for ri, row in enumerate(rows):
                for ci, cell in enumerate(row):
                    cell_txt = cell.replace("**", "")
                    t.cell(ri, ci).text = cell_txt
                    for p in t.cell(ri, ci).paragraphs:
                        for r in p.runs:
                            r.font.size = Pt(9.5)
                            if ri == 0:
                                r.bold = True
        continue
    elif ln.lstrip().startswith("> "):
        p = doc.add_paragraph()
        r = p.add_run(ln.lstrip()[2:])
        r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        r.font.size = Pt(9.5)
    elif re.match(r"^\s*[-*] ", ln):
        p = doc.add_paragraph(style="List Bullet")
        add_runs(p, re.sub(r"^\s*[-*] ", "", ln))
    elif re.match(r"^\s*\d+\. ", ln):
        p = doc.add_paragraph(style="List Number")
        add_runs(p, re.sub(r"^\s*\d+\. ", "", ln))
    else:
        p = doc.add_paragraph()
        add_runs(p, ln.strip())
    i += 1

doc.save(OUT)
print("saved:", OUT)
