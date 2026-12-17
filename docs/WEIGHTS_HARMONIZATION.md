# Harmonizing Bold, Italic and Bold Italic with the hand-drawn Regulars

Started 2026-12-16. The owner: "a mission critical step: use the new regular versions as base and do not regress
in any way", and "do not lose the lessons we learned making the current bold, italic and bold italic. These took
days to fix." Version 3.1 is on hold until this is done.

This file has two parts: the lessons that must survive (with where each one lives in the sources), and the method
and the gates that keep them. Read both before drawing anything.

## The base: what the Regulars are now

| What | Where | Status |
|---|---|---|
| Lowercase a-z (both Regulars) | `sources/companions/handlc.py` (+ `serif.py` flag, foot, ball) | approved 2026-12-15; e's tail = c's, 2026-12-16 |
| Capitals B-Z except R | `handuc.py` (`tl tr bl br` curved serifs, beaks, `spur`) | approved 2026-12-15 |
| R | `handr.py` | approved |
| A (and r b y x outlines) | `headline.py` | "the A is excellent": never redraw |
| J, IJ, ampersand | `handuc._J`, `amp.py` | approved |
| Figures | pinned: `sevens.json`, `nines.json`, `zero.json`; 1 2 3 4 5 8 settled | never redraw without the owner |
| Serif rule | the original n: slanted flag head, bracketed level feet; every slab has the flag's curve under it | memory: curved-serifs-everywhere |
| Ball terminal | the a's ball, `serif.ball`, radius 51 in Regular | owner 2026-12-15 |

## Lessons from the current Bold, Italic and Bold Italic (keep every one)

### Process (cost days when ignored)
1. **Draw from the live Regulars, never from earlier Bold/Italic attempts** (owner 2026-12-03). "Elegant curves,
   a serious look, no excessive flourishes; excellence, not a plain upscale or slant."
2. **Never a global parameter sweep or a whole-contour resample as the design.** The softened rebuild (2026-11-30)
   and the RC1/RC2 variable masters distorted shapes and lost reviewed work (`docs/BOLD_RECONSTRUCTION_SYNTHESIS.md`).
3. **Local grafts read as patches**: lighter H/n or v-z donors beside unchanged Bold letters were rejected
   (D13). Change a construction group together, in all its letters.
4. **Source must reproduce the output.** Work that lived only as a grafted outline (the 7, the 145-counter m) was
   lost by the next rebuild. Every approved drawing is pinned in build data and checked by `build.py`
   (memory: agreed-glyph-designs-must-be-pinned).
5. **Fix everywhere, then prevent**: a defect found in one glyph is fixed in every glyph and face that shares its
   construction, and a release check is added (memory: fix-everywhere-and-prevent).
6. **One letter or small batch at a time, shown large and in text, approved before the next.** Look at every proof
   before reporting. Change only what the owner names (memory: stay-in-scope).
7. **Compare with the readme picture** (`specimens/arboryx.png`) as the benchmark; undo before redrawing.

### Weight and colour
8. **Bold must not be denser than the Regular reads.** Earlier Bolds were "visibly denser"; counters closed
   (D13). The current values in `kit.P` were tuned for this; keep them unless a letter shows a reason:
   S 88/142/86/140, SC 94/152/92/146, O 94/148/94/142, OC 100/158/100/152, thins 55-56/62-64/50/58-60,
   arch joins A 61/70/54/66, bars Hb 62/72/54/68, hairline diagonals 54/62/48/58, serifs T 44/56/44/56,
   bracket 20/28/20/26, ball 51/70/48/66, n counter 228/178/208/164, o counter 238/204/230/187.
9. **Accepted proportional Bold and Bold Italic m: counters about 145-149, centred** (D04). Protect it.
10. **Bold A opens its upper counter**: wider apex, lower and lighter bar, diagonal easing to the apex
    (`uc.A_`; Mono Bold A lighter diagonals again).
