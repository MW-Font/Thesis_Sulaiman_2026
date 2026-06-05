"""
Standalone builder for PROJECT_SUMMARY.docx — a printable supervisor-meeting
summary rendered from PROJECT_SUMMARY.md. Reuses the markdown patterns from
build_thesis_docx.py but keeps this script independent so the summary can be
re-rendered without rebuilding the whole 27 MB thesis.
"""
import os
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

THESIS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Thesis"
SOURCE = os.path.join(THESIS_DIR, "PROJECT_SUMMARY.md")
OUTPUT = os.path.join(THESIS_DIR, "PROJECT_SUMMARY.docx")


def parse_bold_italic(paragraph, text):
    parts = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("*") and part.endswith("*") and not part.startswith("**"):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            paragraph.add_run(part)


def emit_markdown_table(doc, lines):
    rows = []
    for line in lines:
        if re.match(r"^\|[\s\-:|]+\|$", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    if not rows:
        return
    n_cols = max(len(r) for r in rows)
    for r in rows:
        while len(r) < n_cols:
            r.append("")
    tbl = doc.add_table(rows=len(rows), cols=n_cols)
    tbl.style = "Light Grid Accent 1"
    tbl.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            cell = tbl.rows[i].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            parse_bold_italic(p, cell_text)
            for run in p.runs:
                run.font.size = Pt(10)
                run.font.name = "Times New Roman"
                if i == 0:
                    run.bold = True
    doc.add_paragraph()


def process_line(doc, line):
    s = line.strip()
    if not s:
        return
    if s in ("&nbsp;", "&#160;"):
        doc.add_paragraph()
        return
    if s == "---":
        # horizontal rule — render as a thin spacer paragraph
        p = doc.add_paragraph()
        run = p.add_run("\u2014" * 40)
        run.font.color.rgb = RGBColor(180, 180, 180)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return
    if s.startswith("# "):
        h = doc.add_heading(s[2:], level=1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return
    if s.startswith("## "):
        doc.add_heading(s[3:], level=2)
        return
    if s.startswith("### "):
        doc.add_heading(s[4:], level=3)
        return
    if s.startswith("#### "):
        doc.add_heading(s[5:], level=4)
        return
    if s.startswith("- ") or s.startswith("* "):
        p = doc.add_paragraph(style="List Bullet")
        parse_bold_italic(p, s[2:])
        return
    if re.match(r"^\d+\.\s", s):
        p = doc.add_paragraph(style="List Number")
        parse_bold_italic(p, re.sub(r"^\d+\.\s", "", s))
        return
    if s.startswith(">"):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.4)
        run = p.add_run(s.lstrip(">").strip())
        run.italic = True
        return
    p = doc.add_paragraph()
    parse_bold_italic(p, s)


def main():
    if not os.path.exists(SOURCE):
        raise SystemExit(f"Source not found: {SOURCE}")

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    style.paragraph_format.line_spacing = 1.3
    style.paragraph_format.space_after = Pt(4)

    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    for level, size in [(1, 16), (2, 13), (3, 12), (4, 11)]:
        hs = doc.styles[f"Heading {level}"]
        hs.font.name = "Times New Roman"
        hs.font.size = Pt(size)
        hs.font.bold = True
        hs.font.color.rgb = RGBColor(0, 0, 0)

    with open(SOURCE, "r", encoding="utf-8") as f:
        content = f.read()

    table_lines = []
    for raw_line in content.split("\n"):
        s = raw_line.strip()
        if s.startswith("|") and s.endswith("|") and s.count("|") >= 2:
            table_lines.append(s)
            continue
        if table_lines:
            emit_markdown_table(doc, table_lines)
            table_lines = []
        process_line(doc, raw_line)
    if table_lines:
        emit_markdown_table(doc, table_lines)

    doc.save(OUTPUT)
    size_kb = os.path.getsize(OUTPUT) / 1024
    print(f"Summary saved: {OUTPUT}")
    print(f"Size: {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
