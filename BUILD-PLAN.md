# REA Design | Engineering plan

**First release** — Give Codex a flattened poster, get an annotated analysis and a self-contained SVG. Change the headline, accent color and photo independently. See exactly which elements were measured, inferred, substituted or left unresolved.

This is a proposal based on static inspection. The [source index](research/INDEX.md) pins eight revisions and links to individual files. The [local REA Video map](../REA-source-map.md) documents our workflow reference. No model accuracy or runtime performance has been established.

## 1. What to reuse

Repository links below point to the reviewed commits. Use the local research copies only for inspection. Keep third-party files out of the installable skill. For adapted code record the source commit, file, modifications and license notice in THIRD_PARTY_NOTICES. Verify model, font and dataset terms separately.

### [Poster Style Transfer](https://github.com/jiemianduan/poster-style-transfer/tree/b03e603) · MIT · adapt workflow

SKILL.md routes among style analysis, a variable template and direct generation. It distinguishes stable visual rules from adjustable details and theme-specific content. This is instruction-driven. It supplies no pixel measurement engine. Use its distinction in style mode, where a new title may require a different width. In reconstruction mode preserve the supplied content and positions. A style rule must point to example element IDs. Label conclusions from one poster as provisional.

### [Image to SVG Skill](https://github.com/davidpastorvicente/image-to-svg-skill/tree/5832eaa) · MIT · first code candidate

Inspect scripts/measure.py for scan lines, runs, color samples and line/circle fitting. Use svgkit.py for geometry ideas. font_match.py lines 50–82 require a known string, crop and candidate fonts. It thresholds dark glyphs, tests font size and tracking, rejects mismatched dimensions and scores binary mask overlap. It skips some collection faces and draws characters separately. Important failures include white headlines, empty masks, negative tracking, condensed type and scripts that require shaping. Add polarity detection, an empty-mask result, signed tracking and whole-run shaping before using it on sports graphics. A high overlap is a candidate score, never proof of identity.

compare.py lines 51–70 use Inkscape on white and dark silhouette overlap. Retain the regional overlays. Also check RGBA and color because two equally dark fills can score identically. validate.py restricts images and filters for clean vector work. Create separate pure-vector and mixed-poster validation profiles. Skip architectural floor-plan and 3D tooling.

### [Design to PSD](https://github.com/weaiw/design-to-psd/tree/ef53401) · MIT · adapt exporter after SVG

scripts/rebuild_poster_layers.py takes supplied crop, text and label specifications. It saves full-canvas transparent assets and a top-first manifest. Lines 134–169 reject large rectangular slices, including rectangles over 8% of canvas area. Use this as a warning for unexplained crops. A legitimate hero photo can occupy most of a poster. Lines 244–305 reverse the manifest for compositing and can include a hidden original. Exclude that original from default exports and scoring.

scripts/write_layered_psd.js lines 94–149 build optional horizontal, centered point text and cropped pixel layers. Lines 166–171 reverse the manifest for ag-psd. Map our bottom-first order once. Test with three overlapping colors. The writer saves bytes without an independent reopen test. Require a second reader and an actual text change before claiming live type. Support left alignment, baseline coordinates and tracking conversion explicitly. Mark raster effects and unsupported text runs in the report.

### [Image to PSD](https://github.com/link-ding/image-to-psd/tree/e386bf3) · study only

skills/image-to-psd/scripts/layered_assets.py enforces a character-specific 19-part order with an optional hand split. Its SVG path isolates groups and compares their composite to the complete render. Its PNG path checks registration. It checks channel data, layer names and dimensions after reopening. Independently implement those tests for arbitrary poster nodes. Allow opaque backgrounds. Avoid private psd-tools fields. No root license found at this revision.

### [PosterSVG](https://github.com/csust-sonie/PosterSVG/tree/ad61e6d) · MIT repository · borrow architecture

postersvg/step.py and build_mask.py prepare localized training examples. build_sft1.py teaches whole-canvas structure and build_sft2.py prepares per-node outputs with segmentation supervision. inferDOM.py plans a skeleton, refines local fragments and merges the SVG. inpaint.py estimates occlusion using later boxes and masks. Start with the same global-to-local order using measured boxes and agent review. Bounding-box intersection alone cannot prove which object is on top.

The evaluation package includes character-bag F1, LPIPS and DINO. A character bag cannot distinguish 12 from 21. Add ordered transcription checks. The font inventory uses SIGALRM, a Windows portability issue. docs/OPEN_SOURCE_SCOPE.md excludes checkpoints, base weights and training data. Treat model inference as a separate experiment pending a compatible checkpoint, environment and usage review. Do not patch the local development environment.

