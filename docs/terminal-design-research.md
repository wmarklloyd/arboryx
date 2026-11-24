# Designing Jaspera Mono for terminals — research notes

Jaspera Mono's primary use is terminals and code editors: 11–16 px, hinted, dark-on-light and
light-on-dark, letters read in flanked context (code), with Regular, Bold, Italic (comments) and
Bold Italic (keywords) mixed on one grid. These notes collect what the design literature and the
legibility research say about that use, and the design rules taken from them. Compiled 2026-11-23.

## Findings

### Small sizes want a different optical design
- **Size-specific design.** Larson & Carter (Sitka, Microsoft/Carter, 2015) tested a small-size and a
  large-size master: the small-size design (taller x-height, wider letters, *less difference between
  thick and thin strokes*, wider spacing) was more legible at 9 pt (48% vs 39% accuracy) **and** at
  36 pt (56% vs 49%). Small-size optimisations are legibility optimisations at every size.
- **Georgia** (Carter, designed bitmap-first for screens) has a large x-height, "thin strokes …
  thicker than would be common" in print, and reduced contrast with thickened serifs; Carter drew the
  pixel versions first and fitted outlines to them, and credits the result mostly to regular spacing.
- **Serifs at very small sizes.** Morris, Aquilante, Yager & Bigelow (SID 2002), using Lucida
  variants that differ only in serifs: serifs slowed RSVP reading ~20% at very small sizes and made no
  difference at larger sizes. Arditi & Cho (Vision Research 2005): the small serif advantage they found
  was explained by the extra spacing serifs add. Wikipedia's summary of screen readability: at 9–20 px
  fine lines and serifs are thinner than a pixel and render close to the main strokes. Takeaway: at
  terminal sizes serifs must be *sturdy* (slab-like, not hairline) or they become grey noise.
- **Weight.** Go Mono's normal weight is chosen to "maintain clarity on backlit screens, which often
  tend to erode letter features"; its bold is 1.5× the normal stem. Carter: at small sizes a stem can
  only go from one pixel to two, so screen bolds are very bold.

### Narrow letters: make them wide
- **Beier & Larson (Information Design Journal 2010)**, within-font letter variants tested at a
  distance and at short exposure: "we recommend wide versions of narrow letters" — wide j, l and t
  beat their narrow forms; a broad tailed l beat both the narrow tailed l and a straight stem. A t
  variant was frequently **misread as r** at distance (keep t and r distinct). No clear benefit for a
  wide i, but serifs that separate the i's stem from its dot help (also Beier & Dyson 2014).
- **Sitka**: width correlates with recognition (r = .42); narrow letters (f i j l t) are misread as
  *wider* letters when flanked (f→k, t→k, l→h/k) — exactly the terminal situation.
- **Typewriter tradition** (Production Type, "From Stoichedon to programming"): narrow letters were
  given large serifs to fill the fixed width; m and w were drawn narrow. Courier's success is
  credited to its large x-height, large counters and rounded slab serifs.
- Butterick (Practical Typography): the monospace compromise is most visible in f i j l r t.

### Differentiation (DIN 1450 and practice)
- Go Mono follows DIN 1450 by differentiating 0/O, 1/I/l, 5/S and 8/B; b d p q bowls follow
  asymmetric humanist forms. Coding-font reviews (Wilson, "Coding with Character") name 1 I | l and
  0 O as the critical sets. Bouma (1971) groups the most confusable lowercase letters as
  h k b · t i l f r · e o c · a s z x · v w · g q.
- **Single-storey a** is misread as o and q: Beier & Larson "recommend against" it (roman a stays
  two-storey; the italic a is single-storey by convention — keep its stem and exit stroke clear).
- **Apertures.** Sitka: open apertures did better when letters were flanked (as in words and code),
  closed ones only in isolation — choose open.
- **Descenders**: lengthening descenders raised recognition of descending letters most (33→37%).
- Punctuation that is slightly larger helps in code (Dico Code, per Wilson; Input sizes punctuation
  "large and clear in the context of code").

