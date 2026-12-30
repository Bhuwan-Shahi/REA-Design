"""Render an agent-authored layer stack. No reference pixels are used."""

import json
import math
import re
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from PIL import ImageFont
from resvg_py import svg_to_bytes

from .create import asset
from .render import FONTS


def num(n):
    if not isinstance(n, (int, float)) or not math.isfinite(n) or abs(n) > 100000:
        raise ValueError("Invalid coordinate")
    return str(n)


def paint(v):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}|none", v):
        raise ValueError("Use a hex color or none")
    return v


def curve(d):
    if not re.fullmatch(r"[Mm][MmLlVvHhCcSsQqAaTtZz0-9., +\-]+", d):
        raise ValueError("Invalid vector")
    parse_path(d, RecordingPen())
    return d


def box(values):
    _x, _y, w, h = values
    if min(w, h) <= 0:
        raise ValueError("Empty area")
    return dict(zip(("x", "y", "width", "height"), map(num, values)))


def compose(style, brief, base, out):
    w, h = brief["canvas"]
    if not all(type(n) == int and 16 <= n <= 6000 for n in (w, h)) or w * h > 24000000:
        raise ValueError("Invalid dimensions")
    if "reference" in brief and style["sha256"] != brief["reference"]:
        raise ValueError("Wrong inspiration file")
    layers = brief["layers"]
    if not 1 <= len(layers) <= 600:
        raise ValueError("Expected 1–600 layers")
    svg = Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    defs = SubElement(svg, "defs")
    used = set()
    files = set()
    inputs = set()
    images = {}
    for i, v in enumerate(layers):
        kind = v["kind"]
        key = v.get("id", f"layer-{i}")
        if key in used or not re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", key):
            raise ValueError("Invalid or duplicate layer ID")
        used.add(key)
        opacity = v.get("opacity", 1)
        if not 0 <= opacity <= 1:
            raise ValueError("Invalid opacity")
        a = {"id": key, "opacity": num(opacity)}
        if "rotate" in v:
            angle, x, y = map(num, v["rotate"])
            a["transform"] = f"rotate({angle} {x} {y})"
        if "clip" in v:
            clip = SubElement(defs, "clipPath", id=f"_c{i}")
            SubElement(clip, "path", d=curve(v["clip"]))
            a["clip-path"] = f"url(#_c{i})"
        if kind == "image":
            name = brief["assets"][v["asset"]]
            inputs.add((base / name).resolve())
            token = (name, v.get("logo", False))
            if token not in images:
                images[token] = asset(base, name, not token[1])
            align = v.get("focus", "xMidYMid")
            if not re.fullmatch("x(Min|Mid|Max)Y(Min|Mid|Max)", align):
                raise ValueError("Bad focus")
            SubElement(
                svg,
                "image",
                **a,
                **box(v["box"]),
                href=images[token],
                preserveAspectRatio=align + (" meet" if token[1] else " slice"),
            )
            continue
        a["fill"] = paint(v.get("fill", "none"))
        if "gradient" in v:
            g = SubElement(
                defs,
                "linearGradient",
                id=f"_g{i}",
                **dict(
                    zip(("x1", "y1", "x2", "y2"), map(num, v.get("axis", [0, 0, 0, 1])))
                ),
            )
            for offset, c, alpha in v["gradient"]:
                SubElement(
                    g,
                    "stop",
                    offset=num(offset),
                    **{"stop-color": paint(c), "stop-opacity": num(alpha)},
                )
            a["fill"] = f"url(#_g{i})"
        if "stroke" in v:
            a["stroke"] = paint(v["stroke"])
            a["stroke-width"] = num(v.get("weight", 1))
            a["stroke-linejoin"] = "round"
        if kind == "rect":
            SubElement(svg, kind, **a, **box(v["box"]), rx=num(v.get("radius", 0)))
        elif kind == "circle":
            cx, cy, r = v["circle"]
            SubElement(svg, kind, **a, cx=num(cx), cy=num(cy), r=num(r))
        elif kind == "path":
            SubElement(svg, kind, **a, d=curve(v["d"]))
        elif kind == "text":
            value = v["text"].format_map(brief.get("copy", {}))
            face = v.get("font", "arialbd.ttf")
            if not re.fullmatch(r"[\w -]+\.ttf", face, re.IGNORECASE):
                raise ValueError("Use a local TTF filename")
            path = FONTS / face
            files.add(str(path))
            family, style_name = ImageFont.truetype(str(path), 40).getname()
            width = v.get("width", w)
            size = v["size"]
            track = v.get("tracking", 0)
            if (
                not value.strip()
                or not value.isprintable()
                or len(value) > 250
                or not 0 < size <= 5000
            ):
                raise ValueError("Invalid text")
            font = ImageFont.truetype(str(path), size)
            ratio = (width - max(0, len(value) - 1) * track) / max(
                font.getlength(value), 1
            )
            px = min(size, math.floor(size * ratio))
            if px < v.get("minSize", size * 0.55):
                raise ValueError(f"Shorten copy in {key}")
            anchor = v.get("align", "start")
            if anchor not in ("start", "middle", "end"):
                raise ValueError("Invalid text anchor")
            a.update(
                {
                    "font-size": num(px),
                    "font-family": family,
                    "text-anchor": anchor,
                    "letter-spacing": num(track),
                    "font-weight": "700" if "Bold" in style_name else "400",
                    "font-style": "italic" if "Italic" in style_name else "normal",
                }
            )
            SubElement(svg, "text", x=num(v["x"]), y=num(v["y"]), **a).text = value
        else:
            raise ValueError("Unknown layer kind " + kind)
    xml = tostring(svg, encoding="unicode")
    png = svg_to_bytes(svg_string=xml, skip_system_fonts=True, font_files=sorted(files))
    record = {
        "reference": style["sha256"],
        "concept": brief.get("concept", ""),
        "source_observation": style.get("visual_review"),
        "layers": len(layers),
        "fonts": sorted(Path(f).name for f in files),
    }
    out.mkdir(parents=True, exist_ok=True)
    outputs = {
        "post.svg": xml.encode(),
        "post.png": png,
        "direction.json": json.dumps(record, ensure_ascii=False, indent=2).encode(),
    }
    if any((out / p).resolve() in inputs or (out / p).is_symlink() for p in outputs):
        raise ValueError("Output conflicts with input")
    for p, data in outputs.items():
        (out / p).write_bytes(data)


