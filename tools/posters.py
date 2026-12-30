import sys
from pathlib import Path

from rea_design.inspect import inspect


def sources():
    for d in [Path("Inspos"), Path(sys.argv[1])]:
        for p in sorted(d.rglob("*")):
            if p.suffix.lower() in (".jpg", ".png", ".pdf"):
                if p.suffix.lower() == ".pdf":
                    import pypdfium2 as pdf

                    with pdf.PdfDocument(p) as doc:
                        if len(doc) != 1:
                            continue
                yield p


if __name__ == "__main__":
    for i, p in enumerate(sources(), 1):
        dest = Path(sys.argv[2]) / f"{i:02}"
        if not (dest / "ocr.json").exists() and "--cached" in sys.argv:
            continue
        data = inspect(p, dest)
        print(i, p.name, len(data["text"]), flush=True)
