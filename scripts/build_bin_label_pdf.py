"""Place approved category artwork on A4 sheets at an exact physical size."""
from pathlib import Path
import argparse
import fitz

ROOT = Path(__file__).resolve().parents[1]
MM = 72 / 25.4
LABELS = [
    ("KAĞIT", 26, 399, (0, 94, 179), (29, 151, 220), (255, 255, 255)),
    ("PLASTİK", 420, 781, (253, 196, 3), (255, 221, 88), (122, 88, 0)),
    ("CAM", 802, 1169, (4, 131, 33), (76, 190, 80), (255, 255, 255)),
    ("METAL", 1190, 1551, (82, 98, 110), (148, 164, 175), (255, 255, 255)),
    ("DİĞER", 1573, 1944, (106, 63, 33), (174, 135, 96), (255, 255, 255)),
]


def rgb(values):
    return tuple(v / 255 for v in values)


def centered(page, text, y, size, font, color=(0.25, 0.3, 0.35)):
    width = font.text_length(text, fontsize=size)
    page.insert_text((page.rect.width / 2 - width / 2, y), text,
                     fontsize=size, fontname="label_font", color=color)


def build(source, target, preview_dir, width_mm=160, height_mm=200):
    if not (0 < width_mm <= 190 and 0 < height_mm <= 210):
        raise ValueError("Label must fit A4 with room for print instructions.")
    main_mm = height_mm * 122 / 150
    footer_mm = height_mm - main_mm
    # Use PDF clipping, rather than resizing or editing the approved raster artwork.
    with fitz.open(source) as img:
        artwork = fitz.open("pdf", img.convert_to_pdf())
    source_scale = artwork[0].rect.width / 1971
    regular = fitz.Font(fontfile="C:/Windows/Fonts/arial.ttf")
    bold = fitz.Font(fontfile="C:/Windows/Fonts/arialbd.ttf")
    doc = fitz.open()
    for title, left, right, dark, light, foreground in LABELS:
        page = doc.new_page(width=210 * MM, height=297 * MM)
        page.insert_font(fontname="label_font", fontbuffer=regular.buffer)
        page.insert_font(fontname="label_bold", fontbuffer=bold.buffer)
        x, y = (210 - width_mm) / 2 * MM, (297 - height_mm) / 2 * MM
        rect = fitz.Rect(x, y, x + width_mm * MM, y + height_mm * MM)
        main = fitz.Rect(x, y, rect.x1, y + main_mm * MM)
        page.draw_rect(main, color=None, fill=rgb(dark))
        # Fit the symbols without stretching. Solid side margins extend the panel
        # to the requested label width, retaining the reference's visual hierarchy.
        content_width = main.height * (right - left - 4) / (610 - 41)
        center = fitz.Rect(main.x0 + (main.width - content_width) / 2, main.y0,
                           main.x0 + (main.width + content_width) / 2, main.y1)
        # Extend only plain background edge strips. The symbols keep their
        # original proportions, with no hard color seam at either side.
        for region, crop in [
            (fitz.Rect(main.x0, main.y0, center.x0, main.y1), (left+2, 41, left+3, 610)),
            (fitz.Rect(center.x1, main.y0, main.x1, main.y1), (right-3, 41, right-2, 610)),
            (center, (left+2, 41, right-2, 610)),
        ]:
            page.show_pdf_page(region, artwork, 0,
                               clip=fitz.Rect(*(v * source_scale for v in crop)), keep_proportion=False)
        footer = fitz.Rect(x, main.y1, rect.x1, rect.y1)
        page.draw_rect(footer, color=None, fill=rgb(light))
        size = 34 * width_mm / 120
        width = bold.text_length(title, fontsize=size)
        page.insert_text((x + (width_mm * MM - width) / 2, footer.y0 + 19 * height_mm / 150 * MM),
                         title, fontname="label_bold", fontsize=size, color=rgb(foreground))
        # Registration marks are outside the finished label.
        for cx, cy, sx, sy in [(rect.x0, rect.y0, -1, -1), (rect.x1, rect.y0, 1, -1),
                               (rect.x0, rect.y1, -1, 1), (rect.x1, rect.y1, 1, 1)]:
            page.draw_line((cx + sx * MM, cy), (cx + sx * 4 * MM, cy), color=(0.5,)*3, width=0.4)
            page.draw_line((cx, cy + sy * MM), (cx, cy + sy * 4 * MM), color=(0.5,)*3, width=0.4)
        centered(page, f"Etiket: {width_mm / 10:g} × {height_mm / 10:g} cm", 259 * MM, 9, regular)
        centered(page, "A4 · Gerçek boyut / %100 · Sayfaya sığdırmayı kapatın.", 266 * MM, 9, regular)
        page.draw_line((80 * MM, 276 * MM), (130 * MM, 276 * MM), color=(0.35,)*3, width=0.5)
        for mark in (80, 130):
            page.draw_line((mark * MM, 275 * MM), (mark * MM, 277 * MM), color=(0.35,)*3, width=0.5)
        centered(page, "Kontrol çizgisi: 5 cm", 282 * MM, 8, regular)
    target.parent.mkdir(parents=True, exist_ok=True)
    doc.set_metadata({"title": f"BTU - A4 Kutu Etiketleri - {width_mm/10:g} x {height_mm/10:g} cm", "subject": "Kağıt, Plastik, Cam, Metal, Diğer"})
    doc.save(target, garbage=4, deflate=True)
    doc.close()
    artwork.close()
    with fitz.open(target) as check:
        assert len(check) == 5
        preview_dir.mkdir(parents=True, exist_ok=True)
        for i, page in enumerate(check):
            assert abs(page.rect.width / MM - 210) < 0.01
            assert abs(page.rect.height / MM - 297) < 0.01
            assert LABELS[i][0] in page.get_text()
            rectangles = [d["rect"] for d in page.get_drawings() if d["type"] == "f"]
            assert any(abs(r.width / MM - width_mm) < 0.01 and abs(r.height / MM - main_mm) < 0.01 for r in rectangles)
            assert any(abs(r.width / MM - width_mm) < 0.01 and abs(r.height / MM - footer_mm) < 0.01 for r in rectangles)
            page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25)).save(preview_dir / f"etiket-{i+1}.png")
    print(f"Verified: 5 A4 pages, each label {width_mm:g} x {height_mm:g} mm, control line 50 mm.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "output/pdf/BTU_Kutu_Etiketleri_A4_16x20cm.pdf")
    parser.add_argument("--width-mm", type=float, default=160)
    parser.add_argument("--height-mm", type=float, default=200)
    args = parser.parse_args()
    build(args.source, args.output, ROOT / "tmp/pdfs/kutu_etiketleri_16x20", args.width_mm, args.height_mm)
