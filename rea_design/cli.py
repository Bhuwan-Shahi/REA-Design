import argparse
import json
from pathlib import Path

from .render import FONTS, render


def doctor():
    import importlib

    results = {}
    for mod in [
        "PIL",
        "fontTools",
        "resvg_py",
        "cv2",
        "numpy",
        "rapidocr",
        "onnxruntime",
    ]:
        try:
            importlib.import_module(mod)
            results[mod] = "available"
        except (ImportError, OSError) as exc:
            results[mod] = str(exc)
    results["Arial"] = all((FONTS / f).exists() for f in ["arial.ttf", "arialbd.ttf"])
    print(json.dumps(results, indent=2))


def main():
    parser = argparse.ArgumentParser(prog="rea-design")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor")
    run = sub.add_parser("render")
    run.add_argument("source", type=Path)
    run.add_argument("-o", "--out", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "doctor":
        return doctor()
    try:
        print(
            json.dumps(
                {"out": str(args.out), "warnings": render(args.source, args.out)}
            )
        )
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
