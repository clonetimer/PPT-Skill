# Neutral-first journal visual style

Status: **new default starting point; pilot validation in progress** (2026-11-28)

## Why this rule exists

Across original PPT-Skill figures 38–40, a recurring visual signature emerged: pastel-filled module panels, multiple colored headings, and several simultaneous color families. Even when the scientific topology was accurate, this produced a soft infographic appearance unlike the inspected scholarly references. The user explicitly identified this as a systematic style problem.

The goal is not to force every figure into black and white. The goal is to make the **scientific structure dominant**, with color used only where it adds scientific information.

## Default visual grammar

| Element | Default treatment | Exceptions |
|---|---|---|
| Canvas | White | A source figure may require a different ground |
| Text | Near-black / dark gray | Color-coded labels only when source semantics require it; prefer black text plus a colored mark |
| Main outlines | Dark gray / black, consistent weight hierarchy | Source-matched line grammar takes precedence |
| Structural panels | White fill; neutral light-gray heading band or thin separator | Keep boundaries only where grouping/readability needs them |
| Data/tensor fills | Grayscale intensity or sparse accent | Preserve source-defined multichannel color grammar if essential |
| Graph nodes/edges | Neutral nodes; distinguish edge types by direction, dash, arrowhead and/or limited accent | Use source-grounded node classes and legend |
| Primary accent | One restrained, high-contrast color tied to a specific scientific path/type | Add another only for a genuinely independent semantic class |
| Supplementary path | Neutral line or second accent if it must be distinguished from the primary path | Do not color an entire panel simply because it is a separate region |
| Typography | Compact journal-style hierarchy; sans-serif headings and readable body/math | Match the inspected paper when justified |

There is no universal limit on the number of colors. Complex molecular, microscopy, multichannel signal or categorical figures may need more. The test is whether each color has a stable scientific meaning and whether geometry/line style still carries the distinction in grayscale.

## Required pre-drawing style transfer

Inspect one whole scholarly composition reference, not just a palette sample. Freeze 5–7 visible style anchors:

1. Canvas and region/panel background treatment.
2. Boundary geometry (square/rounded, open grouping, separators, nested regions).
3. Outline and connector weight hierarchy, including arrowheads and dashed/solid semantics.
4. Typography hierarchy and math treatment.
5. Fill density and white-space ratio.
6. Accent-color count, semantic assignments and reuse across the figure.
7. Scientific object grammar (tensor, graph, document, pooling, convolution, model head, etc.).

Map the reference's visual grammar to the target's actual source-derived objects. Transfer organization and style, never unsupported scientific content.

## Required post-render review

- Compare the whole figure side by side with the selected reference.
- Inspect at intended final size, not only enlarged.
- Inspect a grayscale preview. The main reading route, grouping, branches/merges and scientific object classes must remain distinguishable.
- Check text and essential marks against their actual backgrounds; avoid low-contrast colored text and pale lines.
- Perform a wrapper-removal test: remove repeated colored cards or rounded boxes if they add no scientific grouping or readability.
- Verify that each accent color has one stable meaning and is not reused for unrelated roles.
- Preserve native editability; no flattened screenshot as a replacement for vector shapes.
- Report what changed, what scientific information was preserved, any relocated explanation, and what remains unverified.

## Pilot: AstroGraph Trial 38 R6

The first candidate baseline is `Trial_38_R6_editable.pptx` (generated from the R5 editable source without changing the scientific text sequence or shape count). It uses:

- White canvas and square-corner neutral panel boundaries.
- Light-gray section headers and near-black text.
- Grayscale for telemetry matrices, temporal kernels, hierarchy aggregation and task heads.
- Deep blue restricted to GAT feature/attention marks and paths.
- Burnt orange restricted to the propulsion guardband ingress/boundary.
- Arial bold for the title/stage headings; Times New Roman retained for body/math.

The R6 file is a visual-style pilot only. It has not yet passed the full R01–R09 gate or Office 2016 verification, and the user has not yet given a final academic acceptance. Do not automatically copy the exact two accents to Trials 39 or 40; derive each figure's accents from its own source semantics.

## Initial remake queue

| Figure | Existing accepted/working source | Remake focus |
|---|---|---|
| 38 R21ParameterNet | R5 editable PPTX | Establish neutral-first architecture-figure baseline |
| 39 BiRRF | R8 editable PPTX | Neutral knowledge graph; color only genuinely distinct evidence/dependency roles |
| 40 evidence-constrained analysis | R12 editable PPTX | Neutral evidence records and host-binding flow; restrained accents for evidence/query classes |

The queue is not an acceptance statement. Each remake requires its own source/visual review and final-size inspection.
