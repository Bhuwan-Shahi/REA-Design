# REA Design 0.1

Windows local build for structured poster layouts. Tested on Python 3.13 with Edge, Arial, Georgia and Verdana. Run from this directory in PowerShell. The existing .venv is ready.

## Render a sample

    .venv/Scripts/rea-design doctor
    .venv/Scripts/rea-design render examples/race/design.json -o runs/race

Edit a copy of the example folder. Change the winner node text, the accent path fill or the photo src. Keep PNG and JPEG files under the design folder. Re-render to a separate directory. SVG contains embedded images and uses installed fonts. Check report.json for overflow and font substitutions. Font metrics may differ between editors. Assumes sRGB input. Paths use canvas coordinates. Text is single-line. See skills/rea-design/SKILL.md.

## Fresh environment

    python -m venv .venv
    .venv/Scripts/python -m pip install -r requirements.lock
    .venv/Scripts/python -m pip install --no-build-isolation --no-deps -e .
    .venv/Scripts/python -m pytest -q

Tests use local Edge and bundled RapidOCR models. Baselines are machine-specific. Tests compare committed renders, verify changed pixel boundaries, individually hide text, check masks, open an offline SVG and read a headline with OCR. The eight development and four reserved layouts share templates. They test rendering, not detection quality. Only regenerate approved baselines intentionally with tools/fixtures.py followed by tools/masks.py from this directory. Regeneration uses local Valley frames. Masks describe isolated layer alpha before occlusion.

The race results are fictional. The sample and tests use local Valley video frames. Keep those assets local unless cleared for distribution. The skill lives under skills/rea-design and depends on this project. No global installation is required. Automated reference decomposition, PSD and Figma are future work.
