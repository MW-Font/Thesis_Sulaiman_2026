"""
Build the final thesis .docx by merging all 7 chapter markdown files
and auto-inserting maps, graphs, and tables at placeholder points.
"""
import os
import re
import pandas as pd
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── Paths ────────────────────────────────────────────────────────────
THESIS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Thesis"
MAPS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Maps"
COMPOSITES_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Composites"
GRAPHS_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Graphs"
TABLES_DIR = r"D:\Thesis\Pakistan_Forest_Analysis_Yearly-20260415T103732Z-3-001\Tables"
OUTPUT = os.path.join(THESIS_DIR, "Sulaiman_Thesis.docx")

# ── Figure/Table placeholder -> actual file map ──────────────────────
FIGURE_MAP = {
    # Workflow and study area figures
    "1.1": os.path.join(GRAPHS_DIR, "Fig1.1_methodology_workflow.png"),
    "3.1": os.path.join(GRAPHS_DIR, "Fig3.1_study_area_location.png"),
    "3.2": os.path.join(GRAPHS_DIR, "Fig3.2_DEM_hillshade.png"),
    "4.1": os.path.join(GRAPHS_DIR, "Fig4.1_methodology_workflow.png"),
    # Chapter 5 - Map catalogue (7 composite 2×2 maps, one per variable)
    "5.1": os.path.join(COMPOSITES_DIR, "Sulaiman_ndvi_Composite.png"),
    "5.2": os.path.join(COMPOSITES_DIR, "Sulaiman_ndmi_Composite.png"),
    "5.3": os.path.join(COMPOSITES_DIR, "Sulaiman_rvi_Composite.png"),
    "5.4": os.path.join(COMPOSITES_DIR, "Sulaiman_mean_temp_Composite.png"),
    "5.5": os.path.join(COMPOSITES_DIR, "Sulaiman_seasonal_precip_Composite.png"),
    "5.6": os.path.join(COMPOSITES_DIR, "Sulaiman_soil_moisture_Composite.png"),
    "5.7": os.path.join(COMPOSITES_DIR, "Sulaiman_total_et_Composite.png"),
    # Derived classification products
    "5.8": os.path.join(MAPS_DIR, "Sulaiman_5Class_KMeans_Map_10m.png"),
    "5.9": os.path.join(MAPS_DIR, "Sulaiman_Binary_Sensitivity_2class_10m.png"),
    "5.10": os.path.join(MAPS_DIR, "Sulaiman_Weighted_FSI_Map_10m.png"),
    # Analysis graphs
    "5.11": os.path.join(GRAPHS_DIR, "Fig1_temporal_trends_all.png"),
    "5.11b": os.path.join(GRAPHS_DIR, "Fig5_multiyear_bars.png"),
    "5.12": os.path.join(GRAPHS_DIR, "Fig4_distributions.png"),
    "5.13": os.path.join(GRAPHS_DIR, "Fig2_correlation_matrix.png"),
    "5.13b": os.path.join(GRAPHS_DIR, "Fig8_pairplot.png"),
    "5.14": os.path.join(GRAPHS_DIR, "Fig3_ndvi_vs_climate.png"),
    "5.14b": os.path.join(GRAPHS_DIR, "Fig3b_ndvi_vs_climate_multiyear.png"),
    "5.8b": os.path.join(GRAPHS_DIR, "Fig7_kmeans_analysis.png"),
    "5.15": os.path.join(GRAPHS_DIR, "Fig6b_fsi_distribution.png"),
    "5.15b": os.path.join(GRAPHS_DIR, "Fig6c_fsi_tier_profiles.png"),
    "5.16": os.path.join(GRAPHS_DIR, "Fig6_sensitivity_analysis.png"),
    "5.17": os.path.join(GRAPHS_DIR, "Fig9_ndvi_change.png"),
    "5.18": os.path.join(GRAPHS_DIR, "Fig10_climate_vegetation_coupling.png"),
}

TABLE_MAP = {
    "3.1": None,  # Climate parameter ranges — small reference table, rendered inline as text
    "4.1": os.path.join(TABLES_DIR, "Table1_data_sources.csv"),
    "5.1": os.path.join(TABLES_DIR, "Table3_yearly_means.csv"),
    "5.2": os.path.join(TABLES_DIR, "Table6_correlation_matrix.csv"),
    "5.3": os.path.join(TABLES_DIR, "Table12_validation_metrics.csv"),
    "5.4": os.path.join(TABLES_DIR, "Table11_rf_feature_importance.csv"),
    "5.5": os.path.join(TABLES_DIR, "Table8_kmeans_clusters.csv"),
    "5.6": os.path.join(TABLES_DIR, "Table7_fsi_classification.csv"),
}

