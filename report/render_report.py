"""Render the working paper from its Markdown source and generated figures."""
from pathlib import Path
import re
from xml.sax.saxutils import escape

from io import BytesIO
import os
from PIL import Image as Bitmap
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = Path(__file__).resolve().parent
FONT_DIR = Path(os.environ.get("TNR_FONT_DIR", "C:/Windows/Fonts"))
for suffix, face in zip(("", "bd", "i", "bi"), ("TNR", "Bold", "Italic", "BoldItalic")):
    pdfmetrics.registerFont(TTFont(face, str(FONT_DIR / f"times{suffix}.ttf")))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="Bold", italic="Italic", boldItalic="BoldItalic")


def style(name, font="TNR", **kwargs):
    return ParagraphStyle(name, fontName=font, fontSize=12, leading=kwargs.pop("leading", 18),
                          allowOrphans=False, allowWidows=False, **kwargs)


STYLES = {
    "title": style("title", "Bold", alignment=TA_CENTER, spaceAfter=10),
    "h2": style("section", "Bold", spaceBefore=10, spaceAfter=6, keepWithNext=True),
    "h3": style("subsection", "Bold", spaceBefore=8, spaceAfter=5, keepWithNext=True),
    "body": style("body", spaceAfter=8),
    "table": style("cell", leading=14),
    "entry": style("entry", leftIndent=36, firstLineIndent=-36, leading=24),
}


def inline(text):
    safe = escape(text)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
    safe = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", safe)
    return re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)", r'<link href="\2">\1</link>', safe)


def build():
    document = SimpleDocTemplate(str(HERE / "working_paper.pdf"), pagesize=(612, 792), topMargin=72,
                                 bottomMargin=62, leftMargin=72, rightMargin=72,
                                 title="U.S. electricity demand response, 2013–2025")
    blocks = []
    references = False
    source = (HERE / "working_paper.md").read_text(encoding="utf-8")
    for block in source.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        elif block == "---":
            continue
        elif block.startswith("#"):
            references = block == "### Works Cited"
            if references or block == "## Technical appendix":
                blocks.append(PageBreak())
            hashes, title = block.split(" ", 1)
            blocks.append(Paragraph(inline(title), STYLES[{"#": "title", "##": "h2", "###": "h3"}[hashes]]))
        elif block.startswith("!["):
            name = block.split("(", 1)[1].split(")", 1)[0]
            image_path = HERE / name
            buffer = BytesIO()
            with Bitmap.open(image_path) as figure:
                figure.convert("L").save(buffer, format="PNG")
            buffer.seek(0)
            graphic = Image(buffer, width=456, height=285, kind="proportional")
            blocks.extend([Spacer(1, 6), graphic, Spacer(1, 5)])
        elif block.startswith("|"):
            rows = [line.strip("|").split("|") for line in block.splitlines() if not re.fullmatch(r"[\s|:\-]+", line)]
            widths = [149, 90, 112, 45, 60] if len(rows[0]) == 5 else [180, 94, 120, 62]
            cells = [[Paragraph(inline(text.strip()), STYLES["table"]) for text in line] for line in rows]
            table = Table(cells, repeatRows=1, colWidths=widths, hAlign="LEFT")
            table.setStyle(TableStyle([("LINEABOVE",(0,0),(-1,0),.7,"black"),
                                       ("LINEBELOW",(0,0),(-1,0),.5,"black"),
                                       ("LINEBELOW",(0,-1),(-1,-1),.7,"black"),
                                       ("TOPPADDING",(0,0),(-1,-1),6), ("BOTTOMPADDING",(0,0),(-1,-1),6),
                                       ("VALIGN",(0,0),(-1,-1),"TOP")]))
            blocks.extend([table, Spacer(1, 12)])
        else:
            blocks.append(Paragraph(inline(block).replace("\n", "<br/>"), STYLES["entry" if references else "body"]))

    def page(canvas, doc):
        canvas.setFont("TNR", 12)
        canvas.drawRightString(540, 36, str(doc.page))

    document.build(blocks, onFirstPage=page, onLaterPages=page)


if __name__ == "__main__":
    build()
