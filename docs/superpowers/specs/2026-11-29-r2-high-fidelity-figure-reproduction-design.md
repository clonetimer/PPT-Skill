# R2 high-fidelity figure reproduction — design

**Status:** approved direction; implementation in progress (2026-11-29)

## Goal

Extend PPT-Skill from semantic drawing to repeatable high-fidelity reproduction of complex published scientific figures. The upgrade must learn from both real paper figures and mature figure-generation/reconstruction Skills, while preserving the existing FigureSpec renderer, FigurePlan compiler, R01–R09 delivery gate and native PowerPoint editability.

## Baseline and observed failure

The first approved neural-network batch (ResNet, Transformer, GAT, TCN) demonstrated basic native object construction, but the user judged the figures too simple because these examples did not stress complex multi-region topology, internal operator detail, repeated parallel paths, and source-specific visual grammar.

The existing PR #22 branch already adds evidence-linked FigurePlan, a bounded semantic glyph vocabulary, critical-edge mutation tests, and a native compiler. Its design explicitly limits automatic semantic inference and routes source redraws to source-specific FigureSpec. It does not yet provide a complete reference-analysis package, recursive visual-unit contract, style-anchor contract, source-to-output visual-unit mapping, or a source/render comparison report.

The current baseline FigurePlan vocabulary has 12 kinds. A AlphaFold 3 Figure 2 requires source-specific patch grids, four directional traversal sequences, repeated parallel S6 processing, equation-rich substructure, and inverse reconstruction paths. The baseline planner rejects triangle_update as an unsupported kind rather than silently pretending it is a generic process box. This is the intended RED baseline.

## Approved approaches

1. **Prompt-only refinement:** rejected. It cannot independently preserve source marks, connector topology, or object mappings.
2. **Image-only reproduction:** rejected as the final path. It can supply a visual concept but cannot prove editable labels, exact operators, or source-to-output relationships.
3. **Hybrid source-grounded reproduction contract plus existing native renderer:** selected. Analyze the actual source PDF/image; review and freeze its source style, visual-unit tree, marks and expected topology; build from the existing FigureSpec/PPTX route; map every source unit/mark/relation to actual output elements; compare the exported render against the source and retain a manual review state.

## Architecture

Source PDF/page/crop → reference analysis → reviewed source contract → visual-unit tree + expected topology + style anchors → source-specific FigureSpec → editable SVG/PPTX → rendered PDF/PNG → structural/text/style comparison + human visual review → revision-bound receipt

The source-analysis tool may extract text spans, vector drawing counts, image regions, font/style statistics and a crop preview. These are candidate evidence only. It must not infer scientific meaning from proximity or automatically promote detected lines into accepted semantic edges.

The contract is an extension of the existing R01–R09 source/mapping gate, not a replacement. Existing marks/relations remain authoritative for scientific coverage. New R2 fields add:
- source PDF SHA-256, page and figure crop;
- 5–7 inspected style anchors tied to actual source locations;
- a recursive visual-unit tree with source bounding boxes, semantic roles, implementation routes, editability and risk;
- explicit source-mark inventory and a source-derived expected relation graph;
- output mapping for each visual unit, mark and directed relation;
- a critic report that separates text coverage, unit coverage, relation coverage, geometry/style observations and pending human review.

## Scope

- Extend the open PR #22 scientific-figure branch; do not create a parallel rendering engine.
- Keep existing R01–R09 checks and existing FigureSpec/semantic FigurePlan behavior.
- Add a reference-PDF analysis utility, R2 contract validation, source/render comparison, stable output element identity where needed, and tests.
- Add one complex held-out reproduction: AlphaFold 3, Nature 2024, Figure 2 (architectural and training details).
- Use the Nature version-of-record PDF for Accurate structure prediction of biomolecular interactions with AlphaFold 3 (DOI 10.1038/s41586-024-07487-w), page index 2 / printed page 495. The article is CC BY 4.0. Do not commit the full paper; CI downloads it for the test artifact and records the runtime hash and figure crop locator.
- Keep panel titles, module labels, operators, arrays, connectors and formulas native/editable. Use licensed source crops only for complex molecule artwork and panel d's plot, whose raw datapoints are not available; record these as replaceable raster assets, not editable charts. Never use a full-slide raster. Preserve the source's four-panel composition, white background, fine neutral outlines, green/blue/red activation roles, yellow ground-truth paths, green prediction paths, stop-gradient symbols and curve legend; do not force a neutral-first palette over the paper's visual grammar.
- Do not begin the next four-figure knowledge-graph batch until the held-out case has passed technical and visual review and the user has approved it.

## Non-goals

- No automatic claim that OCR or line detection understands scientific meaning.
- No general-purpose automatic reconstruction of every PDF figure.
- No image-model generation of equations, text, data, arrows or exact topology.
- No pixel-identical reproduction claim.
- No claim of independent expert review when only author self-review was available.
- No Office 2016 validation claim unless actually run on that host.

## Acceptance

1. Unit tests cover PDF analysis, source hash invalidation, style-anchor requirements, tree acyclicity/bounds, mapping completeness, relation direction/endpoint mutations, text coverage, comparison output and the rule that automated critique cannot approve itself.
2. CI renders the AlphaFold 3 held-out PPTX, SVG, PDF and PNG from one source spec; runs R01–R09 preparation, PPTX strict audit, and source/render comparison.
3. The held-out report includes source hash/page/crop, source-style anchors, unit/mark/edge coverage, missing text, connector mapping, editability inventory, visual comparison image, and unresolved review items.
4. The actual source and output previews are inspected at the same display size. All four panels must preserve their panel order and content. Panel a: pair and single streams, four triangle operations, transition blocks, residual sums and pair-biased single attention. Panel b: per-token/per-atom conditioning, random rotation/translation, local atom attention (3 blocks), global token attention (24 blocks), local atom attention (3 blocks), and molecular output. Panel c: trunk handoff, inference diffusion, 20-iteration mini-rollout, ground truth/permuted ground truth, 48 samples, training diffusion, shared weights, confidence/metrics/loss and stop-gradient. Panel d: the original training curves and stage boundaries; do not invent datapoints.
5. No scientific or visual hard failure is hidden by an aggregate score. A human/user review remains pending until actually performed.

## External methods reviewed

Summaries and transfer decisions are recorded in docs/R2_EXTERNAL_SKILL_METHODS_REVIEW.md. Key influences are Reproduce Any Figure (reference analysis, visual-unit tree plus connector graph, visual-difference critic, revision-bound QA), CVPR-Figure (source style anchors, archetypes, symbol/caption contract), Academic Diagram (choose one whole-figure composition reference and transfer its visual grammar), Fig2Slide (fine-grained editable-object routing and actual-render QA), Scientific Figure Workflow (fine-region inventory and native/asset boundary), and Research Diagram Studio (whole-figure gate plus local-asset gate, hash-bound reviews and bounded repair).

## Implementation decisions

- Reuse PyMuPDF, Pillow, existing render_figure_spec.py, existing academic_delivery_gate.py, and existing CI LibreOffice setup. No new runtime dependency is required.
- Source PDF downloads occur only in the held-out CI job. The repository stores source URL, page locator and expected semantic contract, not the copyrighted PDF.
- Visual critic reports evidence and differences; it does not issue an independent approval.
- The first held-out result is a candidate for user review, not automatic permission to start the next batch.
