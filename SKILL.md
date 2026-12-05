---
name: academic-defense-ppt
metadata:
  version: 7.6.0-dev
  scientific_figure_version: 7.7.0-dev
description: >
  Plan and build source-grounded academic defense slides and editable research figures.
  Use for 科研答辩PPT、论文图重绘、科研绘图、学术汇报, academic defense slides,
  scientific figure redraws, or data-driven research charts. A publication-size
  output requires a named journal target and final-size review. Excludes generic
  marketing decks and scientific claims without traceable evidence.
---

# Academic Defense PPT Skill

Produce technically accurate, readable academic-defense presentations. Select visual grammar from the actual source; do not impose a universal card template.

## Integrated author-PDF / V8 development route

The author-vector PDF recovery, source paint/text fidelity and optional V8 image-first workflows from PRs #10, #17 and #20 are retained in [the detailed workflow](docs/INTEGRATED_PDF_V8_WORKFLOW.md). Use the existing composition-first, source-grounding, native editability and actual-render review gates below regardless of route. Image-first is optional for composition-sensitive slides; exact source topology, text, and quantitative plots remain source/spec-first. Distinguish technical checks, scientific review, and native PowerPoint host acceptance. Development integration is not stable release approval.

## Integrated scientific figure and single-page workflow (7.7.0-dev)

The scientific-object compiler, one-page region composer, source-grounded reproduction R2 and mandatory academic delivery gate from PR #22 are preserved in [the full development workflow](docs/INTEGRATED_SCIENTIFIC_V77_WORKFLOW.md). See also [Scientific Figure Planning](docs/SCIENTIFIC_FIGURE_PLANNING.md), [Single-page Academic](docs/SINGLE_PAGE_ACADEMIC.md) and [Academic Figure Delivery](docs/ACADEMIC_FIGURE_DELIVERY.md). Select source-specific scientific visual primitives and layout; use the mandatory R01–R08 delivery checks and the main composition-first gates together. An unresolved historical example must stay labeled as rejected, draft or pending, not as an approved benchmark. No route may bypass source provenance, scientific topology or actual delivered-render review.

## Native object identity modes

For historical-compatible rendering, the default renderer keeps PowerPoint's legacy object names. For R2 source-to-slide mapping, use `python tools/render_figure_spec.py spec.json --svg out.svg --pptx out.pptx --name-element-ids` (Python: `render(..., name_element_ids=True)`). The semantic scientific-figure and single-page builders opt in automatically. For AST provenance audits, use `--preserve-source-ids` instead; it preserves semantic, source-element and component identities. The modes change names, not drawing geometry. Do not run an R2 mapping audit on a legacy unnamed export.

## Historical scientific illustration archive (Cases 01–79)

Start from [the numbered historical case index](examples/INDEX.md) and [artifact manifest](examples/manifest.json) to study source-specific composition, visual grammar and revision lessons. The archive has 71 native-object PPTX candidates, six SVGs, one A/B comparison-only deck and one missing-original review record. Do not treat historical candidates as approved training references without checking the recorded status. Case 79 remains not approved. Verify original bytes with `python tools/verify_historical_cases.py`; do not regenerate or overwrite historical assets.

## Principles
1. Scientific topology, terminology, equations and evidence boundaries take priority.
2. Prefer editable vector graphics and native PowerPoint text/shapes. When source-matched fidelity calls for a distinctive icon that native shapes would distort, use a provenance-recorded, licensed SVG asset (with a high-resolution transparent raster fallback if the PowerPoint renderer cannot embed that SVG). Keep scientific nodes, edges, labels and annotations editable.
3. Preserve source composition, panel order, proportions, arrows, branches, operators and line grammar.
4. Do not invent layers, edges, node mappings, equations or downstream blocks unsupported by the source.
5. Split dense mechanisms before shrinking labels.
6. Shadows are off by default. Reproduce them only when visible in the selected source, using explicit source-specific shapes; never inherit the PowerPoint theme shadow.
7. Distinguish source-visible redraws, paper/code-grounded reconstructions and domain adaptations.

## Workflow

1. Identify the audience, scientific claim, source files, delivery medium and final size. For a journal figure, record its current author-guide URL and production limits before layout.
2. Retrieve and inspect the actual source artwork before planning. Record the source PDF hash, exact page/crop locator, crop hash, licence and source availability. A hash of a citation ledger is not a hash of the original artwork; never present one as the other.
3. **Freeze whole-figure composition before recursive object decomposition.** Create a composition plan that records the figure archetype, source-verified panel bounds, each panel's purpose and claim, reading order, visual hierarchy, density target, alignment groups, negative-space regions and connector corridors. Inspect the low-detail composition skeleton as one page at intended final size. Do not proceed to atom-level drawing until the composition review is approved. For v2.0 plans, run `python tools/validate_composition_plan_v2.py plan.json --require-approved`. For v2.1 semantic plans, run `python tools/validate_composition_plan_v2_1.py plan.json --require-approved`. A draft, rejected plan, missing source crop hash or unverified panel bounds blocks production drawing. Render v2.1 draft geometry for review only with `python tools/render_composition_skeleton_v2_1.py plan.json --pptx composition.pptx --svg composition.svg --review-only`; this does not authorize detailed drawing.
4. Write the DeckSpec/SlideSpecs for a talk and a FigureContract for each figure. Mark source-visible, paper-grounded, domain-adapted or data-driven evidence and list unresolved claims. Keep the global composition plan independent of the scientific topology.
5. Build ScientificIR and the recursive visual-unit tree from the source: panels → compound visual units → atomic objects. Maintain a separate topology graph for nodes, operators, connectors, directions, ports, branches and feedback. Derive the critical-edge checklist independently from the drawing implementation.
   For a node-link method figure, require a nonempty source-derived critical-route list before rendering. Check grouped states and every repeated member or head separately; the presence of a color somewhere in the figure does not prove every attention bundle contains that head.
   For a source-grounded method figure, include any handoff from prepared artifacts to their query-time or downstream consumers that the claim depends on; a route audit of only self-declared drawing edges cannot detect an omitted relation. Check the source figure/caption for visual structures that carry meaning (such as graph connectivity, nested communities or parallel aggregation), and represent these as editable schematic marks when warranted. See `docs/GRAPHRAG_FIGURE_TRIAL_LESSONS.md` for the bounded example.
