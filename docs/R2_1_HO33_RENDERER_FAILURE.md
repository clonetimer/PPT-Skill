# R2.1 trigger — HO-33 composition skeleton renderer failure

Date: 2026-11-29

## Frozen R2 evidence

- R2 implementation freeze: `9c03a9a0e99e2b917b5489af5c64545da9b1b724`
- R2-HO-33 initial holdout branch head: `ed6d181636edd27ae1d85cad855ae42ec6766f03`
- Initial composition skeleton workflow: https://github.com/clonetimer/PPT-Skill/actions/runs/46239348024
- Artifact: `R2-HO-33-composition-review`, artifact id `15301760329`

## What passed

- Original source PDF SHA-256 and embedded Figure 1 crop SHA-256 matched the frozen provenance.
- Six source-verified composition regions passed the R2 plan validator.
- The editable PPTX skeleton rendered in LibreOffice as a 3-column × 2-row grid with correct panel bounds.

## What failed

1. The SVG renderer multiplied normalized panel coordinates by a fixed 120 rather than the full SVG canvas dimensions. The generated SVG/PNG therefore placed all content in the upper-left corner. The workflow exposed this because it used SVG-to-PNG for the review preview.
2. The initial skeleton showed only panel rectangles, titles and prose claims. It did not render the five inbound routes to the central LM hub or representative internal scientific primitives. As a result, it could not adequately expose the figure's hub-and-spoke organization for whole-figure review.

The PPTX itself had correct macro panel geometry; the failure was not a source-geometry or plan-hash failure. However, the published review preview was unusable, and the skeleton lacked enough topology to evaluate the whole composition.

## Disposition

- Preserve the original R2 workflow and artifact unchanged as the failed first attempt.
- Do not mark R2 as passed.
- Implement a separately identified R2.1 revision: correct SVG scaling, render typed connectors and semantic skeleton marks, and add mutation/render regression tests.
- Keep the plan in draft status. Detailed decomposition and final redraw remain blocked until the user approves the semantic composition skeleton.
