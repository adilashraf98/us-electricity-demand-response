"""Render the working paper from its Markdown source and generated figures."""
from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = Path(__file__).resolve().parent
INK = HexColor("#142639")
MUTED = HexColor("#54697a")
TEAL = HexColor("#147d76")
PALE = HexColor("#e7f0f1")
STYLES = {
    "title": ParagraphStyle("title", fontName="Times-Bold", fontSize=32, leading=35, textColor=INK, spaceAfter=16),
    "h2": ParagraphStyle("h2", fontName="Times-Bold", fontSize=20, leading=23, textColor=INK, spaceBefore=12, spaceAfter=12),
    "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=TEAL, spaceBefore=11, spaceAfter=5),
    "body": ParagraphStyle("body", fontName="Times-Roman", fontSize=11.5, leading=16, textColor=INK, spaceAfter=10, alignment=TA_LEFT),
    "caption": ParagraphStyle("caption", fontName="Helvetica", fontSize=8.5, leading=11, textColor=MUTED, spaceAfter=6),
    "table": ParagraphStyle("table", fontName="Helvetica", fontSize=8.2, leading=10.8, textColor=INK),
}


def inline(text):
    safe = escape(text).replace("–", "-").replace("—", " - ").replace("−", "-")
    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
    safe = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", safe)
    return re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)", r'<link href="\2" color="#147d76">\1</link>', safe)


def build():
    document = SimpleDocTemplate(str(HERE / "working_paper.pdf"), pagesize=(612, 792), topMargin=72,
                                 bottomMargin=62, leftMargin=65, rightMargin=65,
                                 title="U.S. electricity demand response, 2013–2025")
    blocks = []
    source = (HERE / "working_paper.md").read_text(encoding="utf-8")
    for block in source.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        elif block == "---":
            blocks.append(PageBreak())
        elif block.startswith("#"):
            hashes, title = block.split(" ", 1)
            blocks.append(Paragraph(inline(title), STYLES[{"#": "title", "##": "h2", "###": "h3"}[hashes]]))
        elif block.startswith("!["):
            name = block.split("(", 1)[1].split(")", 1)[0]
            image_path = HERE / name
            graphic = Image(str(image_path), width=460, height=285, kind="proportional")
            blocks.extend([Spacer(1, 6), graphic, Spacer(1, 5)])
        elif block.startswith("|"):
            rows = [line.strip("|").split("|") for line in block.splitlines() if not re.fullmatch(r"[\s|:\-]+", line)]
            widths = [155] + [327 / (len(rows[0]) - 1)] * (len(rows[0]) - 1)
            cells = [[Paragraph(inline(text.strip()), STYLES["table"]) for text in line] for line in rows]
            table = Table(cells, colWidths=widths, hAlign="LEFT")
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0), PALE),
                                       ("ROWBACKGROUNDS",(0,1),(-1,-1), ["white","#f5f8f9"]),
                                       ("LINEBELOW",(0,0),(-1,0),.5,TEAL),
                                       ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6),
                                       ("VALIGN",(0,0),(-1,-1),"TOP")]))
            blocks.extend([table, Spacer(1, 12)])
        else:
            blocks.append(Paragraph(inline(block).replace("\n", "<br/>"), STYLES["body"]))

    def page(canvas, doc):
        canvas.setStrokeColor(TEAL)
        canvas.setLineWidth(.8)
        canvas.line(65, 742, 547, 742)
        canvas.line(65, 48, 547, 48)
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 8)
        canvas.drawString(65, 751, "ELECTRICITY DEMAND FLEXIBILITY  /  WORKING PAPER")
        canvas.drawString(65, 35, "FORM EIA-861  /  DECEMBER 2026")
        canvas.drawRightString(547, 35, f"{doc.page:02d}")

    document.build(blocks, onFirstPage=page, onLaterPages=page)


if __name__ == "__main__":
    build()
