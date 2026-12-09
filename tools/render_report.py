"""Render this report's Markdown to a paginated academic PDF."""
from pathlib import Path
import re
from html import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

BASE = Path(__file__).resolve().parents[1]
FONTS = Path('/System/Library/Fonts/Supplemental')
font_files = [('TimesCustom','Times New Roman.ttf'),('TimesCustom-Bold','Times New Roman Bold.ttf'),
                  ('TimesCustom-Italic','Times New Roman Italic.ttf'),('TimesCustom-BoldItalic','Times New Roman Bold Italic.ttf')]
if all((FONTS / file).exists() for _, file in font_files):
    for name, file in font_files:
        pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
else:
    from reportlab.pdfbase.pdfmetrics import Font
    for name, standard in [('TimesCustom', 'Times-Roman'), ('TimesCustom-Bold', 'Times-Bold'), ('TimesCustom-Italic', 'Times-Italic'), ('TimesCustom-BoldItalic', 'Times-BoldItalic')]:
        pdfmetrics.registerFont(Font(name, standard, 'WinAnsiEncoding'))
pdfmetrics.registerFontFamily('TimesCustom',normal='TimesCustom',bold='TimesCustom-Bold',italic='TimesCustom-Italic',boldItalic='TimesCustom-BoldItalic')

styles = {
 'body': ParagraphStyle('body',fontName='TimesCustom',fontSize=11,leading=14.2,spaceAfter=7),
 'title': ParagraphStyle('title',fontName='TimesCustom-Bold',fontSize=17,leading=20,spaceAfter=8,keepWithNext=True),
 'h2': ParagraphStyle('h2',fontName='TimesCustom-Bold',fontSize=12.7,leading=15.2,spaceBefore=4,spaceAfter=7,keepWithNext=True),
 'h3': ParagraphStyle('h3',fontName='TimesCustom-Bold',fontSize=11.2,leading=14,spaceBefore=6,spaceAfter=5,keepWithNext=True),
 'quote': ParagraphStyle('quote',fontName='TimesCustom',fontSize=10.5,leading=13.2,leftIndent=12,rightIndent=6,spaceAfter=7,borderPadding=4),
 'cell': ParagraphStyle('cell',fontName='TimesCustom',fontSize=9.7,leading=12),
}


def markup(s):
    s=escape(s)
    s=re.sub(r'`([^`]+)`',lambda m:'<font name="Courier" size="8.7">'+m.group(1)+'</font>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<i>\1</i>',s)
    s=re.sub(r'https://[^\s<>]+',lambda m:'<link color="#174f78" href="'+m.group(0)+'">'+m.group(0)+'</link>',s)
    return s


story=[]
lines=(BASE/'report.md').read_text().splitlines();i=0
while i<len(lines):
    line=lines[i].strip()
    if not line:
        i+=1;continue
    if line=='<!-- PAGEBREAK -->':
        story.append(PageBreak());i+=1;continue
    if line.startswith('#'):
        level=len(line)-len(line.lstrip('#'))
        story.append(Paragraph(markup(line[level:].strip()),styles[{1:'title',2:'h2',3:'h3'}.get(level,'h3')]))
        i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r':?-+:?',c) for c in cells):rows.append(cells)
            i+=1
        content=[[Paragraph(markup(c),styles['cell']) for c in row] for row in rows]
        widths=[150,24,82.5,82.5,82.5,82.5]
        t=Table(content,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([
          ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9eef2')),
          ('LINEABOVE',(0,0),(-1,0),.6,colors.HexColor('#6b7780')),
          ('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#6b7780')),
          ('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#6b7780')),
          ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f7f8')]),
          ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
          ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
          ('VALIGN',(0,0),(-1,-1),'TOP'),
        ]))
        story.extend([t,Spacer(1,9)]);continue
    if line.startswith('>'):
        block=[]
        while i<len(lines) and lines[i].strip().startswith('>'):
            block.append(lines[i].strip()[1:].lstrip());i+=1
        text=' '.join(block)
        story.append(Paragraph(markup(text),styles['quote']));continue
    block=[line];i+=1
    while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','>','|','<!--')):
        block.append(lines[i].strip());i+=1
    story.append(Paragraph(markup(' '.join(block)),styles['body']))


def footer(canvas,doc):
    canvas.saveState()
    canvas.setFont('TimesCustom',9)
    canvas.setFillColor(colors.HexColor('#505963'))
    canvas.drawString(54,27,'TRGN 599 | CODE-AE-ADV reproduction')
    label=f'Report {doc.page} / 3' if doc.page<=3 else f'References and appendix | {doc.page}'
    canvas.drawRightString(558,27,label)
    canvas.restoreState()


pdf=BASE/'output/pdf/CODE_AE_Figure4_Report.pdf'
pdf.parent.mkdir(parents=True, exist_ok=True)
doc=SimpleDocTemplate(str(pdf),pagesize=(612,792),leftMargin=54,rightMargin=54,topMargin=43,bottomMargin=45,
    title='CODE-AE-ADV Figure 4: Paper Critique and Partial Reproduction',author='TRGN 599 student (AI assistance disclosed)')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(pdf)
