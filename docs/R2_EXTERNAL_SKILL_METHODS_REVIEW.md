# External figure-generation Skill review for PPT-Skill R2

Reviewed on 2026-11-29. This is a method review, not an endorsement or claim that any external Skill's full benchmark has been independently reproduced.

## 1. Reproduce Any Figure
Source: https://github.com/JiahaoZhang-Public/reproduce-any-figure

Methods worth adopting:
- Reference analysis before authoring: OCR/text regions, vector strokes, panel crops and candidate connector topology.
- Recursive visual units plus a separate connector graph.
- Explicit route/asset/editability decisions for each unit.
- Revision-bound visual-difference critic; structural failure cannot be averaged away by pixel similarity.
- Localized repair and invalidation rather than restarting the entire figure.

Adaptation:
- Use PyMuPDF/Pillow already available in PPT-Skill CI for the first PDF-analysis slice.
- Treat detected lines/labels as candidate evidence only. A reviewer must promote the source-derived expected graph.
- Reuse the existing R01–R09 gate rather than importing a parallel FigureDocument engine.

## 2. CVPR-Figure
Source: https://github.com/ChizkiyahuOhayon/CVPR-Figure

Methods worth adopting:
- Declare the one-sentence figure claim, archetype, contribution, venue/size, semantic color map and symbol table before drawing.
- Choose a figure archetype based on the scientific argument, not a universal template.
- Define symbols in the figure or caption and audit every line style/legend entry.
- Build from measured geometry and inspect at final printed size.

Adaptation:
- Keep the source paper's actual composition and style anchors for a source-matched redraw.
- Use archetypes as diagnostic choices, not fixed templates that override the reference.
- Do not copy its corpus-derived typography or palette constants as universal publisher rules.

## 3. Academic Diagram
Source: https://github.com/plbbl/academic-diagram-skill

Methods worth adopting:
- Inspect a whole-figure reference, then inspect only the relevant crops.
- Transfer composition, visual weight, spacing, object grammar and line treatment, not merely colors or icons.
- Put scientific content and the reader's question before visual decoration.
- Remove explanatory prose when the geometry already carries the relation.

Adaptation:
- Require one primary whole-figure reference and at most a small number of local references per reproduction.
- Preserve the target paper's science; the reference supplies visual grammar only.

## 4. Fig2Slide
Source: https://github.com/Yutao-Yang/fig2slide

Methods worth adopting:
- Route labels/equations to native text, relationships to native connectors, repeated grids/tokens to named groups, and genuine photos/heatmaps to replaceable assets.
- Render every slide and inspect title, smallest label, connectors, repeated cells, legend and slide edges.
- Hide raster objects and verify that the editable native structure still carries the diagram.

Adaptation:
- Add stable element IDs and source-to-output mappings to the existing FigureSpec route.
- Never treat a full-slide screenshot as an editable reproduction.

## 5. Scientific Figure Workflow
Source: https://github.com/Yuhang-Xiao/scientific-figure/tree/scientific-figure

Methods worth adopting:
- Fine-grained inventory of all meaning-bearing symbols, route segments, legends and insets.
- Separate the complete composition from the individual complex assets.
- Record source-region to output-element mapping and provenance.
- Use two review gates: whole-figure fidelity, then local asset quality.

Adaptation:
- Use native vectors for exact scientific topology and labels; use image assets only for genuinely image-like content.
- For source-matched work, do not cut a patch from the reference figure and reuse it as a hidden asset.

## 6. Research Diagram Studio
Source: https://github.com/ttttmh0215/research-diagram-studio

Methods worth adopting:
- Separate whole-figure review from per-asset review.
- Bind each review to the exact inspected file/hash.
- Record pass / needs_revision / uncertain and concrete defects.
- Bound retries; change decomposition or route after repeated failure.

Adaptation:
- R2 will use a whole-figure review and local visual-unit review, with a maximum of two grouped repair passes before a blocker is recorded.

## 7. Scientific Schematics
Source: https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/scientific-schematics

Methods worth adopting:
- Generate → review → refine, with saved versioned outputs and review logs.
- Explicitly report when review is unavailable rather than inventing a score.
- Use a domain-appropriate quality threshold only as a local heuristic.

Not adopted:
- Its main output is a raster PNG and its model score is not a scientific or publication-validity test. It cannot replace PPT-Skill's editable vector/PPTX route or source-grounded topology audit.

## 8. OpenAI ImageGen Skill
Source: https://github.com/openai/skills/tree/main/skills/.system/imagegen

Methods worth adopting:
- Explicitly distinguish edit target from style/reference inputs.
- Preserve invariants across revisions and use versioned sibling outputs.
- Inspect output for text, style, composition and content drift.

Not adopted:
- Image generation is not used to author exact text, formulas, arrows, measured data or the entire scientific topology.

## R2 synthesis

PPT-Skill R2 combines:
1. Reference analysis and recursive visual-unit decomposition.
2. Source-derived expected topology independent of the drawing declarations.
3. Whole-figure source-style anchors.
4. Native/editable reconstruction with stable element identities.
5. Separate text, topology, geometry, style, asset and editability evidence.
6. Hash-bound visual review and bounded repair.
7. User approval before a batch advances.

The existing R01–R09 gate remains the scientific delivery boundary; R2 adds the missing high-fidelity reference workflow around it.
