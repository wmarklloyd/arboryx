# What the masters teach — a working checklist for Jaspera

A digest of the canonical writing on type design, turned into checks that can be applied to every
glyph of Jaspera Mono and Jaspera. Paraphrased from the sources (no quotations); the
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
