# B04 user rejection and focused revision gate — 2026-11-29

All four compositions at d16cc8cb401c2d7b51e7728d4f3f2de44fac0819 are rejected by the user: excessive whitespace, undersized text, and recurrence of earlier problems. No next batch or detailed production drawing is authorized. Original source and rejected outputs remain frozen at Actions run 46270846542, artifact 15313759346.

The review found that the earlier 8.5 pt plan-level test did not inspect native PPTX text created inside renderer glyphs. It also checked panel bounds rather than how scientific content occupies the space. The source-relative render audit now reports actual PPTX font runs, edge density and sparse tiles. Edge statistics are diagnostics only: pale boxes, noise and decorative detail must not be added to game the metric. A draft or rejected plan is never accepted by this audit.

## R2 correction sequence (same four sources)

1. Preserve the rejected source/PPTX/PNG/plan hashes in the rejection ledger. Do not relabel the rejected geometry as passed.
2. Use the original source as the composition skeleton, not a generic workflow or card grid. Reclaim empty internal space by restoring actual source-specific scientific objects and operator semantics; compact panels before increasing fonts. Keep exact source topology, example values, and permitted assets.
3. For this B04 presentation review profile, screen all actual native runs against a 10 pt minimum at the current 13.333-inch reference width, target 12 pt or larger for substantive labels, and use a stronger heading hierarchy. These are provisional engineering thresholds, not a universal journal standard. If a source cannot fit legibly at the final use size, provide a separate labeled detail view rather than removing required semantics or shrinking text. Source-image typography still requires visual review. Publication and presentation size are distinct.
4. Inspect source and candidate at matched width and actual final-use size. Explicitly inspect internal whitespace, graph/node/operator detail, typographic fit, labels/line crossings, and source-specific graphics. Do not accept automatically on edge density or CI.
5. Produce real editable PPTX, actual Office-compatible PPTX renders, and immutable before/after evidence. Require renewed individual user review of all four. An SVG preview is not evidence of an Office-host PPTX render.

Case-specific correction targets and exact baseline hashes are in `dist/skill_tests/batch04/B04_user_rejection_20261129.json`. This commit freezes the failure and adds diagnostics; it does not claim the four drawings have been repaired or accepted.
