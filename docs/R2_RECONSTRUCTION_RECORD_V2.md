# R2 reconstruction record v2 — implementation contract

Date: 2026-11-29  
Branch: `feature/r2-1-2-ho33-source-aligned-skeleton-20261129`

## Purpose

The R2.2 composition plan is the whole-figure macro gate. After that composition is approved, the full reconstruction is represented by a separate versioned record. This prevents a locally correct drawing from silently substituting for the source's hierarchy, topology or editability boundaries.

## Three independent structures

1. **Recursive visual-unit tree** — figure → panels → compound visual units → atomic scientific objects. It stores source bounding boxes, semantic types, visual grammar, criticality and parent/child identity.
2. **Independent topology graph** — source-derived nodes, ports, direction, relation semantics and critical edges. The source graph is kept separate from the reconstructed graph so edge recall is measurable and omitted links cannot be hidden by self-declared drawing metadata.
3. **Source-to-PPTX element map** — every atomic source unit maps to stable FigureSpec/PPTX element IDs, source and target boxes, connector ports, implementation route, editability boundary and review status.

## Validation

`tools/validate_figure_reconstruction_v2.py` checks:

- Unique and reachable visual-unit IDs, exact parent/child agreement and cycles (including disconnected components).
- Unique topology node/edge/port identities and valid edge endpoints.
- Critical source-edge recall from the reconstructed topology.
- Complete leaf-unit mappings, duplicate FigureSpec element IDs and source-asset references.
- Explicit editability boundaries: native shape/text/connector, SVG vector or raster source asset.
- Render-region bounds and release gates.

Use `--require-ready` only for a final release candidate. It requires all atomic units mapped, all critical source edges recovered, every mapping and render region reviewed, all technical gates passed, independent review and explicit user approval.

## Visual diagnostics

`tools/compare_figure_render_v2.py` aligns source and render regions and reports MAE, global SSIM and edge F1. The report is always marked `diagnostic_only`. These metrics help locate visual differences; they cannot certify scientific meaning, topology, editability or academic organization, and cannot override a human rejection.

## Test coverage

`tools/test_figure_reconstruction_v2.py` includes synthetic regression tests for a complete source-to-target map, missing mappings, invalid topology endpoints, cyclic visual-unit structures, raster editability declarations, release blocking and near-identical image metrics.

The current HO-33 record intentionally has no populated recursive tree or final element map yet: its composition remains draft. These structures are populated only after the whole-figure composition is approved.