### [Qwen Image Layered](https://github.com/QwenLM/Qwen-Image-Layered/tree/cb400a7) · Apache-2.0 repository · optional experiment

src/app.py loads Diffusers on CUDA with bfloat16 and supplies a seed, resolution and layer count. Export creates pixel layers. The prompt describes the scene and cannot reliably name or order the output layers. src/tool/combine_layers.py resizes to a common height, which need not produce equal widths. Require equal registered canvases before compositing. Compare both composite fidelity and the quality of a moved subject. Treat hidden content as generated. Keep OCR and vector paths independent. TransEditBench/eval.py uses a model judge, unsuitable as the only acceptance test.

### [OmniPSD](https://github.com/showlab/OmniPSD/tree/1bfeae9) · research only

The README describes iterative extraction and erasure. train/train.py wraps a Flux pipeline for training. inference/infer_psd_flux.py lines 100–118 call the pipeline with prompt, seed and optional dimensions and save an image. A reference supplying output dimensions does not demonstrate image-conditioned decomposition. No turnkey flat-poster-to-PSD command verified. No root license found. Revisit when a reproducible image inference path and compatible weights are available.

### [SIGGRAPH poster reconstruction](https://github.com/imveeru/siggraph2025/tree/74fb425) · method only

README and index.html describe semantic reconstruction and overlap ordering. The checked-in JavaScript supports a project website. No reconstruction implementation found. Represent overlap as directional constraints, retain ambiguous pairs for review and flag cycles. Never assume a unique original stack from one flattened image.

## 2. System contract

Use a small Codex skill to interpret intent, inspect evidence and request corrections. Use an installable Python CLI for reproducible measurements, file generation and comparison. Keep PSD serialization in an optional Node adapter. Borrow REA Video's survey, review, finalize and correction loop. Its temporal overlay detection depends on motion and cannot separate a static poster.

| Path | Responsibility |
|---|---|
| skills/rea-design/SKILL.md | Trigger for graphic reference analysis, editable reconstruction and style transfer. Route analysis-only requests without generating anything. |
| skills/rea-design/references/ | Separate guides for review, type, reconstruction, export limits and restyling |
| rea_design/schema.py, io.py | Versioned contract, validation, original dimensions, color profile and asset inventory |
| rea_design/analyze/ | OCR adapter, swatches, text masks, type search, shape fits, alignments and overlap evidence |
| rea_design/review.py | Cropped evidence, unresolved questions, correction patches and targeted invalidation |
| rea_design/render/ | SVG serializer, pinned reference renderer, optional PSD bridge |
| rea_design/compare.py, report.py | Regional errors, editable coverage, warnings, HTML and Markdown |
| tests/fixtures, eval/ | Known-source posters, expected objects, edit scenarios and held-out references |

### Canonical design.json

Use native pixel coordinates after orientation correction, origin top left, x right and y down. Boxes are [x,y,width,height]. Children are listed back to front within each group. Keep local transforms separate from the axis-aligned box. Store straight alpha assets and explicit opacity. Convert profiles to sRGB for previews and record any unhandled conversion. Never overwrite source files.

Example of a reviewed node in a minimal document

~~~json
{
  "version": 1,
  "canvas": {"width": 1080, "height": 1350, "space": "sRGB"},
  "nodes": [{
    "id": "headline", "kind": "text", "box": [64,80,945,160],
    "text": "RACE RESULTS", "fill": "#FAFAFA",
    "baseline": 214, "fontPx": 138, "trackingPx": -2,
    "family": null, "fontCandidates": [],
    "evidence": {"box": "measured", "text": "reviewed", "family": "unknown"},
    "editable": true
  }]
}
~~~

Extend with source fingerprint, stable IDs, asset paths, masks, groups, gradients, role, confidence evidence and renderer warnings. Distinguish observed pixels, inferred structure, user corrections and generated content per property. Save intent.json separately for substitutions and layout constraints. A correction changes only the relevant source revision. Never turn a local choice into a global brand rule automatically.

### Proposed CLI and deliverables

~~~text
rea-design inspect poster.png -o runs/poster
rea-design review runs/poster --apply corrections.json
rea-design render runs/poster --format svg
rea-design compare runs/poster
rea-design restyle runs/poster --intent intent.json
~~~

Each run keeps design.json, annotated.png, assets/, review.json, DESIGN.md and report.html. Reconstruction adds editable.svg, preview.png, diff.png and metrics.json. Store tool versions, available fonts, OCR language and selected renderer. Use relative paths. Reject active SVG content, external resource loads and asset paths escaping the run directory. Keep user images local by default.

## 3. Build sequence and acceptance tests

### M0 — Prepare an isolated baseline

