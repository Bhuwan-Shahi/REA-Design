# Phase 2 test record

[Open the local report gallery](file:///C:/Users/Bhuwan/.codex/visualizations/2026/12/30/01a2c538-9ae9-75c2-8c1c-14a94f9a6f77/REA-Phase2/posters/index.html)

Output folder on this computer

    C:/Users/Bhuwan/.codex/visualizations/2026/12/30/01a2c538-9ae9-75c2-8c1c-14a94f9a6f77/REA-Phase2/posters

Use this C-drive folder as the primary set. E had insufficient space for batch previews. Intermediate files under runs/posters are incomplete. The original poster folders were read only.

## Coverage

49 pytest checks passed. The OCR benchmark in tools/eval_ocr.py recovered 48 of 48 fixture strings after normalizing case, punctuation and spaces. It uses ground-truth boxes for scoring only. Earlier scoring was 45 of 48. These fixtures were inspected while improving the system, so the result is a regression check, not an independent accuracy estimate. This metric does not penalize extra detections outside known text areas.

31 real images and seven single-page certificates yielded 860 OCR candidates. All 38 annotated previews and 860 crops passed file validation. Of the 38 reports, 35 had schema-valid partial drafts. Three background images had no candidate nodes. Seven PDF pages gave 170 OCR substring matches against embedded text, including short fragments. A book and a spreadsheet were outside scope.

The offline Edge test opened the gallery and sampled reports 11, 12, 36 and 37. Five reviewed fields across three posters persisted after a second inspection. The remaining candidates are unverified.

## Real examples

- 11 / 14.png — prize headline and NPR 3,00,000 verified. Background bib digits and misread sponsor text remain unverified.
- 12 / 15.png — verified the nine currency amounts in the three race rows visually. Reading order uses horizontal position within each line. Corrected spacing in PRIZE DETAILS and one NPR amount.
- 36 / emblem — missed the central Devanagari artwork. No reliable Devanagari recognition established.
- 37 / Results.png — reviewed RESULTS ARE OUT after OCR joined the last two words.

## Limits

Text masks approximate foreground from the surrounding color. Font search compares six regular/bold faces in three families. Textured regions can be photographs, grain or decorations. Shapes, hierarchy and guides are estimates. The renderable draft contains only proposed text and simple rectangular regions and cannot recover original source artwork. Check logos, mixed scripts, prices, times, and names visually before use.