# ── Preliminary pages (in order, between title page and chapters) ───
PRELIMINARIES_BEFORE_TOC = [
    "Prelim_01_Declaration.md",
    "Prelim_02_Certificate.md",
    "Prelim_03_Dedication.md",
    "Prelim_04_Acknowledgments.md",
    "Prelim_05_Abstract.md",
]
PRELIMINARIES_AFTER_TOC = [
    "Prelim_09_Abbreviations.md",
]

# ── Chapter files in order ──────────────────────────────────────────
CHAPTERS = [
    "Chapter1_Introduction.md",
    "Chapter2_LiteratureReview.md",
    "Chapter3_StudyArea.md",
    "Chapter4_MaterialsMethods.md",
    "Chapter5_Results.md",
    "Chapter6_Discussion.md",
    "Chapter7_Conclusion.md",
    "References.md",
]

# ── Create document with formatting ──────────────────────────────────
doc = Document()

# Set default styles
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.space_after = Pt(6)

# Set margins (1 inch all sides)
for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

# Heading styles
for level, size in [(1, 16), (2, 14), (3, 12)]:
    hs = doc.styles[f"Heading {level}"]
    hs.font.name = "Times New Roman"
    hs.font.size = Pt(size)
    hs.font.bold = True
    hs.font.color.rgb = RGBColor(0, 0, 0)


# ── Helpers ──────────────────────────────────────────────────────────
def add_image_with_caption(doc, img_path, caption_text, fig_num):
    """Insert image centered with caption below."""
    if img_path is None or not os.path.exists(img_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"[Figure {fig_num}: {caption_text} — placeholder, image to be added]")
        run.italic = True
        run.font.color.rgb = RGBColor(150, 150, 150)
        return

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    try:
        run.add_picture(img_path, width=Inches(5.5))
    except Exception as e:
        run.add_text(f"[Image load failed: {e}]")
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap.add_run(f"Figure {fig_num}: {caption_text}")
    cap_run.bold = True
    cap_run.font.size = Pt(11)
    cap.paragraph_format.space_after = Pt(12)


def add_composite_image(doc, img_path, caption_text, fig_num):
    """Insert a full-width composite map (pre-rendered 2x2 panel) with caption below."""
    if img_path is None or not os.path.exists(img_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"[Figure {fig_num}: {caption_text} — composite image to be added]")
        run.italic = True
        run.font.color.rgb = RGBColor(150, 150, 150)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    try:
        run.add_picture(img_path, width=Inches(6.0))
    except Exception as e:
        run.add_text(f"[Image load failed: {e}]")
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap.add_run(f"Figure {fig_num}: {caption_text}")
    cap_run.bold = True
    cap_run.font.size = Pt(11)
    cap.paragraph_format.space_after = Pt(12)


def _set_row_cant_split(row):
    """Prevent a single Word table row from splitting across pages."""
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement("w:cantSplit")
    trPr.append(cantSplit)


def _set_table_header_repeat(table):
    """Set the first row to repeat as a header on every page the table spans."""
    tr = table.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    trPr.append(tblHeader)


def _set_paragraphs_keep_with_next(paragraphs):
    """Mark paragraphs as 'keep with next' so Word tries not to break between them."""
    for p in paragraphs:
        p.paragraph_format.keep_with_next = True