11. **T and Z beaks as sturdy as the approved released Bold T**: broad level tip, curved bracket (`uc.t_head`).
12. **Heavy strokes need wider turns or density relief**; inner radius > half the stroke, or it folds into a slit
    (CLAUDE.md drawing rules). Bold crotches closed with `close_ink`/rounded counters.
13. **Small closed forms** (% @ zeros) sized like small figures; check their counters stay open in Bold.
14. **The figures keep each face's own weights**: Bold 64-66, italics 45-48 hairlines; the Regulars' 9/6 use 58
    (`nines.THIN_REGULAR`). Figures are pinned per face.

### Italic construction
15. **Designed upright, slanted last** (10 degrees, `kit.finish`); italic capitals shear about their own middle
    (`assemble.offset`, -14).
16. **Italic forms**: single-storey a (spaced as d, `space.ITALIC_AS`); descending f; **two-storey g as in the
    Regular** (owner rejected a single-storey italic g); **O/o lean** in the italics (D05 correction).
17. **Italic feet**: plain cuts, no exit flourishes; restrained asymmetric baseline serifs on stems
    (`lc.italic_baseline_foot`, reach .60/.70); subtle F-style feet on l and i (commit 53d44bf); b has a rounded heel.
18. **Cyrillic italic**: cursive ve (a spike came from the upright construction under an italic flag); Serbian
    italic te fitted as the sha in Mono.
19. **Upright in the italics**: box drawing, blocks, shapes, arrows, technical symbols.
20. **Italic math symbols must not be sheared** (open item from the 2026-12-05 review).

### Spacing and kerning
21. **Pinned spacing**: `rhythm.json` pins a-z A-Z sidebearings and their pair kerning in all four proportional
    faces, fitted with the calibrated proximity measure (p 2, c 80 lowercase; p 4, c 200 capitals). Never the
    area measure. When a drawing changes, refit so every pair keeps its approved optical gap (the method of
    `capkern.py`, 2026-12-15), and judge whole alphabets and text (memory: spacing-judge-holistically).
22. **r in proportional B/I/BI**: shorter arm, smaller ball, right sidebearing set outright (`space.R_RIGHT`),
    hand-set kerning before lowercase (`kern.R_KERN`); rn must not read as m (`kern.KEEP_APART`).
23. **b-c rhythm is solved (D06): keep b-c as close, relative to a-b, as the Regular has it** (`kern`, abc rule).
24. **Italic kerning by white area, not self-pair** (`kern.even_italic`: it had pushed er pr tr ar ur sh apart
    28-42); `space.ITALIC_TRIM` for the italic rounds, diagonals and f.
25. **Capital floors**: K e/o/y, L i had closed up (`kern.CAP_FLOOR`); T/Y/W/V extras (`CAP_EXTRA`).
26. **Clearance**: no two letters or marks closer than 12 units (`kern.CLEAR`); the U+0457, U+00EF, U+02BC
    collisions were opened.

### Arboryx Mono (573 cell)
27. Every spacing glyph advances 573; the drawing is fitted into the cell (`mono.py`): hooks and arms reach further
    instead of stretching (j f r J), density relief for wide letters (w .80, W .76, æ œ Æ Œ, Cyrillic multi-stem),
    **Bold relief** where a counter would close (`BOLD_RELIEF`), shorter serifs for three uprights (`CLOSE`).
28. **Mono Bold keeps n h u counters open** (`open_n`); never much wider than the Mono Regular letter.
29. **Mono italic cell placement** (`ITALIC_NUDGE`): figures, underscore, quotes, period/comma, a d h m n u i.
30. Mono m, w, AE, OE are still dense (open): do not make them denser.

### Hinting and release gates
31. Bold, Italic, Bold Italic are hinted with the Regular as reference (heights on the same pixel rows). The
    hinting reference keeps the earlier outlines of redrawn letters and of the small capitals made from them,
    so zones do not move (fixed 2026-12-15 in `regular.py`).
32. Accents keep a clear pixel row up to 24 px (`hint.TEXT_PPEM`); lifts at every large size made Bold Italic
    a-dieresis too long for FreeType v35 (2026-12-16).