6. Create the element mapping only after the composition plan is frozen. Every visual unit must map to one or more stable FigureSpec/PPTX element IDs with source bbox, target bbox, semantic type, implementation route, editability boundary and review status. Check mapping completeness, but do not treat element coverage as evidence of visual quality.
7. Choose a source-matched visual grammar and refine the layout without breaking the approved composition. Record 5–7 visible SourceStyleSpec anchors (composition, operator shapes/colors, paths, repetition/depth, notation, type/line treatment). For machine-learning architecture, residual and contrastive-matrix figures, adapt the source-grammar presets in `specs/ml_source_grammar_patterns_v76.json`; they define required semantics and marks, not fixed layouts. See `docs/ML_PAPER_FIGURE_FIDELITY_TRIAL.md` and `docs/TRANSFORMER_FIGURE_TRIAL_LESSONS.md`.
   For multi-operator graph figures, distinguish source-required dependencies from a convenient reading order. Do not connect flexible operators into a fixed pipeline unless the paper does. Compare each source panel with the final render for states before and after transformation, node/edge meaning, relative density and annotation placement; document material simplifications. If fidelity and projection readability conflict, produce separately identified source-composition and presentation versions. The Tree-KG trial in `docs/TREEKG_FIGURE_TRIAL_LESSONS.md` shows this failure and correction.
   For a cross-source engineering system diagram, record the technical source and visual reference separately. State the assumed mission/configuration, mark optional hardware, label distinct interface types and line-junction conventions, and do not transfer mission-specific parts or numbers merely because they appear in the visual reference. See `docs/SPACECRAFT_SYSTEM_DIAGRAM_TRIAL_LESSONS.md`.
8. Render a low-detail composition skeleton first, then the full SVG and editable PPTX. Review the whole page before local details. Export PDF on the recorded PowerPoint host. Keep raw data/image and transformation records with the output.
9. Run schema, scientific, topology, geometry, accessibility, cross-format and render-record checks. For node-link figures, audit line intersections with node interiors and text after rendering (`python tools/audit_figure_occlusion.py path/to/FigureSpec.json` is a preflight). Text-box-only overlap checks miss connectors that cross labels or pass through filled nodes. Inspect the actual PDF/PNG at delivery size and reroute ambiguous crossings.
10. Inspect the final composition at intended projection/print size and obtain independent domain review. Treat any hard failure or missing review as a release stop; ship only a clearly labelled development example until the release gate passes.

## R2 composition-first planning gate

A valid ScientificIR, complete element mapping, native editability or high pixel similarity cannot compensate for a weak whole-figure composition.

- The original figure must be retrieved and visually inspected before source panel bounds are recorded. Store actual source PDF/crop hashes and precise page coordinates.
- Review the entire figure before splitting it into atomic objects. Freeze the page archetype, panel geometry, hierarchy, reading path, density, alignment, whitespace and connector corridors.
- Require an approved, SHA-locked composition plan before creating detailed visual-unit mappings. A rejected or unreviewed composition blocks drawing.
- Render and review the low-detail composition skeleton before adding dense local marks. Correct global balance first; only then refine local operators, labels and connectors.
- Keep negative cases. Do not repair a rejected sample cosmetically and relabel it as a successful holdout.
- The validator checks plan integrity and review prerequisites, not academic quality. A human whole-figure review remains mandatory.
- The AlphaFold 3 Figure 2 attempt is preserved as a rejected negative example in `dist/skill_tests/heldout_failures/`; it is not an approved reference or a passed benchmark.

## R2.1 semantic composition skeleton

R2.1 extends the composition-first gate from panel rectangles and prose claims to an editable semantic wireframe.

- Use `specs/composition_plan_v2_1.schema.json` for plans with semantic skeleton marks and typed connector routes.
- Every composition region must contain at least one semantic mark. Each mark has a source panel, normalized bounding box, primitive type and semantic role.
- Every connector has a source panel, target panel, route points, data/control/feedback type and arrow-end declaration. Validate that routes stay within the canvas and terminate inside the declared panels.
- Render draft plans only with `python tools/render_composition_skeleton_v2_1.py plan.json --pptx composition.pptx --svg composition.svg --review-only`. This creates a review skeleton; it does not authorize detailed drawing.
- The SVG and editable PPTX must use the same normalized canvas geometry. Regression tests must verify full-canvas SVG bounds, connector count and editable native objects.
- Use neutral outlines for the skeleton. Distinct scientific marks and connectors carry the macro structure; do not replace the source with a generic grid of text cards.
- Keep the plan in draft until the user or designated reviewer approves the entire composition. Only then may recursive decomposition and final drawing proceed.

