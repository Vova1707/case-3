
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

def test_pdf():
    font_path = '/System/Library/Fonts/Supplemental/Arial.ttf'
    bold_path = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
    font_name = 'Arial'
    bold_name = 'Arial-Bold'
    
    if os.path.exists(font_path):
        pdfmetrics.registerFont(TTFont(font_name, font_path))
        pdfmetrics.registerFont(TTFont(bold_name, bold_path))
        
        doc = SimpleDocTemplate("test_cyrillic_paragraph.pdf")
        styles = getSampleStyleSheet()
        style = styles['Normal']
        style.fontName = font_name
        
        bold_style = styles['Heading1']
        bold_style.fontName = bold_name
        
        story = [
            Paragraph("Привет, мир! Это обычный текст.", style),
            Paragraph("Привет, мир! Это жирный текст.", bold_style)
        ]
        doc.build(story)
        print("PDF with Paragraph created successfully")
    else:
        print(f"Font not found at {font_path}")

if __name__ == "__main__":
    test_pdf()