33. Small capitals must exist before ttfautohint runs; serif humps refused (`humps.py`); pinned 7 9 6 0 checked.
34. Gates before any install: outline check (professional-ttf), defect scan (no more large findings than the
    release), fontspector 0 FAIL, hintqa pedantic 0 errors in all eight faces and alignment as released,
    accent gaps no worse, spacing check, terminal proof at 11/13/16 px, proofs looked at, owner's yes.

## Method (proposed, awaiting the owner)

The current Bold, Italic and Bold Italic come from the parametric kit (`kit.py`, `lc.py`, `uc.py`, `space.py`,
`kern.py`, `mono.py`). That kit is where lessons 8-30 live. So the kit stays; what changes is the construction
it draws with, letter by letter, to the Regulars' hand-drawn one:

1. **Port the construction, not the coordinates.** Put the Regular's serif flag (`serif.flag`), its bracketed
   feet, the capitals' curved slab serifs (`handuc.tl/tr/bl/br`), its beaks and its ball into the kit's
   primitives, driven by the kit's weight parameters (T, k, reach, fr, fth, ball per face).
2. **Prove it on the Regular first.** For each letter, the kit at Regular weight must reproduce the approved hand
   drawing (compared outline against outline, within a few units, by eye large). A letter that does not
   reproduce is not ready for the other weights.
3. **Then the other weights follow from the same construction**, with the kit's existing weights, counters,
   italic forms, Mono fitting and relief. Each letter is compared with its current Bold/Italic/Bold Italic for
   stem weight, counters, advance and colour in text: no regression on any measured lesson above.
4. **Groups, in order**, each shown in all three faces (both families) for approval: n h m u i l (flags and
   feet); b d p q k j r; a c e s g f t; v w x y z; o; then capitals H I L E F T, N M W V X Y K Z, round C G O Q
   D B P S U J.
5. **Spacing**: refit the changed letters so every pair keeps the approved optical gap (capkern method), then
   the holistic check.
6. **Pin** each approved letter per face, add the build check, rebuild, run every gate in lesson 34.

## Progress (2026-12-16, draft in progress)

- Owner: "make those the newer serif standard for all of them": the hand-drawn Regulars' serifs are the standard everywhere.
- `kit.curved_foot` / `cap_serif(curve=True)` / `kit.curved_dserif`: the capital serif of `handuc.py` (no flat; one curve
  from the stem, DROP above the tip, arriving level at a tip T-4 thick; acute sides of slanted strokes turn upright
  first, as `handuc._dturn`). Every capital call in `uc.py`, `cyrillic.py`, `latin.py` passes `curve=True`; the A keeps its
  flat feet (`curve=False`, the pinned Regular A). Lowercase flags and feet already match `serif.py` and are unchanged.
- Backups before this change: `%TEMP%/kit_before_curve.py`, `uc_before_curve.py`, `cyr_before_curve.py`, `latin_before_curve.py`.
- Next: letter shapes that still differ from the hand drawings (C G S beaks, E F L T Z vertical beaks, K M N W J U; e s z
  j r t y of the lowercase); then the Regulars' Greek capitals Γ Θ Λ Ξ Π Σ Ψ Ω and the derived Latin capitals
  (Đ Ħ Ł Ŧ Ø Ɨ Ʉ …) from the hand drawings; then build, spacing refit, gates, proofs.
- Capitals: `handkit.py` draws B–Z (not R) and Γ Π Θ Ξ for every face by calling the `handuc.py` constructions themselves,
  with the face's weights (uc.C) and the kit's width ratios; at Regular weight they are the hand drawings exactly (overlay
  checked). `uc.py` installs them (`handkit.install(UC)`), so Cyrillic and Latin letters built from UC follow. handuc's
  `_O _Q _C _G` gained a counter-height parameter (`ib`), defaults unchanged. The S's spine thickens with the bowls (`dy`).
