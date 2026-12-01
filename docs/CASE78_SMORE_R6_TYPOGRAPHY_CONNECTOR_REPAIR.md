# Case 78 SMORE R6: typography and connector-routing repair

User feedback on R5: diagram text remained too small and some connectors overlapped modules. R6 is a targeted correction; R5 is not accepted. R6 keeps all 18 slides and the first 10 slides' visible content/shape counts unchanged. Slides 11–18 are editable vector/text reproductions; no source-only image pages are used.

## Hard corrections
- Diagram labels, operators, topology captions and batch markers are >=14 pt. Only header descriptors, case label and footer metadata remain 12 pt.
- Slide 12 moves central entity names to a separate letter-to-name legend, so vertical Co-author edges do not pass through entity captions. Missing-link dashed paths use a right-side elbow route and terminate at answer-set boundaries.
- Slide 13 relation labels are wider and sit above connectors, not over nodes.
- Slides 15–16 use three columns with larger topology cards. The seven topologies on each slide retain distinct branch structure and operator order. The 2u-A/2u-B cut positions remain different; inp, pni and pin are not merged.
- Slide 17 shared-memory buses use orthogonal paths in inter-panel gutters. AllReduce paths run through lower whitespace and terminate at the reducer boundary.
- Slide 18 removes vertical dashed separators that crossed event boxes; batch labels and batch-indexed event names preserve concurrency correspondence.

## Render audit
- 18/18 pages rendered through LibreOffice PPTX→PDF→PNG at 120 dpi.
- 1,146 native shapes and 392 connectors across the deck; zero picture objects on the eight reproduction slides.
- Minimum diagram font: 14 pt; metadata font: 12 pt.
- Out-of-bounds objects: 0.
- Slides 1–10 have unchanged shape counts and visible text compared with R5.
- PPTX SHA-256: `dc01c22e5eee24595dbfd532059897e593062336ca140bf395b92c7c00eafed8`.
- PDF SHA-256: `4ce543aba30715de9080e4b8ddac8ff4f5db719b096f15fa9f9655d165b80a32`.
- Package SHA-256: `2b8ea76f91a9dfb2c11b959cf66a7b1575e4b62ea9beac406f42135414fabd17`.

Visual review found no remaining connector-through-label/module collisions in the corrected regions. Office 2016 native-host and independent scientific review remain pending. User approved R6 on 2026-12-01. Case 78 is frozen for the current batch. Case 79 may proceed on the existing feature branch; no main merge.
