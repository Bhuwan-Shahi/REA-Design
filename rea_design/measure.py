from collections import Counter
from functools import lru_cache

import cv2
import numpy as np
from PIL import ImageFont

from .render import FACES, FONTS


def color(rgb):
    return "#{:02X}{:02X}{:02X}".format(*tuple(map(int, rgb)))


def palette(im):
    small = im.copy()
    small.thumbnail((480, 480))
    quant = small.quantize(32)
    table = quant.getpalette()
    picks = []
    for count, idx in sorted(quant.getcolors(), reverse=True):
        c = np.array(table[idx * 3 : idx * 3 + 3])
        if all(np.linalg.norm(c - k) > 42 for k, _ in picks):
            picks.append((c, count))
    # Preserve vivid small-area accents alongside large surfaces.
    if len(picks) > 7:
        picks = picks[:6] + [max(picks[6:], key=lambda x: np.ptp(x[0]))]
    return [color(c) for c, _ in picks]


def regions(im):
    w, h = im.size
    small = im.copy()
    small.thumbnail((850, 850))
    a = np.array(small)
    grey = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(grey, 50, 140)
    result = []
    for contour in cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)[0]:
        x, y, b, t = cv2.boundingRect(contour)
        if b < small.width * 0.075 or b * t < small.width * small.height * 0.002:
            continue
        if cv2.contourArea(contour) < 0.86 * b * t:
            continue
        if any(
            abs(x - X) + abs(y - Y) + abs(b - B) + abs(t - T) < 9
            for X, Y, B, T in result
        ):
            continue
        result.append((x, y, b, t))
    boxes = []
    for x, y, b, t in sorted(result, key=lambda r: -r[2] * r[3])[:18]:
        crop = a[y : y + t, x : x + b]
        boxes.append(
            {
                "box": np.rint(
                    np.array([x, y, b, t]) * ([w / small.width, h / small.height] * 2)
                )
                .astype(int)
                .tolist(),
                "kind": "rectangle"
                if np.mean(crop.std(axis=(0, 1))) < 40
                else "framed region",
                "fill": color(np.median(crop.reshape(-1, 3), axis=0)),
            }
        )
    lines = cv2.HoughLinesP(
        edges, 1, np.pi / 180, 50, minLineLength=small.width * 0.22, maxLineGap=4
    )
    rules = []
    for x, y, X, Y in [] if lines is None else lines.reshape(-1, 4):
        if (
            abs(y - Y) <= 1
            and abs(x - X) > 0.22 * small.width
            and not any(abs(y - r[1]) < 4 for r in rules)
        ):
            rules.append([int(x), int(y), int(X)])
    return boxes, [
        [
            round(x * w / small.width),
            round(y * h / small.height),
            round(X * w / small.width),
        ]
        for x, y, X in rules[:15]
    ]


def ink(im, box):
    x, y, w, h = box
    a = np.asarray(im.crop((x, y, x + w, y + h)))
    ring = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(ring, axis=0)
    dist = np.linalg.norm(a.astype(float) - bg, axis=2)
    mask = dist > max(18, np.percentile(dist, 85) * 0.63)
    return color(np.median(a[mask], axis=0) if mask.any() else bg), color(bg), mask


@lru_cache(maxsize=12)
def face(filename):
    return ImageFont.truetype(str(FONTS / filename), 44)


def fonts(txt, mask):
    if len(txt) > 60 or not txt.isascii() or not mask.any():
        return []
    y, x = np.nonzero(mask)
    target = mask[y.min() : y.max() + 1, x.min() : x.max() + 1]
    height, width = target.shape
    results = []
    for name, pair in FACES.items():
        for bold, file in enumerate(pair):
            if not (FONTS / file).is_file():
                continue
            font = face(file)
            glyphs = font.getmask(txt, mode="L")
            W, H = glyphs.size
            if not W or not H:
                continue
            bitmap = np.array(glyphs, dtype=np.uint8).reshape(H, W)
            candidate = cv2.resize(bitmap, (width, height)) > 120
            iou = (candidate & target).sum() / max(1, (candidate | target).sum())
            fit = iou * min(width * H / (height * W), height * W / (width * H))
            results.append(
                {
                    "family": name,
                    "bold": bool(bold),
                    "fit": round(float(fit), 3),
                    "px": max(1, round(height * 44 / H)),
                }
            )
    return sorted(results, key=lambda r: -r["fit"])[:3]


def layout(rows, w, h):
    guides = []
    for side, k in [("left", 0), ("center", 0.5), ("right", 1)]:
        buckets = []
        for r in sorted(rows, key=lambda r: r["box"][0] + k * r["box"][2]):
            x = r["box"][0] + k * r["box"][2]
            if not buckets or x - buckets[-1][0][0] > 0.017 * w:
                buckets.append([])
            buckets[-1].append((x, r["id"]))
        for group in buckets:
            if len(group) >= 2:
                guides.append(
                    {
                        "side": side,
                        "x": round(np.mean([p[0] for p in group])),
                        "ids": [p[1] for p in group],
                    }
                )
    sizes = [r["box"][3] for r in rows]
    for r in rows:
        r["role"] = (
            "headline candidate"
            if r["box"][3] >= max(sizes) * 0.82
            else ("secondary" if r["box"][3] >= np.median(sizes) * 1.2 else "detail")
        )
    groups = []
    gaps = Counter()
    for r in sorted(rows, key=lambda r: r["box"][1]):
        y = r["box"][1]
        if not groups or y > groups[-1]["bottom"] + h * 0.012:
            if groups:
                gaps[round((y - groups[-1]["bottom"]) / 4) * 4] += 1
            groups.append({"top": y, "bottom": y, "ids": []})
        groups[-1]["bottom"] = max(groups[-1]["bottom"], y + r["box"][3])
        groups[-1]["ids"].append(r["id"])
    return {
        "guides": guides,
        "bands": groups,
        "repeated_gaps": [k for k, v in gaps.items() if v > 1],
    }


def reading_order(rows):
    lines = []
    for row in sorted(rows, key=lambda r: r["box"][1] + r["box"][3] / 2):
        _x, y, _w, h = row["box"]
        center = y + h / 2
        if not lines or abs(center - lines[-1][0]) > 0.48 * min(h, lines[-1][1]):
            lines.append((center, h, []))
        lines[-1][2].append(row)
    return [sorted(group, key=lambda r: r["box"][0]) for _, _, group in lines]


def texture_candidates(im, rows):
    """Locate textured areas after suppressing text. No semantic segmentation."""
    gray = np.array(im.convert("L").resize((480, 480)))
    valid = np.ones_like(gray, dtype=np.uint8)
    for r in rows:
        x, y, w, h = r["box"]
        valid[
            int(y * 480 / im.height) : int((y + h) * 480 / im.height) + 1,
            int(x * 480 / im.width) : int((x + w) * 480 / im.width) + 1,
        ] = 0
    high = cv2.absdiff(gray, cv2.GaussianBlur(gray, (9, 9), 2))
    energy = cv2.resize(high * valid, (16, 16), interpolation=cv2.INTER_AREA)
    count, _, stats, _ = cv2.connectedComponentsWithStats((energy >= 3).astype("uint8"))
    return [
        {
            "kind": "texture or photo candidate",
            "box": [
                round(x * im.width / 16),
                round(y * im.height / 16),
                round(w * im.width / 16),
                round(h * im.height / 16),
            ],
        }
        for x, y, w, h, area in stats[1:count]
        if area >= 8
    ]
