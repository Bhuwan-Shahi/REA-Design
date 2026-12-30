import json
from pathlib import Path

import pytest
from PIL import Image, ImageChops

from rea_design.render import render

cases = sorted((Path(__file__).parent / "fixtures").glob("*/*/design.json"))


@pytest.mark.parametrize("src", cases, ids=[s.parent.name for s in cases])
def test_layer_pixels(src, tmp_path):
    doc = json.loads(src.read_text())
    baseline = Image.open(src.parent / "expected/preview.png").convert("RGB")
    for node in doc["nodes"]:
        mask = Image.open(src.parent / "masks" / (node["id"] + ".png"))
        assert mask.getbbox() and mask.size == baseline.size
        if node["kind"] != "text":
            continue
        # Remove each live text element and require a visible change within its own box.
        x, y, w, h = node["box"]
        box = (x, y, x + w, y + h)
        doc_without = {
            **doc,
            "nodes": [n for n in doc["nodes"] if n != node and n["kind"] != "image"],
        }
        # Keep the photos in place when measuring text over a photograph.
        if any(n["kind"] == "image" for n in doc["nodes"]):
            import shutil

            shutil.copy(src.parent / "trail.jpg", tmp_path)
            doc_without["nodes"] = [n for n in doc["nodes"] if n != node]
        path = tmp_path / "without.json"
        path.write_text(json.dumps(doc_without))
        render(path, tmp_path)
        after = Image.open(tmp_path / "preview.png").convert("RGB")
        assert ImageChops.difference(baseline, after).crop(box).getbbox(), node["id"]


def test_ocr_probe():
    import cv2
    from rapidocr import RapidOCR

    src = Path(__file__).parent / "fixtures/dev/sports-0/expected/preview.png"
    result = RapidOCR()(cv2.imread(str(src))[80:227])
    assert "".join(result.txts).replace(" ", "") == "RACERESULTS"
