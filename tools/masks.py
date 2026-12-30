"""Save each layer's alpha coverage independently for later detector evaluation."""

import io
import json
from pathlib import Path

from PIL import Image
from resvg_py import svg_to_bytes

from rea_design.render import compile_svg


def main():
    for src in Path("tests/fixtures").glob("*/*/design.json"):
        doc = json.loads(src.read_text())
        out = src.parent / "masks"
        out.mkdir(exist_ok=True)
        for node in doc["nodes"]:
            svg, _, fonts = compile_svg({**doc, "nodes": [node]}, src.parent)
            png = svg_to_bytes(svg_string=svg, skip_system_fonts=True, font_files=fonts)
            alpha = Image.open(io.BytesIO(png)).getchannel("A")
            assert alpha.getbbox(), (src, node["id"])
            alpha.save(out / (node["id"] + ".png"))


if __name__ == "__main__":
    main()