The first R2 HO-33 attempt exposed an SVG scaling defect and a prose-only skeleton that omitted hub-and-spoke relations. The R2.1 failure record and corrected review workflow are retained under `docs/R2_1_HO33_RENDERER_FAILURE.md` and `docs/R2_1_HO33_COMPOSITION_REVIEW.md`.

## R2.2 source-aligned semantic skeleton

Before recursive decomposition, the low-detail skeleton must preserve the source figure's visible scientific grammar, not just its panel count and prose claims.

- Use `specs/composition_plan_v2_2.schema.json` for source-aligned plans that include panel frame/title placement, source-specific primitive marks and typed routes.
- Preserve panel boundaries and title bands from the original image. Do not invent a heavy enclosing frame or heading where the source uses an unframed central region.
- Every high-level panel must show its characteristic visual primitive: e.g. prompt/agent roles, parallel low-rank branches, database-query-retrieval grouping, modality-specific encoders and alignment matrix, a central hub, or a repeated attention/normalization stack.
- Avoid generic rectangle substitution. Use distinct native PowerPoint primitives and connectors. Raster assets are reserved for source imagery/logos that cannot be faithfully represented as native geometry; document every such editability boundary.
- The skeleton must expose major intra-panel routes as well as inter-panel convergence. Review both the full-page hierarchy and the scientific organization within each panel.
- Render a draft only in review-only mode: `python tools/render_composition_skeleton_v2_2.py plan.json --pptx composition.pptx --svg composition.svg --review-only --source-image source/figure.jpeg`. If a source-crop mark exists, the original verified image is required and the crop bounds must be recorded in the plan.
- A passed renderer test is evidence of geometry and object construction only. It does not mean the academic composition has been approved.

HO-33 R2.2 records the six source-aligned panels, 64 semantic marks and 35 typed routes, including four explicitly mapped source-crop logo assets in `dist/skill_tests/heldout_cases/R2_HO_33_composition_plan_v2_2.json`. Its status remains `draft` until the user approves the whole-figure composition. See `docs/R2_2_HO33_SOURCE_ALIGNED_REFINEMENT.md`.

## R2 reconstruction mapping and render diagnostics

The composition skeleton is only the macro-layout gate. Once that composition is approved, use `specs/figure_reconstruction_v2.schema.json` to maintain the recursive visual-unit tree, an independent source topology graph and the source-unit-to-FigureSpec/PPTX element map.

- The visual-unit tree must be acyclic, rooted and fully reachable; parent and child declarations must agree.
- The topology graph must be independently derived from the source. Preserve node/port identity, direction, relation type and a source-derived critical-edge list. Report critical-edge recall explicitly.
- Every atomic source visual unit must map to one or more stable FigureSpec element IDs. Record source/target bounding boxes, semantic type, visual grammar, implementation route, connector ports, editability and review status.
- Source logos or complex image assets may remain raster only when their source bbox/hash, attribution, change notice and raster editability boundary are recorded. All surrounding structure should remain native/editable where practical.
- Run `python tools/validate_figure_reconstruction_v2.py record.json` during development and `--require-ready` only for a fully reviewed release candidate.
- Use `python tools/compare_figure_render_v2.py --record record.json --source source.png --render rendered.png --output visual-diagnostics.json` for region-aligned MAE/SSIM/edge-F1 diagnostics. These metrics are explicitly non-gating and cannot compensate for missing scientific elements or incorrect topology.
- A release-ready record requires complete leaf mapping, no duplicate target element IDs, 100% recall of source-declared critical topology edges, reviewed render regions, all technical gates passed, independent review and explicit user approval.

## B04 skeleton visual QA — projection typography and group labels

- Skeleton approval previews must be checked at their actual slide aspect ratio and presentation size, not only as JSON or SVG source.
- For B04-style 13.333-inch reference-width presentation skeletons, screen actual native PPTX text runs against a provisional 10 pt minimum (including renderer-generated labels) and target 12 pt or larger for substantive labels, with stronger headings. The earlier 8.5 pt plan-only check is insufficient for visual approval. These are engineering screening values, not universal journal standards. Recheck final placement/print size, actual render clipping and crossings; re-layout or provide a separately labelled detail view instead of silently reducing or removing scientific content.
- Do not put a text label in the centre of a large background/container shape when internal marks occupy that space. Keep the container label empty and place a separate, aligned heading in a reserved title band.
- Avoid duplicate headings: choose either the panel title band or an internal heading, unless the source explicitly repeats both.
- Every major module must show its scientific function through source-specific operators, typed objects, or input/output roles; avoid empty boxes with generic prose.
- A quantitative plot remains a data figure. Preserve source axes, traces, observations, legends and uncertainty bands as a source crop or a faithful data reconstruction; do not convert it into a mechanism diagram.
- Review each source figure before naming its operators. Do not infer FPN, attention, or other architecture terms from the paper title alone; use the actual figure's labels and topology.


## Cases 41–44: mandatory source selection, semantic density and delivered-render gate

See `docs/CASE41_44_FIGURE_TRIAL_LESSONS_20261130.md` for evidence and case-specific corrections.

