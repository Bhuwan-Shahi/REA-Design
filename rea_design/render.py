import base64
import io
import json
import os
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from PIL import Image, ImageFont, ImageOps
from resvg_py import svg_to_bytes

from .schema import validate

FONTS = Path(os.environ.get("REA_FONT_DIR", "C:/Windows/Fonts"))
FACES = {
    "Arial": ("arial.ttf", "arialbd.ttf"),
    "Georgia": ("georgia.ttf", "georgiab.ttf"),
    "Verdana": ("verdana.ttf", "verdanab.ttf"),
}


def image_uri(root, src):
    if ":" in src or Path(src).anchor:
        raise ValueError("Expected local relative image path")
    path = (root / src).resolve()
    if Path(src).anchor or not path.is_relative_to(root.resolve()):
        raise ValueError("Asset outside design folder")
    with Image.open(path, formats=["PNG", "JPEG"]) as im:
        if im.width * im.height > 24000000:
            raise ValueError("Asset exceeds 24 megapixels")
        buf = io.BytesIO()
        ImageOps.exif_transpose(im).convert("RGBA").save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def compile_svg(doc, root):
    validate(doc)
    w, h = (doc["canvas"][k] for k in ("width", "height"))
    svg = Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width=str(w),
        height=str(h),
        viewBox=f"0 0 {w} {h}",
    )
    defs = SubElement(svg, "defs")
    warnings, files = [], set()
    for n in doc["nodes"]:
        name, kind = n["id"], n["kind"]
        x, y, width, height = n["box"]
        attrs = {"id": name, "opacity": str(n.get("opacity", 1))}
        if not n.get("visible", True):
            attrs["display"] = "none"
        if x < 0 or y < 0 or x + width > w or y + height > h:
            warnings.append(name + " outside canvas")
        box = {"x": str(x), "y": str(y), "width": str(width), "height": str(height)}
        if kind == "image":
            clip = SubElement(defs, "clipPath", id="_clip_" + name)
            SubElement(clip, "rect", **box, rx=str(n.get("radius", 0)))
            attrs["clip-path"] = "url(#_clip_" + name + ")"
            SubElement(
                svg,
                "image",
                **attrs,
                **box,
                href=image_uri(root, n["src"]),
                preserveAspectRatio="xMidYMid slice",
            )
            continue
        attrs["fill"] = n["fill"]
        if kind == "rect":
            if "end" in n:
                g = SubElement(
                    defs, "linearGradient", id="_grad_" + name, x2="0%", y2="100%"
                )
                for offset, field in [("0%", "fill"), ("100%", "end")]:
                    SubElement(g, "stop", offset=offset, **{"stop-color": n[field]})
                attrs["fill"] = "url(#_grad_" + name + ")"
            SubElement(svg, "rect", **attrs, **box, rx=str(n.get("radius", 0)))
        elif kind == "path":
            try:
                parse_path(n["d"], RecordingPen())
            except Exception as exc:
                raise ValueError("Invalid path " + name) from exc
            SubElement(svg, "path", **attrs, d=n["d"])
        else:
            family, bold = n["family"], n.get("bold", False)
            if family not in FACES or not (FONTS / FACES[family][bold]).exists():
                warnings.append(name + " missing font " + family + ", using Arial")
                family = "Arial"
            path = FONTS / FACES[family][bold]
            files.add(str(path))
            size, tracking = n["fontPx"], n.get("trackingPx", 0)
            font = ImageFont.truetype(str(path), size)
            text = n["text"]
            left, top, right, bottom = font.getbbox(text, anchor="ls")
            baseline = n["baseline"]
            if (
                right - left + tracking * (len(text) - 1) > width
                or baseline + top < y
                or baseline + bottom > y + height
            ):
                warnings.append(name + " text overflow")
            attrs.update(
                {
                    "font-family": family,
                    "font-size": str(size),
                    "font-weight": "700" if bold else "400",
                    "letter-spacing": str(tracking),
                    "xml:space": "preserve",
                }
            )
            SubElement(svg, "text", **attrs, x=str(x), y=str(baseline)).text = text
    return tostring(svg, encoding="unicode"), warnings, sorted(files)


def render(source, out):
    doc = json.loads(source.read_text(encoding="utf-8-sig"))
    svg, warnings, fonts = compile_svg(doc, source.parent)
    png = svg_to_bytes(svg_string=svg, skip_system_fonts=True, font_files=fonts)
    outputs = {
        "editable.svg": svg.encode(),
        "preview.png": png,
        "report.json": json.dumps(
            {"warnings": warnings, "layers": len(doc["nodes"])}, indent=2
        ).encode(),
    }
    out.mkdir(parents=True, exist_ok=True)
    for name in outputs:
        dest = out / name
        if (
            dest.is_symlink()
            or dest.resolve() == source.resolve()
            or any(
                (source.parent / n["src"]).resolve() == dest.resolve()
                for n in doc["nodes"]
                if "src" in n
            )
        ):
            raise ValueError("Output collides with input")
    for name, data in outputs.items():
        (out / name).write_bytes(data)
    return warnings