- Lowercase: e has the c's lower terminal in every weight (`lc.e`). Other lowercase match the hand drawings within a few
  units at Regular weight; the w (middle apex at 490 in the hand drawing) is not yet changed.
- Regulars: `derived.py` replaces the traced Æ Œ Ð Đ Ħ Ł Ŧ Ø Þ Ŋ Γ Π Θ Ξ æ œ ð đ ħ ł ŧ ø þ ŋ ß ĸ ſ (and the glyphs carrying them)
  with the kit drawings at Regular weight; the hinting reference keeps their earlier outlines (draft_glyphs lowercase=False).
- Still open: Σ Ω Ψ Δ Λ; Ơ ơ Ư ư; IPA and African letters on the old drawings; the w.
- Draft build 1: `build/harmonize-2026-12-16/draft1/`.
- Draft 1 result (2026-12-16): fonts in `build/harmonize-2026-12-16/draft1/fonts/` (= ttf3: the build plus the spacing refit).
  Spacing: `build/harmonize-2026-12-16/weightfit.py` refitted the Bold, Italic and Bold Italic sidebearings of B–Z and e, and
  the kerning of their pairs, so every pair keeps its released optical gap (two passes; 2,525 pairs per face, all but 11–18
  within 8 units; the largest left are lowercase + W, ~15–22 units, where the W itself changed). Written to `rhythm.json`
  and `capkern.json` (backups `$TEMP/rhythm_before_weights.json`, `$TEMP/capkern_before_weights.json`), so a rebuild gives
  the same fonts. Gates: build pins (7, 9, humps, spacing) pass; hintqa pedantic 0 errors in all eight; fontspector 0 FAIL
  (arboryx, arboryxmono); outline check equal to or better than the release; termproof 11/13/16 clean.
  Proofs: `draft1/proof3/*.png` (draft in black over the release in grey), `draft1/termproof-draft.png`.

## Draft 2 (2026-12-16, after the owner's "keep fixing the outstanding issues including the W")
- w: `lc.w` is now the hand w's construction at every weight (middle strokes cross at 490, heavy first and third
  strokes; measures of handlc._w scaled by the face's width and stroke weights; top serifs as v's).
- V X Y K in Bold: the inner serif turn (handuc._dturn) is shortened in the heavier faces (EDROP/ETURN × √(94/stem)
  in `handkit.weight`); at the Regular's stem it is unchanged. Scaling it up made the curl worse (tried, dropped).