- **Source suitability comes first.** Judge the actual reference figure's hierarchy, meaningful organization, scientific visual encodings, readable typography and essential relationships at intended size. Publication reputation is not evidence of illustration quality. Retain rejected source figures as labelled negative examples and replace unsuitable references; separately approve the replacement source and its actual reproduction. Source-only acceptance never counts as reconstructed-figure acceptance.
- **Scientific topology and visual grammar before geometry.** Preserve source-native grouping, branch/merge/feedback, individual operators within compound modules, data and scientific object types, relation direction, and source examples. Do not transform a research method into a generic card workflow; a labelled box cannot substitute for a required source-visible internal mechanism.
- **Reclaim unproductive internal whitespace.** Inspect every panel against the source at matched width. Restore missing meaningful marks or compact oversized containers; preserve intentional separation. Large enclosing boxes and full-canvas extents are not semantic occupancy. Relative edge/sparse-tile diagnostics identify problems only; never add filler or optimize these numbers as a proxy for academic quality.
- **Use graded editability.** Prefer native scientific components, editable text and connectors; use source-specific vector contours for distinctive artwork when needed. Record localized raster provenance and editability boundaries. Native object count or vector contours alone do not establish semantic editability or fidelity. Keep quantitative plots/data and uncertainty correct and distinct from mechanism drawings.
- **Actual delivered-render review is mandatory.** For B04 review packets run `python tools/audit_batch04_rendered_quality.py --review-dir path/to/packet` to inspect native text and source-relative density; its SVG preview is diagnostic only. Render the delivered PPTX on a recorded Office-compatible host and inspect real final-size output for clipping, line crossings, default shadow effects, missing glyphs and topology. User or independent reviewer rejection overrides technical PASS. PowerPoint 2016 real-host review remains a separate gate.
- **Freeze positive and negative evidence.** Store exact accepted revision hashes and rejected versions. Keep source approval, actual reproduction visual approval, independent scientific review and real-host acceptance distinct; do not advance the next four-case reproduction batch until the pending replacement reconstruction has itself been presented and approved.


## Cases 45–48: illustration-learning value gate for training cohorts

- For skill-training reproduction batches, reject photo/screenshot-dominated figures and generic workflow charts even when the originals look polished. Select complex source-visible scientific structures that require actual construction: typed tensors, matrices, graph edges, geometric/physical primitives, mathematical operations, nested operators and computation dependencies.
- For B06 cases 49–52, select photo-free mechanisms and target zero raster/picture objects in delivered PPTX. Never replace an essential observation with invented graphics or omit source content silently: instead select a different source or explicitly freeze the eligible subfigure. Normal research figures may use scientifically necessary imagery with provenance.
- Distinguish editable source-vector contour recovery from semantic reconstruction. Require parameterized scientific primitives, stable component identities and source-derived topology; demonstrate transfer with a valid independent parameter or topology variation. Shape counts, raster area and source similarity are diagnostics only.
- Audit actual PPTX picture objects and actual rendered content, including source-derived picture area and role, typography, arrow endpoints and shadows. Keep source-selection, user visual acceptance, scientific correctness and Office-host acceptance distinct. See `docs/CASE45_48_FIGURE_TRIAL_LESSONS_20261130.md`.


## Cases 49–52: architecture-level composition training gate

- Retain basic tensor, graph, tree/mask and numerical-symbolic primitives as foundation references, but do not select further standalone basic mechanisms as complex training examples. Zero raster assets, native-object counts and local parameter variation do not establish architecture-level composition ability.
- For cases 53–56 and subsequent training cohorts, prefer complete complex scientific workflows or organizational/method architectures over isolated operator figures. Require substantive source-visible evidence of scientific scope, hierarchy, dependency, varied visual grammar, nontrivial composition, and transferable architectural capability. Review the real source artwork and caption before selection, document rejection reasons, and use `dist/skill_tests/batch06/complex_architecture_selection_rubric.json` for the manual intake review.
- Use source-supported multi-stage, multi-branch and cross-level organization where the science warrants it. Preserve nested computation, real merge/branch points, interfaces, interaction and feedback; never invent complexity merely to meet a visual criterion. Avoid generic rectangular workflows or decorative detail. Keep scientific mechanism density, typography and actual final-size rendered review as separate requirements.
- Require an independently source-derived hierarchy and critical-edge checklist, whole-figure composition review, editable semantic reconstruction, and at least one bounded architecture-level adaptation or reusable component/layout test. A technically correct local operator does not substitute for a complete architecture.
- Prioritize no-photo/no-screenshot mechanism regions for training; do not strip essential evidence or ban necessary imagery from normal scientific figures. A high-quality reference with low training value belongs in the foundation library, not the complex architecture cohort. See `docs/CASE49_52_FIGURE_TRIAL_LESSONS_20261130.md`.


## Cases 53–56: scientific value and final-size type gate

