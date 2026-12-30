---
name: rea-design
description: Build or edit a local poster from a structured design brief or REA design.json, then render editable SVG and PNG. Use for layered typography, race results, product cards and poster layouts. Analyze flat poster images and one-page PDFs for text, colors, typography candidates, alignment and editable layout drafts.
---

Work from the project containing pyproject.toml and rea_design. Use .venv/Scripts/rea-design.exe doctor on Windows. For a new poster, copy tests/fixtures/dev/sports-0/design.json to a new run folder as a structural example. Supply local assets in that folder, replace sample text and omit irrelevant nodes. Never edit the test baselines to create a deliverable.

Use rea_design/schema.py for the supported fields. Native canvas pixels, top-left origin, [x,y,width,height] boxes and a back-to-front node list. Text uses an absolute baseline, one line per node. Use Arial, Georgia or Verdana installed locally. Paths use absolute canvas space and their box describes their extent. Set end on rectangles for vertical gradients. Photos use a center crop. Keep IDs stable for replacements.

Render with .venv/Scripts/rea-design.exe render runs/name/design.json -o runs/name/output. Inspect preview.png and report.json. Resolve overflow, substitution and clipping before delivering, or identify remaining limitations. Return design.json with its relative assets, editable.svg and preview.png. The SVG embeds images and references installed fonts. Do not claim original layer recovery or PSD export.


For flattened references run .venv/Scripts/rea-design.exe inspect INPUT -o OUTPUT using a dedicated writable output directory for each input. Inspect annotated.png, report.html and analysis.json. Compare the source with the crops. Text in photos may be background signage. Check numbers, logos and non-Latin lettering visually, even for high OCR scores. Positions are measured, font matches, fills and textured areas are approximate. Source images remain local. Only single-page PDFs are supported.

For corrections, copy review.json outside the generated reports and set changes to a mapping of text IDs to verified strings. Retain the source hash and previous changes. Run the same inspect command with --apply PATCH. A rerun preserves accepted changes. Keep custom design edits separate because inspect regenerates design.json. A null draft means no editable regions. For analysis requests deliver the report and evidence first. Never present a text and rectangle draft as a complete reconstruction.