## Rules for Jaspera Mono

1. **Low contrast, sturdy hairlines.** Thin strokes, bars and serifs must survive at 12–14 px: no
   element much under ~0.5 px at 12 px (≈ 42 units). Raise the thin stroke, bar, hairline-diagonal and
   serif parameters; keep the transitional modelling but at screen contrast.
2. **Serifs as slabs, not hairlines.** Feet and head serifs are a stroke in their own right (≈ 0.45 ×
   stem) with small brackets; they fill the cell and carry the letter at small sizes.
3. **Narrow letters fill the cell.** i j l t f r get wide, balanced treatments: centred feet and
   long serifs (i, l, r), broad tails (l, j, t), wide crossbars (f, t). A foot that runs out to one
   side only reads as a separate crossbar.
4. **Keep confusables apart**: 0/O (slashed zero), 1/l/I/| (flag, tail, serifs, plain bar), 5/S, 8/B,
   2/Z (curved spine vs straight diagonal), rn/m, t/r (t's crossbar crosses the stem on both sides),
   a/o (two-storey roman a), g/q/9.
5. **Open apertures**, large x-height (52%), generous descenders (230).
6. **Terminals that stay clean at small sizes**: ball terminals moderate in size and flush with the
   stroke; no hairline necks.
7. **Large, clear punctuation** — dots, commas, quotes, brackets readable at 11 px.
8. **Check every change at 11–16 px hinted, in code, in all four styles** (`hintqa.py proof`, the
   terminal sheets) — not only at display size.

## Sources
- Go fonts, notes by Charles Bigelow: https://go.dev/blog/go-fonts
- Morris, Aquilante, Yager & Bigelow (2002), "Serifs slow RSVP reading at very small sizes, but
  don't matter at larger sizes", SID Digest: https://www.cs.umb.edu/~ram/rsvp/publications/SID2002.doc
- Arditi & Cho (2005), "Serifs and font legibility", Vision Research 45(23):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC4612630
- Beier & Larson (2010), "Design improvements for frequently misrecognized letters", Information
  Design Journal 18(2): https://www.microsoft.com/en-us/research/uploads/prod/2021/06/Beier-Larson-2010-Design-Improvements-for-Frequently-Misrecognized-Letters.pdf
- Larson & Carter (2015), "Sitka: a collaboration between type design and science":
  https://www.microsoft.com/en-us/research/uploads/prod/2021/06/Larson-Carter-2015-Sitka.pdf
- Legge & Bigelow (2011), "Does print size matter for reading?", Journal of Vision:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC3428264
- Bouma (1971), "Visual recognition of isolated lower-case letters", Vision Research:
  https://research.tue.nl/en/publications/visual-recognition-of-isolated-lower-case-letters/
- Mueller & Weidemann (2012), letter identification (perceivability, bias, similarity):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC3271710
- Daniel Will-Harris, interview with Matthew Carter on Georgia and Verdana:
  https://neosmart.net/blog/wp-content/uploads/DWH-Georgia-and-Verdana-Interview.pdf
- Emily King, "Digital type decade", Eye 40: https://eyemagazine.com/feature/article/digital-type-decade-full-text
- Alice Savoie, "From Stoichedon to programming", Production Type:
  https://productiontype.com/article/from-stoichedon-to-programming-a-concise-history-of-monospaced-typefaces
- Doug Wilson, "Coding with Character": https://realdougwilson.com/writing/coding-with-character
- Matthew Butterick, monospaced fonts: https://practicaltypography.com/monospaced-fonts.html
- David Jonathan Ross, Input: https://input.djr.com/info/
- IBM Plex (hinting, open terminals for small sizes): https://www.ibm.com/plex/plexness
- Georgia (typeface), Wikipedia: https://en.wikipedia.org/wiki/Georgia_(typeface)
- Serif readability on screens, Wikipedia: https://en.wikipedia.org/wiki/Serif
- DIN 1450:2024 Typefaces – Legibility (paywalled): https://www.dinmedia.de/en/standard/din-1450/384386718
