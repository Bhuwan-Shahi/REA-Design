"""Generate original layout fixtures from local sample photos."""

import json
import shutil
from pathlib import Path

from rea_design.render import render

root = Path(__file__).resolve().parents[1]
data = root / "tests" / "fixtures"
photos = root.parent / "Valley" / "shots"
white = "#F5F4EA"
dark = "#102421"
lime = "#D5FF42"


def text(key, value, x, y, size, width, color=white, family="Arial", tracking=0):
    return {
        "kind": "text",
        "id": key,
        "text": value,
        "box": [x, y - size, width, int(size * 1.32)],
        "baseline": y,
        "fontPx": size,
        "fill": color,
        "bold": True,
        "trackingPx": tracking,
        "family": family,
    }


def rect(key, box, color, **opts):
    return dict(id=key, kind="rect", box=box, fill=color, **opts)


def photo(box, radius=0):
    return {
        "id": "photo",
        "kind": "image",
        "box": box,
        "src": "trail.jpg",
        "radius": radius,
    }


def race():
    nodes = [
        rect("ground", [0, 0, 800, 1000], dark, end="#071613"),
        text(
            "series",
            "RIDGELINE    /    TRAIL SERIES",
            36,
            54,
            17,
            535,
            lime,
            tracking=2,
        ),
        text("edition", "ROUND  03", 640, 54, 17, 140),
        rect("rule", [36, 77, 728, 2], white),
        text("headline", "RACE RESULTS", 30, 197, 95, 760, white, "Arial", -3),
        photo([36, 230, 728, 339]),
        {
            "id": "accent",
            "kind": "path",
            "box": [36, 511, 219, 58],
            "fill": lime,
            "d": "M36 511 H255 L225 569 H36 Z",
        },
        text("distance", "24 KM   /   OPEN", 51, 549, 20, 188, dark),
        text("rank", "POS", 37, 626, 16, 65, lime),
        text("athlete", "ATHLETE", 137, 626, 16, 180, lime),
        text("finish", "FINISH TIME", 615, 626, 16, 145, lime),
    ]
    for i, (name, time) in enumerate(
        [("MIRA RAI", "01:42:08"), ("KAI SHAH", "01:45:12"), ("LEO PARK", "01:48:39")]
    ):
        y = 700 + 83 * i
        nodes.extend(
            [
                rect("line" + str(i), [36, y - 54, 728, 1], "#527068"),
                text("pos" + str(i), f"0{i + 1}", 36, y, 36, 78, lime),
                text("winner" if i == 0 else "runner" + str(i), name, 137, y, 38, 450),
                text("time" + str(i), time, 615, y, 34, 154),
            ]
        )
    return nodes + [
        rect("footer", [36, 906, 728, 2], lime),
        text("location", "VALLEY LOOP", 36, 956, 19, 350),
        text("sample", "DEMO RESULTS    /    01", 513, 956, 16, 255, white, tracking=1),
    ]


def layout(cat, i):
    if cat == "sports" and i == 0:
        return race()
    bg, fg, accent = [
        (white, dark, "#DC451C"),
        (dark, white, lime),
        ("#30104F", white, "#FF9FCE"),
    ][i]
    nodes = [
        rect("ground", [0, 0, 800, 1000], bg),
        text("issue", cat.upper() + "    /    0" + str(i + 1), 45, 75, 22, 700, fg),
    ]
    if cat == "typography":
        for j, t in enumerate(["MOVE", "WITH", "INTENT"]):
            nodes.append(
                text(
                    "type" + str(j),
                    t,
                    38,
                    315 + j * 226,
                    148,
                    748,
                    accent if j == i else fg,
                    ["Georgia", "Arial", "Verdana"][i],
                    -3,
                )
            )
    elif cat == "product":
        nodes.extend(
            [
                rect("bottle", [245, 230, 310, 560], accent, end="#986231", radius=82),
                rect("cap", [319, 168, 162, 90], fg, radius=15),
                rect("label", [245, 421, 310, 180], white, opacity=0.9),
                text("brand", ["DEW", "AIR", "HILL"][i], 279, 541, 85, 270, dark),
            ]
        )
    elif cat == "photo":
        nodes.extend(
            [
                photo([45, 128, 710, 645], i * 48),
                text("title", ["RIDGE", "ASCENT", "TRAIL"][i], 39, 911, 120, 720, fg),
            ]
        )
    else:
        nodes.extend(
            [
                text("title", "SPLITS", 39, 260, 156, 730, fg),
                photo([45, 310, 710, 310]),
                text("time", "01:24:13", 39, 810, 135, 740, accent, "Arial", -5),
            ]
        )
    nodes.append(rect("rule", [45, 940, 710, 8], accent))
    return nodes


def build():
    for cat in ("sports", "product", "photo", "typography"):
        for i in range(3):
            name = f"{cat}-{i}"
            folder = data / ("holdout" if i == 2 else "dev") / name
            folder.mkdir(parents=True, exist_ok=True)
            nodes = layout(cat, i)
            if any(n["kind"] == "image" for n in nodes):
                shutil.copyfile(
                    photos / f"shot_00{3 + i}_first.jpg", folder / "trail.jpg"
                )
            doc = {
                "version": 1,
                "canvas": {"width": 800, "height": 1000, "space": "sRGB"},
                "nodes": nodes,
            }
            source = folder / "design.json"
            source.write_text(json.dumps(doc, indent=2))
            print(name, render(source, folder / "expected"))


if __name__ == "__main__":
    build()
