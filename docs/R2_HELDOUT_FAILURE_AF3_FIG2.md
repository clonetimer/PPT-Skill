# R2 negative-case review — AlphaFold 3 Figure 2

**Status: REJECTED — negative example. Not a successful held-out pressure test.**

Date: 2026-11-29  
Repository baseline: `5bc34491904f3540638d85e27f3db7440fa201d5`  
R2 branch: `feature/r2-high-fidelity-reconstruction-20261129`

## User review

The user rejected this attempted reproduction as not meeting academic figure requirements. The explicit findings are:

- Overall organization is poor.
- Elements are spatially scattered.
- The result is a negative example, not a candidate to approve or use as a positive style template.

This assessment takes precedence over element counts, JSON validity, declared semantic edges or any automatic score.

## Correction to the previous progress report

The previous assistant report incorrectly implied that the original publisher figure had been inspected and that the source-aligned composition was established. That claim was not supported by the actual work completed in this session: the source PDF/image was not fetched, hashed and visually inspected before coordinates were authored. The attempted panel geometry and many element positions were manually estimated from textual figure information. No verified original-image overlay, final PowerPoint-host export or independent domain review was completed.

The prior counts (384 FigureSpec elements, 147 visual units before later mapping completion, and 29 declared critical relations) describe authored metadata only. They are not evidence of academic quality, source fidelity or a passed pressure test.

## Failure diagnosis

| Failure class | Status | Finding |
|---|---|---|
| Global composition | **FAIL** | The whole figure does not read as one coherent academic composition. |
| Spatial cohesion | **FAIL** | Local objects are distributed without sufficiently strong grouping, alignment and visual continuity. |
| Visual hierarchy | Not verified | No independent hierarchy review was completed. |
| Source fidelity | Not verified | Source pixel regions and visual anchors were not verified against the actual original figure. |
| Scientific topology | Not independently verified | The topology graph was authored alongside the drawing, not independently derived and audited against the source image. |
| PPTX editability | Not verified | The spec describes intended native objects; a final exported PPTX was not audited. |
| Final-size rendering | Not verified | No verified PowerPoint-host final-size export was reviewed. |

## Root causes

1. **Composition was not frozen first.** The workflow proceeded to many local visual units and coordinates before producing and reviewing a coherent whole-figure composition blueprint.
2. **Coverage was mistaken for quality.** Counting elements, units and declared edges says nothing about panel balance, hierarchy, density, alignment, negative space or reading flow.
3. **Source geometry was guessed.** The source image and crop were not verified before target coordinates and source bounding boxes were authored.
4. **No render-before-claim gate existed.** The case was described as a pressure-test candidate before a real rendered artifact had passed source-aligned visual review.
5. **The test-selection gate was too weak.** A complex-looking caption was treated as sufficient evidence of a useful holdout; complexity of content does not guarantee that the source image is a suitable or reproducible composition test.

## Required R2 changes

1. Retrieve the original PDF and selected figure page; record the actual PDF hash, page crop hash, page locator and licence before drawing.
2. Inspect the entire source figure at high resolution. Freeze source-pixel panel bounds and 5–7 visible style anchors; do not infer coordinates from caption text.
3. Create a composition blueprint before recursive object decomposition. It must define panel bounds, panel purpose, hierarchy, reading path, density, alignment groups, negative-space regions and connector corridors.
4. Require an explicit composition review before creating the visual-unit tree or element mappings. A rejected or unreviewed blueprint blocks drawing. The neutral skeleton renderer is `tools/render_composition_skeleton_v2.py`; its `--allow-rejected` option is only for inspecting a negative fixture, not for approval.
5. Only after composition approval, create the visual-unit tree, independent topology graph and source-to-PPTX element mapping.
6. Render an early low-detail composition skeleton first. Inspect the full page at final size and correct macro layout before adding dense local details.
7. Use region metrics only as diagnostics. No SSIM, pixel similarity, shape count or edge count can override a global-composition failure.
8. Keep this attempt unchanged as a negative regression sample. Do not cosmetically repair it and relabel it as a successful holdout.

## Disposition

- Preserve the FigureSpec and reconstruction record under `dist/skill_tests/heldout_failures/`.
- Remove it from the production `figure_specs/` corpus so it cannot be treated as an approved FigureSpec or a successful benchmark item.
- Mark all source-visual, editability and final-size gates as not passed/not verified.
- Do not begin the next four-paper batch.
- After the composition-first gate is implemented, select a different unseen complex paper figure for the actual R2 holdout. Freeze the R2 implementation before the new holdout is disclosed to the builder.
