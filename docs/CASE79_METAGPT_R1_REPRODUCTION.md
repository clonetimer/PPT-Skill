# Case 79 MetaGPT R1 reproduction

## Source
- Paper: MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework
- Venue/version: ICLR 2024, arXiv:2308.00352v7
- Source: https://arxiv.org/html/2308.00352v7
- Source PDF SHA-256: `17582e47647fac8eaa3681feade41c8408310c4133acc5c6823565fbe880e1ac`
- Figures covered: 1–3

## R1 scope
1. Figure 1: human SOP stages mapped to five specialized MetaGPT roles and their artifacts.
2. Figure 1 detail: role goals, inputs and structured output contracts.
3. Figure 2 left: shared message pool and role-based publish–subscribe.
4. Figure 2 right: executable feedback, history retrieval, artifact comparison and retry loop.
5. Figure 3: SOP-driven PRD/design/task/code/QA artifact pipeline.
6. Figure 3 detail: artifact dependency graph and role-specific input/output subscriptions.

## R1 render audit
- 6/6 pages rendered through LibreOffice at 120 dpi.
- 237 native shapes; 76 connectors; zero embedded picture objects.
- Minimum diagram font: 14 pt; metadata: 12 pt.
- Out-of-bounds objects: 0.
- All six reproduction slides are editable native PowerPoint drawings.
- PPTX SHA-256: `18e7fc6044a1e52aa937409db2da4c36e3b42c4e867e15a1c58319b31261efe9`
- PDF SHA-256: `886390732f55338a60fa8d9b93db261201e72144f96b725a4c096890c6c68275`
- Review package SHA-256: `e54c5d361f852e2d02e43fb82c9559bc53d9e807cbcf0c0ed4df761272b69b72`

## Internal source-fidelity review
The original source PDF was retrieved from the verified B13 source-intake artifact; its hash matches the frozen source manifest. High-resolution source-to-render review has now been performed.

The R1 technical/render checks pass, but the internal visual review recommends R2 restoration:
- Figure 1: restore the explicit human input/acceptance-feedback lane and the source's five MetaGPT phases alongside the seven human SOP activities.
- Figure 2(A): make publish and profile-based subscribe relations explicit for the roles and restore the complete source-supported message schema.
- Figure 2(B): restore the source-specific code/execution artifact, test evidence, memory retrieval details and source-supported retry policy.
- Figure 3: restore the concrete software-development example and its intermediate design/code/QA artifacts; distinguish text-grounded explanatory additions from source-visible figure reconstruction.

Detailed findings and the R2 acceptance checklist are recorded in [CASE79_METAGPT_R1_SOURCE_REVIEW_AND_R2_PLAN.md](CASE79_METAGPT_R1_SOURCE_REVIEW_AND_R2_PLAN.md).

## Limits and status
- R1 is an immutable first-pass baseline; it is **not user-approved** and is not accepted as source-faithful final reproduction.
- Technical validity, editable-object counts and zero-overflow checks do not establish source fidelity or scientific completeness.
- Office 2016 native-host verification and independent scientific/domain review remain pending.
- Case 80 remains queued until Case 79 R2 receives user disposition.
- No main merge.


## Follow-up

R2 is now available as a separate 10-slide artifact. R1 remains immutable. See [CASE79_METAGPT_R2_REPRODUCTION.md](CASE79_METAGPT_R2_REPRODUCTION.md) and the R2 audit/receipt under `dist/skill_tests/batch13/`. R2 is awaiting user visual review; no approval is inferred.
