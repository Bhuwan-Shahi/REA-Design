"""Compose a new 4:5 graphic from a reviewed direction and a separate brand brief."""

import base64
import io
import json
import re
from xml.etree.ElementTree import Element, SubElement, tostring

from PIL import Image, ImageFont, ImageOps
from resvg_py import svg_to_bytes

from .render import FONTS


def asset(base, name, photo=False):
    src = (base / name).resolve()
    if not src.is_relative_to(base.resolve()):
        raise ValueError("Keep assets inside the brief folder")
    with Image.open(src, formats=["JPEG", "PNG"]) as im:
        if im.width * im.height > 40000000:
            raise ValueError("Asset too large")
        im = ImageOps.exif_transpose(im)
        im.thumbnail((2160, 2700))
        buf = io.BytesIO()
        im.convert("RGB" if photo else "RGBA").save(
            buf, format="JPEG" if photo else "PNG", quality=96
        )
        return (
            "data:image/"
            + ("jpeg" if photo else "png")
            + ";base64,"
            + base64.b64encode(buf.getvalue()).decode()
        )


def create(style_file, brief_file, out):
    style = json.loads(style_file.read_text(encoding="utf-8-sig"))
    brief = json.loads(brief_file.read_text(encoding="utf-8-sig"))
    if "layers" in brief:
        from .artboard import compose

        return compose(style, brief, brief_file.parent, out)
    mode = brief.get("direction", style["direction"])
    if mode not in ("diagonal", "hero", "editorial"):
        raise ValueError("Invalid direction")
    accent = brief["accent"]
    if not re.fullmatch("#[a-fA-F0-9]{6}", accent):
        raise ValueError("Expected hex accent")
    photo = asset(brief_file.parent, brief["photo"], True)
    logo = asset(brief_file.parent, brief["logo"])
    svg = Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        width="1080",
        height="1350",
        viewBox="0 0 1080 1350",
    )
    defs = SubElement(svg, "defs")
    for label, values in [
        ("shade", [(0, 0.44), (0.45, 0.02), (0.67, 0.02), (1, 0.95)]),
        ("veil", [(0, 0.58), (1, 0.01)]),
    ]:
        g = SubElement(
            defs,
            "linearGradient",
            id=label,
            x2="0" if label == "shade" else "1",
            y2="1" if label == "shade" else "0",
        )
        for offset, alpha in values:
            SubElement(
                g,
                "stop",
                offset=str(offset),
                **{"stop-opacity": str(alpha), "stop-color": "#051328"},
            )

    def rect(id, x, y, w, h, fill):
        SubElement(
            svg,
            "rect",
            id=id,
            x=str(x),
            y=str(y),
            width=str(w),
            height=str(h),
            fill=fill,
        )

    def text(
        parent, id, value, x, y, size, width, fill="#FFFFFF", display=False, tracking=0
    ):
        if not value.strip() or len(value) > 100:
            raise ValueError("Invalid copy for " + id)
        file = "impact.ttf" if display else "arialbd.ttf"
        face = ImageFont.truetype(str(FONTS / file), size)
        usable = width - (len(value) - 1) * tracking
        px = min(size, int(size * usable / max(1, face.getlength(value))))
        if px < size * 0.6:
            raise ValueError("Shorten " + id + " for legibility")
        SubElement(
            parent,
            "text",
            id=id,
            x=str(x),
            y=str(y),
            fill=fill,
            **{
                "font-family": "Impact" if display else "Arial",
                "font-size": str(px),
                "font-weight": "400" if display else "700",
                "letter-spacing": str(tracking),
            },
        ).text = value

    align = brief.get("focus", "xMidYMid")
    if not re.fullmatch(r"x(Min|Mid|Max)Y(Min|Mid|Max)", align):
        raise ValueError("Invalid focus")
    SubElement(
        svg,
        "image",
        id="hero",
        href=photo,
        width="1080",
        height="1350",
        preserveAspectRatio=align + " slice",
    )
    rect("shadeLayer", 0, 0, 1080, 1350, "url(#shade)")
    if mode == "editorial":
        rect("veilLayer", 0, 0, 1080, 1350, "url(#veil)")
    SubElement(
        svg,
        "image",
        id="brand",
        href=logo,
        x="877",
        y="44",
        width="140",
        height="190",
        preserveAspectRatio="xMidYMid meet",
    )
    text(svg, "eyebrow", brief["brand"], 56, 78, 26, 760, tracking=4)
    rect("signal", 56, 102, 78, 8, accent)
    title = brief["title"]
    if not isinstance(title, list) or len(title) != 2:
        raise ValueError("Supply two headline lines")
    rotation = style.get("rotation", 0)
    if mode == "diagonal":
        angle = brief.get("angle", rotation if -16 <= rotation <= -7 else -12)
        if not -16 <= angle <= -6:
            raise ValueError("Use a rising angle between -16 and -6")
        group = SubElement(
            svg, "g", id="title", transform=f"translate(70 365) rotate({angle})"
        )
        text(group, "first", title[0], 0, 0, 186, 650, display=True)
        text(
            group,
            "second",
            title[1],
            0,
            157,
            168,
            706,
            brief.get("highlight", "#FFEA47"),
            True,
        )
    elif mode == "hero":
        group = SubElement(svg, "g", id="title")

        text(group, "first", title[0], 53, 866, 142, 940, display=True)
        text(
            group,
            "second",
            title[1],
            53,
            1036,
            192,
            960,
            brief.get("highlight", "#FFEA47"),
            True,
        )
    else:
        SubElement(
            svg,
            "path",
            id="ridge",
            d="M0 164 L538 318 L538 604 L0 800 Z",
            fill="#051D3B",
            opacity=".84",
        )
        SubElement(
            svg, "path", id="trail", d="M0 780 L538 584 L538 611 L0 807 Z", fill=accent
        )
        text(svg, "first", title[0], 49, 435, 110, 450, display=True)
        text(
            svg,
            "second",
            title[1],
            46,
            562,
            148,
            460,
            brief.get("highlight", "#FFEA47"),
            True,
        )
    text(svg, "location", brief["location"], 56, 1145, 30, 950, tracking=2)
    rect("line", 56, 1175, 968, 2, "#FFFFFF")
    text(svg, "details", brief["details"], 56, 1267, 56, 572, display=True)
    rect("action", 664, 1207, 360, 88, accent)
    text(svg, "link", brief["link"], 688, 1263, 31, 310)
    for node in svg.iter():
        if node.get("fill") and not re.fullmatch(
            r"#[0-9a-fA-F]{6}|url\(#(shade|veil)\)", node.get("fill")
        ):
            raise ValueError("Invalid fill")
    xml = tostring(svg, encoding="unicode")
    png = svg_to_bytes(
        svg_string=xml,
        skip_system_fonts=True,
        font_files=[str(FONTS / name) for name in ["impact.ttf", "arialbd.ttf"]],
    )
    out.mkdir(parents=True, exist_ok=True)
    (out / "post.svg").write_text(xml, encoding="utf8")
    (out / "post.png").write_bytes(png)
    (out / "direction.json").write_text(
        json.dumps(
            {"reference": style["sha256"], "mode": mode, "brief": brief}, indent=2
        ),
        encoding="utf8",
    )