- Greek Λ (the V turned over), Δ (its strokes and a base bar), Σ (Ξ's beaked bars and two diagonals), Ω (the O raised
  and opened into legs and feet), Ψ (the I's stem through a cup made from the U; wider than the U; in Mono the stem has
  a plain top, the head serif ran into the arms' serifs) in `handkit.py`; also Ɨ Ʉ (handkit) and ɨ ʉ (lc.py).
- Regulars: `derived.LETTERS` adds them; `derived.horns` rebuilds Ơ ơ Ư ư and their accented forms on the new O o U u
  with the kit's horn at its anchor, keeping the old glyphs' accents.
- Still open: Mono Bold Ψ counters are narrow; IPA and African letters other than Ɨ Ʉ ɨ ʉ (Ɓ Ƒ Ǝ Ə Ɛ Ɔ …) keep their
  earlier drawings; the R of the weights is the kit R with curved serifs.
- Spacing in draft 2: the w is refitted on its right side only (its left serif is unchanged; splitting the change
  over both sides had pushed the left slab 36 units into the preceding letter). The symmetric capitals H I O T U V W
  X Y of Bold, Italic and Bold Italic are rebalanced inside their advance to the release's left/right balance (the
  draft-1 refit had left the Bold W at −65/+79, the release has −2/−2), and the kerning refitted around them.
  Result against the release: per face at most 9 pairs differ by 8 units or more; the f + W/V/X/U pairs measure looser
  (the f's hook), but look as close as the release's. Study files: `draft2/` (w-spacing.png, fW.png).
- Final draft build: `build/harmonize-2026-12-16/draft3/` (a clean build from the sources, nothing patched afterwards).
- Draft 3 result: the clean build's spacing was refitted against the build's own packaging step (re-applying rhythm on
  an already kerned font had dropped some capital kerning in the draft-2 checks; `repackage.py` reruns build.package()
  only). Per face at most 6 pairs differ from the release's optical gap by 8 units or more (Italic tX the most, 22).
  Gates on `draft3/ttf`: build pins and humps pass; hintqa pedantic 0 errors (8 faces); fontspector 0 FAIL in both
  families; outline check equal to or better than the release; termproof clean. Proofs `draft3/proof/`, `draft3/termproof.png`.
- Draft 4 (2026-12-16, `draft4/ttf`): new @ (`punct.at`: upright single-storey a with the o's contrast, leaned 12
  degrees, its stem sweeping into an open ring that ends in a cut terminal) and © ® with the letter centred on its
  ink, the C moved left by 7.5% of its width for its open side (`latin._ring_mark`); `derived.py` puts © ® into the
  Regulars too. Owner: "that looks better" for the @. Gates: build checks pass, hintqa 0 errors (8 faces),
  fontspector 0 FAIL in both families.
- Draft 5 (2026-12-16, `draft5/ttf`): the @ redrawn again after the owner called draft 4's "terrible", working from
  the owner's reference sheet (Times, Georgia, Garamond, Baskerville, Palatino, Cambria, Merriweather; proportions
  measured, nothing traced). `punct.at` is now an explicit outline, one drawing for all eight faces:
  an elliptical ring (outside a true ellipse 1.04 times as wide as high; weight heavy at the sides, hairline at top
  and bottom, the right side ~30% lighter, as on the sheet), an italic a leaning 10 degrees (oval bowl, straight
  stem with a level top above the bowl), and the a's foot running on as one stroke that turns up into the ring's
  right side. The white between the stem and the ring is a U (its inside leaves the stem tangent to it); the ring
  ends at the lower right in a tail with a blunt cut. Lessons from the failed tries: a pen stroke folded at the
  tight foot turn (notches); a level hairline from the foot read as a shelf with a corner at the ring; a turn
  starting at the ring made an elbow; the U must have a real bottom point (two cubics), or one long cubic fills it.
  The Regular's @ now takes the drawing's own sidebearings (`regular.new_shapes`; it had a fixed 688 advance).