def add_image_panel_2x2(doc, img_paths, sublabels, caption_text, fig_num):
    """Insert a 2x2 grid of images (one parameter across 4 years) as a Word table."""
    tbl = doc.add_table(rows=2, cols=2)
    tbl.autofit = False
    cell_w = Inches(3.0)
    for i, (path, sub) in enumerate(zip(img_paths, sublabels)):
        r, c = divmod(i, 2)
        cell = tbl.cell(r, c)
        cell.width = cell_w
        cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        cell.paragraphs[0].clear()
        p_img = cell.paragraphs[0]
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p_img.add_run()
        if path and os.path.exists(path):
            try:
                run.add_picture(path, width=Inches(2.9))
            except Exception as e:
                run.add_text(f"[Image load failed: {e}]")
        else:
            run.add_text(f"[missing: {fig_num}{sub}]")
        p_sub = cell.add_paragraph()
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sub_run = p_sub.add_run(f"({sub})")
        sub_run.italic = True
        sub_run.font.size = Pt(10)

    # Layout: stop the grid from being split awkwardly across pages.
    for row in tbl.rows:
        _set_row_cant_split(row)
    # Bind the first row to the second so they stay on the same page.
    first_row_paragraphs = [p for cell in tbl.rows[0].cells for p in cell.paragraphs]
    _set_paragraphs_keep_with_next(first_row_paragraphs)

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap.add_run(f"Figure {fig_num}: {caption_text}")
    cap_run.bold = True
    cap_run.font.size = Pt(11)
    cap.paragraph_format.space_after = Pt(12)


def add_table_with_caption(doc, csv_path, caption_text, table_num):
    """Load CSV and insert as Word table with caption above."""
    if csv_path is None or not os.path.exists(csv_path):
        p = doc.add_paragraph()
        run = p.add_run(f"[Table {table_num}: {caption_text} — placeholder]")
        run.italic = True
        run.font.color.rgb = RGBColor(150, 150, 150)
        return

    # Caption above
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap.add_run(f"Table {table_num}: {caption_text}")
    cap_run.bold = True
    cap_run.font.size = Pt(11)

    df = pd.read_csv(csv_path, encoding="utf-8")
    rows, cols = df.shape

    tbl = doc.add_table(rows=rows + 1, cols=cols)
    tbl.style = "Light Grid Accent 1"
    tbl.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Header row
    for j, col in enumerate(df.columns):
        cell = tbl.rows[0].cells[j]
        cell.text = str(col)
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(10)
                r.font.name = "Times New Roman"

    # Body rows
    for i, row in enumerate(df.itertuples(index=False)):
        for j, val in enumerate(row):
            cell = tbl.rows[i + 1].cells[j]
            if isinstance(val, float):
                cell.text = f"{val:.4f}" if abs(val) < 1 else f"{val:.2f}"
            else:
                cell.text = str(val) if val is not None else ""
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10)
                    r.font.name = "Times New Roman"

    # Keep each row intact when the table spans pages, and repeat the header row.
    for row in tbl.rows:
        _set_row_cant_split(row)
    _set_table_header_repeat(tbl)

    doc.add_paragraph()  # Spacing


def add_inline_climate_table(doc, caption_text):
    """Build the Chapter 3 climate parameters table manually."""
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap.add_run(f"Table 3.1: {caption_text}")
    cap_run.bold = True
    cap_run.font.size = Pt(11)

    data = [
        ("Parameter", "Typical Range"),
        ("Mean temperature (Sep–Nov)", "17.8 °C – 23.1 °C"),
        ("Seasonal precipitation (Sep–Nov)", "10.2 mm – 37.3 mm"),
        ("Soil moisture (layer 1)", "0.04 – 0.12 m³/m³"),
        ("Total evapotranspiration (Sep–Nov)", "35 – 120 mm"),
    ]
    tbl = doc.add_table(rows=len(data), cols=2)
    tbl.style = "Light Grid Accent 1"
    tbl.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for i, (col1, col2) in enumerate(data):
        tbl.rows[i].cells[0].text = col1
        tbl.rows[i].cells[1].text = col2
        for cell in tbl.rows[i].cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10)
                    r.font.name = "Times New Roman"
                    if i == 0:
                        r.bold = True
    doc.add_paragraph()


