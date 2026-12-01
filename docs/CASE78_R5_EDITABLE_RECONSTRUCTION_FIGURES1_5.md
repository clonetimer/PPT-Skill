# Case 78 R5: editable reconstruction of source figures 1–5

User identified that slides 11–12 in R2/R3 were only pasted source images and therefore not reproductions. R5 replaces the source-image-only pages with eight editable vector/text pages (slides 11–18). No picture objects are embedded anywhere in the 18-slide deck.

- 11–12: Figure 1 logical query, computation plan and grounded KG.
- 13–14: Figure 2 query instantiation, forward caching, backward verification and traversal baseline.
- 15–16: all 14 Figure 3 query topologies, split into seven per page for readability; two 2u structures and distinct inp/pni/pin operator order retained.
- 17: Figure 4 two-worker/shared CPU/GPU/AllReduce architecture.
- 18: Figure 5 four-lane asynchronous pipeline and batch-indexed events.

The editable pages use native PowerPoint text, shapes, nodes, arrows, relation edges, operators, legends and groupings. Audit: 18 slides, 1,149 native shapes, 398 connectors, zero picture objects, minimum explicit font 12 pt, zero out-of-bounds shapes, 18/18 LibreOffice renders. The original first ten slides were retained. Exact artifact and coverage matrix hashes in `dist/skill_tests/batch13/case78_r5_editable_figures_receipt.json`.

This is source-guided editable reconstruction, not pixel-perfect tracing. It awaits user review. Office 2016 actual-host and independent scientific review are not completed. Cases 79–80 remain untouched pending sequential approval. No main merge.