- Freeze 53–56 as visually accepted reproductions, not academic-quality exemplars. Select each new reference for its distinct scientific claim and actual computational transformation. Record claim, mechanism-to-visual mapping, source-specific operators, data type distinctions, and what would be lost if the internal mechanism were replaced by a labelled box.
- A 10.5 pt minimum at 13.333-inch reference width did not satisfy user visual review. For the next architecture cohort use 12 pt minimum for normal labels, target 14–16 pt for principal scientific labels, and stronger module headings. At intended placement verify effective size; no assumption that these are universal print standards. Where dense scientific notation needs an exception, record it and provide an enlarged detail, rather than uniformly shrinking the figure. Resize containers/re-route scientific relationships before reducing typography. Inspect actual rendered PPTX, not only declared font sizes.
- Scientific value is independent of similarity, primitive counts, number of branches, and raster-free status. Preserve core scientific inputs, intermediate transformations, meaningful output quantities and the mechanism by which they are obtained. A source-grounded mechanism review must precede final visual review. Never invent scientific details for density. Avoid copied quantitative results: schematic visualizations must be visibly identified when exact data are unavailable.
- See `docs/CASE53_56_FIGURE_TRIAL_LESSONS_20261130.md`. User accepts reproduction and still requests higher scientific value; retain both assessments separately.

## Cases 57–60: state lineage, scientific interaction and local revision gate

- For repeated time/scale or layer states, record state identities, sharing versus changing parameters/topology, ordering, and actual input/output boundaries. A temporal bundle may be multiple predictions from one decode, not a recurrent chain; do not conflate them.
- For cross-modal mechanisms, explicitly map the source-supported interaction operators, directions, gate/attention inputs, updated states and residual return. For expert routing and latent compression, preserve selection, weighted aggregation, positional and latent paths with matching notation.
- For targeted revisions, freeze the baseline PPTX and non-target shape IDs/XML/order. Declare the local review region and interfaces before patching. Render before and after with the same host and dimensions and compare outside-region pixels. Any unexpected difference blocks local acceptance. Preserve font size and editability; keep accepted versions immutable.
- Review source-dependent schematic data and source-version differences explicitly. The mechanisms and localized revision evidence from cases 57–60 are in `docs/CASE57_60_FIGURE_TRIAL_LESSONS_20261130.md`. Continue to separate visual approval, independent science review and Office 2016 host verification.

## Cases 61–64: scientific correspondence and hierarchy gate

- Treat paired curves, signals, tensors, state graphs and output trees as semantic units, not decorative content. Map each input and output representation to its operator, state identity and transformation direction. Preserve source-supported temporal/scale correspondence; clearly mark qualitative curves as schematic.
- Distinguish interaction/interface nodes from domain entities. Encode incidence, relation, data and control links with distinct source-grounded line grammar and endpoints. Show the handoff to the relevant cross-modal computation.
- For staged computations and generated trees, map each operator stage to the corresponding output-depth band. Reserve hierarchy bands and vertical space before drawing; separate embeddings, predictions, heads and sampling where required. Check hierarchy and relation semantics at actual placement.
- For source-derived composites, identify every figure/region, preserve scientific interfaces, and label the output as a composite adaptation. Do not claim pixel-exact single-source reproduction.
- Freeze actual editable files, scripts, hashes and render evidence before declaring a revision complete. For local edits protect non-target XML/order and compare actual rendered pixels outside declared regions. See `docs/CASE61_64_FIGURE_TRIAL_LESSONS_20261130.md`.

## Cases 65–68: enlargement, color identity, interpretive views and open cardinality

- A local enlarged view must have a source module identity and explicit zoom relationship. Reconstruct source-specific internal arrangement and scientific curve/arrow grammar; distinguish ordered time states from attention links.
- Maintain color/mark identity between graph entities, natural-language descriptions and symbolic computational views. Keep symbolic IDs where needed for computation, but omit redundant indices from interpretation views when the source does not require them. Give relationship arrows readable heads and clear label clearance at actual placement.
- Treat ellipses, repeated-family notation and generic first/last indices as scientific content. Preserve open cardinality throughout typed encoders, K/V paths, repeated layers and merges. Never silently turn a generic family into a fixed count.
- For memory/cross-modal mechanisms, maintain independent state identities and directions. Freeze exact approved files and verify local changes with same-host render comparison. See `docs/CASE65_68_FIGURE_TRIAL_LESSONS_20261130.md`.

## Cases 69–72: source-specific visual grammar and fidelity gate

- Preserve source palette semantics, line styles, arrow endpoints/directions, branch/merge topology, repeated objects, and source-specific scientific glyphs. Never impose the default pastel palette on a monochrome or saturated source. Do not simplify away operators, tree-edit actions, subgraphs, typed nodes, equations or constraints merely to make the drawing cleaner.
- For complex mechanisms, use an overview plus one or more source-linked detail views. Keep module identity, zoom leaders, interfaces and data lineage explicit. Avoid crowding by distributing scientific content across slides rather than shrinking fonts or deleting semantics.
- Source PDF vector geometry can serve as a fidelity scaffold when semantic redraw loses source grammar. Prefer native DrawingML paths and recover safe text spans as editable text. Clearly disclose outlined math/text and source-native raster exceptions. Vector tracing is source-faithful reproduction, not proof of original scientific understanding or independent illustration generation.
- Review each arrow and connector against the source, including start/end/direction and causal/visibility rules. Render the actual PPTX, inspect source palette and critical edge topology, and provide provenance and editability boundaries. Keep visual acceptance, scientific review and Office-host verification distinct.
- See `docs/CASE69_72_FIGURE_TRIAL_LESSONS_20261130.md` for case-specific evidence and transfer lessons.

## Cases 73–76: source-panel completeness and overview/detail correspondence

