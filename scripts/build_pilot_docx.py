"""
Standalone builder for Chapter4_AI_Rewrite_Pilot.docx.
Reuses the markdown patterns from build_summary_docx.py but points at the
pilot MD file so you can upload just Chapter 4 to GPTZero and get a clean
score without the rest of the thesis averaged in.
"""
import os
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

THESIS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Thesis"
SOURCE = os.path.join(THESIS_DIR, "Chapter4_AI_Rewrite_Pilot.md")
OUTPUT = os.path.join(THESIS_DIR, "Chapter4_AI_Rewrite_Pilot.docx")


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


def process_line(doc, line):
    s = line.strip()
    if not s:
        return
    if s in ("&nbsp;", "&#160;"):
        doc.add_paragraph()
        return

    # Skip [INSERT FIGURE] and [INSERT TABLE] placeholders — GPTZero doesn't
    # need to see them, and stripping them makes the AI-pattern scan cleaner.
    if re.match(r"\*?\*?\[INSERT (FIGURE|TABLE|FIGURE GRID)\b", s, re.IGNORECASE):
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
    if s.startswith("- ") or s.startswith("* "):
        p = doc.add_paragraph(style="List Bullet")
        parse_bold_italic(p, s[2:])
        return
    if re.match(r"^\d+\.\s", s):
        p = doc.add_paragraph(style="List Number")
        parse_bold_italic(p, re.sub(r"^\d+\.\s", "", s))
        return
    p = doc.add_paragraph()
    parse_bold_italic(p, s)


def main():
    if not os.path.exists(SOURCE):
        raise SystemExit(f"Source not found: {SOURCE}")

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(6)

    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    for level, size in [(1, 16), (2, 14), (3, 12)]:
        hs = doc.styles[f"Heading {level}"]
        hs.font.name = "Times New Roman"
        hs.font.size = Pt(size)
        hs.font.bold = True
        hs.font.color.rgb = RGBColor(0, 0, 0)

    with open(SOURCE, "r", encoding="utf-8") as f:
        content = f.read()

    # Handle multi-line code blocks — wrap in monospace paragraphs
    in_code_block = False
    code_lines = []
    for line in content.split("\n"):
        if line.strip().startswith("```"):
            if in_code_block:
                if code_lines:
                    p = doc.add_paragraph()
                    p.paragraph_format.left_indent = Inches(0.3)
                    run = p.add_run("\n".join(code_lines))
                    run.font.name = "Consolas"
                    run.font.size = Pt(10)
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            continue
        if in_code_block:
            code_lines.append(line)
            continue
        process_line(doc, line)

    doc.save(OUTPUT)
    size_kb = os.path.getsize(OUTPUT) / 1024
    print(f"Pilot saved: {OUTPUT}")
    print(f"Size: {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