- Owner on the first draft-5 @: "The weird curve where the a meets the circle should be much more like georgia".
  Reworked against Georgia's measured profile (`atrows.py`: ink runs per height; `atover.py`: Georgia under the
  outline at the same size, for comparison only): the bowl's bottom, the stem's foot and the stroke into the ring
  are one underside, nearly level under the stem, rising into the ring's right side (no foot spur below the bowl);
  the ring keeps its weight down the turn until the turn is half level, and only below that does its inside become
  the U (the first try ran the U all the way up and pinched the ring to half Georgia's weight); the stem stays
  straight down to about .35 of the height, so the white between stem and ring is a narrow, deep U. The counter's
  right side runs down the stem (low crotch). Stress of the ring turned to 28 degrees (heavy at 2 and 8 o'clock).
- Owner: "this is still horrible ... look at where the interior character meets and make the circle". Studied the
  @ of Georgia, Cambria, Times, Palatino, Baskerville, Garamond, Constantia and Noto Serif rendered large from the
  installed fonts (`at-study/refs-large.png`; measured, not traced). What every one does, and the earlier drafts
  did not: the a's STEM and the RING are one stroke. The stem runs down, rounds a heel like the bottom of a u,
  runs right as a hairline (.04 of the height) and rises, swelling, into the ring's right side; the ring goes on
  over the top, heavy down the left (.10 of the width), light on the right (.055), thin at top and bottom (.05),
  and ends in a square-cut tail below the heel. The bowl is a separate leaning oval that meets the stem at the top
  (small notch) and curls into it low down, leaving a notch above the heel. `punct.at` is now built that way: one
  contour for stem + ring, one oval bowl with its counter. Drafts that grew the ring out of a flat foot or a
  level underside under the bowl looked like a slab: never join the bowl's bottom to the ring.
- Second pass ("make the curve more even and elegant"): the stem + ring contour is no longer a dense polyline
  refitted by `_fit_dense`. It is now a few cubics, with points only at the extremes and corners: the heel, one
  sweep up the right side, four quarter arcs and the tail; the inside follows the same quarters. The bowl is no
  longer a sheared oval, which made it lemon-shaped. It is drawn upright with its four extremes placed: the top
  arcs into the stem below the stem's top, and the bottom rounds up into the stem, leaving a small notch above
  the heel. The counter is a round oval closed on its right by the stem. Row and column profiles are within
  about .02 of the reference proportions. Bold is slightly heavier (stem 92, bowl 94, ring 98/58/46).

## Draft 5 (2026-12-16): full set with the accepted @
`build/harmonize-2026-12-16/draft5/ttf`, all eight faces. Build log: every pin held (7, 9/6, 0), no humps, letter
spacing as pinned in all four proportional faces, largest fit move 3.00; numbers equal to draft 3 apart from the @
(capital kerning of the italics changed by 3 and 1 pairs). hintqa pedantic: 0 errors in all eight (66 sizes x 4
modes). Alignment with the Regular: x-height, cap height, figures and baseline on the same pixel rows at 6-48 ppem
in every face; only the ascender tip differs (18/14 sizes Bold/BoldItalic, as in the release). fontspector: 0 FAIL
(Arboryx 23 WARN, Arboryx Mono 27 WARN, as draft 3). Outline check: same share free of hard faults as the release
(92-96%); @ © ® have none. Open: Mono Italic / Bold Italic @ leave 6 / 1 unit on the right of the cell (the slanted
tail); Mono Bold Ψ counters; IPA/African letters other than Ɨ Ʉ ɨ ʉ; the R of the weights; Italic tX -22.

## The R of the weights and the Mono italic @ (2026-12-16, owner: "Fix both first")
- `handkit._R`: the approved Regular R (`handr.py`) as a construction for Bold, Italic, Bold Italic (and their
  Mono faces): its bowl, the leg leaving the bowl's foot as a straight diagonal of the face's diagonal weight (`c.hl`),
  the leg's foot a flat slab with one bracket outside and a plain corner inside; the stem's serifs the capitals' curved
  ones (`tl br bl`), as P and B. Widths follow each face's released R. Where a heavy leg would leave the bowl's lower
  curve almost upright (Mono Bold), the leg starts further left. Mono: drawn for the cell (`mono.DIRECT`), as
  `handr._mono`: stem and serifs in place, the rest narrowed to the released ink width, bowl and leg drawn heavier
  first (f^-0.8, f^-0.6). ® and every composed R follow. The Regulars keep the approved `handr` drawing.
- `mono.ITALIC_NUDGE['@'] = -8`: Mono Italic and Bold Italic @ left 6 / 1 unit on the right of the cell.
- The new R is narrower than the kit R it replaces, so its pinned advance (rhythm.json) left it ~45 units loose on
  the right in proportional Bold, Italic and Bold Italic. Advances set so the right sidebearing is the released one:
  Bold 768 -> 722, Italic 698 -> 677, Bold Italic 742 -> 720 (lsb unchanged).

## Draft 7 (2026-12-16): the candidate set
`build/harmonize-2026-12-16/draft7/ttf`. Build log: pins held, no humps, letter spacing as pinned (4/4), largest fit
move 3.00. hintqa pedantic 0 errors (all eight); alignment as released (ascender tip only). fontspector 0 FAIL
(23 / 27 WARN, as before). Outline check equal to draft 5; R, @, ® no hard faults. R sidebearings: Bold 46/20,
Italic -8/84, Bold Italic -12/78 (as released); Mono italic @ 15/14 and 10/9.
