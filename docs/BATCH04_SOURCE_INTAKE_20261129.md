# B04 source intake and integrity record

**Date:** 2026-11-29  
**Workflow:** https://github.com/clonetimer/PPT-Skill/actions/runs/46252323710  
**Workflow artifact:** `B04-original-sources-and-crop-candidates` (artifact id `15307005176`)  
**Branch:** `feature/batch04-real-figure-reproduction-20261129`

All four original PDFs were retrieved, their SHA-256 values frozen, and the target figure crops visually inspected. The PDF and figure-image hashes are independent. The source URLs and full crop metadata are retained in `dist/skill_tests/batch04/B04_source_manifest.json` and `B04_source_intake_receipt.json`.

| Case | Figure | PDF page index (0-based) | PDF SHA-256 | Figure crop SHA-256 | Crop dimensions |
|---|---:|---:|---|---|---|
| B04-33 | MBRANet Figure 2 | 3 | `c50fd91ace04836ea2e91b394f4e715a1b1461cb4e9e117bd0bd0d3f387e6231` | `a569344dac61d9113f452ea5184ebe13ed9f5e66eee1381a4f91494dd0a990a4` | 1772 × 973 |
| B04-34 | Edge-Aware GNN Figure 2 | 4 | `87b0c4f2ede0a8df86e4d1576274fb8b13938164e2e6b462e0e38a73cd81ea71` | `d0ba38a97ab1e866ce47e2ddc830ee5fc33bcbb1411b2007801f64d6f6f39700` | 2168 × 1492 |
| B04-35 | LLM multi-agent survey Figure 1 | 1 | `c39a7abf36a6df397138177cde5fe7015f120a9670438e91e357c6e1031555ce` | `918b32f4456c10027f9e492218221b1751aeb640fcfae4ce62721be92a51a848` | 1946 × 1141 |
| B04-36 | Hybrid Bayesian PINN Figure 1 | 1 | `0303d072aec5fc6e48b4c487b8ceba7d20c0008512523c3177df627201c5ab69` | `d9831c20a7854fed242105806da5094e6ce4a78b86e11d594a134e3d2188cb45` | 2010 × 824 |

## Extraction decisions

- **B04-33:** use the original full-size Springer figure image. The PDF page also contains separately placed image objects, so the largest embedded image alone is not the whole figure.
- **B04-34:** use a high-resolution crop rendered from the original PDF page at the recorded page bounds `[38, 75, 580, 448]` PDF points. The PMC XML figure asset (655 × 516) is retained as a secondary source check. PMC OA metadata reports `CC BY`; the exact licence version is not specified.
- **B04-35:** use the full-size Springer figure image; the original PDF is separately archived and hashed.
- **B04-36:** use the full-size Springer figure image; the original PDF is separately archived and hashed.

The four crops are source assets, not reconstructions. The B04 composition plans remain `draft`; source verification does not equal composition approval or scientific acceptance.
