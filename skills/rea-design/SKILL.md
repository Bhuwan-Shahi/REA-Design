---
name: rea-design
description: Turn an inspiration poster and local brand assets into a distinctive original graphic. Analyze layout, effects, type and multilingual copy, direct a new composition, and deliver editable SVG and PNG. Also handles structured design.json rendering and analysis-only requests.
---

## Reference to original post

Work from the REA Design project. On this machine use ./rea.ps1 inspect INPUT -o D:/REA-Design-Phase2B/runs/UNIQUE_NAME. Use a fresh folder for each new source. Never write over original assets. Use the local .venv/Scripts/rea-design.exe directly if the optional Nepali setup is absent.

1. Inspect the actual image, annotated.png, analysis.json and ambiguous crops visually. Identify the eye path, subject silhouette, view angle, contrast, type posture, layering, photo treatment and negative space. Separate lettering on clothing or signage from campaign copy. Compare the supplied logo and photographs with the reference. Do not assign confidence to a source font or production effect from appearance alone.
2. Write a visual review JSON with the analysis sha256, direction (a descriptive name you invent for the composition), observation, transfer, replace and optionally script. Explain the spatial relationship that makes this reference work. Record the matching visual relationship in the new assets and what must change. Run inspect again with the same output and --visual REVIEW.json. This combines local measurements with agent judgement. For analysis only stop after presenting the report.
3. Use the actual brand mark and photography. Preserve the logo aspect ratio and clear space. Never transfer the reference copy, dates, sponsors, images or distinctive illustration by default. Separate supplied facts from creative copy. If event details are ambiguous label the work as a draft and identify unverified details.
4. Choose a different composition when the subject, brand or requested format requires it. Design for the composition, not a fixed template. See references/art-direction.md. Author a custom canvas and layer stack for each direction using references/freeform.md. For a compatible portrait brief run ./rea.ps1 create OUTPUT/style.json BRIEF.json -o NEW_FOLDER. For other layouts author a dedicated SVG or design.json with live text. For variations change the composition, type hierarchy and photo treatment. Render a shared campaign with ./rea.ps1 series CAMPAIGN.json -o OUTPUT. Treat the three old presets as optional shortcuts only.
5. Render and inspect the new post at full resolution and thumbnail size. Check silhouette and gaze, text fit, color contrast, logo integrity, numbers, date and destination. Revise weak placements. Deliver the PNG, editable SVG and a short explanation of the original creative choices.

## Analysis and rendering

Local inputs are PNG, JPEG, WebP or a single PDF page. Text in photos may be incidental. Compare Nepali OCR against the artwork. Never rebuild custom lettering when the brand file is available. Copy review.json outside the report and set changes to verified ID-to-string corrections, preserving sha256. Pass --apply PATCH to inspect. Keep edits outside generated folders. The regenerated design.json is a draft of text and rectangles, sometimes null. It is not a reconstruction.

For structured rendering use ./rea.ps1 render PATH/design.json -o OUTPUT. See rea_design/schema.py. Native pixels, top-left origin, [x,y,width,height], back-to-front nodes. Text uses an absolute baseline and one line per node. Use Arial, Georgia or Verdana in this renderer. Save relative image assets under the design folder. Inspect preview.png and report.json. SVG embeds images and references local fonts.

