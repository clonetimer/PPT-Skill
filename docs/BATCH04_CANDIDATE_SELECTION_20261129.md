# B04 — Real-paper figure reproduction batch

**Date:** 2026-11-29  
**Branch:** `feature/batch04-real-figure-reproduction-20261129`  
**R2 baseline:** HO-33 was explicitly accepted by the user as a passed complex holdout on 2026-11-29. The R2.2 source-aligned skeleton and its source-specific visual grammar are now the baseline for this batch.  
**Main:** unchanged; this work remains on a feature branch.

## 1. Batch scope

B04 starts the next four real-paper figure reproductions, with one figure in each previously agreed theme:

| Case | Theme | Paper / figure | Main visual grammar |
|---|---|---|---|
| B04-33 | Neural networks | Li et al., MBRANet, Figure 2 (2024) | Repeated Conv/Identity feature extractor, four-scale feature maps, sum/upsampling feature fusion, four CSRA branches and weighted sigmoid diagnosis |
| B04-34 | Knowledge graphs | Zhang et al., Edge-Aware GNN for Multi-Hop Path Reasoning over Knowledge Base, Figure 2 (2022) | Query graph, typed entities/relations, graph encoder, multi-hop updates, answer scoring |
| B04-35 | LLMs | Li et al., A Survey on LLM-Based Multi-Agent Systems, Figure 1 (2024) | Five-module workflow: profile, perception, self-action, mutual interaction and evolution |
| B04-36 | Mathematical/physics fusion | Nascimento et al., Hybrid Bayesian Physics-Informed Neural Network for Li-ion Battery Prognosis, Figure 1 (2023) | Heterogeneous data, physics/data/Bayesian graph nodes, RNN state update, uncertainty-aware prognosis |

## 2. Why these four

- **B04-33** is not a repeat of the earlier ResNet or dual-branch-attention examples. Its central challenge is the full chain from repeated Conv/Identity feature extraction to four aligned feature maps, sum/upsampling feature fusion, four CSRA branches and weighted sigmoid diagnosis. It exercises nested topology and multi-scale data typing.
- **B04-34** is a knowledge-base question-answering graph, not another generic GNN or GraphRAG application. The figure combines question-conditioned graph construction, typed entity and predicate representations, iterative message passing and answer scoring.
- **B04-35** is a unified LLM-based multi-agent framework with five distinct lifecycle modules. Its figure combines multimodal perception, knowledge/memory/retrieval, reasoning/planning trajectories, agent interaction and reflection-driven evolution. It tests a broader agent workflow and the distinction between inputs, internal state, collaboration and self-improvement.
- **B04-36** combines mathematical models, learned components and Bayesian uncertainty in one engineering application. It tests the visual expression of physical equations, neural recurrence, heterogeneous data and uncertainty rather than another plain PINN block diagram.

## 3. Source and licence controls

All four candidates have public source records and CC BY 4.0 notices. B04-33 and B04-36 are Scientific Reports papers; B04-34 is a PMC OA article whose cloud metadata reports CC BY; B04-35 is a Springer Nature open-access paper with an explicit CC BY 4.0 notice. The exact per-figure credit line and any excluded third-party material must still be checked against the downloaded source before derivative artwork is released.

Original PDF bytes, original figure crop bytes, exact page/crop locator, PDF SHA-256 and crop SHA-256 must be recorded independently. A URL, a caption, or a generated reconstruction is not a source hash. If a figure contains third-party material excluded from the article licence, that material must be replaced with a separately licensed equivalent or excluded from derivative reuse.

## 4. Exclusion ledger

This batch excludes all known earlier sources and samples:
- Cases 01–20 from the archived 20-case review, including Deformable CNN, EdgeConv, Neural ODE, DeepONet, Swin, STN, SENet, MobileNets, ShuffleNet, ResNet, GVP, OpenVINS B-spline, GIN multi-task, dual-branch attention, UCFNet, AWTA-ELCNN, spacecraft dual-attention, PINN, reaction-wheel modelling and feature-weighted random forest.
- Cases 21–32, including the decision-tree fault-isolation example, DenseNet, Yu & Koltun, Mask R-CNN, ESPCN, FPN, V2V-PoseNet, train-bogie GraphRAG, LLM-TSFD, MultiCogniGraph and satellite hybrid fault diagnosis.
- Additional NN-01–NN-04 samples, the Wide-ResNet component holdout, Mamba/Swin generalization trials, HO-33 and the rejected AlphaFold 3 Figure 2 negative sample.

The exact title of case 21 was not recoverable from the archived summary; its documented visual structure (fault detection/isolation, Y/N branches, three decision trees and majority voting) is retained in the exclusion review. An initial JAMA Network Open multiagent-system candidate was dropped because the PMC cloud supplied the original Figure 1 image and CC BY metadata but did not provide an accessible PDF; the Springer Nature survey was selected instead to preserve the R2 source-PDF requirement. The four B04 papers and figure numbers are distinct from the known earlier sources.

## 5. Acceptance sequence

1. Fetch the original PDFs and exact target figure assets; freeze hashes and licence notices.
2. Review the source crops and figure captions. If the PDF/crop or licence cannot be verified, that case remains blocked.
3. Create one source-aligned composition plan per case and render a low-detail skeleton.
4. Review whole-figure organization, information density, reading order and semantic topology before detailed decomposition.
5. After composition review, create the recursive visual-unit tree, independent topology graph and source-to-PPTX mapping.
6. Produce editable PPTX reconstructions, render on an actual office-compatible host, run topology/geometry/font/editability checks and conduct source-aligned review.
7. Present four cases for individual user approval. Do not start the next batch until all four are approved.

The R2 workflow is reused as-is. No automatic score can override a scientific, topology or global-composition failure.