def series(campaign, out):
    """Rerender independently art-directed scenes with shared campaign edits."""
    from html import escape
    from shutil import copyfile

    def read(p):
        return json.loads(p.read_text(encoding="utf-8-sig"))

    root = campaign.resolve().parent
    plan = read(campaign)
    cards = []
    names = set()
    for item in plan["posts"]:
        name = item["name"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name) or name.lower() in names:
            raise ValueError("Invalid or repeated post name")
        names.add(name.lower())
        dest = out / name
        if not dest.resolve().is_relative_to(out.resolve()):
            raise ValueError("Bad destination")
        scene = read(root / (name + ".json"))
        style = read(root / (name + ".style.json"))
        for key in ("copy", "assets"):
            scene[key] = {
                **scene.get(key, {}),
                **plan.get(key, {}),
                **item.get(key, {}),
            }
        compose(style, scene, root, dest)
        reference = ""
        if item.get("preview"):
            source = (root / item["preview"]).resolve()
            if not source.is_relative_to(root) or source.suffix.lower() not in (
                ".jpg",
                ".png",
            ):
                raise ValueError("Expected local reference")
            if source != (dest / "reference.jpg").resolve():
                copyfile(source, dest / "reference.jpg")
            reference = f'<img class="ref" src="{name}/reference.jpg" alt="Reference">'
        cards.append(f"""<section><div><small>INSPIRATION</small>{reference}<h2>{escape(item.get("title", name))}</h2>
        <p>{escape(scene.get("concept", ""))}</p><a href="{name}/post.png">Open PNG</a> &nbsp; <a href="{name}/post.svg">Editable SVG</a></div>
        <a href="{name}/post.png"><img src="{name}/post.png" alt="{name}"></a></section>""")
    if not cards:
        raise ValueError("No posts")
    html = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Art direction review</title>
    <style>body{background:#f6f3ed;color:#182532;font:17px/1.5 system-ui;max-width:950px;margin:auto;padding:32px}h1,h2{line-height:1.08;letter-spacing:-.045em}h1{font-size:clamp(32px,6vw,62px)}h2{font-size:34px}small{font-weight:bold;letter-spacing:.15em}section{display:grid;grid-template-columns:34fr 66fr;gap:6%;padding:40px 0;border-top:1px solid #888}img{width:100%;display:block}.ref{max-width:190px;max-height:225px;object-fit:contain;object-position:left top;margin:14px 0}a{color:#b2023b;font-weight:bold} @media(max-width:650px){section{display:block}section>a{display:block;margin-top:18px}}</style>"""
    (out / "index.html").write_text(
        html
        + "<small>REA DESIGN / CREATIVE REVIEW</small><h1>"
        + escape(plan["title"])
        + "</h1>"
        + "".join(cards),
        encoding="utf8",
    )
