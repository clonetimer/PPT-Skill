# R2 High-Fidelity Figure Reproduction Implementation Plan

> **For agentic workers:** Execute task-by-task on the existing scientific-visual-planning branch. Use the current FigureSpec renderer and R01–R09 gate; do not create a second renderer.

**Goal:** Add source-analysis, recursive visual-unit, style-anchor, topology-mapping and render-critic capabilities, then pressure-test them on AlphaFold 3 Figure 2.

**Architecture:** Reference PDF analysis → reviewed R2 contract → source-specific FigureSpec → native PPTX/SVG → LibreOffice PDF/PNG → structural/text/style critic and manual review.

**Tech Stack:** Python 3.12, PyMuPDF, Pillow, existing python-pptx renderer, LibreOffice. No new mandatory dependency.

**Spec:** docs/superpowers/specs/2026-11-29-r2-high-fidelity-figure-reproduction-design.md

## Global Constraints

- Preserve all existing FigureSpec, FigurePlan, R01–R09, chart and deck tests.
- Never infer semantic edges solely from geometric proximity.
- Source-analysis output is draft evidence until reviewed.
- Every critical source mark and relation has an independent source-derived record.
- Every visual unit, mark and relation maps to output elements.
- The held-out PDF is downloaded in CI; do not commit the full paper or page image.
- The AlphaFold 3 figure must preserve source composition and keep meaning-bearing structures native/editable.
- Automated visual comparison cannot set human review to approved.

## Review Focus

- Panel a's pair/single stream handoff and residual branches must remain distinct.
- Panel b's per-token and per-atom streams must remain distinct through local/global attention.
- Panel c's inference and training diffusion paths, shared weights, rollout and stop-gradient must remain correctly connected.
- Panel d's axes, eight metric series, raw scatter, fine-tuning boundaries and 97% markers must be preserved from the source.
- A missing panel, triangle operation, residual edge, conditioning path, stop-gradient, plot series or stage marker must fail.
- A style-anchor score cannot hide a topology failure or unresolved scientific ambiguity.

---

### Task 1: RED baseline and R2 contract tests

**Files:**
- Create: tools/test_figure_reproduction_r2.py
- Modify: .github/workflows/validate-assets.yml

- [x] Add baseline assertion documenting that the existing 12-glyph FigurePlan rejects the AlphaFold 3-specific triangle_update kind instead of inventing a generic box.
- [ ] Add failing tests for source PDF analysis, style-anchor count, visual-unit tree validity, mark/edge mapping, direction mutations, stale reference hashes, text recall, comparison output and non-self-approval.
- [ ] Wire the test file into CI and observe the expected RED failure before implementing the module.

### Task 2: Reference PDF analysis

**Files:**
- Create: tools/reference_figure_analysis.py
- Create: tools/test_reference_figure_analysis.py

- [ ] Extract page text spans, vector drawing items, image blocks, font/style statistics and crop preview with PyMuPDF.
- [ ] Record source SHA-256, page index, crop coordinates, page dimensions and analysis limitations.
- [ ] Add synthetic-PDF tests for text, drawings, crop and hash stability.

### Task 3: R2 reproduction contract and mapping validator

**Files:**
- Create: tools/figure_reproduction_r2.py
- Modify: tools/academic_delivery_gate.py only where needed for high-fidelity extension checks.
- Modify: tools/test_figure_reproduction_r2.py

- [ ] Validate 5–7 source style anchors with precise locators.
- [ ] Validate visual-unit parent tree, normalized source bboxes, route/editability/risk fields and unique IDs.
- [ ] Validate source marks and independent expected relations.
- [ ] Validate complete source-unit/mark/edge mapping to FigureSpec element IDs and actual PPTX shape names/IDs.
- [ ] Add mutations for missing unit, mark, relation, reversed edge, wrong endpoint, unknown output element, stale source hash and cyclic tree.

### Task 4: Source/render comparison critic

**Files:**
- Modify: tools/figure_reproduction_r2.py
- Create: tools/test_figure_reproduction_critic.py

- [ ] Extract candidate PDF text and compare required source labels.
- [ ] Report source-unit, source-mark and expected-relation coverage separately.
- [ ] Generate source-crop/candidate/difference comparison board.
- [ ] Record geometry/style observations separately from semantic/topology results.
- [ ] Always leave visual review pending; no numeric or global similarity score can auto-approve.

### Task 5: Complex held-out AlphaFold 3 Figure 2

**Files:**
- Create: dist/skill_tests/r2_holdout_af3/SOURCE.md
- Create: dist/skill_tests/r2_holdout_af3/source_contract.json
- Create: dist/skill_tests/r2_holdout_af3/expected_topology.json
- Create: dist/skill_tests/r2_holdout_af3/source_style.json
- Create: dist/skill_tests/r2_holdout_af3/figure_spec.json
- Create: tools/build_af3_holdout.py
- Create: tools/validate_af3_holdout.py

- [ ] Pin the Nature version-of-record PDF, DOI 10.1038/s41586-024-07487-w, page index 2 / printed page 495, CC BY 4.0, and Figure 2 crop.
- [ ] Inventory panels a–d, all pair/single streams, triangle operators, residual routes, diffusion conditioning and attention blocks, training/rollout paths, stop-gradient marks, plot axes/series/markers, and all critical connectors.
- [ ] Freeze style anchors before rendering.
- [ ] Build the source-matched FigureSpec and editable PPTX/SVG.
- [ ] Export PDF/PNG with LibreOffice and run R01–R09 plus R2 validation.
- [ ] Run mutations removing each panel, triangle operator, residual edge, conditioning stream, attention block, shared-weight relation, stop-gradient, plot series or phase marker; all must fail.

### Task 6: Skill integration, CI and review packet

**Files:**
- Modify: SKILL.md
- Create: docs/R2_EXTERNAL_SKILL_METHODS_REVIEW.md
- Create: docs/R2_HIGH_FIDELITY_REPRODUCTION_WORKFLOW.md
- Modify: .github/workflows/validate-assets.yml
- Modify: README.md / manifest only if the current package contract requires it.

- [ ] Add the source-analysis → visual-unit tree → topology graph → style-anchor → native rebuild → comparison workflow to SKILL.
- [ ] Record which external methods were adopted, adapted or rejected.
- [ ] Add CI for the R2 tests and AlphaFold 3 held-out build; upload source crop, comparison board, PPTX, SVG, PDF, PNG and QA report.
- [ ] Verify all existing CI checks remain green.
- [ ] Preserve the first rendered candidate and every repair as separate revision-bound evidence.

## Release boundary

R2 capability upgrade is technically ready only when the new tests and existing regression suite pass, the AlphaFold 3 held-out mutation tests reject missing scientific relations, and the actual PPTX/PDF/PNG have been visually inspected. The held-out case still requires user approval. Do not start the next four-example batch before that approval.
