"""
doc_builder.py - shared helper to render filled-in template PDFs using
reportlab Platypus, matching the style of the SmartBridge/SmartInternz
project template (header meta box, section headings, tables).
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, ListFlowable, ListItem, Image)

styles = getSampleStyleSheet()
title_style = ParagraphStyle("TitleX", parent=styles["Title"], fontSize=18, spaceAfter=6)
h_style = ParagraphStyle("H", parent=styles["Heading2"], fontSize=13, spaceBefore=14, spaceAfter=6)
body_style = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=10, leading=14)
meta_style = ParagraphStyle("Meta", parent=styles["BodyText"], fontSize=10, leading=14)
cell_style = ParagraphStyle("Cell", parent=styles["BodyText"], fontSize=9, leading=12)
cell_head_style = ParagraphStyle("CellHead", parent=styles["BodyText"], fontSize=9,
                                  leading=12, textColor=colors.white, fontName="Helvetica-Bold")


def P(text):
    return Paragraph(text, cell_style)


def H(text):
    return Paragraph(text, cell_head_style)


def build_doc(path, doc_title, team_id, project_name, max_marks, blocks):
    """
    blocks: list of tuples describing content, in order:
      ("heading", text)
      ("para", text)
      ("table", header_row_list, data_rows_list, col_widths_optional)
      ("bullets", [items])
      ("space", height_in_points)
    """
    doc = SimpleDocTemplate(path, pagesize=A4,
                             leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                             topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    story = [Paragraph(doc_title, title_style)]

    meta_table = Table(
        [["Date", "15 July 2026"],
         ["Team ID", team_id],
         ["Project Name", project_name],
         ["Maximum Marks", max_marks]],
        colWidths=[4 * cm, 12 * cm],
    )
    meta_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 14))

    for block in blocks:
        kind = block[0]
        if kind == "heading":
            story.append(Paragraph(block[1], h_style))
        elif kind == "para":
            story.append(Paragraph(block[1], body_style))
            story.append(Spacer(1, 4))
        elif kind == "bullets":
            items = [ListItem(Paragraph(b, body_style)) for b in block[1]]
            story.append(ListFlowable(items, bulletType="bullet", leftIndent=14))
            story.append(Spacer(1, 6))
        elif kind == "table":
            header, rows = block[1], block[2]
            col_widths = block[3] if len(block) > 3 else None
            header_cells = [H(c) for c in header]
            data = [header_cells] + [[P(str(c)) for c in row] for row in rows]
            t = Table(data, colWidths=col_widths, repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e2a3a")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f9")]),
            ]))
            story.append(t)
            story.append(Spacer(1, 10))
        elif kind == "space":
            story.append(Spacer(1, block[1]))
        elif kind == "image":
            img_path = block[1]
            max_w = 16 * cm
            img = Image(img_path)
            ratio = img.imageHeight / img.imageWidth
            img.drawWidth = max_w
            img.drawHeight = max_w * ratio
            story.append(img)

    doc.build(story)
    print("Created:", path)