def _restart_list_numbering(paragraph, doc):
    """Force this paragraph to restart its numbered list count at 1."""
    try:
        numbering_part = doc.part.numbering_part
    except KeyError:
        return
    numbering = numbering_part._element

    pPr = paragraph._p.get_or_add_pPr()
    numPr = pPr.find(qn("w:numPr"))
    if numPr is None:
        return
    numId_elem = numPr.find(qn("w:numId"))
    if numId_elem is None:
        return
    current_num_id = int(numId_elem.get(qn("w:val")))

    abstract_num_id = None
    for num_elem in numbering.findall(qn("w:num")):
        if int(num_elem.get(qn("w:numId"))) == current_num_id:
            abstract_ref = num_elem.find(qn("w:abstractNumId"))
            if abstract_ref is not None:
                abstract_num_id = abstract_ref.get(qn("w:val"))
            break
    if abstract_num_id is None:
        return

    existing_ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
    new_num_id = max(existing_ids) + 1

    new_num = OxmlElement("w:num")
    new_num.set(qn("w:numId"), str(new_num_id))
    abs_ref = OxmlElement("w:abstractNumId")
    abs_ref.set(qn("w:val"), str(abstract_num_id))
    new_num.append(abs_ref)
    lvl_override = OxmlElement("w:lvlOverride")
    lvl_override.set(qn("w:ilvl"), "0")
    start_override = OxmlElement("w:startOverride")
    start_override.set(qn("w:val"), "1")
    lvl_override.append(start_override)
    new_num.append(lvl_override)
    numbering.append(new_num)

    numId_elem.set(qn("w:val"), str(new_num_id))


def clean_markdown_line(line):
    """Remove inline markdown formatting — basic cleanup."""
    # Remove bold **text** -> text (will apply bold via run)
    return line


def parse_bold_italic(paragraph, text):
    """Add text to paragraph with bold/italic formatting based on markdown."""
    # Simple regex split to handle **bold** and *italic*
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


def process_markdown_line(doc, line):
    """Translate a single markdown line into a Word element."""
    stripped = line.strip()
    if not stripped:
        return

    # &nbsp; lines (used as visible vertical spacers in prelim pages):
    # markdown does not decode HTML entities, so render as a true empty paragraph
    if stripped in ("&nbsp;", "&#160;"):
        doc.add_paragraph()
        return

    # Placeholder: figure GRID (e.g. [INSERT FIGURE GRID 5.1: NDVI 2019-2025])
    grid_match = re.match(
        r"\*?\*?\[INSERT FIGURE GRID (\d+\.\d+)(?::|\u2014| —| -)?\s*([^\]]*)\]\*?\*?",
        stripped,
        re.IGNORECASE,
    )
    if grid_match:
        num = grid_match.group(1)
        caption = grid_match.group(2).strip() or f"Figure {num}"
        caption = re.split(r"\s*[-\u2014]\s*from ", caption)[0].strip()
        img = FIGURE_MAP.get(num)
        add_composite_image(doc, img, caption, num)
        return

    # Placeholder: figure (supports 5.1, 5.1a, 5.10, etc.)
    fig_match = re.match(
        r"\*?\*?\[INSERT FIGURE (\d+\.\d+[a-d]?)(?::|\u2014| —| -)?\s*([^\]]*)\]\*?\*?",
        stripped,
        re.IGNORECASE,
    )
    if fig_match:
        num = fig_match.group(1)
        caption = fig_match.group(2).strip() or f"Figure {num}"
        # Trim trailing "- from ..."
        caption = re.split(r"\s*[-\u2014]\s*from ", caption)[0].strip()
        img = FIGURE_MAP.get(num)
        add_image_with_caption(doc, img, caption, num)
        return

    # Placeholder: table
    tbl_match = re.match(
        r"\*?\*?\[INSERT TABLE (\d+\.\d+)(?::|\u2014| —| -)?\s*([^\]]*)\]\*?\*?",
        stripped,
        re.IGNORECASE,
    )
    if tbl_match:
        num = tbl_match.group(1)
        caption = tbl_match.group(2).strip() or f"Table {num}"
        caption = re.split(r"\s*[-\u2014]\s*from ", caption)[0].strip()
        # Special case: Table 3.1 is built inline (small reference table)
        if num == "3.1":
            add_inline_climate_table(doc, caption)
            return
        csv = TABLE_MAP.get(num)
        add_table_with_caption(doc, csv, caption, num)
        return

    # Horizontal rule
    if stripped == "---":
        doc.add_paragraph()
        return

    # Headings
    if stripped.startswith("# "):
        h = doc.add_heading(stripped[2:], level=1)
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return
    if stripped.startswith("## "):
        doc.add_heading(stripped[3:], level=2)
        return
    if stripped.startswith("### "):
        doc.add_heading(stripped[4:], level=3)
        return
    if stripped.startswith("#### "):
        doc.add_heading(stripped[5:], level=4)
        return

    # Bullet list
    if stripped.startswith("- ") or stripped.startswith("* "):
        p = doc.add_paragraph(style="List Bullet")
        parse_bold_italic(p, stripped[2:])
        return

    # Numbered list
    m_num = re.match(r"^(\d+)\.\s", stripped)
    if m_num:
        p = doc.add_paragraph(style="List Number")
        parse_bold_italic(p, re.sub(r"^\d+\.\s", "", stripped))
        if int(m_num.group(1)) == 1:
            _restart_list_numbering(p, doc)
        return

    # Blockquote (skip for now)
    if stripped.startswith(">"):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.5)
        run = p.add_run(stripped[1:].strip())
        run.italic = True
        return

    # Code block skip
    if stripped.startswith("```"):
        return

    # Regular paragraph
    p = doc.add_paragraph()
    parse_bold_italic(p, stripped)


