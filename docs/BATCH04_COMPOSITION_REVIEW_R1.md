# B04 composition review plan — R1

Date: 2026-11-29  
Status: four source-aligned skeleton plans prepared; awaiting rendered review packet and user approval.

## Review sequence

The four cases deliberately exercise four different scientific visual grammars. The whole-figure skeleton is the first review gate; detailed object decomposition and final redraw remain blocked until the corresponding skeleton is approved.

### B04-33 — MBRANet, Figure 2

- Main horizontal path: chest radiograph → residual feature extractor with coordinate attention → four feature scales F1–F4 → FPN lateral/top-down fusion → MFC/CSRA branches → weighted decision fusion → sigmoid → heatmap/final diagnosis.
- Two lower insets remain separate: Conv Block and Identity Block. Their operator sequences and residual-add semantics must not be merged.
- Hard checks: all four scales and four classifier outputs remain distinct; element-wise sum and upsampling paths remain explicit; do not relabel this stage as FPN; heatmap and diagnosis are separate outputs.

### B04-34 — Edge-Aware GNN, Figure 2

- Two-column multi-region composition: question/retrieved knowledge subgraph; query-graph construction; graph encoder; multi-hop graph update; answer prediction.
- Entity nodes, predicate edges and query node use distinct visual grammars.
- Hard checks: query node attachment, relation direction, typed node/edge embeddings, hop-state progression and final answer scoring.

### B04-35 — LLM multi-agent survey, Figure 1

- Preserve the source's asymmetric five-module layout: Mutual Interaction, Perception, Agent Profile, Self-Action, Reasoning & Planning, Evolution.
- Keep text/image/audio inputs distinct; knowledge and memory sources distinct; successful and failed reasoning trajectories distinct; evolution as a feedback path rather than a terminal box.
- Original agent illustrations are source-cropped raster assets with explicit editability boundaries; surrounding structure remains native PowerPoint.

### B04-36 — Hybrid Bayesian PINN, Figure 1

- Preserve the abstract hybrid framework on the left and the Li-ion battery prognosis application on the right.
- Keep principle-based, deep-learning and variational-Bayesian model nodes distinct.
- Preserve recurrent state flow, physics constraints and uncertainty components. The original quantitative forecast plot remains a data figure, not a mechanism diagram.

## First render visual-QA findings

The first rendered skeleton pass exposed three recurring presentation issues before user review:

- B04-33: container labels were overlaid by internal branches, lower detail panels duplicated their headings, and weighted branch outputs needed explicit convergence into the weighted sum. The main feature-fusion operator semantics also needed clearer upsampling and sum routes.
- B04-34: the overall five-region composition was coherent, but the multi-hop panels and graph encoder were too empty to communicate graph-state updates and hidden-state structure. Small relation labels needed a presentation-size floor.
- B04-35: the asymmetric five-module layout was preserved, but several knowledge/memory labels and trajectory annotations were too small; modality-to-embedding flow needed explicit connectors.
- B04-36: the hybrid graph container titles overlapped internal nodes, the battery-to-model arrow crossed deployment text, and the forecast plot was displayed at the wrong aspect ratio. The plot must retain its data-figure identity and source proportions.

These are first-pass engineering findings, not user rejections. The plans were revised to separate container headings, enlarge labels, enrich graph-state/trajectory semantics, remove crossing routes, and preserve the forecast plot's aspect ratio. The next render is the second visual-QA pass.

## User review criteria

1. Whole-figure organization and reading order.
2. Whitespace balance and information density.
3. Font size at final slide size; no essential label below a readable presentation threshold.
4. Module functions are understandable from the diagram, not dependent on long explanatory prose.
5. Critical scientific entities, operators and topology are present.
6. Source-specific visual grammar is retained; do not force all four figures into one visual style.
7. Raster assets are explicitly identified; all other feasible shapes, labels and connectors remain editable.

## Release boundary

A skeleton review pass authorizes detailed decomposition only. It does not mean the final reproduction is approved. Each case still needs a recursive visual-unit tree, independent source topology graph, complete source-to-PPTX mapping, actual PPTX export, final-size inspection and individual user approval.
