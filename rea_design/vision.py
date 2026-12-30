import hashlib
import json
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageOps


def read_image(path):
    embedded = ""
    if path.suffix.lower() == ".pdf":
        import pypdfium2 as pdf

        with pdf.PdfDocument(path) as doc:
            if len(doc) != 1:
                raise ValueError("Supply a single poster page")
            page = doc[0]
            embedded = page.get_textpage().get_text_range()
            im = page.render(scale=1800 / max(page.get_size())).to_pil().copy()
    else:
        with Image.open(path, formats=["PNG", "JPEG", "WEBP"]) as src:
            if src.width * src.height > 24000000:
                raise ValueError("Image exceeds 24 megapixels")
            im = ImageOps.exif_transpose(src)
    rgba = im.convert("RGBA")
    return Image.alpha_composite(Image.new("RGBA", im.size, "white"), rgba).convert(
        "RGB"
    ), embedded


@lru_cache(maxsize=1)
def engine():
    from rapidocr import RapidOCR

    return RapidOCR(
        params={
            "EngineConfig.onnxruntime.intra_op_num_threads": 4,
            "EngineConfig.onnxruntime.inter_op_num_threads": 1,
            "Global.log_level": "error",
        }
    )


def overlap(a, b):
    x, y, w, h = a
    X, Y, W, H = b
    inter = max(0, min(x + w, X + W) - max(x, X)) * max(
        0, min(y + h, Y + H) - max(y, Y)
    )
    return inter / min(w * h, W * H)


def merge(rows):
    out = []
    for r in sorted(rows, key=lambda r: -r["score"]):
        if not any(overlap(r["box"], b["box"]) > 0.68 for b in out):
            out.append(r)
    return sorted(out, key=lambda r: (r["box"][1], r["box"][0]))


def detect(im, full_only=False):
    w, h = im.size
    if max(np.std(np.asarray(im.resize((96, 96))), axis=(0, 1))) < 1:
        return []
    rows = []

    def scan(tile, x, y, scale):
        W, H = tile.size
        img = tile.resize((max(1, int(W * scale)), max(1, int(H * scale))))
        result = engine()(cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR))
        if result.boxes is None:
            return
        for poly, txt, s in zip(result.boxes, result.txts, result.scores):
            pts = (
                np.rint(poly / [img.width / W, img.height / H] + [x, y])
                .astype(int)
                .clip([0, 0], [w, h])
            )
            a, b = pts.min(axis=0).tolist()
            c, d = pts.max(axis=0).tolist()
            if c > a and d > b and txt.strip():
                rows.append(
                    {
                        "text": txt.strip(),
                        "score": round(float(s), 4),
                        "box": [a, b, c - a, d - b],
                        "polygon": pts.tolist(),
                    }
                )

    scan(im, 0, 0, min(1, 1800 / max(w, h)))
    if full_only:
        return merge(rows)
    for x in [0, int(0.4 * w)]:
        for y in [0, int(0.4 * h)]:
            tile = im.crop(
                (x, y, min(w, x + int(0.6 * w) + 1), min(h, y + int(0.6 * h) + 1))
            )
            scan(tile, x, y, min(2, 1350 / max(tile.size)))
    return merge(rows)


def refine(im, rows):
    w, h = im.size

    def clipped(r):
        x, y, b, t = r["box"]
        return any(
            abs(a - limit) < max(4, dim * 0.009)
            for a, limit, dim in [
                (x, 0.4 * w, w),
                (y, 0.4 * h, h),
                (x + b, 0.6 * w, w),
                (y + t, 0.6 * h, h),
            ]
        )

    if not any(clipped(r) for r in rows):
        return rows
    full = detect(im, True)
    extras = [
        r
        for r in rows
        if not clipped(r) and not any(overlap(r["box"], q["box"]) > 0.62 for q in full)
    ]
    return merge(full + extras)


def analyze_input(path, out):
    key = hashlib.sha256(path.read_bytes()).hexdigest()
    im, embedded = read_image(path)
    cache = out / "ocr.json"
    if cache.is_file():
        old = json.loads(cache.read_text(encoding="utf8"))
        if old.get("sha256") != key:
            raise ValueError("Use a separate folder for each source")
        if old.get("version") == 2:
            return im, old
    out.mkdir(parents=True, exist_ok=True)
    raw = old["rows"] if cache.is_file() and old.get("version") == 1 else detect(im)
    data = {"sha256": key, "version": 2, "embedded": embedded, "rows": refine(im, raw)}
    cache.write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")
    return im, data
