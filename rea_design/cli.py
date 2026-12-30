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
        "pypdfium2",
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
    series = sub.add_parser("series")
    series.add_argument("campaign", type=Path)
    series.add_argument("-o", "--out", type=Path, required=True)
    make = sub.add_parser("create")
    make.add_argument("style", type=Path)
    make.add_argument("brief", type=Path)
    make.add_argument("-o", "--out", required=True, type=Path)
    scan = sub.add_parser("inspect")
    scan.add_argument("source", type=Path)
    scan.add_argument("-o", "--out", type=Path, required=True)
    scan.add_argument("--apply", type=Path)
    scan.add_argument("--visual", type=Path)
    run = sub.add_parser("render")
    run.add_argument("source", type=Path)
    run.add_argument("-o", "--out", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "doctor":
        return doctor()
    if args.action == "series":
        from .artboard import series

        try:
            series(args.campaign, args.out)
        except (OSError, ValueError, KeyError) as exc:
            parser.error(str(exc))
        return
    if args.action == "create":
        from .create import create

        try:
            create(args.style, args.brief, args.out)
        except (OSError, ValueError, KeyError) as exc:
            parser.error(str(exc))
        return
    if args.action == "inspect":
        from .inspect import inspect

        try:
            result = inspect(args.source, args.out, args.apply, args.visual)
            print(
                json.dumps(
                    {
                        "report": str(args.out / "report.html"),
                        "text": len(result["text"]),
                    }
                )
            )
        except (OSError, ValueError, RuntimeError) as exc:
            parser.error(str(exc))
        return
    try:
        print(
            json.dumps(
                {"out": str(args.out), "warnings": render(args.source, args.out)}
            )
        )
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
