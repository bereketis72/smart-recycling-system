"""Build the presentation revision sheet without changing runtime settings."""
from pathlib import Path
import html
import re
import fitz

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'docs/sunum/BTU_GUNCEL_SORU_CEVAP.md'
out = ROOT / 'output/pdf/BTU_Sunum_Soru_Cevap.pdf'
out.parent.mkdir(parents=True, exist_ok=True)
parts = []
for block in source.read_text(encoding='utf-8').strip().splitlines():
    if not block.strip():
        continue
    if block.startswith('# '):
        parts.append('<h1>' + html.escape(block[2:]) + '</h1>')
    elif block.startswith('## '):
        parts.append('<h2>' + html.escape(block[3:]) + '</h2>')
    else:
        parts.append('<p>' + html.escape(block).replace('\n', '<br>') + '</p>')
css = '''
@font-face {font-family: Review; src: url(arial.ttf);}
@font-face {font-family: Review; src: url(arialbd.ttf); font-weight: bold;}
body {font-family: Review; font-size: 10.5pt; line-height: 1.44; color: #243247;}
h1 {font-size: 22pt; line-height: 1.15; color: #135b55; margin-bottom: 15pt;}
h2 {font-size: 12pt; color: #135b55; margin-top: 16pt; margin-bottom: 6pt; page-break-after: avoid;}
p {margin: 0 0 7pt; orphans: 3; widows: 3;}
'''
archive = fitz.Archive('C:/Windows/Fonts')
cards = []
for part in parts:
    if part.startswith(('<h1>', '<h2>')):
        cards.append(part)
    else:
        cards[-1] += part
writer = fitz.DocumentWriter(str(out))
page_rect = fitz.paper_rect('a4')
body = fitz.Rect(44, 48, page_rect.width - 44, page_rect.height - 47)
device = writer.begin_page(page_rect)
y = body.y0
for card in cards:
    story = fitz.Story(html=card, user_css=css, archive=archive)
    more, filled = story.place(fitz.Rect(body.x0, y, body.x1, body.y1))
    if more:
        writer.end_page()
        device = writer.begin_page(page_rect)
        story = fitz.Story(html=card, user_css=css, archive=archive)
        more, filled = story.place(body)
        assert not more, 'Question exceeds a page'
    story.draw(device)
    y = fitz.Rect(filled).y1
writer.end_page()
writer.close()
doc = fitz.open(out)
for i, page in enumerate(doc):
    page.draw_line((44, 32), (page.rect.width - 44, 32), color=(.12, .43, .39), width=.7)
    page.insert_text((44, 25), 'BTU | SUNUM CALISMA NOTLARI', fontsize=8, color=(.3, .4, .43))
    page.insert_text((44, page.rect.height - 26), f'Soru-cevap / {i + 1} - {len(doc)}', fontsize=8, color=(.3, .4, .43))
doc.set_metadata({'title': 'BTU Sunum Soru ve Cevaplar', 'subject': '34 soruluk sunum hazirligi'})
doc.saveIncr()
text = '\n'.join(p.get_text() for p in doc)
for number in range(1, 35):
    assert re.search(rf'\b{number}\.\s', text), f'Missing question {number}'
assert '\ufffd' not in text
preview = ROOT / 'tmp/pdfs'
preview.mkdir(parents=True, exist_ok=True)
for i in sorted({0, len(doc)//2, len(doc)-1}):
    doc[i].get_pixmap(matrix=fitz.Matrix(1.2, 1.2)).save(preview / f'btu_qa_{i+1}.png')
print(f'PDF: {out}\nPages: {len(doc)}\nQuestions: 34 verified\nCharacters: {len(text)}')
