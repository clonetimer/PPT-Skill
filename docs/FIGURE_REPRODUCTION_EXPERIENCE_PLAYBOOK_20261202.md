# Scientific figure reproduction experience — consolidated for local Skill use

Date: 2026-12-02
Scope: Cases 28–79, with Case 79 MetaGPT as the latest unresolved reproduction.
Status: reusable engineering guidance; Case 79 is **not approved**.

## 1. Non-negotiable order of work

1. **Select a suitable scientific source.** Inspect the actual source figure, caption, relevant equations and method/code. A prestigious paper is not automatically a good reproduction target. Reject figures whose visual structure is too weak, too ambiguous or too dominated by photographs for the intended skill-training objective.
2. **Freeze the whole-page composition first.** Record figure archetype, panel bounds, hierarchy, reading direction, density, grouping, whitespace and connector corridors. Review a low-detail skeleton at the intended slide size before decomposing the figure into atomic objects. A weak page composition cannot be repaired by adding more shapes.
3. **Freeze scientific meaning independently of drawing.** Create a source-derived inventory of objects, data/artifact types, operations, ports, directed relations, branches, feedback and panel-specific details. Derive critical edges from the source, not from the rendered drawing.
4. **Map every source unit to the output.** Maintain stable IDs, source crop/bounds, target bounds, semantic type, implementation route and review state. A coverage percentage is a completeness diagnostic, not proof of fidelity.
5. **Render and inspect the actual delivered PPTX.** Compare source and output panel-by-panel at matched size. Check topology, geometry, labels, line crossings, visual grammar, whitespace and final-size readability. Keep initial and every revision immutable.
6. **Separate acceptance gates.** Source approval, composition approval, reproduction visual approval, scientific review, Office-host round-trip and technical CI are distinct. A green CI or editable PPTX never substitutes for visual/scientific approval.

## 2. Lessons accumulated across reproduction cases

### Scientific meaning and topology
- Preserve the source's actual grouping, order, branches, merges, feedback and arrow directions. Do not turn a flexible dependency graph into a linear pipeline for convenience.
- Do not replace distinctive operations or scientific objects with generic rectangles, cuboids or text descriptions. Geometry must communicate the object/operation; color alone is not a semantic encoding.
- Distinguish data and artifact types using source-grounded internal marks and labels. A database cylinder means storage, not every structured record; do not invent internals to make an icon look technical.
- Preserve individual repeated units (attention heads, branches, graph members, channels) rather than validating only one representative member.
- Check arrow endpoints and operator ports explicitly. A connector that merely touches an operator's bounding box is not proof that it reaches the correct operand/control port.
- Preserve source-specific examples, code artifacts, equations, legends and small but meaningful visual marks. Never silently drop details to simplify layout.

### Composition and visual grammar
- Avoid turning every region into a pale card. Retain a boundary only when it represents source grouping or improves scientific decoding.
- Use the source's own visual grammar: panel hierarchy, operator silhouettes, color semantics, line weights, icon style and repetition/depth. Neutral-first is a starting point, not a mandate to recolor a source whose accents carry meaning.
- Do not force every scientific object into the same rectangular template. Use freeform contours, matrices, graphs, waveforms, spatial layouts and domain-specific marks where the source requires them.
- Remove explanatory prose that duplicates the figure; move it to captions, notes or adjacent text. Do not remove essential labels, units, mathematical symbols, branch names or evidence qualifications.
- Correct global balance before local polish. Avoid both excessive whitespace and overfilled panels. Never add filler merely to improve occupancy metrics.

### Text, layout and render integrity
- Judge text at its final placed size, not only by PPTX point-size metadata. If the figure is too dense, split it into source-faithful detail views rather than shrinking all labels.
- Check font substitution, clipping, symbol loss, overlap, line-through-text and connector-through-node intersections in the exported render.
- Keep native editable text/shapes/connectors wherever practical. Use vector/raster assets only for source-specific imagery that cannot be faithfully reconstructed, with provenance and explicit editability boundaries.
- A deck assembled from individually valid slides must be audited again as a whole; theme effects, order, scaling or assembly can reintroduce defects.
- Never let a PPTX shape count, zero-picture count, SSIM score or bounds audit become a proxy for scientific correctness.

### Review and evidence management
- Preserve source PDF and crop hashes with precise page/crop locators. Do not describe a citation-ledger hash as the source artwork hash.
- Keep a frozen source-to-slide checklist and compare every source panel, not only the most visually prominent one.
- Retain rejected examples and user rejection notes as negative training evidence. Do not relabel a rejected holdout as a success after cosmetic repair.
- Report what is source-visible, what is derived from paper text/code, what is a schematic simplification and what remains unknown.
- Keep separate immutable R1/R2/... artifacts, before/after renders, object-level diffs, audit JSON and review disposition.

