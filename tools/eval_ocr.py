import json
import re
from pathlib import Path

from rea_design.vision import analyze_input


def norm(t):
    return re.sub("[^A-Z0-9]", "", t.upper())


for src in sorted(Path("tests/fixtures").glob("*/*/expected/preview.png")):
    dest = Path("runs/benchmark") / src.parents[1].name
    im, raw = analyze_input(src, dest)
    truth = json.loads((src.parents[1] / "design.json").read_text())
    labels = [n for n in truth["nodes"] if n["kind"] == "text"]
    misses = []
    for n in labels:
        x, y, w, h = n["box"]
        cells = []
        for r in raw["rows"]:
            a, b, c, d = r["box"]
            if x <= a + c / 2 <= x + w and y <= b + d / 2 <= y + h:
                cells.append((a, r["text"]))
        if norm(n["text"]) != norm("".join(t for a, t in sorted(cells))):
            misses.append(n["id"])
    print(
        dest.name, len(labels) - len(misses), len(labels), ",".join(misses), flush=True
    )