- Before drawing, inventory every source panel, subpanel, inset, legend, image region, and mechanism. Map each to an overview or detail slide in a source-to-slide coverage matrix. Do not replace a missing scientific panel with a text-only placeholder. Use linked zoom insets or matching identifiers so the overview and detail views correspond.
- Inspect all slide edges and corners, especially lower/right regions, after rendering. Bounds and font checks do not prove source-content completeness. Compare every source panel with its assigned reproduction region.
- Keep complex high-level organization intact on the overview; move internal detail to dedicated slides when needed, preserving module identity and interface mapping. Avoid compressing a multi-agent control hierarchy into a generic pipeline.
- Retain source-native scientific images when they carry actual field, coefficient, observation or solution information. Record provenance and image editability boundaries; do not replace them with invented or merely symbolic fields. Keep computational operators, arrows and labels editable where possible.
- See `docs/CASE73_76_FIGURE_TRIAL_LESSONS_20261201.md` for the accepted 73–76 examples and review evidence.

## Case 77 VMamba: full mechanism and panel coverage gate

- For state-space vision models, preserve the four distinct 2D traversal orders, independent scan paths, inverse reorder and shared merge. Do not flatten cross-scan to a single token sequence.
- Expand continuous SSM, discretization, input-dependent Delta/B/C, recurrent state and associative scan. A generic state-space box is insufficient.
- Differentiate Mamba/VSS variants by their true branch topology, gates, normalization, residual additions and operator substitutions.
- Preserve ablation steps, metric values and baseline comparisons as scientific evidence. Use source-to-slide coverage for every panel, legend and inset; no text-only substitute for a missing source figure.
- When dense, separate overview and detailed mechanism slides while preserving their cross-reference. Keep equations/computation editable and disclose source-native image regions.
- See `docs/CASE77_VMAMBA_R2_FIGURE_TRIAL_LESSONS_20261201.md` for the accepted R2 evidence and transferable restoration practices.

## Cases 77–78: readable topology and connector-routing gates

- For presentation-sized scientific figures, use at least 14 pt for diagram labels, relation names, operators, topology captions and batch markers. Header descriptors and source/footer metadata may remain 12 pt. Do not treat a 12 pt minimum as sufficient for dense projected diagrams.
- Connector endpoints must terminate at node/operator boundaries, not pass through their centres or text. Place relation labels in whitespace, not on top of arrows or nodes.
- Prefer orthogonal routing through gutters between modules for CPU/GPU, memory and gradient buses. Keep dashed route lines outside text boxes and module interiors. Remove vertical separators that cross workflow boxes; use batch IDs or lane annotations instead.
- When topology cards are crowded, increase card area or split the taxonomy across more pages. Do not shrink labels or collapse distinct operators to preserve a one-page layout.
- After rendering, inspect each slide at actual presentation size for connector-through-label/module collisions, line direction, text wrapping and lower/right-edge clipping. Shape bounds and object counts alone do not establish visual quality.
- See `docs/CASE78_SMORE_R6_TYPOGRAPHY_CONNECTOR_REPAIR.md` for the R6 accepted repair pattern and audit evidence.

## Scope

The presentation profile supports projected defense slides. The publication profile re-lays out the same science for a named journal's final dimensions; its automatic checks are a technical preflight. Evidence status describes how directly a source supports the figure, separately from the output profile. This skill does not certify journal acceptance or make unsupported statistical, biological or engineering claims.

## Profiles
- A: black-and-white academic framework, Times New Roman, thin strokes and restrained section boundaries.
- B: engineering system flow, Microsoft YaHei, muted pastel modules, feedback and state transitions.
- C: source-matched journal/network figure, paper-specific typography, graph nodes/edges, sensor waveforms, pooling geometry, readout and fusion layout.

## Neutral-first journal visual style

For original academic figures and remakes of existing figures, use a **neutral-first, source-matched journal style as the default starting point**. This is not a universal monochrome template: transfer the actual reference paper's visual grammar when it has a justified scientific role.

- Start from a white canvas, near-black text, dark neutral outlines and grayscale structural fills. Avoid assigning a different pastel panel color to every module by default.
- Use accent color only for source-grounded scientific identities or paths (for example, a primary learned-feature path versus a separate physical guardband). Reuse the same encoding consistently. One or two accents are often enough; there is no fixed color quota.
- Let geometry, topology, line style, spatial grouping and internal marks carry scientific meaning. Do not use color as a substitute for object type, operation or edge semantics.
- Keep ordinary labels black/dark gray. Avoid colored headings and colored explanatory prose. Preserve essential symbols, dimensions, units and branch labels.
- Do not flatten or rasterize a style remake. Keep tensors, nodes, edges, operators, labels and annotations as editable native/vector objects.
- Review both the color render and a grayscale render at final placement. The figure must retain its main hierarchy, node/edge distinctions and reading path in grayscale; accent colors must also have sufficient contrast on their actual background.
- Record the reference style anchors (background/panel treatment, outline and line-weight hierarchy, typography, fill/white-space ratio, accent-color semantics, geometry and composition). A palette swap alone is not a style transfer.

The implementation checklist, style audit template and the first AstroGraph baseline are in [NEUTRAL_FIRST_JOURNAL_STYLE.md](docs/NEUTRAL_FIRST_JOURNAL_STYLE.md). Trial 38 R6 is a **candidate baseline**, not an independently accepted or release-qualified template; adapt its accents to each figure's actual science rather than copying blue/orange mechanically.

## FigureSpec

