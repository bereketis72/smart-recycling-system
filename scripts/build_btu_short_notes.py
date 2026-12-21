"""Build a study guide and an offline slide copy from verified slide content."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parents[1]


def main():
    data = json.loads((ROOT / "docs/sunum/btu_kisa_sunum.json").read_text(encoding="utf-8"))
    assert len(data["slides"]) == 10
    guide = ["# BTU kısa sunum: anlatım ve olası sorular", "", data["duration"], "",
             "Önce slayttaki ana fikri anlat. Altındaki soru-cevapları sunum öncesinde çalış; hepsini sunum sırasında okumak gerekmez.", "",
             "Sunum: https://chatgpt.com/space/page_d5657332ee4c8191b1457b5715b3ecdb", ""]
    sections = []
    for i, slide in enumerate(data["slides"], 1):
        guide += [f"## {i}. {slide['title']}", ""]
        visible = []
        if i == 1:
            visible.append("BTU Projesi\nGörüntü sınıflandırma, ESP32 kontrolü ve MSSQL kayıt sistemi")
        if slide.get("lead"):
            visible.append(slide["lead"])
        if slide.get("headers"):
            visible.append(" / ".join(slide["headers"]))
        visible += [" — ".join(r) for r in slide.get("rows", [])]
        visible += [" — ".join(r) for r in slide.get("stats", [])]
        if slide.get("body"):
            visible.append(slide["body"])
        for side in ("left", "right"):
            if slide.get(side):
                visible.append(slide[side + "Title"] + ":\n" + slide[side])
        if slide.get("foot"):
            visible.append(slide["foot"])
        guide += ["### Slayttaki içerik", "", *(x + "\n" for x in visible), "### Anlatım ve soru cevaplar", ""]
        guide += [p + "\n" for p in slide["notes"].split("\n")]
        title = html.escape(slide["title"])
        paragraphs = "".join(f"<p>{html.escape(t).replace(chr(10), '<br>')}</p>" for t in visible)
        notes = "".join(f"<p>{html.escape(t)}</p>" for t in slide["notes"].split("\n"))
        sections.append(f'<section><h1>{title}</h1>{paragraphs}<details><summary>Konuşmacı notları ve olası sorular</summary>{notes}</details><footer>{i} / 10</footer></section>')
    guide_path = ROOT / "docs/sunum/OKUMA_VE_SORU_CEVAP_NOTLARI.md"
    guide_path.write_text("\n".join(guide), encoding="utf-8")
    out = ROOT / "output/sunum"
    out.mkdir(parents=True, exist_ok=True)
    page = '''<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BTU Kısa Teknik Sunum</title><style>
body{margin:0;background:#e5ebe5;color:#143d34;font:22px/1.45 'Segoe UI',sans-serif}section{position:relative;box-sizing:border-box;max-width:1280px;min-height:720px;margin:30px auto;padding:55px 75px;background:#f6f8f3;break-after:page}h1{font-size:40px;line-height:1.15;margin:0 0 35px}p{margin:16px 0}details{font-size:18px;margin-top:28px;color:#365e50}summary{cursor:pointer}footer{margin-top:24px;text-align:right;color:#547267;font-size:17px}@media print{body{background:white}section{margin:0;min-height:0;height:100vh}details{display:none}}@media(max-width:700px){section{padding:30px;min-height:0}h1{font-size:30px}body{font-size:18px}}
</style>''' + "\n".join(sections) + "</html>"
    (out / "BTU_Kisa_Teknik_Sunum.html").write_text(page, encoding="utf-8")
    (out / guide_path.name).write_text(guide_path.read_text(encoding="utf-8"), encoding="utf-8")
    print("10 slayt, konuşmacı notları ve çevrimdışı HTML kaydedildi.")


if __name__ == "__main__":
    main()
