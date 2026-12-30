# REA Design 0.2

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

The race results are fictional. The sample and tests use local Valley video frames. Keep those assets local unless cleared for distribution. The skill lives under skills/rea-design and depends on this project. No global installation is required. Full reconstruction, PSD and Figma are future work.


## Phase 2 inspection

    .venv/Scripts/rea-design inspect Inspos/ultraInspo.jpg -o C:/path/to/unique-output
    .venv/Scripts/rea-design inspect Inspos/ultraInspo.jpg -o C:/path/to/unique-output --apply corrections.json

Use a different output directory for each input. Copy review.json to corrections.json, keep its sha256 value and set changes to an object such as {"t001":"corrected title"}. Each entry replaces one OCR string. The raw OCR cache stays unchanged. The corrected analysis is regenerated on every run. Keep your own edits to design.json in a different directory.

Inputs include PNG, JPEG, WebP and single-page PDF. PNG transparency is composited on white. PDF coordinates refer to a raster preview with a long side around 1800 pixels. PDF text is used for substring checks only. For local batch review use tools/posters.py SECOND_FOLDER EMPTY_OUTPUT from this project to scan Inspos plus a second folder, then tools/gallery.py EMPTY_OUTPUT. Start a new batch folder if input ordering changes. Generated files contain private source content.

See [Phase 2 testing and gallery](PHASE2.md).

## Phase 2B — inspiration to branded artwork

Use ./rea.ps1 in PowerShell for optional Nepali recognition on this machine. Large local dependencies and results live in D:/REA-Design-Phase2B. The wrapper expects tesserocr 2.13.0 installed under deps and nep.traineddata from https://github.com/tesseract-ocr/tessdata_fast under tessdata. Without them the base analysis still runs. The full regression run used Windows fonts, Arial and Impact for creative output. All files remain local.

    ./rea.ps1 inspect 'Inspos/Sport Flyer Design.jpg' -o D:/REA-Design-Phase2B/posters/04
    ./rea.ps1 create D:/REA-Design-Phase2B/posters/04/style.json D:/REA-Design-Phase2B/creative/brief.json -o D:/REA-Design-Phase2B/creative

See skills/rea-design/SKILL.md and references/art-direction.md under the same skill. Agent visual review is an explicit step. The CLI alone measures image properties and proposes a direction. The create command offers three 4:5 layouts. Use original custom layouts when a different relationship is central to the reference.

Regression results for 0.2.1 — 54 tests passed. 38 real reports opened offline in Edge with all images loaded. 860 OCR candidates, 93 display rankings, 313 local faces indexed. Five reviewed text fields persisted. Nepali OCR returned the race-name word on 23 designs. Some regions produced OCR bounding-box warnings and false readings. No script accuracy rate has been established. The new gallery supersedes the earlier C-drive reports.
