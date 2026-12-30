import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from PIL import Image, ImageChops

from rea_design.render import compile_svg, render
from rea_design.schema import schema

fixtures = Path(__file__).parent / "fixtures"
race = fixtures / "dev/sports-0"
cases = sorted(fixtures.glob("*/*/design.json"))


def load(src):
    return json.loads(src.read_text())


def test_inventory():
    Draft202012Validator.check_schema(schema)
    assert len(cases) == 12
    assert sum("holdout" in p.parts for p in cases) == 4


@pytest.mark.parametrize("src", cases, ids=[p.parent.name for p in cases])
def test_baseline(src, tmp_path):
    assert render(src, tmp_path) == []
    for key in ["preview.png", "editable.svg"]:
        assert (tmp_path / key).read_bytes() == (
            src.parent / "expected" / key
        ).read_bytes()
    root = ET.parse(tmp_path / "editable.svg")
    nodes = load(src)["nodes"]
    assert [e.get("id") for e in root.getroot() if e.get("id")] == [
        n["id"] for n in nodes
    ]
    for im in root.findall(".//{*}image"):
        assert im.get("href").startswith("data:image/png;base64,")
        assert int(im.get("height")) < 1000


@pytest.mark.parametrize(
    "name,change",
    [
        ("winner", {"text": "AVA SEN"}),
        ("headline", {"text": "FINAL TIMES"}),
        ("accent", {"fill": "#FF7722"}),
        ("photo", {"src": "other.jpg"}),
        ("photo", {"visible": False}),
    ],
)
def test_edit(tmp_path, name, change):
    doc = load(race / "design.json")
    layer = next(n for n in doc["nodes"] if n["id"] == name)
    layer.update(change)
    shutil.copy(race / "trail.jpg", tmp_path)
    shutil.copy(fixtures / "dev/photo-1/trail.jpg", tmp_path / "other.jpg")
    src = tmp_path / "design.json"
    src.write_text(json.dumps(doc))
    assert not render(src, tmp_path)
    old = Image.open(race / "expected/preview.png").convert("RGB")
    new = Image.open(tmp_path / "preview.png").convert("RGB")
    diff = ImageChops.difference(old, new).getbbox()
    x, y, w, h = layer["box"]
    assert (
        diff and diff[0] >= x and diff[1] >= y and diff[2] <= x + w and diff[3] <= y + h
    )
    if change.get("visible") == False:
        assert new.getpixel((400, 400)) == new.getpixel((10, 400))


@pytest.mark.parametrize(
    "change",
    [
        {"src": "../outside.jpg"},
        {"src": "https://example.org/x.jpg"},
        {"src": "trail.svg"},
        {"id": "winner"},
        {"opacity": 2},
        {"box": [0, 0, -1, 100]},
        {"onload": "x"},
    ],
)
def test_invalid(change):
    doc = load(race / "design.json")
    next(n for n in doc["nodes"] if n["id"] == "photo").update(change)
    with pytest.raises(ValueError):
        compile_svg(doc, race)


def test_warnings_and_escape():
    doc = load(race / "design.json")
    n = next(n for n in doc["nodes"] if n["id"] == "winner")
    n.update(text="<A&B>" * 12, family="Missing")
    svg, warnings, _ = compile_svg(doc, race)
    assert "&lt;A&amp;B&gt;" in svg
    assert any("missing font" in w for w in warnings)
    assert "winner text overflow" in warnings


def test_source_protection(tmp_path):
    doc = load(race / "design.json")
    next(n for n in doc["nodes"] if n["id"] == "photo")["src"] = "preview.png"
    src = tmp_path / "design.json"
    src.write_text(json.dumps(doc))
    shutil.copy(race / "expected/preview.png", tmp_path)
    with pytest.raises(ValueError, match="collides"):
        render(src, tmp_path)


def test_offline_browser(tmp_path):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(offline=True, viewport={"width": 800, "height": 1000})
        path = tmp_path / "standalone.svg"
        shutil.copy(race / "expected/editable.svg", path)
        page.goto(path.as_uri())
        assert page.locator("#winner").text_content() == "MIRA RAI"
        assert page.locator("#headline").bounding_box()["width"] > 500
        page.screenshot(path=tmp_path / "browser.png")
        im = Image.open(tmp_path / "browser.png").convert("RGB")
        assert len(im.crop((50, 250, 750, 500)).getcolors(1000000)) > 500
        browser.close()
