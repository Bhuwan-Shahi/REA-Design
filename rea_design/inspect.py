"""Evidence and editable candidates from flattened designs."""

import json
from html import escape

from PIL import ImageDraw, ImageFont

from .measure import (
    fonts,
    ink,
    layout,
    palette,
    reading_order,
    regions,
    texture_candidates,
)
from .schema import validate
from .vision import analyze_input, overlap


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def apply(rows, patch, key):
    if patch.get("sha256") != key:
        raise ValueError("Correction belongs to another source")
    changes = patch.get("changes", {})
    if not isinstance(changes, dict) or set(changes) - {r["id"] for r in rows}:
        raise ValueError("Unknown text ID")
    for r in rows:
        if r["id"] in changes:
            value = changes[r["id"]]
            if (
                not isinstance(value, str)
                or not value.strip()
                or not value.isprintable()
            ):
                raise ValueError("Expected printable correction")
            r.update(text=value, reviewed=True)
    return changes


def inspect(path, out, patch=None, visual=None):
    if path.resolve().is_relative_to(out.resolve()):
        raise ValueError("Use a separate output folder")
    im, data = analyze_input(path, out)
    key = data["sha256"]
    w, h = im.size
    rows = [
        dict(r, id=f"t{i:03}", reviewed=False, original=r["text"])
        for i, r in enumerate(data["rows"], 1)
    ]
    saved = out / "corrections.json"
    edits = {}
    if saved.exists():
        edits.update(apply(rows, read(saved), key))
    if patch:
        edits.update(apply(rows, read(patch), key))
    lines = reading_order(rows)
    rows = [r for line in lines for r in line]
    guides = layout(rows, w, h)
    guides["reading_lines"] = [[r["id"] for r in line] for line in lines]
    boxes, rules = regions(im)
    colors = palette(im)
    nodes = []
    for i, region in enumerate(boxes):
        if region["kind"] == "rectangle":
            nodes.append(
                {
                    "id": f"r{i}",
                    "kind": "rect",
                    "fill": region["fill"],
                    "box": region["box"],
                }
            )
    for r in rows:
        _x, y, _b, t = r["box"]
        fg, bg, mask = ink(im, r["box"])
        choices = fonts(r["text"], mask)
        font = (
            choices[0]
            if choices
            else {"family": "Arial", "bold": False, "px": max(1, int(0.8 * t))}
        )
        r.update(fill=fg, surround=bg, fonts=choices, flags=[])
        if r["score"] < 0.85:
            r["flags"].append("low OCR score")
        if any(c.isdigit() for c in r["text"]):
            r["flags"].append("check numbers")
        if any(other != r and overlap(other["box"], r["box"]) > 0.12 for other in rows):
            r["flags"].append("overlap")
        if data["embedded"] and r["text"].casefold() in data["embedded"].casefold():
            r["flags"].append("PDF text match")
        nodes.append(
            {
                "id": r["id"],
                "kind": "text",
                "text": r["text"],
                "box": r["box"],
                "baseline": y + round(t * 0.87),
                "fontPx": min(t * 2, font["px"]),
                "family": font["family"],
                "bold": font["bold"],
                "fill": fg,
            }
        )
    report = {
        "source": path.name,
        "sha256": key,
        "width": w,
        "height": h,
        "palette": colors,
        "layout": guides,
        "regions": boxes,
        "assets": texture_candidates(im, rows),
        "rules": rules,
        "text": rows,
        "unresolved": [
            "Photos, logos, effects and unrecognized lettering require visual review.",
            "Typography and layer order are estimates.",
        ],
    }
    design = {
        "version": 1,
        "canvas": {"width": w, "height": h, "space": "sRGB"},
        "nodes": nodes,
    }
    if nodes:
        validate(design)
    from .intelligence import study

    review_file = out / "visual.json"
    review = (
        read(visual) if visual else read(review_file) if review_file.exists() else None
    )
    report["style"] = study(im, report, review)
    if visual:
        save(review_file, review)
    save(out / "style.json", report["style"])
    save(out / "analysis.json", report)
    save(
        out / "review.json",
        {
            "sha256": key,
            "changes": edits,
            "pending": [r["id"] for r in rows if not r["reviewed"]],
        },
    )
    if patch:
        save(saved, {"sha256": key, "changes": edits})
    save(out / "design.json", design if nodes else None)
    draw_reports(im, out, report)
    return report


