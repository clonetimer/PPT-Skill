# Case78 SMORE R3: clean Figure 1 crop on slide 11

User noted that slide 11 appeared to include text outside the illustration. Inspection confirmed the Figure 1 crop contained the figure caption and part of the adjacent paper body-text column. R3 tightly crops the actual Figure 1 artwork and excludes both. The original Figure 2 crop remains as before.

The R3 PPTX was created by replacing only `ppt/media/image1.png` in the R2 package. All 12 slide XML files and relationships are byte-identical to R2; all other package entries are unchanged. LibreOffice 25.2.3.2 rendered all 12 slides to PDF/PNG. Minimum explicit font 12 pt, five source image objects, zero out-of-bounds shapes. The source Figure 1 itself remains an image, not individually editable; the editable query/KG mechanisms are on slides 1–3. R3 awaits user review. Cases79–80 remain untouched and queued. No main merge.
