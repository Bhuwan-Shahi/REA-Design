import json

import pytest
from PIL import Image

from rea_design.artboard import series
from rea_design.create import create


def fixture(root):
    style = root / "split.style.json"
    scene = root / "split.json"
    style.write_text(json.dumps({"sha256": "a", "direction": "split field"}))
    scene.write_text(
        json.dumps(
            {
                "reference": "a",
                "canvas": [600, 240],
                "copy": {"name": "RIDGE"},
                "layers": [
                    {"kind": "rect", "box": [0, 0, 600, 240], "fill": "#123456"},
                    {"kind": "circle", "circle": [510, 120, 62], "fill": "#FFFFFF"},
                    {
                        "kind": "text",
                        "text": "{name}",
                        "size": 68,
                        "x": 40,
                        "y": 136,
                        "width": 350,
                        "fill": "#ffffff",
                        "rotate": [-7, 40, 136],
                    },
                ],
            }
        )
    )
    return style, scene


def test_freeform(tmp_path):
    style, scene = fixture(tmp_path)
    create(style, scene, tmp_path)
    im = Image.open(tmp_path / "post.png")
    assert im.size == (600, 240)
    assert im.getpixel((510, 120))[:3] == (255, 255, 255)
    plan = tmp_path / "series.json"
    plan.write_text(
        json.dumps(
            {"posts": [{"name": "split"}], "title": "Proof", "copy": {"name": "A & B"}}
        )
    )
    series(plan, tmp_path)
    assert "A &amp; B" in (tmp_path / "split/post.svg").read_text()
    assert (tmp_path / "index.html").exists()


@pytest.mark.parametrize(
    "change",
    [
        {"reference": "other"},
        {"canvas": [500000, 300]},
        {"layers": []},
        {"layers": [{"kind": "script"}]},
        {"layers": [{"kind": "path", "d": "<script>"}]},
        {"layers": [{"kind": "circle", "id": "a", "circle": [5, 5, 3]}] * 2},
    ],
)
def test_invalid_art(tmp_path, change):
    style, scene = fixture(tmp_path)
    scene.write_text(json.dumps({**json.loads(scene.read_text()), **change}))
    with pytest.raises(ValueError):
        create(style, scene, tmp_path)
