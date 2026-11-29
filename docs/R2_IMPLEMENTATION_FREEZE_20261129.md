# R2 implementation freeze — 2026-11-29

## Frozen baseline

- Repository: `clonetimer/PPT-Skill`
- Main baseline: `5bc34491904f3540638d85e27f3db7440fa201d5`
- R2 implementation freeze commit: `9c03a9a0e99e2b917b5489af5c64545da9b1b724`
- CI run: https://github.com/clonetimer/PPT-Skill/actions/runs/46237040808
- CI conclusion: success

The implementation freeze includes:

- `specs/composition_plan_v2.schema.json`
- `tools/validate_composition_plan_v2.py`
- `tools/test_composition_plan_v2.py`
- `tools/render_composition_skeleton_v2.py`
- `tools/test_composition_skeleton_v2.py`
- Composition-first workflow requirements in `SKILL.md`
- The AlphaFold 3 Figure 2 negative fixture and failure record

## What the freeze proves

- Composition plans have a versioned schema and canonical SHA-256.
- Reading order must cover all declared composition regions.
- Visual hierarchy must assign every region exactly once.
- Panel bounds must remain within the canvas.
- Approval requires source PDF and crop hashes, source-verified panel bounds and review evidence.
- Draft/rejected plans block production drawing.
- The low-detail skeleton renderer is fail-closed by default. Rejected plans can only be rendered with an explicit diagnostic-only flag.
- Regression tests cover stale hashes, incomplete reading order, invalid bounds, hierarchy errors, missing source hashes and rejected-plan blocking.

## What the freeze does not prove

- It does not automatically judge whether a composition is beautiful, coherent or academically appropriate.
- It does not prove scientific correctness, source fidelity, or native PowerPoint editability for an arbitrary new paper.
- It does not convert AlphaFold 3 Figure 2 into a passing case.
- It does not authorize the next four-paper batch.

A human whole-figure composition review remains mandatory. Visual similarity, element counts, topology coverage and schema validity cannot override a rejected composition.

## Holdout protocol

The next complex holdout must be selected from a source-disjoint case not present in the prior 1–32 trial inventory or the current repository test corpus. Retrieve and inspect its original PDF and exact figure crop; record actual source PDF/crop SHA-256 values; freeze the composition plan; render and review the low-detail skeleton; and only then proceed to recursive decomposition and full reconstruction.

Do not modify the frozen R2 implementation in response to the next holdout's visual defects without first preserving the frozen result and opening a separately identified R2.1 change. If the next holdout fails, preserve it as a negative case and report the failure honestly.
