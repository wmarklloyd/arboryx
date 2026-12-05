# What the masters teach — a working checklist for Arboryx

## Arboryx family review

Arboryx Mono came first. Its fixed cell made the wide letters, narrow letters, numeral
distinctions and small counters the first design problems to solve. The proportional Arboryx
reuses the stroke model, accents and overall vertical proportions, then gives letters room
to take natural widths and kern together. Both faces use a 520-unit x-height and 700-unit
cap height on a 1,000-unit em. Both sit on the same baseline. The proportional setting of
the test paragraph occupied 23% less line width than the mono setting. In the mixed proof,
inline code was easy to separate from prose while variables and numerals still looked related.
That makes a case for the mono-first approach in this family. A reverse build would be needed
to compare the effort directly.

### Outlines

The roman **i** had a wide, square-ended foot. The stem and serif shared the same baseline, but
their smooth union pushed the middle of the foot 6–7 font units below it. The head serif used the
same kind of join and left a small step on the right edge of the stem.

Caslon’s multi-size broadside makes the lowercase rhythm easy to compare across sizes.
Baskerville’s *Virgil* and double-pica specimen show how a tapered serif can join the stem
gradually while still finishing crisply. Arboryx applies those observations to its existing
construction, with enough thickness at the tip for screen use.
[Caslon broadside](https://emuseum.toledomuseum.org/objects/49938/a-specimen-showing-broadside) ·
[Baskerville's Virgil](https://www.c82.net/images/printing-types/figs/fig-269.jpg) ·
[Baskerville's double-pica specimen](https://www.c82.net/images/printing-types/figs/fig-271.jpg)

- The mono roman **i** and **ı** use a foot 44 units shorter, with 8 units of taper at each tip.
  The proportional forms and roman **l** use the same taper with their existing shorter reach.
- The bracket stays rounded above the baseline. The undersides of the roman **i**, **ı**, **h**,
  **m**, **n**, and **r** sit on the baseline in the field, like the proportional roman **l**.
- The shared flag join preserves the straight edge opposite the flag. Accented forms pick up the
  corrections through composition, and the italics retain their rising exits.

### Terminal counters

I compared white spaces in rasterized glyphs at 9–20 pixels per em across all four mono
styles. The pass used FreeType grayscale hinting and a fixed coverage threshold to find
enclosed white pixels. I checked findings in terminal lines because a loop that opens into
an adjacent pixel can read clearly even when the threshold counts it as open.
[Charles Bigelow’s notes on Go Mono](https://go.dev/blog/go-fonts)

- **g**. The roman upper bowl is wider and deeper with lighter walls, especially in Bold.
  The ear, two-storey structure and lower loop keep their roles. At 11 px the Bold original
  showed only its lower counter in the thresholded proof. The revision showed both. At 16 px
  the Bold upper counter grew from three to five low-coverage pixels. The single-storey italic
  forms were assessed separately.
- **% and ‰**. The percent bowls have more white space. Both lower per-mille bowls now
  sit to the right of the slash. The old Bold lower bowls had walls wider than their
  horizontal radii. The new outlines restore the three counters at outline scale,
  though some still fill at small terminal sizes.
- **Other tight spots**. At the smallest sizes, the roman **a**, the upper **e** counter and
  the openings in **&** and **@** depend on the weight and grid fit. **A**, **B**, **8**,
  and the slashed **0** were checked in context. The lightest white pixels in these
  counters sometimes fall below the threshold in very small settings. The terminal
  proofs record the limits of this pass with one grayscale renderer.

### Academic settings

The mixed proof sets proportional prose beside mono identifiers and an aligned table. It
also checks Greek variables, scholarly accents, percentages, and inline mathematical
symbols. HarfBuzz checks compare precomposed and decomposed accented forms. Both families
provide inline math coverage. A dedicated math font handles layout that needs an OpenType
MATH table, including extensible delimiters and vertically stacked fractions.

### Proofs

The internal atlas renders outlines at **600 pixels per em** with hinting disabled. It indexes every
glyph ID, including combining marks, ligatures, other unencoded glyphs, and spaces. Select a face's
overview for the full repertoire or open a numbered sheet at native resolution.

```powershell
.venv/Scripts/python.exe sources/glyphproof.py build/glyph-review/after (Get-ChildItem fonts/ttf/*.ttf).FullName
```

## General checklist

A digest of the canonical writing on type design, turned into checks that can be applied to every
glyph of Arboryx Mono and Arboryx. Paraphrased from the sources (no quotations); the
"how we check it" column points at the tools in `sources/`.

## Sources

| Author | Work | What it is about |
|---|---|---|
| Pierre-Simon Fournier | *Manuel typographique* (1764–66) | the punchcutter's system: proportions of the body, consistency through a family |
| Giambattista Bodoni | *Manuale tipografico* (1818), preface | regularity, clarity, "good taste", contrast in service of grace |
| Edward Johnston | *Writing & Illuminating & Lettering* (1906) | the broad pen as the source of stress and of the relation between letters |
| Frederic Goudy | *Typologia* (1940) | letters as a family, the virtue of subtle irregularity, legibility before novelty |
| W. A. Dwiggins | *WAD to RR: A Letter about Designing Type* (1940) | Electra/Caledonia: sharp outer corners, curved interiors, design for how the letter *prints small* |
| Jan Tschichold | *The Form of the Book*, *Treasury of Alphabets* | restraint, proportion, legibility of the classical forms |
| Hermann Zapf | *About Alphabets* (1960), *Manuale Typographicum* | calligraphic logic of joins and terminals, optical adjustments by eye |
| Adrian Frutiger | *Signs and Symbols* (1978/89) | the inner form (counter) and outer form; harmony of the alphabet as one image |
| Walter Tracy | *Letters of Credit* (1986) | the two controls n and o, fit and colour, the H–O–n–o spacing method, how text faces fail |
| Gerrit Noordzij | *The Stroke* (1985/2005), *Letterletter* | contrast types (translation vs expansion), the counter as the real subject, consistency of stress |
| Fred Smeijers | *Counterpunch* (1996) | counters are designed first; letters share counters and parts |
| Matthew Carter | essays and interviews (Bell Centennial, Georgia/Verdana, Sitka) | design for the size and the medium: open counters, ink traps, wider letters, hinting |
| Robert Bringhurst | *The Elements of Typographic Style* | evenness of colour, italic as a companion voice, figures and their styles |
| Gerard Unger | *While You're Reading* (2007), *Theory of Type Design* (2018) | the reader sees whole words: rhythm, regularity, distinctive word shapes |
| Karen Cheng | *Designing Type* (2005) | the concrete optical rules letter by letter |

## Principles and checks

1. **One stroke model throughout** (Johnston, Noordzij). Stress angle and contrast are the same in
   every round: o, c, e, s, the bowls, the figures, the round capitals. A letter whose thin parts are
   in the wrong place looks borrowed from another typeface.
   *Check:* thinnest point of each round letter at the same angle (≈10° transitional axis); the thick
   of top and bottom curves on the same side.

2. **Counters first** (Smeijers, Noordzij, Frutiger). Related letters share counters: n ↔ h ↔ m ↔ u
   (u is the n turned), o ↔ b d p q, c ↔ e (aperture), H ↔ N ↔ U. The white is designed, the black
   follows.
   *Check:* counter width of n, h, u, m; bowl counters of b d p q against o.

3. **Even colour** (Tracy, Bringhurst, Unger). In a line of text no letter is a dark or light spot.
   In a monospace this is harder: narrow letters (i l j f t r) must reach out and wide letters
   (m w M W) must thin down without looking starved.
   *Check:* ink per x-height band, per letter; outliers against n.

4. **Optical, not geometric, proportions** (Cheng, Tracy, Fournier).
   - Upper halves are smaller than lower halves: B E S X K 3 8, and the waist sits above the middle.
   - Crossbars of H E F sit at or slightly above the optical centre; A's bar lower (the apex
     crowds the triangle above it).
   - Horizontals are thinner than verticals of the same nominal weight.
   - Rounds and points overshoot; the overshoot is the same for every round.
   - Round letters are a little larger than straight ones (O wider than H in a proportional face).
   *Check:* `audit.py` measures waist heights, bar heights and overshoots.

5. **Joins are thin, crotches open** (Carter, Dwiggins, Cheng). Where a curve meets a stem it thins
   so the junction does not clot; at small sizes the inside corner is cut deeper (an ink trap in
   spirit). Done in v2.100 for bowls; the same applies to arch joins (n h m r), k, and y/v/w vertices.

6. **Sharp outside, curved inside** (Dwiggins' "M-formula"). Exterior corners crisp, interior shapes
   round: the letter stays sharp at small sizes while its counters stay open.

7. **Terminals belong to one family** (Zapf, Johnston). Ball terminals, beaks and serifs share size
   and logic; a ball is the end of a stroke, not an object attached to it.

8. **Design for the size and the medium** (Carter). For screens and terminals: large x-height, open
   apertures, low contrast with sturdy thins, generous counters, distinct confusables, and the hinting
   as part of the design. (Collected in `terminal-design-research.md`.)

9. **Words, not letters** (Unger, Frutiger, Tracy). Every change is judged in words and lines at
   text size: `termproof.py`, `sheet.py`, the specimen.

10. **The italic is a companion voice** (Bringhurst, Tschichold): a cursive of its own, narrower in
    rhythm, but with the roman's weight, x-height and colour.

## Audit of v2.100 (`python sources/audit.py r|b|i|bi`)

**Already in line with the masters**
- *Stress:* one axis throughout. The thinnest point of o, O, e and the bowls sits 90–108° (the ≈10°
  transitional pen); the thick sides lie on the matching diagonal.
- *Proportions:* upper halves are smaller. Waist / middle-bar heights as a fraction of cap height:
  B .531, E .531, F .517, H .543, S .534, X .510, 8 .537, 3 .572. A's bar is low at .331.
- *Overshoot:* 11–12 units on every round, top and bottom (o c e s a O C G S 0 3 6 8 9).
- *Counters:* n = h = u (229 Regular / 137 Bold); the b d p q bowls equal the o (239 / 237).

**Fixed in this pass**
- **m:** the counters were unequal (134 / 124). The middle stem is now centred between the outer
  stems.
- **K:** the leg's top end poked out of the arm and left a notch at the junction. The leg now springs
  from inside the arm.
- **6 and 9:** the entry stroke was 4 units off the ring's outer edge, leaving a step. It now runs
  flush and ends at the bowl's widest point.
- **{ }:** redrawn as one written stroke per half. The terminal hooks over and thins, the stem keeps
  full weight, the point on the maths axis is sharp, and the turns are wide enough for the Bold pen.
  The Bold corners used to crack.
- **Head serifs (every lowercase stem):** the smooth union bulged along the serif's top edge. The top
  is now the straight, crisp cut and the bracket stays underneath (Dwiggins: sharp outside, soft
  inside). The slit in the n and m crotches is closed in Bold.

**Accepted, with reasons**
- *Colour:* in a monospace the narrow letters stay lighter than n and m stays darker. Measured over
  the x-height band (n = 100): i 59, l 47, r 69, t 65, m 119 in Regular. Pushing them to 100 would
  mean slab-like serifs or a starved m. c 70, s 75 and v 70 sit at the light end, as in Go Mono and
  Noto Serif Mono; revisit if they read as light spots in `termproof.py`.