CSS = """body{max-width:1240px;margin:36px auto;padding:0 22px;font:16px/1.5 system-ui;background:#f7f6f1;color:#192d28}
a{color:#14594d}h1{overflow-wrap:anywhere;line-height:1.15}small{color:#48655f}main{display:grid;grid-template-columns:46% 1fr;gap:24px}
img{width:100%;max-height:82vh;object-fit:contain;object-position:top;position:sticky;top:10px}
article{border-top:1px solid #becdc4;padding:12px 0;overflow-wrap:anywhere}i{display:inline-block;width:32px;height:18px;margin-right:5px;vertical-align:middle;border:1px solid #aaa}
@media(max-width:760px){main{display:block}img{position:static}}"""


def draw_reports(im, out, report):
    annotated = im.copy()
    d = ImageDraw.Draw(annotated)
    font = ImageFont.load_default(size=max(10, min(23, im.width // 65)))
    for region in report["regions"]:
        x, y, w, h = region["box"]
        d.rectangle((x, y, x + w, y + h), outline="#11d5ff", width=2)
    title = escape(report["source"])
    rows = report["text"]
    md = [
        f"# {report['source']}",
        f"{im.width} × {im.height} · {len(rows)} OCR candidates",
        " ".join(report["palette"]),
        *report["unresolved"],
    ]
    html = [
        f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>{CSS}</style><title>{title}</title><small>REA DESIGN / ANALYSIS</small><h1>{title}</h1>',
        f"<p>{md[1]} · {len(report['regions'])} framed regions · {len(report['rules'])} possible rules</p>",
        " ".join(f'<i style="background:{c}"></i>{c}' for c in report["palette"]),
        "<p>Yellow indicates unverified OCR, green reviewed text and cyan possible frames. Font matches are estimates. Check missing lettering against the source.</p>",
        '<p><a href="analysis.json">Measurements</a> · <a href="review.json">Review queue</a> · <a href="DESIGN.md">Notes</a></p>',
        '<main><a href="annotated.png"><img src="annotated.png"></a><section>',
    ]
    html.append(
        f"<p>{len(report['assets'])} textured areas · {len(report['layout']['guides'])} alignments</p>"
    )
    from .intelligence import panel

    html.insert(
        next(i for i, value in enumerate(html) if "<main>" in value), panel(report)
    )
    if not rows:
        html.append(
            "<p>No reliable text regions detected. Check for stylized or unsupported lettering.</p>"
        )
    crops = out / "crops"
    crops.mkdir(exist_ok=True)
    for r in rows:
        x, y, w, h = r["box"]
        crop = im.crop(
            (
                max(x - 3, 0),
                max(y - 3, 0),
                min(im.width, x + w + 3),
                min(im.height, y + h + 3),
            )
        )
        crop.save(crops / (r["id"] + ".png"))
        c = "#40ff92" if r["reviewed"] else "#ffda41"
        d.line([tuple(p) for p in r["polygon"] + [r["polygon"][0]]], fill=c, width=2)
        pos = (x, max(0, y - font.size - 4))
        d.rectangle(d.textbbox(pos, r["id"], font=font), fill=c)
        d.text(pos, r["id"], font=font, fill="black")
        match = (
            ", ".join(
                a["family"]
                + (" Bold" if a["bold"] else "")
                + f" {a['px']}px ({a['fit']:.2f})"
                for a in r["fonts"]
            )
            or "unresolved"
        )
        meta = f"{r['id']} · {r['role']} · {r['box']} · OCR {r['score']:.0%}"
        status = "reviewed" if r["reviewed"] else "unverified"
        notes = status + " · " + ", ".join(r["flags"])
        md.extend([f"## {meta}", r["text"], notes, match])
        html.append(
            f"<article><a href='crops/{r['id']}.png'><img style='position:static;width:auto;max-width:100%;max-height:78px' src='crops/{r['id']}.png'></a><br><small>{meta}</small><br><b>{escape(r['text'])}</b><br><i style='background:{r['fill']}'></i>{r['fill']} · {notes}<br><small>{match}</small></article>"
        )
    html.append("</section></main>")
    annotated.save(out / "annotated.png")
    thumb = im.copy()
    thumb.thumbnail((350, 390))
    thumb.save(out / "thumb.jpg", quality=88)
    (out / "report.html").write_text("".join(html), encoding="utf8")
    (out / "DESIGN.md").write_text("\n\n".join(md), encoding="utf8")
