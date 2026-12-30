"""Local visual measurements and review evidence. No external inference."""

import math
import os
import re
from functools import lru_cache
from html import escape
from pathlib import Path

import cv2
import numpy as np
from PIL import ImageFont

from .measure import ink
from .render import FONTS


@lru_cache(maxsize=2)
def inventory(directory):
    found = []
    for file in sorted(Path(directory).glob("*.ttf")):
        try:
            font = ImageFont.truetype(str(file), 32)
            family, style = font.getname()
            if any(
                k in family.lower()
                for k in ("symbol", "ding", "emoji", "icons", "marlett", "webdings")
            ):
                continue
            if not (font.getlength("W") and font.getlength("a")):
                continue
            found.append((file, family, style))
        except (OSError, ValueError):
            continue
    return found


@lru_cache(maxsize=320)
def getface(file):
    return ImageFont.truetype(str(file), 32)


def rank(text, mask):
    if not text.isascii() or not mask.any() or len(text) > 55:
        return []
    ys, xs = np.nonzero(mask)
    target = mask[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    h, w = target.shape
    width = min(520, max(8, round(w / h * 48)))
    target = (
        cv2.resize(target.astype("uint8"), (width, 48), interpolation=cv2.INTER_NEAREST)
        > 0
    )
    ranks = []
    for file, family, style in inventory(FONTS):
        font = getface(file)
        l, t, r, b = font.getbbox(text)
        if b <= t or r <= l:
            continue
        ratio = (r - l) * h / (w * (b - t))
        if not 0.58 < ratio < 1.65:
            continue
        glyph = font.getmask(text, mode="L")
        W, H = glyph.size
        if W * H == 0:
            continue
        buf = np.frombuffer(bytes(glyph), dtype=np.uint8).reshape(H, W)
        test = cv2.resize(buf, (width, 48)) > 115
        fit = (
            (test & target).sum()
            / max(1, (test | target).sum())
            * math.exp(-abs(math.log(ratio)) * 0.65)
        )
        ranks.append(
            {
                "face": family + " " + style,
                "fit": round(float(fit), 3),
                "size": round(h * 32 / H),
            }
        )
    return sorted(ranks, key=lambda r: -r["fit"])[:3]


@lru_cache(maxsize=1)
def nep_api(folder):
    import tesserocr as tr

    return tr.PyTessBaseAPI(path=folder, lang="nep", psm=tr.PSM.SPARSE_TEXT)


def nepali(im):
    folder = os.environ.get("REA_TESSDATA")
    if not folder:
        return {"status": "disabled", "words": []}
    import tesserocr as tr

    api = nep_api(folder)
    api.ClearAdaptiveClassifier()
    api.SetImage(im)
    api.Recognize()
    words = []
    it = api.GetIterator()
    if it:
        for item in tr.iterate_level(it, tr.RIL.WORD):
            level = tr.RIL.WORD
            try:
                text = (item.GetUTF8Text(level) or "").strip()
            except RuntimeError:
                continue
            score = item.Confidence(level)
            if (
                not re.fullmatch("[ऀ-ॣ]+", text)
                or len(re.findall("[अ-ह]", text)) < 2
                or score < 40
            ):
                continue
            x, y, X, Y = item.BoundingBox(level)
            words.append(
                {
                    "text": text,
                    "box": [x, y, X - x, Y - y],
                    "score": round(score / 100, 2),
                }
            )
    return {"status": "unverified", "words": words}


def effects(im):
    a = np.asarray(im.convert("L").resize((192, 192)), dtype=float)
    r = a.mean(axis=1)
    corners = np.concatenate((a[:32, :32], a[-32:, :32], a[:32, -32:], a[-32:, -32:]))
    detail = np.abs(a - cv2.GaussianBlur(a, (5, 5), 1.2))
    top, bottom = r[:36].mean(), r[-36:].mean()
    signals = []
    if abs(top - bottom) > 32:
        signals.append("Darker lower third" if bottom < top else "Darker upper third")
    if a[60:132, 60:132].mean() - corners.mean() > 30:
        signals.append("Dark corners around a bright center")
    if np.mean(detail > 18) > 0.09:
        signals.append("Strong fine texture or edges")
    return {
        "top": round(top),
        "bottom": round(bottom),
        "edge_fraction": round(float(np.mean(detail > 18)), 3),
        "signals": signals,
    }


def study(im, report, review):
    _w, _h = im.size
    rows = report["text"]
    heads = sorted(
        rows, key=lambda r: r["box"][2] * r["box"][3] * r["score"], reverse=True
    )[:3]
    for row in heads:
        _, _, mask = ink(im, row["box"])
        row["display_matches"] = rank(row["text"], mask)
        x, y, b, t = row["box"]
        pts = row["polygon"]
        row["angle"] = round(
            math.degrees(math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0])), 1
        )
        a = np.asarray(im.crop((x, y, x + b, y + t)))[mask]
        if len(a) > 10:
            # Color variation within estimated glyphs can also come from photo bleed.
            lo, hi = np.percentile(a, [20, 80], axis=0)
            if np.linalg.norm(hi - lo) > 100:
                row["flags"].append("mixed fills or background interference")
    a = np.array(im.convert("L").resize((150, 180)))
    spaces = {}
    for key, x, y in [
        ("upper left", 0, 0),
        ("upper right", 75, 0),
        ("lower left", 0, 110),
        ("lower right", 75, 110),
    ]:
        tile = a[y : y + 70, x : x + 75]
        spaces[key] = round(float((cv2.Canny(tile, 45, 100) > 0).mean()), 3)
    anchors = [g for g in report["layout"]["guides"] if len(g["ids"]) >= 3]
    angle = next((r["angle"] for r in heads if 6 < abs(r["angle"]) < 40), 0)
    strategy = "diagonal" if angle else "editorial" if len(anchors) >= 4 else "hero"
    if review:
        if review.get("sha256") != report["sha256"]:
            raise ValueError("Review belongs to a different poster")
        if (
            not isinstance(review.get("direction"), str)
            or not review["direction"].strip()
        ):
            raise ValueError("Unknown direction")
        strategy = review["direction"]
    return {
        "sha256": report["sha256"],
        "direction": strategy,
        "rotation": angle,
        "display_ids": [r["id"] for r in heads],
        "font_pool": len(inventory(FONTS)),
        "effects": effects(im),
        "edge_density": spaces,
        "quiet_corner": min(spaces, key=spaces.get),
        "aligned_groups": len(anchors),
        "nepali": nepali(im),
        "visual_review": review,
        "guidance": {
            "hero": "Give the photo one focal point. Place the title in negative space.",
            "diagonal": "Align the headline with the motion. Keep the logo and details level.",
            "editorial": "Organize facts along shared column edges. Separate the title from the data.",
        }.get(
            strategy,
            review.get("transfer", "Review subject placement.") if review else "",
        ),
    }