Create a Windows virtual environment and pin Pillow, NumPy, OpenCV headless, fontTools and a schema validator. Probe a local OCR engine and an SVG renderer using a known font. Record supported commands with a doctor subcommand. The default Python lacked Pillow during review. Node was available. Inkscape, Tesseract and nvidia-smi were absent from PATH. This does not establish which GPU is installed.

Build 12 original editable fixtures across typography, sports results, product ads and photo layouts. Render them once with known dimensions, masks, layer IDs and ground truth. Reserve one per category as held out. Include dark-on-light, white-on-dark, tightly spaced numerals, gradients, transparent edges and a missing font. Do not let the analyzer read the truth files.

**Exit** — Fresh setup renders the same baseline twice and produces comparable pixel data. Missing optional tools produce actionable diagnostics.

### M1 — Prove editability before automating detection

Write schema validation and a renderer for rectangles, simple paths, gradients, clipped raster assets and live text. Hand-author one race-results fixture. Round-trip through JSON and SVG. Change the winner, recolor the accent and replace the photo without touching the other elements. Flag overflow on a longer name. Preserve text as text. Emit an explicit fallback if a font is missing.

**Exit** — A second renderer opens the SVG offline. Three edits affect only intended regions. Hiding the photo exposes a real background or a documented unknown area. No full reference bitmap can masquerade as the reconstruction.

### M2 — Analyze the flattened reference

Normalize orientation and alpha. Run OCR at native and enlarged scale, map polygons back to source coordinates and merge duplicates. Estimate fill from interior pixels and background from surrounding rings. Cluster palette colors by area and preserve small accents. Fit aligned edges and repeated gaps. Build candidate rectangles, rules and groups. Use Codex to review roles, line breaks, uncertain masks and overlapping regions from annotated crops. Store reviews as field-level patches. Degrade to agent transcription or manual boxes when OCR is unavailable.

**Exit** — Produce an analysis-only report with visible evidence, unresolved regions and editable candidate nodes. A correction to one name survives re-rendering. No guessed score, date or sponsor name is silently accepted.

### M3 — Close the reconstruction loop

Index local fonts by coverage and style. Shortlist by proportions before fitting size, tracking and baseline against glyph masks. Preserve the top three alternatives with a preview. Use shaped text for complex scripts. Measure color differences, edge offsets, mask overlap and ordered text independently per node. Keep user-approved fields locked. Try up to three refinements, retaining the best valid result and stopping on no improvement. Never optimize by adding a screenshot.

**Exit** — Blind PNG input to reviewed editable SVG works on all four categories. Report automatic and assisted results separately. Publish failures alongside successes. This is the first usable release.

### M4 — Add layered PSD and optional subject extraction

Translate the canonical stack into an ag-psd manifest. Preserve supported text and export unsupported effects as clearly named raster assets. Reopen via a separate reader and check canvas, order, alpha, visibility and pixel bounds. Check an actual text edit in a compatible editor before promising Photoshop-native handoff. Independently benchmark Qwen against supplied cutouts and simpler masks on overlapping photo examples. Record time, peak memory, edge leakage and invented regions. Ship the model adapter only if it improves outcomes on available hardware.

### M5 — Add design transfer and reusable brand rules

Infer consistent margins, palette roles, type scales and image treatments across multiple references. Show supporting examples and exceptions. Use approved rules to reflow new copy and user assets. Test a long headline, a portrait-to-square adaptation and a logo swap. Keep references, production assets and inferred brand preferences separate. Consider Figma only after SVG import tests reveal concrete gaps.

## 4. Evaluation and release decisions

Initial engineering targets for simple supported fixtures, subject to revision after baseline measurement. These are targets, not achieved results.

| Check | Proposed release rule |
|---|---|
| Critical text | All reviewed names, dates, prices and results exact. Report raw character error rate separately. |
| Layout | Median matched box IoU at least 0.90. Report missed and extra nodes separately. |
| Flat fills | Median CIEDE2000 at most 3 on opaque interiors. Exclude photos and antialiasing. |
| Typography | Record top-three recall when the font exists and missing-font behavior when it does not. |
| Editability | All designated edit tests pass. Show live text count, vector count, raster area and unresolved area. |
| Fidelity | Per-region error overlays and whole-image comparison. Include small text and occlusion tests. |
| Reliability | No hidden original, broken links, silent substitutions or unreported failures. |

Validate the skill with quick_validate.py and realistic prompts for analysis only, editable rebuilding and new-theme transfer. Verify routing, generated files and visible edits. Hold out unseen real posters before making broader claims. Twelve synthetic fixtures alone cannot establish product accuracy.

**First implementation ticket** — Create the M0 environment and one original race-results fixture, then build the M1 edit test end to end. Expand the fixture suite before tuning detection. Defer paid inference, model training, external integrations and automatic brand memory until the local loop passes.
