import json
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFont

from rea_design.create import create
from rea_design.intelligence import effects, inventory, rank, study
from rea_design.render import FONTS


def test_pool():
    assert len(inventory(FONTS)) > 6
    im = Image.new("L", (500, 90))
    ImageDraw.Draw(im).text(
        (2, 0),
        "RACE DAY",
        fill=255,
        font=ImageFont.truetype(str(FONTS / "impact.ttf"), 56),
    )
    assert "Impact" in rank("RACE DAY", np.array(im) > 120)[0]["face"]
    assert not rank("दौड", np.array(im) > 120)


def test_measure():
    im = Image.new("RGB", (200, 300), "white")
    ImageDraw.Draw(im).rectangle((0, 200, 200, 300), fill="black")
    assert "Darker lower third" in effects(im)["signals"]
    with pytest.raises(ValueError):
        study(
            im, {"sha256": "a", "text": [], "layout": {"guides": []}}, {"sha256": "b"}
        )


@pytest.mark.parametrize("direction", ["editorial", "hero", "diagonal"])
def test_create(tmp_path, direction):
    style = tmp_path / "style.json"
    style.write_text(
        json.dumps({"direction": direction, "sha256": "hash", "text": "SOURCE COPY"})
    )
    Image.new("RGB", (450, 600), "#156395").save(tmp_path / "photo.png")
    Image.new("RGBA", (110, 140), "red").save(tmp_path / "logo.png")
    brief = {
        "brand": "TRAIL SERIES",
        "title": ["ONE", "MORE"],
        "accent": "#CC1144",
        "location": "POKHARA",
        "link": "Race & run",
        "details": "5 KM",
        "photo": "photo.png",
        "logo": "logo.png",
    }
    file = tmp_path / "brief.json"
    file.write_text(json.dumps(brief))
    create(style, file, tmp_path)
    svg = (tmp_path / "post.svg").read_text(encoding="utf8")
    assert "SOURCE COPY" not in svg and "Race &amp; run" in svg
    assert len(ET.fromstring(svg).findall(".//{*}image")) == 2
    assert Image.open(tmp_path / "post.png").size == (1080, 1350)
    for patch in [
        {"title": ["hi"]},
        {"photo": "../other.jpg"},
        {"accent": "red"},
        {"link": "TEST" * 24},
    ]:
        file.write_text(json.dumps({**brief, **patch}))
        with pytest.raises(ValueError):
            create(style, file, tmp_path)
