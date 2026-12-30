import json

import numpy as np
import pytest
from PIL import Image, ImageDraw

from rea_design import vision
from rea_design.inspect import inspect, read
from rea_design.measure import fonts, ink, layout, palette, regions
from rea_design.schema import validate


def row(text, box):
    x, y, w, h = box
    return {
        "text": text,
        "score": 0.94,
        "box": box,
        "polygon": [[x, y], [x + w, y], [x + w, y + h], [x, y + h]],
    }


def test_empty_and_alpha(tmp_path):
    p = tmp_path / "blank.png"
    Image.new("RGBA", (100, 100), (0, 0, 0, 0)).save(p)
    r = inspect(p, tmp_path / "a")
    assert not r["text"] and r["palette"] == ["#FFFFFF"]
    assert read(tmp_path / "a/design.json") is None


def test_shapes():
    im = Image.new("RGB", (1400, 1000), "black")
    ImageDraw.Draw(im).rectangle((200, 250, 900, 450), fill="red")
    boxes, rules = regions(im)
    assert any(
        np.max(np.abs(np.array(b["box"]) - [200, 250, 700, 200])) < 6 for b in boxes
    )
    assert rules and "#FF0000" in palette(im)
    fg, bg, _ = ink(im, [100, 200, 900, 300])
    assert (fg, bg) == ("#FF0000", "#000000")


def test_align():
    rows = [{"id": str(i), "box": [10, i * 40, 80, 20]} for i in range(3)]
    result = layout(rows, 300, 300)
    assert result["guides"][0]["x"] == 10
    assert 20 in result["repeated_gaps"]


def test_refine(monkeypatch):
    frag = row("NPR 3,", [20, 10, 40, 10])
    full = row("NPR 3,00,000", [20, 10, 70, 10])
    monkeypatch.setattr(vision, "detect", lambda *args: [full])
    assert vision.refine(Image.new("RGB", (100, 100)), [frag]) == [full]


def test_review(tmp_path, monkeypatch):
    path = tmp_path / "a.png"
    Image.new("RGB", (320, 200), "white").save(path)
    monkeypatch.setattr(
        vision,
        "detect",
        lambda *a: [row("bad", [10, 10, 50, 20]), row("stay", [10, 80, 50, 20])],
    )
    out = tmp_path / "out"
    report = inspect(path, out)
    patch = tmp_path / "patch.json"
    patch.write_text(
        json.dumps({"sha256": report["sha256"], "changes": {"t001": "<script> & 42"}})
    )
    inspect(path, out, patch)
    result = inspect(path, out)
    assert result["text"][0]["text"] == "<script> & 42"
    assert read(out / "review.json")["pending"] == ["t002"]
    assert read(out / "ocr.json")["rows"][0]["text"] == "bad"
    assert "<script>" not in (out / "report.html").read_text(encoding="utf8")
    validate(read(out / "design.json"))
    patch.write_text('{"sha256":"no"}')
    with pytest.raises(ValueError):
        inspect(path, out, patch)
    Image.new("RGB", (320, 200), "red").save(path)
    with pytest.raises(ValueError):
        inspect(path, out)


def test_font():
    im = Image.open("tests/fixtures/dev/sports-0/expected/preview.png").convert("RGB")
    _, _, m = ink(im, [137, 662, 450, 50])
    assert fonts("MIRA RAI", m)[0]["family"] == "Arial"
    assert not fonts("नमस्ते", m)


def test_pdf(tmp_path):
    p = tmp_path / "poster.pdf"
    im = Image.new("RGB", (100, 150), "white")
    im.save(p)
    assert vision.read_image(p)[0].size == (1200, 1800)
    im.save(p, save_all=True, append_images=[im])
    with pytest.raises(ValueError):
        vision.read_image(p)


def test_reading_order():
    from rea_design.measure import reading_order

    rows = [
        row("3rd", [310, 503, 71, 40]),
        row("1st", [50, 509, 65, 41]),
        row("42K", [20, 541, 143, 69]),
        row("2nd", [180, 507, 77, 36]),
    ]
    assert [[r["text"] for r in line] for line in reading_order(rows)] == [
        ["1st", "2nd", "3rd"],
        ["42K"],
    ]