# ── Build title page ─────────────────────────────────────────────────
def _centered_block(doc, text, *, size=12, bold=False, italic=False, space_after=Pt(6)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = space_after
    p.paragraph_format.space_before = Pt(0)
    for i, line in enumerate(text.split("\n")):
        if i > 0:
            p.add_run().add_break()
        r = p.add_run(line)
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
        if bold:
            r.bold = True
        if italic:
            r.italic = True
    return p


def add_title_page(doc):
    # Tighter layout — fits on a single page without the previous overflow.
    # Single leading gap (small) so the title isn't flush against the top margin.
    doc.add_paragraph()

    _centered_block(
        doc,
        "SPATIO-TEMPORAL ASSESSMENT OF CLIMATE-DRIVEN FOREST BIODIVERSITY "
        "SENSITIVITY IN PAKISTAN USING SENTINEL-1 SAR AND SENTINEL-2 NDVI TIME SERIES",
        size=16, bold=True, space_after=Pt(18),
    )

    _centered_block(
        doc,
        "A Thesis Submitted in Partial Fulfilment of the Requirements for the Degree of "
        "BS in Space Science",
        size=13, italic=True, space_after=Pt(36),
    )

    _centered_block(doc, "By", size=13, space_after=Pt(6))
    _centered_block(
        doc,
        "Muhammad Waseem Hanif\nAdeel Ehsan",
        size=14, bold=True, space_after=Pt(36),
    )

    _centered_block(doc, "Supervisor", size=13, space_after=Pt(6))
    _centered_block(
        doc,
        "Dr. Khalid Mahmood\nAssociate Professor",
        size=13, bold=True, space_after=Pt(36),
    )

    _centered_block(
        doc,
        "INSTITUTE OF SPACE SCIENCE\nUNIVERSITY OF THE PUNJAB\n"
        "QUAID-E-AZAM CAMPUS, LAHORE\nAPRIL 2026",
        size=13, bold=True, space_after=Pt(0),
    )

    doc.add_page_break()


# ── Markdown table renderer ──────────────────────────────────────────
def emit_markdown_table(doc, lines):
    """Render accumulated markdown pipe-table lines as a Word table."""
    rows = []
    for line in lines:
        # Skip separator rows like |---|---| or |:--|--:|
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


# ── Markdown file processor (refactored from inline loop) ────────────
def process_markdown_file(doc, path, label=None):
    """Process a single markdown file into the document, then add a page break."""
    label = label or os.path.basename(path)
    if not os.path.exists(path):
        print(f"  SKIP: {label} (not found)")
        return
    print(f"  Processing: {label}")
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    in_code_block = False
    code_lines = []
    table_lines = []

    def flush_table(buf):
        if buf:
            emit_markdown_table(doc, buf)
        return []

    for line in content.split("\n"):
        if line.strip().startswith("```"):
            table_lines = flush_table(table_lines)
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

        s = line.strip()
        if s.startswith("|") and s.endswith("|") and s.count("|") >= 2:
            table_lines.append(s)
            continue
        else:
            table_lines = flush_table(table_lines)

        process_markdown_line(doc, line)

    table_lines = flush_table(table_lines)
    doc.add_page_break()


# ── Word field helpers (TOC, etc.) ───────────────────────────────────
def add_word_field(paragraph, instr_text, placeholder):
    """Insert a Word field (e.g. TOC) that updates on F9 / right-click."""
    run = paragraph.add_run()
    r = run._element
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instr_text
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    holder = OxmlElement("w:t")
    holder.text = placeholder
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    for elem in (fld_begin, instr, fld_sep, holder, fld_end):
        r.append(elem)


def add_toc_page(doc):
    """Insert a Table of Contents heading and Word TOC field."""
    h = doc.add_heading("TABLE OF CONTENTS", level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    nr = note.add_run(
        "(In Word: right-click below and choose 'Update Field' \u2192 'Update entire table' to populate.)"
    )
    nr.italic = True
    nr.font.size = Pt(10)
    nr.font.color.rgb = RGBColor(120, 120, 120)
    p = doc.add_paragraph()
    add_word_field(
        p, 'TOC \\o "1-3" \\h \\z \\u',
        "Right-click here and select 'Update Field' to populate the Table of Contents."
    )
    doc.add_page_break()


# ── Static lists of figures & tables (scanned from chapters) ─────────
def extract_figures_tables_from_chapters():
    """Walk all chapter MD files and collect (number, caption) for figures & tables."""
    figures, tables = [], []
    seen_f, seen_t = set(), set()
    fig_re = re.compile(
        r"\[INSERT FIGURE (?:GRID )?(\d+\.\d+[a-d]?)(?::|\u2014| —| -)?\s*([^\]]*)\]",
        re.IGNORECASE,
    )
    tbl_re = re.compile(
        r"\[INSERT TABLE (\d+\.\d+)(?::|\u2014| —| -)?\s*([^\]]*)\]",
        re.IGNORECASE,
    )
    for ch_file in CHAPTERS:
        path = os.path.join(THESIS_DIR, ch_file)
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        for m in fig_re.finditer(content):
            num = m.group(1).lower()
            cap = re.split(r"\s*[-\u2014]\s*from ", m.group(2).strip())[0].strip()
            if num not in seen_f:
                seen_f.add(num)
                figures.append((num, cap))
        for m in tbl_re.finditer(content):
            num = m.group(1)
            cap = re.split(r"\s*[-\u2014]\s*from ", m.group(2).strip())[0].strip()
            if num not in seen_t:
                seen_t.add(num)
                tables.append((num, cap))
    # Natural sort by chapter then sub-number
    def sort_key(item):
        n = item[0].rstrip("abcd")
        major, minor = n.split(".")
        return (int(major), int(minor), item[0])
    figures.sort(key=sort_key)
    tables.sort(key=sort_key)
    return figures, tables


def add_list_page(doc, title, items, label_word):
    """Render a list of (number, caption) as a 2-column Word table with caption above."""
    h = doc.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if not items:
        doc.add_paragraph("(no entries found)")
        doc.add_page_break()
        return
    tbl = doc.add_table(rows=len(items), cols=2)
    tbl.style = "Light Grid Accent 1"
    tbl.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, (num, cap) in enumerate(items):
        c0 = tbl.rows[i].cells[0]
        c1 = tbl.rows[i].cells[1]
        c0.text = f"{label_word} {num}"
        c1.text = cap or ""
        for cell in (c0, c1):
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(10)
                    run.font.name = "Times New Roman"
        for run in c0.paragraphs[0].runs:
            run.bold = True
    doc.add_paragraph()
    doc.add_page_break()


# ── Build sequence ───────────────────────────────────────────────────
print("Building thesis document...")
add_title_page(doc)

# Preliminary pages before TOC
for prelim in PRELIMINARIES_BEFORE_TOC:
    process_markdown_file(doc, os.path.join(THESIS_DIR, prelim))

# Auto Table of Contents (Word field)
add_toc_page(doc)

# Static List of Figures and List of Tables
print("  Building List of Figures and Tables from chapter scans...")
figures, tables = extract_figures_tables_from_chapters()
add_list_page(doc, "LIST OF FIGURES", figures, "Figure")
add_list_page(doc, "LIST OF TABLES", tables, "Table")

# Preliminary pages after TOC (e.g., abbreviations)
for prelim in PRELIMINARIES_AFTER_TOC:
    process_markdown_file(doc, os.path.join(THESIS_DIR, prelim))

# Chapters (and References)
for ch_file in CHAPTERS:
    process_markdown_file(doc, os.path.join(THESIS_DIR, ch_file))


# ── Save ─────────────────────────────────────────────────────────────
doc.save(OUTPUT)
print(f"\nThesis saved: {OUTPUT}")
print(f"Total size: {os.path.getsize(OUTPUT) / 1024 / 1024:.2f} MB")