The UCI Wine scatter and distribution examples test a second chemistry dataset using `specs/wine_charts_v76.json`, `python tools/build_wine_scatter.py` and `python tools/validate_wine_scatter.py`. Its source does not report physical units for the selected measurements; the numeric axes disclose this, and coded cultivars are not named varieties.

`tools/chart_data.py` loads both datasets with source hashes and row links. `tools/chart_contract.py` enforces sample size, source and derived fields, axis type/unit/domain/category coverage, zero policy and bootstrap definitions across both datasets; run `python tools/test_chart_contract.py` when changing either contract. Other chart renderers still need dataset-specific adaptation.

Canonical source is JSON under `figure_specs/`. Render SVG and editable native PowerPoint from the same FigureSpec. C01 primitives include text, rect, trapezoid, line, polyline, ellipse, sensor and graph. F07 also uses grid and stack_grid. FigureSpec also supports editable freeform polygons and rotated text for paper-specific silhouettes and spatial labels; compare these primitives in the exported PPTX/PDF, since an SVG preview can hide a PowerPoint geometry error. For ML method figures, call the parameterized native components in `tools/ml_figure_components.py` after checking the source grammar; see `docs/ML_COMPONENT_PRESETS.md` for ports, visual bounds, examples and limits. GAT and DETR cross-family trials in `docs/ML_CROSS_FAMILY_TRIAL_2026-11.md` show why visible group ports, per-head checks, arrowhead scale and rendered math labels matter. The component gallery tests parameterized drawing; the Wide Residual Networks Figure 1 trial tests reuse within the residual family. Neither establishes speed or accuracy on a frozen, independent paper set.

Before drawing, write a FigureContract with one defensible claim, output mode, evidence status and unverified items. Every FigureSpec element must have a stable ID, semantic role and evidence reference. EvidenceRecords include a local source file hash and a precise local locator; when the primary artwork is not stored locally, state that the hash covers the evidence ledger rather than the original artwork. Validate against `specs/figure_spec_v76.schema.json` and run `python tools/validate_scientific_ir.py`. For C01, declared critical relations must agree with visible connectors in both `specs/c01_expected_topology_v76.json` and `specs/c01_standalone_expected_topology_v76.json`.

For quantitative figures, define source file/hash, row unit, variable units, sample size, transformations, chart kind, numerical axis domains and zero policy, and the meaning of each statistic/interval before rendering. Declare every derived axis/group field with its unit, source columns and calculation rule. Specify model algorithm, data split, tie handling and compared feature sets as structured fields that the builder and validator both use; do not let a renderer invent predicted labels or summary measures. Disclose why a numerical axis excludes zero. Use `specs/iris_charts_v76.json` for scatter, distribution, point interval, confusion matrix, ablation and trend interval examples; run `python tools/build_quantitative_examples.py` and `python tools/validate_quantitative_examples.py`. Preserve row-level links for raw points and calculation links for summaries; check plotted coordinates and summary geometry against their source values. Separate coincident or closely spaced raw points with bounded display-only offsets, keep summary marks clear of them, and disclose offsets in the caption; never silently hide observations. A preview chart is not evidence for an unprovided statistical claim.

Each quantitative FigureSpec records a canonical SHA-256 of its complete ChartSpec. Keep the ChartSpec, source data and FigureSpec together; `validate_scientific_ir.py` checks the digest, the embedded chart definition and source metadata against that exact configuration. The FigureSpec schema requires quantitative data-lineage fields. The independent review template separately locks the raw ChartSpec file hash, so configuration edits require a fresh review.

For image panels, retain raw image hash and license, calibration, crop/stitch/LUT/intensity history, scale bar calculation, linked quantification and text descriptions. The CC0 cell example is built with `python tools/build_image_quant_example.py` and checked with `python tools/validate_image_quant_example.py`. A raster picture is permitted only for a disclosed source image, never as a flattened substitute for editable axes and annotations.
If a source-paper photo or result crop is embedded for local comparison, give it a separate `source_artwork_excerpt` evidence record with file hash, page/crop locator and rights status. Describe any annotations already inside that crop as raster; do not call them editable because the surrounding method diagram is native PowerPoint.

Run `python tools/check_scientific_accessibility.py` before review. This project preflight checks text at 4.5:1 and essential chart marks/lines against the white plotting area at 3:1, then generates grayscale and approximate color-vision previews. These thresholds draw on WCAG non-text contrast guidance but do not certify a PPT or journal figure as WCAG conformant; inspect the actual delivery size and adjacent backgrounds manually.

Use `presentation` for projection QA and `publication` only after checking the target journal's current final-size and file-format rules. Both modes use the same scientific relationships and source data. Record actual PDF renderer, canonical hashes of generation-pipeline sources, and manual final-size inspection separately from automated checks. See `docs/SCIENTIFIC_FIGURE_GAP_AND_UPGRADE_PLAN_2026.md`.
Run `python tools/validate_output_profiles.py` to enforce the declared presentation size and minimum text floor. The 9.5 pt floor is a preflight threshold, not proof of projected readability. Publication builds require a journal-specific target contract; see `specs/output_profiles_v76.json`.
For a concrete publication example, run `python tools/build_publication_example.py` after the Iris build, then validate `python tools/validate_publication_example.py`. Record the journal, main/extended/supplementary figure class, current author-guide check date, maximum height and preferred submission format before building; these rules differ by figure class. The Q03 Nature-size main-figure panel reuses the same source rows and bootstrap summaries while changing layout and type size; its caption is in `docs/Q03_NATURE_PUBLICATION_CAPTION.md`.
Before delivery, run `python tools/validate_render_record.py`, `python tools/validate_render_semantics.py`, and `python tools/validate_legacy_label_parity.py`. The first checks canonical SVG/PPTX payloads, the committed Windows PowerPoint PDF export attestation and embedded PDF font names against the requested family; the second compares rendered scientific labels across SVG, editable PPTX and PDF; the third checks the five migrated figures against committed pre-V7.6 labels with only the documented C01 publisher-source correction allowed. B01/F07 did not have committed PPTX at that baseline, so their current PPTX is compared against the historical FigureSpec. The historical check needs full Git history. Font-name checks cannot establish every glyph's appearance, so inspect the final-size output as well. Regenerate the export record only on the actual export host after running `tools/export_quantitative_pdf.ps1`.

