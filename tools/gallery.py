"""Build a local, script-free index from completed inspection runs."""

import json
import sys
from html import escape
from pathlib import Path

from rea_design.inspect import CSS


def gallery(root):
    cards = []
    total = 0
    for path in sorted(root.glob("*/analysis.json")):
        data = json.loads(path.read_text(encoding="utf8"))
        name = escape(data["source"])
        link = path.parent.name
        if not link.isdecimal():
            continue
        count = len(data["text"])
        total += count
        swatches = "".join(
            f'<i style="background:{color}"></i>' for color in data["palette"]
        )
        cards.append(
            f'<a href="{link}/report.html"><img loading="lazy" src="{link}/thumb.jpg" alt="{name}"><p>{swatches}</p><b>{name}</b><br><small>{count} text candidates · {len(data["layout"]["guides"])} alignments</small></a>'
        )
    html = f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>REA Design · Poster review</title>
    <style>{CSS}section{{display:grid;grid-template-columns:repeat(auto-fill,minmax(245px,1fr));gap:24px}}img{{height:280px;position:static;object-fit:contain;background:#edece7}}a{{text-decoration:none;overflow-wrap:anywhere}}a:hover b{{text-decoration:underline}}i{{width:23px}}h1{{font-size:42px}}</style>
    <small>REA DESIGN &nbsp; / &nbsp; PHASE 02</small><h1>Poster review</h1><p>{len(cards)} designs · {total} text candidates</p><p>Open a design to compare its lettering with the detected text. Verify names, logos and numerical details before reuse.</p><section>{"".join(cards)}</section>"""
    (root / "index.html").write_text(html, encoding="utf8")


if __name__ == "__main__":
    gallery(Path(sys.argv[1]))
