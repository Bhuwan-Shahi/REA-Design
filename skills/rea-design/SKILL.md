---
name: rea-design
description: Build or edit a local poster from a structured design brief or REA design.json, then render editable SVG and PNG. Use for layered typography, race results, product cards and poster layouts. Automatic decomposition of flattened references is not implemented.
---

Work from the project containing pyproject.toml and rea_design. Use .venv/Scripts/rea-design.exe doctor on Windows. For a new poster, copy tests/fixtures/dev/sports-0/design.json to a new run folder as a structural example. Supply local assets in that folder, replace sample text and omit irrelevant nodes. Never edit the test baselines to create a deliverable.

Use rea_design/schema.py for the supported fields. Native canvas pixels, top-left origin, [x,y,width,height] boxes and a back-to-front node list. Text uses an absolute baseline, one line per node. Use Arial, Georgia or Verdana installed locally. Paths use absolute canvas space and their box describes their extent. Set end on rectangles for vertical gradients. Photos use a center crop. Keep IDs stable for replacements.

Render with .venv/Scripts/rea-design.exe render runs/name/design.json -o runs/name/output. Inspect preview.png and report.json. Resolve overflow, substitution and clipping before delivering, or identify remaining limitations. Return design.json with its relative assets, editable.svg and preview.png. The SVG embeds images and references installed fonts. Do not claim original layer recovery, PSD export or automatic OCR layout extraction.