For release evaluation, run `python tools/validate_research_benchmark.py` and apply the anchored six-dimension rubric and all hard failures in `specs/research_figure_benchmark_v76.json`. Every dimension must meet the stated score floor; no average score overrides a critical relation/value error, unclear source status, undisclosed image processing or unreadable content. Use `docs/SCIENTIFIC_FIGURE_V76_COMPLETION_AUDIT.md` to distinguish current machine evidence from still-missing human checks. Automatic checks are a preflight; record independent domain review separately.
Before naming a build stable, prepare an unfilled review file with `python tools/validate_release_readiness.py --prepare review.json`. Assign each of the 15 tasks to an independent reviewer whose declared expertise covers that task's benchmark discipline. Reviewers first inspect sources and figures without the benchmark expectations or implementation notes, recording task-level initial scores and evidence. They then inspect the specs and known traps, reconcile differences, and record source checks, six evidence-backed final scores, final-size inspection and hard failures. Run `python tools/validate_release_readiness.py --review review.json`; any missing review, mismatched reviewer field, changed SVG/PPTX/PDF/preview hash or hard failure blocks release. The gate verifies the review record, not the actual order of inspection. The in-memory tests in `tools/test_release_readiness.py` are synthetic and do not count as an actual review.
For a portable handoff, create two separate archives: `python tools/prepare_scientific_review_bundle.py --stage initial --output initial_review.zip` and `python tools/prepare_scientific_review_bundle.py --stage reconciliation --output reconciliation_review.zip`. Send the initial archive first and freeze each reviewer's scores and evidence before sending the reconciliation archive. The first contains only sources, figures and a neutral initial form. The second contains task inputs, builders, validators, expected findings, known traps and an unfilled JSON template; it can rebuild the quantitative figures and recheck canonical output hashes. File names and source documents may still disclose the project version. Neither archive asserts reviewer approval.

## Deck planning (V7.5 draft)
Before drawing, create a DeckSpec with audience, time budget, narrative order, delivery requirements and ordered SlideSpecs. Each SlideSpec needs one defensible claim, source evidence/status, page role, layout, on-slide text and speaker notes. Keep FigureSpec scientific topology independent of style and page layout. Derive a SourceStyleSpec from 5–7 evidenced visual anchors. Follow `docs/DECK_PLANNING_V75.md` and validate the example contract with `python tools/validate_deck_spec.py`.

## C01 source-matched pattern
FBG: sensor rows and waveforms → OCF/notch filter (operational component suppressed; subtle fault cues clearer) → band-pass filters → frequency-band subgraphs → connected total graph → SEANet input. Show inter-band links schematically when the exact adjacency is unavailable; do not depict a star aggregation as the graph topology.
SEANet: Input → first GCN → first pooling → second GCN → second pooling → upper SR → summation → Dense → fault class. Input also enters the energy-assist module, which feeds the first GCN; the first pooling branches to a lower SR that also feeds the summation. Do not draw an EA-to-lower-SR shortcut.
The paper text defines SR as sensitivity-aware readout. Sensor photographs may be replaced with vector silhouettes when vector-first output is required; disclose this. Graph coordinates remain schematic unless a numerical adjacency matrix is available.

## Composite defense-slide layout
When the user wants the complete method on one slide, use the V7.4 layout:
- Two related figure panels stacked in the left column.
- Reading guide, evidence boundary and citation in the right column.
- Reflow dense modules for the narrow panel; do not uniformly scale a full-width diagram.
- Keep the two-slide V7.3 version as the detail/teaching alternative.

## QA
Verify topology and terminology against the paper/caption/official code. Render the complete deck to PDF. Check text overlaps, line-through-node/text occlusion, clipping, out-of-bounds objects, SVG validity, raster objects and theme shadows. For a source-matched redraw, compare the final rendered image side by side with the cited source figure and record material visual differences and their scientific effect. Do not claim pixel identity without high-resolution source and direct overlay.

Current C01 composite QA: 241 native shapes; 46 text boxes; zero text-box intersections, out-of-bounds objects, raster pictures and theme shadows. Five upper-panel, one cross-panel and eleven lower-panel critical relations are checked against visible connectors. The standalone diagnosis figure has twelve checked routes. The publisher graphical abstract confirms total graph → SEANet input, EA → first GCN, first pooling → lower SR, and summation → Dense; see `docs/C01_V76_SOURCE_CORRECTION.md`. Windows PowerPoint 16.0 PDF/PNG export was inspected. Independent domain/final-size review remains pending; pixel identity is not a target for this reflowed structural redraw.
