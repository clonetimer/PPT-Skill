# Held-out source record — AlphaFold 3 Figure 2

## Bibliographic identity

- Title: Accurate structure prediction of biomolecular interactions with AlphaFold 3
- Authors: Josh Abramson et al.
- Journal: Nature, volume 630, pages 493–500 (2024)
- DOI: https://doi.org/10.1038/s41586-024-07487-w
- Version of record: published online 8 May 2024; issue date 13 June 2024
- Primary source PDF: https://www.nature.com/articles/s41586-024-07487-w.pdf
- Open-access licence: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Selected figure: Fig. 2, “Architectural and training details”
- PDF page index: 2 (zero-based); printed page: 495
- Accessed for this R2 pressure test: 2026-11-29

## Caption summary (paraphrase, not a transcription)

- Panel a explains the Pairformer block, its pair and single representation streams, and the repeated trainable blocks.
- Panel b shows diffusion conditioning at token and atom scales, including coordinate perturbation and local/global attention.
- Panel c depicts the training arrangement, including inference rollout, training diffusion, ground-truth and predicted paths, shared weights, gradient stops and loss/metric outputs.
- Panel d plots evaluation LDDT over optimizer steps through initial training and two fine-tuning phases. The paper describes raw points and median-filtered curves; the raw plotted datapoints are not supplied here.

## Frozen source-visible structure checklist

1. Panel a spans the upper width. It contains parallel pair and single representations; a five-operation pair path; residual additions; a pair-biased single-attention handoff; a single transition; and matching input/output representation glyphs.
2. Panel b is a lower-left module. It distinguishes coarse per-token arrays from fine per-atom representations and physical coordinates; it contains per-token conditioning, per-atom conditioning, random rotation/translation, local atom attention (3 blocks), global token attention (24 blocks), and a second local atom-attention stack (3 blocks).
3. Panel c is a lower full-width training diagram. It distinguishes the network trunk, inference diffusion, 20-iteration mini-rollout, ground truth, permuted ground truth, 48 samples, training diffusion, confidence, metrics, loss outputs, stop-gradient marks, and shared diffusion weights.
4. Panel d is a lower-right quantitative plot. It has LDDT on the vertical axis, optimizer steps (×10^3) on the horizontal axis, initial training and two fine-tuning phases, eight labelled metric curves, raw scatter, smoothed traces and 97%-of-maximum markers.
5. Use the source's semantic color encoding: green input activations, blue pair activations, coral/red single activations, yellow/orange ground-truth paths, green predicted paths, blue abstract activation paths, red stop-gradient marks, and distinct but restrained curve colors in panel d.
6. Use a white background, thin neutral outlines, compact dark labels, sparse unfilled operator boxes, direct connector routing and source-like panel proportions. Do not replace the figure with pastel cards or a generic four-column pipeline.
7. Preserve repeated depth as explicit labels (48 blocks; 3/24/3 attention blocks; 48 samples) rather than drawing every repeated layer as an independent box.

## Evidence and reproduction boundary

The source PDF is linked, not redistributed in this repository. The committed SHA-256 therefore covers this evidence ledger, not the publisher PDF or figure pixels. The R2 CI source-fetch step may generate a runtime-only PDF hash and page crop for comparison; that runtime hash must not be represented as a committed source hash.

Panel d is a visual trace of the published chart geometry only. The paper does not provide the raw curve datapoints in the figure caption. No exact numerical data, re-analysis or raw-data reproducibility claim is made from the visual trace.