def panel(report):
    s = report["style"]
    review = s["visual_review"] or {}
    signals = " · ".join(s["effects"]["signals"]) or "No strong tonal pattern"
    words = ", ".join(r["text"] for r in s["nepali"]["words"]) or "None confirmed"
    notes = "".join(
        "<p><b>" + key.title() + "</b> " + escape(str(review[key])) + "</p>"
        for key in ("observation", "transfer", "replace", "script")
        if review.get(key)
    )
    matches = []
    for r in report["text"]:
        if r.get("display_matches"):
            matches.append(
                r["id"]
                + " — "
                + ", ".join(
                    f"{m['face']} ({m['fit']:.2f})" for m in r["display_matches"]
                )
            )
    return f"""<section style="background:#e4ebe2;padding:18px;margin:18px 0">
    <small>ART DIRECTION · {escape(s["direction"].upper())}</small><h2>{escape(s["guidance"])}</h2>{notes}
    <p>{signals}. Least edge detail in the {s["quiet_corner"]}. {s["aligned_groups"]} repeated alignments.</p>
    <p>Nepali OCR candidates · {escape(words)} · {s["nepali"]["status"]}</p>
    <details><summary>Display type estimates · {s["font_pool"]} local faces indexed</summary>{"<br>".join(escape(m) for m in matches)}</details></section>"""
