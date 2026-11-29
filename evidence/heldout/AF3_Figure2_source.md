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

## Figure caption (source text)

Fig. 2 | Architectural and training details. a, The pairformer module. Input and output: pair representation with dimension (n, n, c) and single representation with dimension (n, c). n is the number of tokens (polymer residues and atoms); c is the number of channels (128 for the pair representation, 384 for the single representation). Each of the 48 blocks has an independent set of trainable parameters. b, The diffusion module. Input: coarse arrays depict per-token representations (green, inputs; blue, pair; red, single). Fine arrays depict per-atom representations. The coloured balls represent physical atom coordinates. Cond., conditioning; rand. rot. trans., random rotation and translation; seq., sequence. c, The training set-up (distogram head omitted) starting from the end of the network trunk. The coloured arrays show activations from the network trunk (green, inputs; blue, pair; red, single). The blue arrows show abstract activation arrays. The yellow arrows show ground-truth data. The green arrows show predicted data. The stop sign represents stopping of the gradient. Both depicted diffusion modules share weights. d, Training curves for initial training and fine-tuning stages, showing the LDDT on our evaluation set as a function of optimizer steps. The scatter plot shows the raw datapoints and the lines show the smoothed performance using a median filter with a kernel width of nine datapoints. The crosses mark the point at which the smoothed performance reaches 97% of its initial training maximum.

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
