# Historical illustration recovery: cases 01–79 (2026-12-05)

## Library recovery evidence

A local recovery archive was assembled from 83 distinct Library files (original packets and standalone files; SHA-256 verified). Case numbers 02–79 have retrieved primary artifacts; Case 01 has a historical review record but the original file was not located.

| range | artifact class | status |
|---|---|---|
| 01 | historical review only | original missing; failed Deformable CNN invalid pair |
| 02–07 | SVG original/revision | not PPTX |
| 08–26 | 19 PPTX candidates with native shapes | historical status not reverified |
| 27 | A/B comparison PPTX | standalone reconstruction not recovered; sealed archive encrypted |
| 28–78 | 51 PPTX candidates with native shapes | historical status not reverified |
| 79 | PPTX candidate with native shapes | NOT APPROVED |

Case 79 R2 original SHA-256: `28f0edf37f2f974be0fa1ead11960ea656194f41c104994eb64bea005724bd06`. OOXML has 10 slides, 483 native shapes, zero pictures. This is structural evidence, not scientific or visual approval.

**Binary import completed by the repository owner on main.** The 79 directories and manifest are under `examples/` at main baseline `7a15f521e17b658da1bc6a1a4d4c1e7f6afe9fd5`. All 78 primary files and two Case 79 variants have matching Git blob IDs and sizes against the original, locally SHA-256-verified import package. The historical record and assets are preserved unchanged. The archive verification command checks manifest identity, SHA-256 and OOXML object counts in CI. The repository is public; preserve source licensing and private-source boundaries. No wholesale original trial packages were added.

## Integration provenance

This branch integrates the stack #10 → #17 → #20 and the independent #22 branch, preserving the latest main composition/visual quality gates from #24. The root Skill keeps main's existing rules and links separate detailed PDF/V8 and scientific-figure workflows. The renderer retains the existing optional source-ID tagging mode and uses explicit element-ID naming on the new scientific/single-page paths. All combined-head checks must run before merge; actual Office2016 runtime and human scientific acceptance remain separate. Case 79 stays rejected.

Actual asset directories: `examples/case_001/` through `examples/case_079/`; [index](../examples/INDEX.md), [manifest](../examples/manifest.json), verifier `tools/verify_historical_cases.py`. Do not count missing files, SVG originals, or comparison-only PPTX as approved editable reproductions.