## 3. Case 79 MetaGPT: concrete failure-to-repair record

Source: *MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework*, ICLR 2024, arXiv:2308.00352v7. Source PDF SHA-256:
`17582e47647fac8eaa3681feade41c8408310c4133acc5c6823565fbe880e1ac`.

### R1 source-fidelity deficiencies
- **Figure 1:** human input and acceptance/feedback were not represented with the source's prominence; the five MetaGPT phases were not clearly distinguished from the seven human SOP activities; source-specific artifact handoffs and visual grammar were replaced by generic role cards.
- **Figure 2(A):** publishing was more visible than profile-based subscription; the five message fields and sender/recipient semantics were compressed; tool affordances and directionality were not sufficiently explicit.
- **Figure 2(B):** code/execution evidence and memory/feedback details were over-abstracted; the profile's goal and coding constraints were compressed. The retry bound must be sourced to §3.3, not misrepresented as a label visible in Figure 2(B).
- **Figure 3:** the concrete 2048 development example was reduced to generic role cards and artifact lists, losing the human request, design context, code/QA handoff and source-specific instance evidence.

### R2 restored coverage
- Figure 1: three-part human SOP / MetaGPT collaboration / human interaction composition; seven SOP activities remain distinct from five MetaGPT phases.
- Figure 2(A): shared message pool, msgA–msgD, five fields (content, instruct_content, cause_by, sent_from, send_to), role publishers, Engineer subscription, tool affordances and distinct publish/subscribe directions.
- Figure 2(B): Engineer profile, Memory/history messages, code artifact, executable test decision, feedback/debugging and memory retrieval. The maximum-three-retry condition is attributed to §3.3.
- Figure 3: concrete 2048 request, Pygame/Python design context, Main/Game/GUI/Database call sequence, game loop and game-over branch, class attributes/methods, PRD, competitive analysis, task package, code and QA.

### R2 technical evidence and unresolved approval
- 10 slides; 10/10 rendered through LibreOffice PPTX→PDF→PNG at 120 dpi.
- 483 native PowerPoint shapes; 97 connectors; zero picture objects; zero out-of-bounds objects.
- 384 non-empty text runs; explicit font range 7.8–21 pt.
- PPTX SHA-256: `28f0edf37f2f974be0fa1ead11960ea656194f41c104994eb64bea005724bd06`.
- PDF SHA-256: `109fd36d474ae90a6ed51841f460be0fc8cb071048ea8e1cc7e18eb32c8dbc08`.
- Review ZIP SHA-256: `8104be000065f88da6fd9558953db98c1ff3f15ac1b6d73f0dff0b29add9837b`.

**Important:** Case 79 R2 remains an internal technical candidate, not approved. The 7.8 pt minimum is a concrete readability risk requiring final-size/projection review. Independent scientific/domain review and Microsoft PowerPoint 2016 native-host open/save/export remain pending. The 2048 board is a redraw of the source snapshot, not a newly executed game or benchmark.

## 4. Local Skill usage and delivery policy

- The repository's `SKILL.md` is the local entry point. Keep the version explicitly marked development until the independent review and host gates are complete.
- Use the Case 79 source review, R1/R2 reproduction records, source-to-slide coverage JSON and technical audit JSON as a worked example and a negative/repair history—not as an approved gold-standard image.
- The binary R1/R2 PPTX, PDF and review ZIP are separately distributed conversation artifacts; the repository currently contains their checksums and audit/coverage metadata, not the binary decks. Do not claim the binaries have been committed to `main`.
- Before the local handoff is called complete, place both requested PPTX deliverables (the source-figure reproduction deck and the original-illustration deck) in the repository's agreed asset location, verify their SHA-256 values, render them, and link them from the documentation. Keep source-paper originals and restricted assets out of the public repository.

## 5. Source records

- `docs/CASE73_76_FIGURE_TRIAL_LESSONS_20261201.md`
- `docs/CASE77_80_VMAMBA_SMORE_METAGPT_TRANSOLVER_REVIEW.md`
- `docs/CASE79_METAGPT_R1_SOURCE_REVIEW_AND_R2_PLAN.md`
- `docs/CASE79_METAGPT_R2_REPRODUCTION.md`
- `dist/skill_tests/batch13/case79_metagpt_r2_receipt.json`
- `dist/skill_tests/batch13/case79_metagpt_r2_audit.json`
- `dist/skill_tests/batch13/case79_metagpt_r2_source_to_slide_coverage.json`
