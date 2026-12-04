from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from xml.sax.saxutils import escape

def make_pdf_bytes(title: str, content: str) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=48, leftMargin=48, topMargin=54, bottomMargin=48)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BodyCustom", parent=styles["BodyText"], leading=15, spaceAfter=8))
    story = [Paragraph(escape(title), styles["Title"]), Spacer(1,18)]
    for line in content.splitlines():
        line = line.strip()
        if not line:
            story.append(Spacer(1,6))
        elif line.startswith("#"):
            story.append(Paragraph(escape(line.lstrip("# ").strip()), styles["Heading2"]))
        elif line.startswith("- "):
            story.append(Paragraph("• " + escape(line[2:]), styles["BodyCustom"]))
        else:
            story.append(Paragraph(escape(line), styles["BodyCustom"]))
    doc.build(story)
    return buffer.getvalue()
