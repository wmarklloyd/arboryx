# monoserif — Arboryx Mono

Project file for Claude Code. Read this first; it is the complete context for the project.

**Before changing any letter shape, read `docs/LETTER_WORK.md` and follow it:** letters that share a construction
move together, judged as a set in words, old and new shown at full size, the owner's eye decides, a yes locks the drawing, no
builds or searches before that. For the Bold Italic use the skill `arboryx-bold-italic` (locked set: `sources/companions/bi_set.py`; the other
drawings locked on 2026-12-26, all faces: `sources/companions/agreed.py`).

---

## 1. What this is

**Arboryx Mono** is an original serifed monospace typeface, built entirely in code (Python). It is meant
to be elegant enough for academic writing and robust enough for terminals and code editors.

- Four styles: **Regular** (400), **Bold** (700), **Italic** and **Bold Italic** (true cursive italics,
  10°, v1.400). Static TTFs in `fonts/ttf/`.
- **Arboryx** (v2.000): the proportional companion family, four styles, built from the same sources (§5.6).
- **2,397 glyphs per style, 1,837 code points** (Arboryx: 2,423 and 1,837; small capitals included). Every spacing glyph advances exactly 573 units
  (UPM 1000, the advance of Noto Serif Mono; v2.200, see §5.7); the 36 combining marks are zero-width.
- Coverage: complete Basic Latin, Latin-1, Latin Extended-A; Latin Extended Additional (Vietnamese,
  scholarly transliteration) 246/256; Latin Extended-B essentials; monotonic Greek + math variants;
  common IPA; combining diacritics with GPOS mark positioning; mathematical operators; arrows;
  letterlike symbols (ℕℤℚℝℂ…); super/subscripts; fractions; currency; complete box drawing; block
  elements; geometric shapes. Full list: `docs/COVERAGE.md`.
- Cyrillic: GF_Cyrillic_Core and GF_Cyrillic_Plus (164 letters), with localized forms. Fully covers Google Fonts **GF_Latin_Core** (list in `docs/gf_latin_core.txt`) and **GF_Latin_African** (557/557).
- License intent: **SIL OFL 1.1**. Goal: publish on GitHub and onboard to **Google Fonts**.

The project directory is `monoserif`; the font's family name is currently **"Arboryx Mono"** (see §2,
naming).

---

## 2. Owner's goals, preferences and decisions (from the design conversation)

**Google Fonts is stopped (owner, 2026-12-28):** do not work toward it, run its checks (fontspector), report on it, or update its files and notes. The passages
about it below are history, not tasks.

Treat these as requirements unless the owner changes them.

- **Concept:** "an elegant monospace font, using lessons from Go Mono, but the formal elegance of
  Georgia and Noto Serif." These fonts are **guidance and inspiration only — never copy outlines.**
  (Georgia is proprietary Microsoft/Matthew Carter; copying it would block OFL/Google Fonts. Noto Serif
  is OFL and Go Mono BSD-style, but this project draws everything from scratch anyway.)
  The original brief is preserved in `docs/original-brief.txt`.
- Must work **both as a terminal/code font and as an academic typeface.**
- Feedback history (keep these decisions):
  - v0.1 → "The **A is excellent**" — do not redesign the A (Regular A has no centering shift on purpose).
  - "The capital **M** needs work" → redrawn in v0.2 (thin left stem, heavy diagonal to a sharp
    baseline vertex with overshoot, hairline to heavy right stem).
  - Owner **prefers a slashed zero** → slash confined inside the counter (cannot be read as Ø).
  - Owner asked for an expert pass on **stroke widths** (v0.2) and on **optical centering** in the cell,
    e.g. P Q R (v0.3). Watch for one correction creating another imbalance.
  - Owner asked for a **complete Latin + mathematics** set for academic work (v1.0).
  - Owner's next request: make the fonts **pass Google's fontspector** (googlefonts profile). Started,
    not yet implemented — the full plan is §9.
- **Name (2026-12-05): Arboryx.** The owner renamed the family *Arboryx*: the monospace is
  **Arboryx Mono**, the proportional companion **Arboryx**. Earlier names: Jaspara (v2.300), Jaspera
  (v2.100), Arbor before that. Whether "Arboryx" is already used by another typeface has not been
  searched. ("Puget" was rejected earlier: it exists.)
  To rename again, change `FAMILY` / `PROP_FAMILY` in `sources/buildx.py`, the family stems and name
  tables of the pinned fonts in `sources/companions/` (with `SHA256SUMS`), then `OFL.txt`, `check.sh`,
  the drafts in `docs/google-fonts-drafts/`, `academic_specimen.py`, `termproof.py`, `hintqa.py`,
  `Makefile`, the readme specimen and this file.
- Repository: `github.com/wmarklloyd/arboryx`, public since 2026-12-06 (created 2026-12-05 as `jaspara`, renamed the same day). It holds the fonts, the
  sources that build them and the main notes; study scripts and process logs stay on the owner's PC.

---

## 3. Repository layout

```
monoserif/
├── CLAUDE.md                 ← this file
├── README.md                 ← short public readme
├── OFL.txt                   ← SIL OFL 1.1 (GF header format; replace OWNER in the copyright line)
├── Makefile                  ← build / specimen / proof / check targets
├── requirements.txt
├── fonts/ttf/                ← the released fonts, eight faces (both families). Protected: see §4
├── specimens/                ← PNG specimens (academic specimen, before/after comparisons)
├── build/                    ← generated: features-*.fea, proofs, reports (git-ignored)
├── docs/
│   ├── COVERAGE.md           ← per-block coverage + full character list
│   ├── gf_latin_core.txt     ← GF_Latin_Core code points (319), all covered
│   ├── case_mapping_gaps.txt ← 23 case pairs missing (fontspector case_mapping) — see §9
│   ├── original-brief.txt    ← the owner's original design brief / prior AI conversation
│   └── google-fonts-drafts/  ← METADATA.pb, DESCRIPTION.en_us.html drafts for onboarding
└── sources/                  ← all Python (run scripts from here)
    ├── companions/           ← THE SOURCE of the released Bold, Italic, Bold Italic (both families):
    │                           hand-drawn Béziers (uc, lc, num, punct, latin, marks, mono, kern, assemble);
    │                           amp.py = J, IJ and ampersand; headline.py = A r b y x of the Regulars;
    │                           greek.py = Greek letters with stacked accents, rebuilt from their parts;
    │                           regular.py = patches the redrawn glyphs into the Regulars;
    │                           build.py is the driver; base/ = pinned input fonts + SHA256SUMS
    ├── engine.py             ← SDF geometry engine, pen strokes, tracing + Bézier fitting
    ├── glyphs.py             ← ASCII glyphs, weight parameters (class P), SHIFT table
    ├── xfigures.py           ← upright Bold figures drawn as outlines (not traced); derived forms use their field
    ├── xcore.py              ← registry, field transforms, diacritic marks, anchors, composition
    ├── xcompose.py           ← Unicode-decomposition → precomposed letters; SPECIAL overrides
    ├── xlatin.py             ← extended Latin, Latin-1 symbols, IPA, modifiers, sups/subs, fractions
    ├── xgreek.py             ← Greek
    ├── xmath.py              ← punctuation, currency, letterlike, math operators, arrows
    ├── xbox.py               ← box drawing, blocks, geometric shapes, ✓ ✗
    ├── xextra.py             ← v1.1: IPA case partners, African hooks, ◌, dotless soft-dotted forms
    ├── xafrican.py           ← v1.2: rest of GF_Latin_African (letters, modifiers, tone marks)
    ├── xitalic.py            ← v1.4: cursive lowercase, slant, italic centring, anchor transport
    ├── buildx.py             ← distance-field build (charset, tracing, tables, features) → build/fields-ttf
    ├── preview.py, prev.py, xprev.py   ← fast raster proofs straight from fields (no font build)
    ├── measure.py            ← stroke cross-sections and ink coverage per glyph
    ├── center.py             ← optical-centering analysis (depth-limited side areas)
    ├── hoh.py                ← HxH / nxn spacing proof sheets from a TTF
    ├── audit.py              ← masters' optical rules: colour, waists, overshoot, counters, stress
    ├── defects.py            ← outline defect scan of a built TTF (notches, slits, specks, spurs)
    ├── book.py               ← glyph-book page for a code-point range from a TTF
    ├── hint.py               ← ttfautohint (strongest settings) + accent-gap control files
    ├── hintqa.py             ← FreeType QA: pedantic bytecode, Regular/Bold alignment, proofs
    ├── hinting/              ← generated ttfautohint control files (one per style)
    └── academic_specimen.py  ← the academic specimen (uses Raqm shaping)
```

Coloured version (Scheme B, light and dark): `docs/repo-tree-colours.html`. Each folder takes the colour of what it mainly holds: sources and companions green, docs amber, fonts teal, specimens magenta, build/ and hinting/ grey and italic (generated), project root red.

---

## 4. Setup and commands

**Clean outlines, version 3.000** (2026-12-14; built into `build/release-3.0/ttf`; installed in `fonts/ttf` with the owner's approval): every face is redrawn
by `fit.py` before hinting: few on-curve points, no part of an outline moves more than 3 units, so serif brackets and
curves stay (never refit with a method that can flatten them: the owner rejected that). Box drawing and the pinned
6 7 9 forms are left alone. `dq.py` makes the approved double-struck Q (U+211A); `smallr.py` rebuilds U+0280/0281/0299,
the circled R P A and clears slivers in the bold beta and kappa; `rhythm.settle` keeps the agreed letter pairs exact;
`polish.py` sets the version. `check_outline.py` is a copy of the professional-ttf checker.

**The released fonts (v51, then J, ampersand, the Regular A r b y x and the proportional r redrawn
and the polytonic Greek rebuilt, 2026-12-05).** `python sources/companions/build.py` (or
`make companions`) draws, kerns, hints and names the six Bold, Italic and Bold Italic faces into
`build/companions/`, puts the two Regulars beside them and compares all eight with `fonts/ttf`. Only
`--install` (`make install-companions`) writes `fonts/ttf` (the files that differ), and only an
owner-approved build is installed. Everything is derived from the fonts pinned in
`sources/companions/base/`. The Regulars are the base files patched by `regular.py` (both families): J, J circumflex,
IJ and the ampersand; A r b y x and every glyph carrying their outlines (`headline.py`; the
proportional r advances 420 instead of 412, with the kerning after it reset in `headline.R_KERN`); 
the narrower `zero.slash` of the proportional one; Q, the companion drawing at Regular weight (2026-12-11:
the traced tail was lumpy); and the notches and steps where traced parts were joined (circumflex, caron,
hook above, horn, ogonek, ff/fl, angle brackets, ℕ ℚ ≮ …), closed by `repair.py` in the glyphs it names
(`APPROVED`; installed with the owner's approval 2026-12-11, study files `build/repair-2026-12-11/`). The
new Mono Q moved ttfautohint's capital overshoot zone 713 → 712, so the other Mono faces were re-hinted too.
The steps in other glyphs (38 Mono-only ones and the built glyphs of every face) are closed since 2026-12-17 by `repair.clean_font` (below). **Serif humps** (2026-12-11): the base
fonts' serifs were joined to their stems by a smooth union, which also bulged the shared outer face 4–7 units
past the cap line, baseline, x-height, descender or small-cap height (B K L M N P R U W X Y, Greek, IPA, small
capitals; ~260 glyphs per Regular, ~110 per other face). `humps.py` flattens them in all eight faces
(`regular.py`, and `hintit.py` before and after the small capitals) and `build.py` refuses `--install` while any
face has one. Study files `build/humps-2026-12-11/`. **a c B C** (2026-12-11, installed with the owner's
approval): `letters.py` replaces the traced a c B C of both Regulars (and every glyph carrying them: accented
forms, а с В С Β ℂ Ⅽ, Mono small capitals) with the companion drawings at Regular weight, keeping each letter's
optical sidebearings; b is already the companion drawing (`headline.py`). Study files `build/abc-2026-12-11/`.
**The 7** (2026-12-11, restored and installed with the owner's approval, as drawn): the owner iterated on its upper-right corner and diagonal for two days (about 40 studies,
`build/seven-*-2026-12-0[23]/`); the agreed drawing is the last one, the "controlled sweep"
(`build/seven-controlled-sweep-2026-12-03/`: one sloped sweep, the bar tapering into the diagonal, the outer edge
unbroken from the top corner to the foot). It lived only as a grafted outline in the Dec 3 drafts, so the Dec 4–5
rebuilds from the pinned bases brought back the Dec 2 shape (S-bend, step in the diagonal, notch under the bar).
`sevens.py` + `sevens.json` now pin U+0037 U+2077 U+2087 U+2150 U+215E for all eight faces; `regular.py` and
`hintit.py` patch them in before hinting, and `build.py` refuses `--install` when a face has a different 7. Never
redraw it without the owner's word. The Dec 3 weight review found it slightly light in upright Bold
(`build/seven-controlled-sweep-2026-12-03/outcome.md`, +4–8 units suggested); applied 2026-12-17 as +7 (approved, `sevens.json`).
**The 9 and the 6** (2026-12-11, installed with the owner's approval, all eight faces): the old 9 was the 6 turned over, and its bowl
(65% of the figure) dwarfed its neighbours. `nines.py` draws a new 9 as a figure of its own with the 6's construction
(ball terminal, same ring weights and hairlines): bowl about 95% as wide and 90% as high as before, chosen by the owner
from 94/90/86% studies. The 6 is that 9 turned over again (`num.py`), so the pair match. ⁶ ⁹ ₆ ₉ ⅙ ⅚ ⅑ are rebuilt from them.
`nines.json` pins the nine glyphs per face (U+0036/39, 2076/79, 2086/89, 2151, 2159, 215A); `regular.py` and `hintit.py` patch
them in before hinting and `build.py` refuses `--install` when a face differs. Do not warp them: redraw in `nines.py`, then
`python sources/companions/nines.py --derive DIR` and `--extract DIR` (only on the owner's word). One 4-unit kerning pair of
Bold Italic (before the six) fell out of the automatic kerning because the 6 changed. The Regulars' 9 and 6 have a 58 hairline
(`nines.THIN_REGULAR`, matching the Regulars' 0 3 8 at 54-61); the drawn 48 looked faint at 12-18 px. Bold and the italics keep their
own figure weights (Bold 64-66, italics 45-48). Study files `build/nine-2026-12-11/`.
**The 0 of the Regulars** (2026-12-11, installed with the owner's approval): same shape within 4 units, redrawn with points at its
extremes (`zero.json`, `regular.plain_zero`); the traced one had none, ran to -15 / 715, and ttfautohint left its bottom nearly
invisible at 11-24 px. `0` is in the list of characters that keep their base outline in the hinting reference, so no other glyph moved.
**The lowercase a–z of both Regulars** (2026-12-15, installed with the owner's approval): drawn by hand in
`handlc.py` on one serif, the classic flag and bracketed feet of the original n (`serif.py`: `flag`, `foot`), and one
ball terminal, the a's (`serif.ball`); approved letter by letter in batches (study files `build/terminals/`). `regular.build`
patches them in after headline/letters/R/N (`handlc.redraw`; i and j also put their new stem into ı ȷ and the letters
accented on them). `fit.py` leaves the 26 as drawn (`keep`), and the hinting reference keeps the outlines from before them,
so the other six faces and every hinting zone are unchanged. Left as they were, for the derived set: ơ ư and their tone
forms, ł, Mono ĥ ȟ ḧ (`handr.PENDING`). Scratch build and proofs: `build/lowercase-2026-12-15/` (replaced fonts in its
`replaced/`). `ARBORYX_FIT_WORKERS` lowers the fitting step's worker count when memory is short. The Bold and italic
lowercase are not redrawn.
**The capitals B–Z except R of both Regulars** (2026-12-15, installed with the owner's approval): drawn by hand in
`handuc.py` with the lowercase flag's curve under every serif slab (`tl tr bl br`), beaks on C G S E F L T Z, inward-curving
serifs on V X Y K; the J is now drawn here too (curved top serif, same ball and hook as `amp.jay`), so `amp.jay` survives only
for IJ. `APPROVED` lists what goes into a build; A and R keep their earlier drawings. The hinting reference keeps the earlier
capitals *and the small capitals made from them* (Mono, Greek, Cyrillic), so the other six faces and every zone stay as
released. The horn letters Ơ Ư are built on the new O U (`derived.horns`); the Mono IJ is `handkit.narrow_IJ` (2026-12-17). Scratch build and proofs: `build/capitals-2026-12-15/`.
**Spacing and accent hinting after the capitals** (2026-12-16, installed with the owner's approval, all eight faces): the
proportional Regular's capital sidebearings and their pairs in `rhythm.json` were refitted so each pair keeps the optical gap
it had in the 2026-12-11 release (proximity measure; changes capped at 60 units, so Cy Cv stay ~25-30 looser: the new C's
tail is shorter); the lowercase + capital and punctuation pairs are `capkern.py` + `capkern.json`, applied after
`rhythm.apply`. `hint.py`: up to 24 px (`TEXT_PPEM`) an accent gets a 1 px lift unless it has a whole clear pixel row
(`TEXT_CLOSED` 1.0; above 24 px 0.5 as before: lifts at every size made Bold Italic ä too long for FreeType v35). Only
hinting changed in the other seven faces. The capitals derived from the old drawings (Ø Đ Ħ Ł Ŧ …) were redrawn on 2026-12-16 (`derived.py`, horns `derived.horns`; IPA and African forms `kin.py`).
Study files `build/pro-pass-2026-12-15/` (kerncheck.py, capfit.py, accentgap.py; build in `build2/`).
**Version 3.100** (2026-12-16, installed with the owner's approval from `build/harmonize-2026-12-16/draft7/ttf`, all eight faces; committed and pushed as e9deb9f. Bold, Italic and Bold Italic harmonized with the Regulars' hand drawings: `handkit.py` capitals incl. the R (`_R`), the serif @ (`punct.at`), centred © ®; record in `docs/WEIGHTS_HARMONIZATION.md`; replaced fonts and zip in `draft7/replaced/`): the hand-drawn
lowercase and capitals of both Regulars, the spacing and accent hinting above, and the e's lower tail made the c's
(same curve and cut terminal, `handlc._e`; approved 2026-12-16). `polish.VERSION` sets it.
**Draft 23 installed** (2026-12-17, owner: "Install draft 23"; from `build/harmonize-2026-12-16/draft23/ttf`, all eight faces; replaced
fonts, zip, readme picture and SHA-256 record in `draft23/replaced/20261217-171605/`; zip and readme picture refreshed;
committed and pushed as 930bae0): everything below since 3.100 (kin letters, Ə, the hooks, the S, the Mono IJ, the Bold 7, `repair.clean_font`, the small
items). The version string is still 3.100 (`polish.VERSION`).
**IPA and African letters after 3.100** (2026-12-16, scratch build `build/harmonize-2026-12-16/draft13/ttf`, not installed):
`kin.py` makes about 55 letters per face again from the face's redrawn letters (turned/mirrored forms, hooks and tails,
bars, Ɵ ɵ; see `docs/WEIGHTS_HARMONIZATION.md`), called from `regular.draft_glyphs` and `hintit.kinned`; Ψ centred between
its arms; capkern also edits glyph pairs that come before the class matrix (Italic tX and eight f + capital pairs had never
applied); `fit.py` keeps the old outline when fitting would overlap (and, for kin letters, add a hard fault).
**The capital Ə** (2026-12-17, drawn at the owner's request and approved; scratch build `build/harmonize-2026-12-16/draft16/ttf`,
not installed): `handuc._Schwa`, the turned e at capital height: the C's lower half turned over (its clean cut, opened 25 units),
a closed bowl on the O's curve below, the bar across the middle at the thin weight. It is in `handuc.APPROVED` (`DRAFT` holds
drawings awaiting approval, which go into scratch builds only);
`handkit._Schwa` carries it into the other weights; Mono width from `mono.RATIO`; spaced against the O (`handuc._sides_as`,
`space.SIDES_AS`, `rhythm.FOLLOW`). Study files `build/schwa-2026-12-17/`.
**The hooks of Ɓ Ɗ Ƥ Ƙ Ƴ ƴ Ⱳ ⱳ** (2026-12-17, redrawn at the owner's request and approved the same day; scratch build
**The capital S** (2026-12-17, after Cambria's S at the owner's request; approved in all eight faces the same day): `handuc._S` ends each arm in a vertical cut (the arc full weight into the corner, the cut 48 wide at its foot and
about 136 deep, its inner edge leaving the foot on a slant); the earlier beak-and-hollow drawing is kept as `_S_beak`.
`handkit._S` carries it into Bold and the italics, `DRAWN_MONO['S']` into the Mono. The cuts put ink at the edges where the
beak left white, so the S's pinned sidebearings in `rhythm.json` were widened (Regular +8/+8, Bold +6/+10, Italic +8/+9, Bold
Italic +7/+8) to give back draft 18's optical gaps (proximity measure, mean change within 2 units). Study files `build/s-2026-12-17/`.
The outer arcs into the cuts were then made rounder (owner's choice C of five, 2026-12-17, `build/s-roll-2026-12-17/`): corner
676 -> 648 at the top and 20 -> 48 at the bottom, the arc meeting the cut at about 50 degrees instead of 12 (`_S` arguments
`arc`, `roll`); S sidebearings refitted to keep the optical gaps (`rhythm.json` S: Regular 41/522, Bold 23/543, Italic -17/496,
Bold Italic -22/531). Draft 25 installed 2026-12-17 (owner: "Install draft 25"; replaced files in
`build/harmonize-2026-12-16/draft25/replaced/20261217-184959/`; zip and readme picture refreshed).
**The e** (2026-12-19, owner: "the top loop and it's whole stroke style is out of sync"; chose C of five, `build/e-2026-12-19/`;
installed with draft 32 on 2026-12-20): the loop as heavy as the o's right side with the eye centred
(the old eye leaned left, its shoulder the heaviest round stroke), widest just above the bar and coming back in to it, the letter
about 16 units narrower, the bar 10 higher; the c's tail stays. `handlc._e` (both Regulars), `lc.e` with `e_outer`, `eye`, `e_eye`
(the other weights; `latin.py` cuts the same eye into æ œ), `superiors.py` (ᵉ ₑ). The Regulars' accents move
with the narrower e (`handlc.FOLLOW`, `handr.replace_letter(follow=)`). `rhythm.json` e: Regular 43/500, Bold 30/528, Italic
25/464, Bold Italic 29/506; `capkern.json` e-hyphen -16/-12/-8. 
**The superior and inferior letters** (2026-12-19, owner: "Fix the ᵃ first", then "Fix them first" for the rest; same draft,
`build/a-superior-2026-12-19/`): all 40 (ᵒ ʰ ʲ ʷ … ₒ ᵢ ₓ …) and the Regulars' ª º are drawn by `superiors.py` from the full-size
letters of `lc.py` at one small-letter weight (between light and bold, thin strokes and serifs heavier), scaled .625, on the
base ᵒ / ₒ line; ɛ ɣ ʔ ʕ have their own drawings there for the small size. The Regulars' ª º lost their underline
(2026-12-20, owner: "look at other typefaces and make the change if necessary"): 14 of 20 faces compared, Georgia, Noto Serif
and Go Mono among them, have none, and none of the 20 differs between weights; they now stand at the other faces' height
(`build/ord-2026-12-20/`).
**The full-size epsilon, gamma and glottal stops** (same day, owner: "fix the flaws you found"; `build/phon-2026-12-19/`):
ɛ ɜ ε Ɛ, γ ɣ Ɣ ɤ Ɤ, ʔ ʕ Ɂ ɂ and the letters carrying them (έ ἐ …) are drawn by `phonetic.py` in place of the traced
base glyphs, each as wide as the old one; the rams-horn crossings stand higher (ɤ 186, Ɣ 232) so their loops have no knob.
**Spikes** (same day): stacked accents of the Mono small capitals ran together when `scgen` thickened them (ḗ ṓ ṻ ắ …, 28 per
face): `scgen._apart` leaves 16 units between them; the tailed Mono Italic į takes its ogonek under the curve (`compose.py`);
the Mono Bold Italic љ has a wider crotch beside its ball.
**Draft 32 installed** (2026-12-20, owner: "Install draft 32"; from `build/harmonize-2026-12-16/draft32/ttf`, all eight faces;
all checks passed: fontspector 0 FAIL / 23 (Arboryx) and 27 (Mono) WARN checks per family, no new outline faults, hintqa 0 errors; replaced fonts, zip,
readme picture and SHA-256 record in `draft32/replaced/20261220-083139/`; zip and readme picture refreshed): the e, the
small letters, the epsilon / gamma / glottal families, the spikes and ª º above.
**The r** (2026-12-21, owner: "the small r looks a little out of place, maybe spacing and/or the upper arc", then "look at the
length of the top portion and the end of the arc bulb compared to the c"; installed with draft 35 on 2026-12-21; study files `build/ord-2026-12-20/`): the arm rose 10 units above the n's arch and dived into a ball 28 units higher
than the a's and c's (neck 60 against their 89). Now: the n's own curve to a peak 118 from the stem, the arm 134 long (the c's top
portion is 185, the old r's was 118; Georgia's and Noto Serif's r arms are shorter still), the ball at the c's height (414 / 406 /
414 / 406), the r 30 units wider (`rhythm.json` r advance +30 in the four proportional faces), kerning after r opened (rc re ro +16,
rd rq +8, rg +4, ra +4 to +10, to keep the optical gaps the lower ball took). `handlc._r` (both Regulars), `lc.r` (the other
weights, Mono included). Measure used: proximity ratio of r + X to n + X (`build/ord-2026-12-20/rprox.py`), unchanged within
0.05 for most pairs, round letters 0.1 to 0.2 looser.
**Draft 35 installed** (2026-12-21, owner: "Install draft 35"; from `build/harmonize-2026-12-16/draft35/ttf`, all eight faces; all checks passed:
fontspector 0 FAIL / 23 (Arboryx) and 27 (Mono) WARN checks per family, no new outline faults, hintqa 0 errors, Mono advances 573; replaced fonts, zip, readme picture
and SHA-256 record in `draft35/replaced/20261221-190933/`; zip and readme picture refreshed): the r above.
**The Mono r** (2026-12-21, owner: "I think the mono small r is still too narrow"; installed as draft 37 on "Install draft 37", see below; `build/ord-2026-12-20/`):
its ink was 0.86 (Regular) and 0.91 (Bold) of the n's, in Consolas, Courier New and Lucida Typewriter 0.92 to 1.02. The Regular's arm is
47 longer (`handlc._r(arm=47)` in `DRAWN_MONO`, ink 483 = 0.95); the Mono Bold, Italic and Bold Italic r are fitted by `mono.py`, which
capped an EXTENDED letter at the pinned Mono Regular's width plus 48/52/44/50, so lengthening `lc.r` changed their shape but not their
width (drafts 33-36): the Bold's cap is now 26 higher (`mono.py`, ink 508 = 0.96); the italics stay (1.06, 1.01).
**Draft 37 installed** (2026-12-21, owner: "Install draft 37"; from `build/harmonize-2026-12-16/draft37/ttf`, all eight faces; all checks passed: pins/humps 12 of 12, no new hard faults, hintqa 0 errors, fontspector 0 FAIL / 23 (Arboryx) and 27 (Mono) WARN checks per family, Mono advances 573; only the Mono Regular and Bold r and letters built on them differ from draft 35; backups, zip, picture and SHA-256 record in `draft37/replaced/20261221-202032/`; zip and readme picture refreshed). Drafts 35 and 37 were committed as bb20e18.
**Hinting of small parts** (2026-12-22, owner: "can you see if the hinting can be improved on the mono % character?", then "look for
cases where you can improve the hinting"; built as draft 38, then with the repairs below as draft 39, `build/harmonize-2026-12-16/draft39/ttf`; installed 2026-12-22): ttfautohint misses the
tops and bottoms of small or tightly curved parts and moves one side of a stroke only (Mono % rings open at 9-24 px, g filled up at
9-11 px). `sources/companions/hintedges.json` pins control lines (edge direction `l` / `r`, or `n` = release) per face for % (not Arboryx
Regular), g and its accented forms, © (not the Italics), the Mono Bold Italic f, and ‰ of Arboryx Italic and Bold Italic; `hintedges.lines` feeds them to
`hint.make_controls` before the accent corrections. Each glyph carries an outline fingerprint: a changed drawing stops the build
until its lines are chosen again. Release check `hintedges.check` (in `build.outline_checks`): no glyph may have more sizes with a
broken stroke or closed gap (9-36 px) than recorded; `--record DIR` after an approved change. Outlines and spacing are those of draft
37. Choose lines from before/after pictures: searches that only counted broken strokes made black blobs, `touch` deltas on letters
looked worst; the distance from the unhinted drawing (`opt4.py`) agreed with the eye. **The rest, size by size** (same day, owner:
"Work on them first"): `hintnudges.json` moves single edges at single sizes (`touch`) in about 1,680 glyphs of the eight faces (® © ¥ € fractions,
superiors, ≡ ≧ ℃, å ů rings, accented letters, small capitals, Greek, Cyrillic); `hintedges.finish` merges them with the accent corrections.
Broken glyph-sizes 9-36 px: installed 4,888, draft 38 4,667, draft 39 1,290; no glyph worse. A nudge was kept only if the fault went, the
character came closer to its drawing, and letters kept exact height, crispness and accent distance; about 500 of 3,400 were looked at.
Rejected by eye (`drop.json`): @ above 9 px, ® ℗ from 14 px, © in the Regulars from 12 px, Ả Ẻ Ỉ Ỏ Ủ Ỷ from 14 px, italic ⁵ ₅ at 12 px. A redrawn
glyph loses its nudges with a message; search again with `build/hint-rest-2026-12-22/rest.py` (setup, touch), `full.py drop.json`, `pin.py`. Study files `build/hint-audit-2026-12-22/`, `build/percent-2026-12-22/`.
**Draft 39 installed** (2026-12-22, owner: "Install draft 39"; all eight faces, hinting only: outlines, widths and kerning as draft 37; all checks passed:
fontspector 0 FAIL / 23 (Arboryx) and 27 (Mono) WARN checks per family, no new outline faults, hintqa 0 errors; replaced fonts, zip, readme picture and SHA-256 record in
`draft39/replaced/20261222-111405/`; zip refreshed, readme picture regenerated and unchanged). Drafts 35 and 37 were committed and
pushed as bb20e18; GitHub release v3.100 was published 2026-12-22 from that commit.
**Version 3.101** (2026-12-22, owner: "Build 3.101"; built as draft 40, `build/harmonize-2026-12-16/draft40/ttf`; installed the same day, "Install and publish"; replaced files in `draft40/replaced/20261222-115917/`): the fonts of draft 39 with the
version raised in `polish.VERSION`; only the name and head tables differ (`build/v3101-2026-12-22/compare40.py`). Changelog entry added.
**Version 3.102** (2026-12-24, owner: "Install draft 42"; built as draft 42, `build/harmonize-2026-12-16/draft42/ttf`; replaced files, backup and `install.json` in `draft42/replaced/20261224-130234/`; installed by `build/v3102-2026-12-24/install42.py`; zip rebuilt, readme picture unchanged): the Mono Regular and Bold **w and v** redrawn (wider feet, new vertex; `handlc._w_mono` `_v_mono`, `lc.w`), with their hint repairs: `hintedges.json` edge lines for ŵ and ẁ (Mono Regular), ŵ's old nudges removed. Draft 41 was the same build without the ŵ fix and is kept in `draft41`. Checks as for draft 40 (pins and humps 12 of 12; stroke check 8 of 8; pedantic 0 errors; fontspector 0 FAIL, 23 / 27 WARN). Committed and pushed as 3fc9c9a; GitHub release v3.102 published 2026-12-24 from that commit.
**Version 3.103** (2026-12-25, owner: "Ship draft 50 as is"; `build/harmonize-2026-12-16/draft50/ttf`; installed by `build/v3103/install50.py`, replaced files in `draft50/replaced/20261225-073159/`): Regular u heavier at the bottom right (`handlc._u`); Mono italic i and l wider and centred (`lc.i`, `lc.l`, `mono.ITALIC_NUDGE`; ĳ keeps the narrow i); Bold Italic joins 110 instead of 66 (`kit.arch`, `lc._join_bowl`, `lc.u`); `fit.py` keeps the contours of drawn letters (`drawn=`) instead of straightening gentle curves; hint repairs carried to the new outlines. The owner accepted 18 glyphs with a stroke lost at one to three sizes, recorded in `hintedges.json`. All other checks passed (pins and humps 12 of 12, pedantic 0 errors, fontspector 0 FAIL, 24 / 27 WARN).
**Version 3.104** (2026-12-25, owner: "Yes, ship 3.104"; `build/harmonize-2026-12-16/draft55/ttf`, the draft 54 fonts with the version raised; installed by `build/v3103/install55.py`, 3.103 files in `draft55/replaced/20261225-092421/`): Mono Bold Italic a b d p q bowls 90 instead of the join weight 110, joins halfway back (`lc._light`, `lc.p_`); their hint repairs moved onto the new points (`build/v3103/carry53.py`, no new search). Checks: pins and humps 12 of 12, stroke check 8 of 8, pedantic 0, fontspector 0 FAIL (24 / 27 WARN). The measured stems fell only 1 to 4 units.
**Version 3.105** (2026-12-26, owner: "Approve and install"; built by `build/bi-build/full105c.py` into `build/bi-build/v3105c/ttf`; installed by
`build/bi-build/install105c.py`, 3.104 files in `build/bi-build/replaced-3105/20261226-144547/`; zip and readme picture refreshed): the coherent Bold Italic set in
both families (`bi_set.py`), and in all faces the approved s j y f i l, hooks, tails, ogoneks, cedillas, Ŋ Ʈ ŋ Ɲ ɲ, 17 Greek lowercase letters and some symbols,
pinned in `agreed.json` (`agreed.py`; modules in `docs/LETTER_WORK.md`). `fit.py` remembers its results in the folder named by `ARBORYX_FIT_CACHE`: a full build
takes about 5 minutes. All checks passed (fontspector 0 FAIL, 24 / 27 WARN; pedantic 0). Accepted: 97 glyphs, mostly accented Greek, above the earlier count of lost
strokes at small sizes (new counts in `hintedges.json`); ύ of the bold faces keeps a flatter accent at one to four sizes. The Greek has not been seen by a Greek reader.
**Version 3.106** (2026-12-26, owner: "Use halfway", then "Install 3.106"; built by `build/bi-build/full106b.py` into `build/bi-build/v3106b/ttf`; installed by
`build/bi-build/install106.py`, 3.105 files in `build/bi-build/replaced-3106/20261226-154351/`): the **c** of the four bold faces carries weight in its turns halfway between the o's
and those of b and d (`bi_set._c`, `bi_soft.c`); in the Bold Italics also the smaller, higher ball. ç ć ĉ ċ č ḉ ¢ ɔ ƈ с э є follow; ƈ (four faces), the Bold Italics' ɔ and the Bolds' c are
pinned in `agreed.json`, because the fitting step roughened them. In ç ḉ ¢ the c's lowest point falls inside the cut, so `hintedges.json` marks that edge. All checks passed (fontspector 0 FAIL, 24 / 27 WARN; pedantic 0).
**Version 3.107** (2026-12-27, owner: "Install 3.107"; built by `build/bi-build/check107.sh` into `build/bi-build/v3107/ttf`; installed by
`build/bi-build/install107.py`, 3.106 files in `build/bi-build/replaced-3107/20261227-080416/`; zip and readme picture refreshed): a smoother, shorter **y** in all
eight faces (`ytail.py`: a swept tail ending in a ball, bottom 180 below the line, above the g's; owner's choice B), with the 16 letters built on it (y ý ÿ ŷ ƴ ȳ ʎ ẏ ẙ ỳ ỵ ỷ ỹ у ў ӯ).
All checks passed (fontspector 0 FAIL, 24 / 27 WARN; pedantic 0; no new broken strokes). A hint repair may lower a count of broken strokes by moving a serif: after any repair, compare the serif rows
with the release (`build/y-tail/rows.py`); the checks do not see it.
**Version 3.108** (2026-12-27, owner: "Install 3.108"; built by `build/bi-build/check108.sh` into `build/bi-build/v3108/ttf`; installed by
`build/bi-build/install108.py`, 3.107 files in `build/bi-build/replaced-3108/20261227-141653/`; zip and readme picture refreshed): hinting only, 439 glyph repairs written into the
finished fonts by `hintpatch.py` (last step of `build.package()`), from `hintpatches.json`; broken glyph-sizes 1,321 -> 749, recorded in `hintedges.json`. The repairs come from the
skill `truetype-hinting` (`patch.py` on the release, with the owner's earlier rejections). A glyph that is redrawn or hinted otherwise loses its repair with a message in the build log:
run `patch.py` on the new build and take over its reports (`hintpatch.py --take DIR`). All checks passed (fontspector 0 FAIL, 24 / 27 WARN; pedantic 0).
**Version 3.109** (2026-12-27, owner: "Fix the pairs", "do all the kerning", "Build and install"; built by `build/bi-build/check109.sh` into `build/bi-build/v3109/ttf`;
installed by `build/bi-build/install109.py`, 3.108 files in `build/bi-build/replaced-3109/20261227-145002/`): kerning only. `morekern.py` kerns every letter group of the proportional family that had
none (Greek in the Regular, polytonic Greek, accented small capitals, rarer Latin) by an optical rule calibrated on the pinned Latin pairs, in class lookups of its own; accented letters
follow their base letter. Then `pairgap.py` opens every pair closer than 12 units to 20 (25 after the Regular's Υ); `build.py` refuses `--install` while any pair touches. Both measure the
finished outlines, so a redrawn letter needs no new data. Pairs pinned in `rhythm.json` are untouched. Shapes, hinting and Mono as 3.108. All checks passed (fontspector 0 FAIL, 25 / 27 WARN: the
Regular now also passes 1 MB). **The owner expects kerning, hinting and repairs to cover the whole font: report any group left out at once.**
**Version 3.110** (2026-12-27, owner: "Replace and build", then "ok" to installing with the flagged characters as they are; built by `build/bi-build/all110.sh` into `build/bi-build/v3110/ttf`;
installed by `build/bi-build/install110.py`, 3.109 files in `build/bi-build/replaced-3110/20261227-192012/`; zip refreshed, readme picture unchanged: it has no changed character): the new capital C, Greek capitals and ο
drawn as their Latin twins (`twins.py`), 36 Cyrillic letters (6 Bashkir, 30 that complete GF_Cyrillic_Plus: fontspector's `shape_languages` fails when a set is mostly but not wholly covered), ∬ ∭ (`signs.py`), larger figures in the
vulgar fractions (⅐ ⅑ ⅙ ⅚ ⅞ and ⅖ ⅗ ⅜ re-pinned). **ttfautohint reads the Greek and small-capital stroke widths from Ο, ο and omicron.sc while it computes instructions**: `hintmodel.py` + `hintmodel.json` keep the 3.109 outlines
of those three in place during hinting; writing the widths back afterwards is too late (flattened accents); `hintit.check_widths` stops the build if they change. Hand-chosen repairs (ỹ, ⅖, dots on small capitals) are in
`hintpatches.json`, made by `build/bi-build/handfix.py`; `hintpatch.py --take` overwrites them, so run it again after a full rebuild. fontspector 0 FAIL, pedantic 0. 52 characters had more lost strokes than the earlier record: all looked at (ten as in 3.109), accepted by the owner and recorded in `hintedges.json`.
**Version 3.111** (2026-12-28, owner: "do the new version so they are done now", then "Install 3.111"; built by `build/bi-build/all111.sh` into `build/bi-build/v3111/ttf`;
installed by `build/bi-build/install111.py` and `install111-resume.py` (Windows held Arboryx-Regular.ttf open; the file was moved aside), 3.110 files in
`build/bi-build/replaced-3111/20261228-072907/`; zip and readme picture refreshed): in both Bold Italics the bowls of a b d p q are 9 lighter than the o's heavy side (`bi_set.SIDE`, joins 88 / 384), the Mono c and s
heavier (`MONO_C_WEIGHT`, `MONO_S_WEIGHT`), and ɖ ɡ ǥ ɠ ɑ (Mono also ɔ ƈ) are pinned again in `agreed.json`; study `build/bi-weight-2026-12-28/`. In all faces: `redrawn.py` (currency, letterlike and double-struck signs, phonetic and Greek
letters, Roman numerals, Mono Æ Œ), `smallfigs.py` (raised and lowered figures, fractions), `geometry.py` (arrows, ≪ ≫ ≮ ≯), `signs.py` (№, ™, end-of-proof square), `handhints.py` + `handhints.json` (hint repairs chosen by hand, applied last).
All small-size repairs come from the skill `truetype-hinting`. 17 characters-in-a-font lose more strokes than recorded: all looked at, accepted by the owner. **`fonts/ttf` is not what Windows uses:** Windows has its own copies
(C:\Windows\Fonts and the user's font folder, versions 3.101 and 2.100 on 2026-12-28); never change them without the owner's word.
**Version 3.112** (2026-12-28, owner: "fix everything", then "Install 3.112"; built by `build/bi-build/again112c.sh` and `finish112c.sh` into `build/bi-build/v3112c/ttf`; installed by
`build/bi-build/install112.py`, 3.111 files in `build/bi-build/replaced-3112/20261228-112331/`; zip and readme picture refreshed): `copies.py` rebuilds 31 older characters from the present letters (`early` before the
small capitals are made, `late` after fitting; `shifts` moves their accent anchors); double-struck letters of the Regulars and Italics with a clear white line; `cellfit.py` moves the Mono f and g sideways in
the finished fonts (compare pinned letters through `cellfit.undone`); `handheights.json` holds hand-chosen stroke heights for single glyph-sizes, applied last by `handhints.py` ("heights" rule), keyed to
the outline: a redrawn glyph is named in the build log and needs new ones (`build/all-2026-12-28/heal.py`, look at the sheet, `keep.py`). Broken glyph-sizes 860 -> 256, at 13 px and up 426 -> 44.
The count misses gaps under 0.9 px (the bars of a first new ₸ had merged unseen): always look at redrawn characters at 9 to 16 px beside the installed fonts.
**Version 3.200** (2026-12-28, owner: "Make this version 3.2 commit and push"; `build/bi-build/renumber32.py`, 3.112 files in `build/bi-build/replaced-32/20261228-112555/`): the 3.112 fonts with the number raised
(`polish.VERSION`); only the name and head tables differ. Committed together with 3.109 to 3.111, which were never pushed on their own.
**Version 3.300** (2026-12-28, owner: "Start the repairs", "everything", then "Install 3.3"; repairs made on copies in `build/last44/`, packed from the sources by `build/bi-build/pack33.py` into
`build/bi-build/v33/pack/ttf`; installed by `build/bi-build/install33.py`, 3.200 files in `build/bi-build/replaced-33/`): hinting only. Marks above and below stand a pixel clear of their letter wherever
the line has room (about 11,900 glyph-sizes; `handclear.json`, rule "clear" in `handhints.py`); `handhints.resting()` finds marks that rest on a letter, and `handhints.check` fails a build that has one with room.
255 of the last 257 broken glyph-sizes are repaired (`handheights.json`). **The count of broken strokes never saw touching accents: look at accented words at 9 to 15 px, not only at counts.** Tools for hand
repairs on finished fonts: `build/last44/` (`info.py`, `try.py`, `take.py`, `BRIEF.md`; Sonnet can use them), about a minute per round instead of a build.
**Known, for one later batch** (owner's word needed): the Mono "fg" is closer since 3.112 (`cellfit.py`). Choose shapes from drawn pictures first, then build and repair hinting once. **Cheap hint repair after a small outline change:** move the old lines and nudges onto the new points (`build/v3103/carry53.py`) instead of searching again.
**Finishing the open items** (2026-12-17, owner: "Finish them all"; scratch build `build/harmonize-2026-12-16/draft21/ttf`):
the Mono IJ drawn in the hand style (`handkit.narrow_IJ`, via `latin.ij`; approved by the owner); the Mono italic ĳ keeps its i clear of the j;
Mono ł Ɨ ɨ take their base letter's fit (`mono.SAME_AS`); `repair.clean_font`, run by `fit.redraw` in every face, closes
steps (area gate `AREA_ALL`), combs (Mono Bold small-cap M N), hairs (`_despur`: Ⅱ Ѫ ѫ …) and outlines that cross
themselves (union; Mono Greek capitals with breathings), adding no hard fault and moving no glyph by more than 0.75% of its
ink (study `build/steps-2026-12-17/`); kin.py remakes ɯ Ʊ Ɐ Ǝ ɉ in every face (`kin.FORCE`) and builds ǥ on ɡ; the upright
Bold 7 diagonal +7 through the middle (`sevens.json`, approved by the owner 2026-12-17, `build/seven-weight-2026-12-17/`). The small items after
(owner: "Fix them now"; scratch build `build/harmonize-2026-12-16/draft23/ttf`, study `build/small-2026-12-17/`): the pinned
fractions ⅐ ⅑ ⅙ ⅚ ⅞ in `nines.json` / `sevens.json` cleaned in all eight faces (tiny pieces, doubled and collinear points, the
1-unit notch at the slash's top, points at curve extremes; points dropped or curves split, at most 5 units of change at a
corner kink; backups `build/small-2026-12-17/*-before.json`); `repair.unite` now reverses pathops' PostScript direction (the
outlines united in drafts 20-21 had their contours the wrong way round) and tidies the union; `repair.polish_glyph`, the last
step of `clean_font`, drops tiny pieces and hairs and splits curves at extremes in every glyph when that lowers its hard faults
and moves nothing more than 5 units; `clean_glyph` polishes what rounding leaves before its fault check (Bold ɑ.sc, Italic ν.sc,
Mono Ὕ now close their steps).
`build/harmonize-2026-12-16/draft18/ttf`, not installed): the old hooks were about one stem wide and read as serifs at text size.
`kin.py` method `curl` cuts the stroke's end off and draws the J's hook turned up (`_curl`: a ball with a counter between it and
the stroke, `CURL`; the Ƙ's hook, between stem and arm, is smaller). In the Mono a smaller hook (`CURL_MONO`) and the letter
narrowed to the cell (`_condensed`, `MONO_SIDE` 18). A ball at the right edge (Ƴ ƴ) gets its own sidebearing (`HOOK_SIDE`).
`kin._clamped` (also in `fit.py` for kin letters) draws back handles that carried a curve 1-2 units past its points. Ƭ keeps its hook;
Ƈ Ɠ ƈ ɓ ɗ ƙ ƥ ƭ are unchanged. Study files `build/hooks-2026-12-17/`.
**The figures are settled** (owner, 2026-12-11): 1 2 3 4 5 8 stay as they are in `specimens/arboryx.png`. A redraw of the whole set was
rejected; it is kept, unused, in
`build/set-aside-figure-redraw-2026-12-11/`. Change only the character the owner names and show it beside the readme picture.
After an install, refresh `dist/Arboryx-fonts.zip` and run `python sources/readme_specimen.py`.
**Letter spacing** (proportional family, 2026-12-11; installed with the owner's approval): the
automatic kerning (`xkern.py`, towards the mean of the self-pair gaps) had closed AB and pushed ordinary pairs
apart (Bold bc +32, ab +18, EF +20), and "equal white area" sidebearings left hijklm cramped beside a loose abcd.
`rhythm.py` + `rhythm.json` pin the sidebearings of a–z A–Z and the kerning of their pairs (not lowercase +
capital), applied as the last step of `build.package()`; `build.py` refuses `--install` when a face differs from
them. They override `space.py`, `kern.py` and `headline.R_KERN` for those pairs. Never judge spacing by the area
measure: calibrated on 24 serif faces it misses by 23 units (lowercase) and 42 (capitals), a proximity measure
(mean of (gap + c)^-p, p 2, c 80 lowercase; p 4, c 200 capitals) by 16 and 26. Look at whole alphabets and text,
not single pairs. A first attempt that only trimmed the round letters was rejected. Figures (tabular), small capitals and
Mono are unchanged. Study files `build/rhythm-2026-12-11/`.
No source redraws their other glyphs. ttfautohint
reads its zones from the unchanged base outlines, so fpgm, prep and cvt stay those of the base.
The r of proportional Bold, Italic and Bold Italic has a shorter arm (`lc.r`), a set right sidebearing
(`space.R_RIGHT`) and hand-set kerning before the lowercase (`kern.R_KERN`); `kern.R_AIM` keeps the
automatic kerning of its other pairs where it was.
Proportional Italic spacing is `ITALIC_TRIM` in `space.py` plus the area-based `even_italic` in
`kern.py`; Mono Italic cell placement corrections are `ITALIC_NUDGE` in `mono.py`.
**Polytonic Greek** (2026-12-05, installed with the owner's approval): the base fonts'
stacked accents were cut off at the top of the old drawing grid. `greek.py` rebuilds 150 letters per
face, all eight faces, from the font's own plain letters and the marks of its single-accent letters:
lowercase breathing and accent side by side, circumflex above; on capitals the marks stand to the left
(proportional capitals widen, Mono capitals are condensed within the cell). It also covers the tonos
and single-accent capitals. These letters have no kerning of their own; only the tonos capitals have
mark anchors. The Mono capitals' grave sits higher than its acute, or the letter would be pushed far
narrower. Study files: `build/polytonic-2026-12-05/`.
The bold base fonts' eta iota subscript was merged into the long leg; `greek.py` hangs the alpha's
iota below those twelve letters (installed with the owner's approval, 2026-12-05; study files
`build/eta-iota-2026-12-05/`).
**Small capitals** (2026-12-06, installed with the owner's approval, all eight faces): `smcp` and
`c2sc`, 532 `.sc` glyphs per Arboryx face, 524 per Arboryx Mono face (Mono: every one made by `scgen.py` from the
Mono capital, centred in the 573 cell, no kerning). Latin ones are drawn from the capitals by `sc.py` (capital drawing run with raised weights,
then reduced to 560 high and 0.90 wide; optical spacing against small-cap h); Greek, Cyrillic and the other cased letters are
made by `scgen.py` from the font's own capital outlines (reduce, offset 3.5 / 5.0, union); `scfont.py` adds glyphs, anchors,
GSUB (smcp/c2sc ahead of liga, Turkish i), kerning and, after hinting, identity entries for letters without a capital
(fontspector `missing_small_caps_glyphs`). On by default; `ARBORYX_SMALLCAPS=0` builds without. The feature must exist before
ttfautohint runs (it assigns styles by GSUB coverage) and the Regular is hinted whole, with a reference Regular that has the
same scripts; 14 Cyrillic descender letters render one pixel differently from the earlier release. Study files
`build/smallcaps-2026-12-06/`, plan and results `docs/SMALL_CAPS_PLAN.md`. Not reviewed by a Greek or Cyrillic reader.
**Cyrillic** (2026-12-05, installed with the owner's approval; `build/cyrillic-2026-12-05/`): GF_Cyrillic_Core
and Bulgarian, Serbian, Macedonian and Bashkir localized forms in all eight faces. `cyrillic.py` holds the
drawings, `cyrtables.py` the copies of Latin shapes, accented forms, kerning, anchors and OpenType rules
(`layout` must run after hinting). Not yet reviewed by a Cyrillic reader.
`buildx.py` and `hint.py` now write to `build/fields-ttf/` and refuse to write
`fonts/ttf` (`ARBORYX_ALLOW_LIVE=1` overrides). The builder needs `skia-pathops` and `uharfbuzz`.
Much of §5 and §6 describes the distance-field drawings; about 950 glyphs per companion face still
carry earlier outlines from the base fonts, the rest are drawn in `sources/companions/`.

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # fonttools numpy scipy scikit-image Pillow skia-pathops uharfbuzz
make companions   # released companion faces → build/companions/ (compared with fonts/ttf)
make build        # distance-field Arboryx Mono → build/fields-ttf  (uses multiprocessing)
make specimen     # specimens/ArboryxMono-academic-specimen.png
make proof        # glyph-book PNGs per block → build/proof/
make check        # fontspector googlefonts profile -> build/fontspector/ (no make? `sh check.sh`)
make hint         # re-hint build/fields-ttf from build/fields-unhinted
make hintqa       # pedantic bytecode check (7-72 ppem, v35/v40, gray/mono) + weight alignment
cd sources && python termproof.py /tmp/t.png 11,13,16   # terminal proof, all styles, light + dark
```

From `sources/`:

```bash
python3 buildx.py r            # Regular only (b = Bold)
SC=0.25 python3 xprev.py "ÀßΩ∑ℝ" r /tmp/p.png 8     # instant proof of any characters from fields
SC=0.3 python3 prev.py "nMQ" b /tmp/p.png 3          # proof ASCII glyphs (applies SHIFT)
YB=1060 SC=0.2 python3 xprev.py "ǗẪ" r /tmp/p.png    # taller crop for stacked accents (YA/YB env)
python3 measure.py "nobdM" r    # stroke widths + ink %
python3 center.py "PQRFL" r     # centering metrics
python3 hoh.py ../fonts/ttf/ArboryxMono-Regular.ttf /tmp/hoh.png
python3 book.py ../fonts/ttf/ArboryxMono-Regular.ttf /tmp/greek.png 0370 0400 46
```

Shaped proofs (combining marks, `sups`/`subs`) need Pillow with **libraqm**
(`PIL.features.check('raqm')`); `academic_specimen.py` relies on it.

Always **look at proofs** (Read the PNG) after changing a glyph; build only when the fields look right.

---

## 5. Architecture

### 5.1 Geometry engine (`engine.py`)
- Every glyph is a **signed distance field** (negative = ink) on a fixed grid:
  x −120…720, y −340…1020, step 1 unit (`XX`, `YY`, shape 1361×841, float32).
  The grid is **symmetric about x = 300** (needed by `mirror_x`) and Y0+Y1 = 680 (used by `rot180`).
- Primitives: `rect`, `circle`, `ellipse` (superellipse, rotatable), `poly` (convex), `line`,
  `halfplane`, `keep_left/right/above/below`, `wedge`.
- Operations: `U` (union/min), `I` (intersect/max), `D` (difference), `SU` (smooth union → bracketed
  serifs and soft joins; k ≈ fillet radius), `SD`.
- **Pen strokes** `stroke(nodes, pen, widths)`: Metafont-like Hermite path through
  `(x, y, direction_deg[, {'t': tension}])` nodes; width from a transitional broad-nib model
  `Pen(thick, thin, angle=10°, power=1.5)` or explicit per-node widths (None = pen model),
  smoothstep-blended. Implemented as a union of quads with an exact outline-distance magnitude.
  `_handles` derives handle lengths from tangent-line intersections (clamped 0.18–0.62 × chord;
  nearly parallel tangents → chord/3) — this prevents loops and cracks.
- **Tracing:** `trace()` = marching squares on the zero level set (scikit-image). `fit_contour()`
  detects corners, splits at extrema, fits cubic Béziers (Schneider), converts to TrueType quadratics
  (cu2qu). Vectorised; ~0.06 s per glyph. Because the outline is the boundary of the *union*, contours
  do **not** overlap by construction.

### 5.2 Glyph definitions
- `glyphs.py`: class `P(bold)` holds all metrics and weights; ASCII glyph functions registered with
  `@glyph('x')`; `SHIFT` table (per weight) for optical centering; `G.draw(ch, p)` applies the shift.
  Helpers: `foot` (serif slab), `bracket` (smooth-union serifs), `flag`/`stem_with_flag` (lowercase
  head serifs), `ring`, `dbowl` (D-shaped bowls), `n_arch`, `c_stroke`, `hook_with_ball`, `diag`,
  `HS` + `vee` (edge-defined straight strokes for sharp vertices), `beak`, `mirror`, `rot180`.
- `xcore.py`: `UNI` registry `{codepoint: builder(p) -> field}` (`@reg(cp)`), per-process field cache,
  transforms (`shift`, `mirror_x`, `mirror_y`, `rot180`, `resample`/`scale` with emboldening,
  `fit_width`), **marks** (`MARKS` table: name, attachment class, drawing function; normal and flatter
  `case` variants), `anchors()` (top/bottom/ogonek/horn computed from the field), `compose()`
  (precomposed letters incl. stacking, dotless i/j, Vietnamese side-by-side tone marks, compact capital
  stacks, clamping marks inside the cell).
- `xcompose.py`: `get(cp, p)` → registered field, or NFD decomposition (base + supported marks) →
  `compose`. `SPECIAL` holds overrides (Latvian comma-below, ģ turned comma). **Adding one mark or one
  base letter automatically adds every Unicode precomposed combination.**
- `xlatin.py` (`squeeze`, `sup`, `inf`, `smallcap` helpers), `xgreek.py`, `xmath.py`, `xbox.py`
  (box drawing parsed from Unicode character names; double lines = pipe minus channel).

### 5.3 Build (`buildx.py`)
- `charset()` scans `RANGES`, keeps every code point that is drawn or composable. Space variants
  U+2000–200A, 202F, 205F map to `space`.
- Parallel `work()` (Pool of 2): field → trace → TTGlyph; base letters also return anchors.
  Combining marks are drawn at lowercase height and offset −573 (sit over the previous cell).
- Tables via `FontBuilder`: glyf, hmtx (lsb = xMin), hhea/OS2 metrics, name, post (fixed pitch),
  gasp (0xFFFF → 0x000F; ttfautohint rewrites it), OS/2 code pages + recalculated Unicode ranges.
- After `finalize()`, `hint.hint_family()` (§5.4) hints `build/fields-ttf` in place; the unhinted fonts
  stay in `build/fields-unhinted/` and hinting always starts from them, so `hint.py` can be re-run.
  (`fonts/ttf` is not an output of this build, §4.)
- `features()` writes feaLib code (dumped to `build/features-<style>.fea`): `mark` (classes @TOP,
  @BOTTOM, @CEDILLA, @OGONEK, @HORN with anchors for every base letter), `mkmk` (top-mark stacking),
  `ccmp` (i/j → dotless before top marks), `sups`, `subs`, `sinf`, GDEF glyph classes.
- Glyph names: AGL (`fontTools.agl.UV2AGL`) or `uniXXXX`; marks use names from `MARKS`.


### 5.4 Hinting (`hint.py`, v1.300)
- **ttfautohint at its strongest:** hinting at every size (`-G 0`, range 6–96 ppem), strong stem
  widths in grayscale, GDI and DirectWrite ClearType (`-a sss`: stems snap to whole pixels),
  x-height rounded up to 14 ppem (`-x 14`), Windows compatibility (`-W`), Latin default and fallback
  script (symbols and maths are hinted too).
- **Family alignment:** Bold is hinted with Regular as reference font (`-R`), so x-height, cap
  height, figures and baseline land on the same pixel rows at every size (`hintqa.py align`; the
  ascender has slanted head serifs and no flat zone, so only its anti-aliased tip differs).
- **Control files** (`sources/hinting/*.ttfa.txt`, regenerated on every run because they address
  points by index): box drawing, blocks and ◌ get no-direction segments (scaled, not grid-fitted:
  lines meet across cells and rows); accent deltas move an accent 1 px off its letter where hinting
  closed the gap (method from the sister project). 9 stacked capitals still touch at 14/16 px because
  lifting them would cross usWinAscent (GDI clipping).
- No ttfautohint info string and no TTFA table: the pip build reports a dev version
  (`1.8.4.16-eb64`) that fontspector's `old_ttfautohint` cannot parse (FAIL); the sister project omits
  the string too. head.flags bit 3 (integer ppem) is set.
- QA: `hintqa.py pedantic` (0 errors in both weights), `hintqa.py align`, `hintqa.py proof OUT.png`.


### 5.5 Italics (`xitalic.py`, v1.400)
- **Designed upright, slanted last.** `P(bold, italic=True)`; `xcore.field()` returns the upright
  cursive design from `X.ITALIC` when one exists, else the roman builder (which, called with italic
  `p`, builds on the cursive bases: đ ħ ɓ ɗ ǟ … are derived from the italic letters). Accents, bars
  and hooks are composed upright. `xitalic.final()` then shears the finished glyph by 10° (`p.tan`;
  horizontal weights are kept exactly) about the middle of the x-height (lowercase), cap height (caps,
  figures) or the glyph itself (symbols).
- **Cursive lowercase** (redrawn): a g (single-storey) b d f (descending) h i ı k m n p q r u ŋ ɖ. Entry
  strokes are the roman head flags; baseline serifs become exit strokes on a d h i k m n u (none on
  p q r or the left stems of h m n); p q keep descender feet. c e o s t v w x y z j l are the roman
  drawings slanted. Stems sit on roman positions so derived glyphs work.
- **Exit strokes** (`exit_tail`): the inner radius of the turn is tied to the stem width (0.55 × S)
  and the stem stops where the turn starts (`exit_start`); terminals are cut level at y = 70. A cap
  square to the rising stroke reads as a notch, and a radius smaller than half a stem folds into a slit
  (both were visible in Bold before these rules). `close_slivers` fills sub-4-unit folds.
- **Centring:** after the slant each letter is moved so its depth-limited side-area balance equals the
  roman glyph's (`italic_dx`, clamped ±40); accented letters take their base letter's shift.
- **Upright in the italics:** box drawing, blocks, geometric shapes, arrows, technical symbols (they
  must tile or align with upright text) — `UPRIGHT`.
- **GPOS:** anchors are measured on the upright glyph and carried through the shear and shift
  (`anchor_xy`); each mark is sheared about its own attachment height, mkmk anchors follow the slant.
  Typed base + mark renders identically to the precomposed letter (checked with HarfBuzz).
- **Tables:** fsSelection ITALIC (+ BOLD), macStyle, post.italicAngle −10, hhea caret 1000/176, STAT
  `ital` = 1 'Italic'. Hinting: Regular is the blue-zone reference for every other style.
- Build: `buildx.py i bi` (or `make italic`); a run writes only the styles it built (`finalize(…,
  built)`), so a style locked by another program (an installed copy) only matters if rebuilt.
- Previews: `xprev.py TEXT i|bi OUT.png`; `UP=1` shows the upright design before the slant.


### 5.6 Arboryx — the proportional family (`xprop.py`, `xkern.py`, v2.000)
- `P(bold, italic, prop=True)`; `xcore.field` looks up `PROP_ITALIC` → `ITALIC` → `PROP` → mono. Built
  with `buildx.py pr pb pi pbi` (`p` = all four) into `build/fields-ttf/Arboryx-*.ttf`; fontspector with
  `sh check.sh googlefonts arboryx`. Family name `PROP_FAMILY`.
- **What changes from the mono** (everything that existed only to fill the 600 cell): narrow letters
  i ı j ȷ l r f t get natural serifs (roman l is the classic serifed l; italic l a short cursive
  exit); m w drawn at full weight and natural width; capitals widened by `widen()` (horizontal
  stretch + horizontal erosion back to the exact stem weight: same drawings, text proportions;
  factors in `CAP_WIDTH`, `GREEK_CAP_WIDTH`, `SYMBOL_WIDTH`); M W I J drawn; æ œ Æ Œ ĳ Ĳ, tonos
  capitals, Ⅱ Ⅲ ‼, ellipsis, en/em dashes at natural width; plain text zero (slashed zero via `zero`).
- **Spacing** (`spacing`): sidebearings from depth-limited white area per side, calibrated so n
  (lowercase, symbols) and H (capitals) get `REF` sidebearings; `ADJUST` holds per-glyph corrections.
  Accented letters inherit their base's spacing. Tabular: figures, operators, currency, scripts,
  fractions at `TAB_ADV` 560 (centred); box drawing, blocks, shapes, arrows keep the 600 cell.
  Typographic spaces (`PROP_SPACES`) get their own widths.
- **Kerning** (`xkern.py`): class-based (base letter + its accented forms), computed from the traced
  outlines: per-row gaps with a vertical neighbourhood, kerned K = 0.62 of the way to the mean of the
  two letters' self-pair gaps, never closer than 0.55 × stem; ~4 000 class pairs per style.
- **Ligatures** (`liga`): fi (the f's ball stands in for the i's dot), fl (the f's hook arches into
  the l), ff/ffi/ffl (one crossbar); italics join only the ff crossbars.
- The spacing offset is applied when tracing (`_trace(f, dx)`), never by shifting a field: a wide
  glyph shifted on the grid can wrap round its edge (the engine grid is now x −330…930).

### 5.7 The 573-unit cell (`xnarrow.py`, v2.200)
- Arboryx Mono advances **573** (Noto Serif Mono's advance); the glyphs are still *drawn* in a 600 cell
  centred on x = 300. Each glyph is mapped x' = dc + (x - dc)*a + tx: tx = -13.5 (cell centre moves),
  and a glyph that would leave less than `MIN_SB` (22) on a side is narrowed about its ink centre
  (a < 1; ~200 glyphs, widest Ⱳ a≈0.84, W a≈0.93) with stems thickened back (`minimum_filter1d`).
- Box drawing, blocks and em dashes are scaled by 573/600 about x = 0 so they still tile.
- Applied to fields before tracing (only when a < 1), to the outline as a translation when tracing,
  and to GPOS anchors; marks sit at `MARK_X_MONO` (-286). Heights and weights are unchanged and equal
  to Arboryx's. The proportional family is untouched. `NARROW=0` turns it off in `xprev.py`.

---

## 6. Design system

### Metrics (UPM 1000; Arboryx Mono advance 573 for every spacing glyph, drawn in a 600 cell, §5.7)
| | value |
|---|---|
| x-height | 520 |
| cap height | 700 |
| ascender | 750 |
| descender | −230 |
| overshoot (rounds) | 12 |
| math axis (`p.ma`) | 290 (+ − = < > × ÷ ∈ … centre here) |
| hhea / typo ascender, descender, gap | 960 / −280 / 0 (USE_TYPO_METRICS set) |
| win ascent / descent | bbox (currently 1016 / 299) |
| box-drawing line box | −280 … 960 (glyphs extend 2 units past to avoid seams) |

### Weights (Regular / Bold) — class `P` in `glyphs.py`
| stroke | Regular | Bold |
|---|---|---|
| lowercase stem `S` | 88 | 134 |
| uppercase stem `SC` | 94 | 142 |
| round strokes | S × 1.07 (`p.rnd`) | S × 1.04 |
| thick diagonals | perpendicular ≈ 0.95–0.99 × stem | same |
| thin of curves `C` | 54 | 72 |
| bars `Hb` / hairline diagonals `HC` / serifs `T` | 64 / 58 / 44 | 94 / 82 / 54 |
| operators & punctuation `OP` | 68 | 104 |
| bracket radius `k` | 22 | 26 |
| density relief in busy bold glyphs `p.dn` | 1.0 | 0.80 |

### Conventions
- Transitional stress (pen angle 10°), bracketed serifs, ball terminals on a c f j r y 2 3 5 6 9 J,
  two-storey a and g, tailed l, slashed zero, flagged 1, beaked capitals E F L T Z.
- Vertices (v w y V W M) are built from **outer edges** (`HS.by_left/by_right/by_lr`, `vee`) with
  narrow flats and overshoot below the baseline.
- **Optical centering:** `center.py` measures white on each side, row by row, limited to 100 units
  past the glyph's extreme (the HT Letterspacer idea); the `SHIFT` table applies ≈60% of the balancing
  shift. Deliberate exceptions: operators/brackets stay geometric (so `<=`, `[i]` align); **r is not
  moved right** (would make "rn" read as "m"); j is left as drawn; l only −12; b/d and p/q move by
  equal and opposite amounts; O and Q share one bowl; Regular A untouched.
- Lowercase Greek is unserifed (academic Porson/Didot tradition) with the same pen and weights.
- Language conventions: Latvian comma-below (ģ with turned comma above); ď ľ ť Ľ use the apostrophe
  caron; Vietnamese acute/hook to the right of the circumflex, grave to the left, tones stacked above
  the breve; Romanian Ș Ț comma-below (from Unicode decomposition); Turkish/Gagauz Ş ş keep cedilla.


### Terminals first
The primary use is terminals and code at 11–16 px. `docs/terminal-design-research.md` collects the
literature (Bigelow on Go Mono, Carter on Georgia/Verdana, Beier & Larson 2010, Larson & Carter 2015
Sitka, Morris et al. 2002, Arditi & Cho 2005, DIN 1450) and the rules taken from it: low contrast with
sturdy thin strokes and serifs (none under ~0.5 px at 12 px — hence C 54 / T 44 in Regular, bars Hb 64
(~2/3 of the stem) and hairline diagonals HC 58 (~60 %); Bold Hb 94 / HC 82). Bars inside small closed
bowls (e, θ, Θ, ɵ, Ɵ) take the bowl's thin weight (~C), accents (incl. macrons) the OP-based accent
weight, so heavier bars never close a counter, wide narrow letters with centred feet (r, i, l), confusables kept apart, open
apertures, sturdy punctuation (&& must stay dark), italic stems +5 % (+3 % Bold) because slanted stems
cannot snap to pixels. **Judge every change with `python termproof.py OUT.png 11,13,16`** (all four
styles hinted, code and confusable groups, light and dark), not only at display size.

### Drawing rules (design review, v1.500)
Lessons from reviewing every glyph at display size. Keep them when drawing new glyphs.
- **Ball terminals** (`hook_with_ball`): the ball sits on the inside of the hook's curve, flush with
  the stroke's outer edge, centred on the stroke's end. Then the end cap is swallowed and stroke and
  ball read as one teardrop. A ball hung below or behind the end leaves a notch (old r and f).
- **Related letters share construction:** r's arm is n's arch cut short (`r_arm`: same spring point,
  same shoulder, then a turn into the ball). A flat-topped arm on a hairline reads as a lollipop.
- **Small closed forms** (% zeros, @): size strokes like small figures (~0.5–0.55 × the cap
  stem) and check that the counters stay open in Bold. `ring()` thickness eats the counter from the
  outside.
- **Teardrops and tapers as geometry:** the comma (and every quote built from it) is a circle plus
  a tail between two tangent circular arcs. Pen strokes that taper to a point over a short distance
  wobble and pinch.
- **Continuous strokes where the eye expects one:** φ's loop flows into its stem with the same
  tangent and thickness at the join.
- **Ampersand (2026-12-05, `companions/amp.py`):** a figure eight of two strokes that cross at a waist.
  The heavy stroke leaves the top of the upper loop, runs down its left side and on as the diagonal to
  a serifed foot; the light stroke runs down the loop's right side, crosses, swells into the lower bowl
  and crosses again into a serifed arm. Never a closed ring set on a bowl (the earlier drawing, which
  the owner rejected).
- **J (same date):** stem, hook and ball are one contour with a round inner bowl; never a flat sole. A
  narrow J for a shared cell (Mono IJ) is its own drawing, not a squeezed one.
- **Turns:** keep a curve's tangents consistent with its chords (a tangent shallower than the chord
  makes an S-bend), and its inner radius larger than half the stroke width, or the stroke folds
  into a slit. Heavy Bold strokes need wider turns or density relief (`p.dn`).
- **Bowls and curved joins (v2.100):** a lowercase bowl is one pen stroke, the way the n's arch is
  (`bowl_right`, used by b d p q þ ɑ ɡ and the italic a b d p q; `u_bowl` for u): it springs from
  *inside* the stem as a hairline, runs over the top thin, swells to full round weight on the outside
  (stress a little above the middle) and returns into the stem as a hairline. The counter meets the
  stem in acute crotches; an oval butted against the stem darkens both joins and presses the counter
  into a D. The u's bowl leaves its right stem high (~0.45 x-height) and is lowest left of centre.
  Stroke end caps stay buried in the stem (a cap at the stem's edge pokes out as a spur: the a). Where
  a heavy stroke turns, its inside folds; `close_ink` / `open_ink` (disc closing/opening, with a
  re-distanced field) round the counter's corners to a radius tied to the stem. Exit strokes are
  closed the same way (a crack in the Bold Italic turns).
- **Defect scan before every release:** `python defects.py FONT.ttf OUT.png` renders each glyph large
  and ranks small notches, slits, specks and spurs; acute crotches (M W N K ≺) are legitimate, the
  rest are bugs. Root causes found so far: stroke quads that twist at sharp bends (fixed in
  `engine.stroke`: non-convex quads are covered with triangles), stroke ends poking out of the stroke
  they join (bury them: the 1's flag, K's leg, £'s tail), widths fixed in units instead of following
  the weight (₹ bars, ª º bar, double-struck inlines). Every glyph is passed through
  `glyphs.clean_field` before tracing (fills specks < 400 units², closes slits < 6 units).
- **Masters' checklist** (`docs/masters-review.md`, `python audit.py r|b|i|bi`): one stress axis,
  counters first (n = h = u, bowls = o), upper halves smaller, equal overshoots, thin joins, crisp
  outside / soft inside (head serifs: straight top, bracket underneath), terminals of one family.
  Run the audit after changing a letter's proportions.
- **Check confusables:** a curled italic x reads as χ, and an aleph whose arms meet the diagonal at
  one point reads as X.
- **Review at display size, in context:** `sheet.py OUT.png "TEXT" FONT…` draws glyphs large in their
  cells with metric lines; `prev.py` / `xprev.py` draw straight from the fields.

---

## 7. Recipes

**Add a new glyph:** write a function returning a field in the right module and register it:
```python
@reg(0x2A00)                    # in xmath.py
def g_ncircledot(p):
    return ...                  # build from primitives / existing fields: field(0x2299, p)
```
Proof with `xprev.py`, then `make build`. It is picked up automatically if its code point is inside
`RANGES` in `buildx.py` (extend `RANGES` for new blocks).

**Add a diacritic:** add a drawing function `m_xxx(p, case=False)` (centered on x=300; top marks sit on
y=0, bottom marks hang from y=0) and an entry in `MARKS` with its attachment class. All composable
precomposed letters appear on the next build, and GPOS anchors are generated.

**Precomposed letter needs a different construction:** add to `xcompose.SPECIAL` (different marks) or
register it explicitly with `@reg` (e.g. `_caronalt` in `xlatin.py`).

**Tune weights:** edit class `P`; check `measure.py` before/after; rebuild both weights.

**Recenter a glyph:** run `center.py`, edit `SHIFT[bold]` in `glyphs.py`, check with `hoh.py`.
Mirror pairs must move symmetrically.

---

## 8. Gotchas

- `np.roll` shifts wrap around the grid: keep ink within roughly −100…700 horizontally.
- Pen strokes crack when the inner offset folds (radius of curvature < half the width) or when Bézier
  handles degenerate: use gentler curves or more nodes. `preview.py` shows such cracks as white lines.
- Fields are cached per process (`xcore._cache`); call `X.clear_cache()` if you change `P` in-process.
- Composites and anchors are computed from the **shifted** base fields (`G.draw`).
- `resample` multiplies distances by min(sx, sy); `squeeze` uses a horizontal min-filter to restore
  stem weight after compression — counters shrink accordingly.
- `SU` adds ink wherever both shapes are within k, **including outside a face they share**: a serif and a stem
  ending on the same line bulge past it by k/4. Serifs are bracketed with `E.SUF` (via `glyphs.bracket`), which
  adds nothing beyond the hard union on the serif's outer side; use it for any smooth join of two shapes that
  share an outer edge. `python sources/companions/humps.py FONT…` finds such humps in a built font.
- `SU` (smooth union) needs reasonably accurate distances near the join; don't apply it after heavy
  anisotropic resampling.
- The old ASCII-only `build.py` from early versions is gone; `buildx.py` is the only build.
- Preview tiles crop y −280…940 by default (`YA`, `YB` env vars to change).

---

## 9. fontspector (googlefonts profile) — passing

Status: **v1.200 — 0 FAIL** (baseline was 6 failing checks). `make check` / `sh check.sh` runs
fontspector 1.9.1 (Windows binary borrowed from the sister project, see §9a) and writes
`build/fontspector/report-googlefonts.md`. The "likely" lists further down were written before
fontspector could run; the runs below are the real state and take precedence.

### Current run (v1.200, 2026-11-23): 0 FAIL / 26 WARN items (10 checks) / 199 PASS
Fixed in v1.100: copyright URL, family-wide win metrics (1012/327, set in `buildx.finalize()`), one
underline thickness (`UNDERLINE`), case mapping (Ϝ removed; 13 capitals added), font version, STAT,
`meta`, WWS bit, Mac names dropped, name IDs 8/11/12, ◌ with anchors, U+2028/2029 → space, soft
hyphen removed, soft-dotted ccmp (unencoded `*.dotless` glyphs from `xextra.DOTLESS`), ʙ speck,
most degenerate segments (`buildx.clean_glyph`). Glyphs in `sources/xextra.py`.
Fixed in v1.200: **GF_Latin_African complete** (557/557; `sources/xafrican.py`: 70 letters and
modifiers, tone marks U+1DC4–1DC7, double macron below U+035F), plus Ǥ ǥ. Checked with
`pip install glyphsets`: `glyphsets.unicodes_per_glyphset('GF_Latin_African')`.
- **Why this was needed:** fontspector's `shape_languages` tests every language of any GF glyphset
  the font covers above ~80%. Adding a few letters of a set can therefore *create* failures; finish
  the set or stay well below the threshold.
- **Mark attachment gotcha:** shaperglot reports "didn't attach" when GPOS moves a mark by exactly
  (0, 0), which happened on centred letters (I U Ɨ Ʉ e). Marks are now drawn at `MARK_X = -299`
  (1 unit right of the cell centre) with their anchors there, and `features()` nudges any base anchor
  that would still give a zero offset. Rendering is unchanged.
- `shape_languages` WARN only: polytonic Greek (auxiliary for some languages) — roadmap item 3.
- Accepted WARNs (as in Noto Serif Mono): alt_caron decomposed-outline, contour_count, jaggy /
  semi-vertical segments, numberOfHMetrics, unreachable_subsetting, vendor ID (owner to choose).
- Small WARNs left: overlaps_bit (œ ℓ Ẩ), overlapping_path_segments (1-unit spikes in ḅ and the
  hook-above capitals Ả Ẻ Ỉ Ỏ).
- Shaped proofs without libraqm: `pip install uharfbuzz freetype-py` and shape with HarfBuzz
  (Pillow's BASIC layout ignores GPOS).

### Baseline run (2026-11-23, fonts as committed in 0f05cce)
Summary: 39 FAIL items / 42 WARN / 175 PASS. Failing checks:
- `googlefonts/font_copyright`: name ID 0 lacks the repo URL (`… Project Authors (https://github.com/…)`).
- `family/vertical_metrics` + `family/win_ascent_and_descent`: usWinAscent/Descent differ between
  Regular and Bold and are too small (need ≥ 1012 / 327; highest Ṏ U+1E4E, lowest Ģ U+0122). Set the
  **same family-wide** win values from the max bbox of both weights.
- `opentype/family/underline_thickness`: post.underlineThickness 61 vs 93 — use one value for both.
- `case_mapping`: the 23 gaps in `docs/case_mapping_gaps.txt` (14 per style reported).
- `googlefonts/glyphsets/shape_languages`: missing African Latin bases — Ɓ ɓ Ɗ ɗ Ƙ ƙ Ƴ ƴ (Hausa, Fulah),
  Ɔ Ɛ (Twi, Fanti, Bambara), Ɲ ɲ (Bambara); Ɔ/Ɛ also fix case mapping. Auxiliary: polytonic Greek
  (ὰ ᾶ ῖ ὦ …) — WARN only.
Warnings worth fixing: no `meta` table (script/lang tags), no STAT table, `overlaps_bit` (set
OVERLAP_SIMPLE), dotted circle ◌ missing, soft hyphen present (remove U+00AD as GF now prefers), U+2028/
2029 separator glyphs missing, soft-dotted ccmp gaps, `fsselection_wws`, `numberOfHMetrics` (fontTools
compacts hmtx only if trailing widths repeat — sort marks first or accept), a degenerate single-point
contour in U+0299 ʙ, contour_count, jaggy/semi-vertical outline segments, vendor ID.
Already passing: name IDs 13/14 (license), smart dropout / gasp, monospace flags, GF_Latin_Core.

### 9a. Lessons from the sister project `%USERPROFILE%\arbor-mono` (Noto Serif Mono)
The owner's other monospace serif (repo `wmarklloyd/noto-serif-mono`, v2.502) went from 21 FAIL to 1
FAIL under the same profile. Reuse its practice:
- **fontspector binary:** `%USERPROFILE%\arbor-mono\out\tools\extract\fontspector-1.9.1-x86_64-pc-windows-gnu\fontspector.exe`
  (not on PATH; `make check FONTSPECTOR=…` or the Makefile default). Flags it uses:
  `-p googlefonts -l warn --full-lists --succinct --html … --ghmarkdown …`.
- **Check a copy in a directory named like google/fonts** (`build/fontspector/arboryxmono/`), so
  `dirname_matches_nameid_1` passes.
- **Post-build fix-up script** (its `scripts/hint.py`): set head.flags bit 3, add STAT (wght + ital
  axes; GF requires STAT on statics), add `meta` (`dlng`/`slng`), set OVERLAP flags, rewrite WOFF2 from
  the final TTFs. Here this belongs at the end of `buildx.py`.
- **Hinting:** ttfautohint (via `ttfautohint-py`) with per-style control files; it built a FreeType QA
  harness (`scripts/qa/`: pedantic bytecode, clipping at win metrics, alignment). Roadmap item 4.
- **Repo layout GF expects:** `AUTHORS.txt`, `CONTRIBUTORS.txt`, `OFL.txt` (copyright line = name ID 0),
  `documentation/DESCRIPTION.en_us.html`, `CHANGELOG.md`, `ONBOARDING.md` checklist, GitHub Actions
  build + fontspector on push, tagged releases with a fixed-name ZIP.
- **Sources:** it ships UFO sources + `sources/config.yaml` for `gftools builder`, and a
  `verify_sources.py` round-trip check — the model for option (b) in the strategic questions below.
- **Its remaining WARNs are accepted ones:** `numberOfHMetrics`, alt_caron "decomposed-outline",
  outline_colinear/jaggy/semi_vertical, contour_count, vendor ID, unreachable_subsetting, file_size.
- **Mark positioning lessons:** anchors on every letter that can take marks (including ◌ with a
  `center`/top anchor); compare precomposed letters with base + combining mark ink (`inkcmp.py`) and
  fit anchor corrections; give the ogonek its own anchor; soft-dotted letters lose their dot under
  every above-mark even with a below-mark in between. shaperglot also FAILed there on `m̀` (Yoruba)
  when m had no top anchor.
- **Process:** one-off fix scripts kept in `scripts/history/<version>/` with a README, backups of
  sources before each pass, changelog entry with FAIL/WARN counts before and after.

### Already compliant (verify)
- GF_Latin_Core fully covered (`docs/gf_latin_core.txt`).
- Monospace: `post.isFixedPitch = 1`, PANOSE bFamilyType 2 / bProportion 9, all spacing glyphs 573,
  marks zero-width, `hhea.advanceWidthMax = 573`, xAvgCharWidth 573.
- Vertical metrics: typo = hhea = 960 / −280, lineGap 0, USE_TYPO_METRICS (fsSelection bit 7);
  sum 1240 (1.24 × UPM); win metrics cover the bbox.
- fsType 0; fsSelection/macStyle consistent; usWeightClass 400/700; RIBBI names; PostScript names;
  file names `ArboryxMono-Regular.ttf` / `ArboryxMono-Bold.ttf`; version string "Version 1.000".
- gasp 0xFFFF → 0x000F (correct for unhinted fonts). No DSIG, no unwanted tables.
- Space and NBSP (`uni00A0`) are inkless with equal widths; .notdef has contours.
- GDEF classes: combining marks in the mark class, no spacing glyphs in it; legacy spacing accents are
  spacing glyphs without anchors; ď ľ ť Ľ use the alternate caron.
- Contours are non-overlapping by construction (boundary of a union) — confirm with the overlap checks.

### Must fix (likely FAIL)
1. **Name ID 13 (license):** exactly
   `This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org`
2. **Name ID 14 (license URL):** `https://openfontlicense.org`
3. **Name ID 0 (copyright):** must match `Copyright YYYY The <Family> Project Authors (<repo URL>)`,
   `Copyright 2026 The Arboryx Project Authors (https://github.com/wmarklloyd/arboryx)` (owner decision, 2026-12-06: the Google Fonts form, which fontspector requires; Mark Lloyd is named in `AUTHORS.txt`; it replaces the 2026-12-04 form that named him in the notice). Set by `sources/companions/polish.py` for all eight faces, and identical to the first line of `OFL.txt` and to `copyright` in METADATA.pb.
   to the first line of `OFL.txt` and to `copyright` in METADATA.pb.
4. **Smart dropout control** (`googlefonts/smart_dropout`): unhinted fonts need a `prep` table with
   `PUSHW[] 511, SCANCTRL[], PUSHB[] 4, SCANTYPE[]` (bytes `B8 01 FF 85 B0 04 8D`). Set maxp accordingly
   (`maxStackElements ≥ 1`, `maxZones = 1`, others 0). Also set head.flags bit 3 (integer ppem).
5. **Dotted circle** (`opentype/dotted_circle`): add U+25CC ◌ and give it top/bottom/ogonek/cedilla/horn
   anchors in the `mark` feature so marks attach to it.
6. **Case mapping** (`googlefonts/case_mapping`): 23 lowercase/uppercase partners missing —
   `docs/case_mapping_gaps.txt`. Add the capitals (Ƒ Ɐ Ɑ Ɒ Ɔ Ɛ Ɜ Ɡ Ɣ Ɥ Ɨ Ɪ Ɫ Ɯ Ɵ Ʀ Ʃ Ʉ Ʊ Ʌ; small roman
   numerals ⅱ ⅲ) or remove the unpaired characters. Remove U+03DC Ϝ (currently just an F) or add ϝ.
   Many capitals are cheap with existing transforms (Ɐ = rot180 A, Ɔ = mirror C, Ʌ = rot180 V,
   Ɯ = rot180 M, Ɵ = O + bar, Ʉ = U + bar, Ɨ = I + bar, Ʃ = Σ shape, Ʊ = rot180 Ω).
7. **Repository files for onboarding:** `OFL.txt` (done — replace OWNER), `METADATA.pb` and
   `DESCRIPTION.en_us.html` (drafts in `docs/google-fonts-drafts/`; DESCRIPTION must contain the git URL,
   be valid HTML, be at least 200 characters and end with a newline).

### Should fix (likely WARN / INFO)
- Drop Macintosh (platform 1) name records: `fb.setupNameTable(..., mac=False)`.
- Add name IDs 8 (manufacturer), 11 (vendor URL), 12 (designer URL).
- `achVendID` is `NONE`: choose a vendor ID (register it with Microsoft) or accept the WARN.
- **Soft-dotted** (`googlefonts/soft_dotted`): extend `ccmp` so į ị ỉ ɨ ĳ etc. also lose their dot under
  top marks (needs dotless variants of those bases).
- Outline checks (short segments, collinear vectors, jaggy/semi-vertical segments) will WARN because
  outlines are curve-fitted from a raster contour. Possible post-pass in `fit_contour`: merge collinear
  line segments, snap nearly vertical/horizontal lines, drop sub-2-unit segments.
- Contour-count expectations (WARN) may differ for some glyphs; review case by case.
- Stacked capital accents reach y = 1016 (> 960 ascent) — clipped in tight terminals; consider
  compressing stacks further.
- `googlefonts/glyphsets/shape_languages` (shaperglot) will test languages claimed by the glyphsets;
  review and fix any mark-positioning failures it reports.

### Strategic questions for Google Fonts onboarding (raise with the owner)
- Google Fonts expects **reproducible builds from standard sources** (usually `.glyphs`, `.ufo` or
  `.designspace` via `gftools builder`). This project's source *is* Python code. Options: (a) ask GF if
  a scripted build is acceptable; (b) add a UFO export (e.g. `ufoLib2`) as the canonical source and
  build with gftools.
- **No variable fonts** (owner decision, 2026-12-05). The families are four static styles each. Google
  Fonts prefers variable fonts for new families, so raise this with them if onboarding goes ahead.
- Final family name (see §2).

---

## 10. Roadmap after compliance

1. ~~**Italic**~~ — done in v1.400 (§5.5). Earlier note: true cursive italic, as the original brief asks (single-storey a, descending f,
   entry/exit strokes instead of serifs), same cell; then Bold Italic.
2. **Glyph quality pass:** done in v1.500 for r t , ; quotes & @ % ℵ ϑ ≺ ≻ ∡ ∞ φ, italic r x, and all ball
   terminals (§6, "Drawing rules"). Still open: Æ Œ æ œ ĳ are condensed composites;
   Greek tonos capitals are squeezed; italic z is the slanted roman.
3. ~~**Cyrillic** (GF_Cyrillic_Core), **polytonic Greek**~~ done 2026-12-05 (§4).
4. ~~Hinting~~ — done in v1.300 (§5.4). Possible next step: manual deltas for the 9 stacked-accent
   capitals that still touch at 14/16 px, or a lower usWinAscent trade-off.
5. More math (U+27C0–27EF, U+2980–29FF, more arrows), `frac` and `zero` features, `case` forms.
6. CI: build + fontspector on every push (GitHub Actions).

---

## 11. Version history

- **v0.1** — ASCII Regular/Bold from the distance-field engine.
- **v0.2** — new M; slashed zero; vertices built from outer edges; optical weight corrections (rounds
  +7%, b/d/p/q bowls 79→93, diagonals measured perpendicular, m 66→73, bars/operators heavier);
  Bold k and @ fixed.
- **v0.3** — optical centering pass (SHIFT table); F longer arms, L longer base, P wider bowl; Q tail
  kept inside its cell and Q bowl matched to O.
- **v1.0** — extended Latin, Greek, IPA, combining marks with GPOS/ccmp, maths, arrows, letterlike,
  super/subscripts, fractions, currency, box drawing, blocks, shapes; 10× faster tracer; parallel build.
- **v1.100** — fontspector pass (§9): 13 case-partner capitals, African hook letters (Ɓ ɓ Ɗ ɗ Ƙ ƙ Ƴ ƴ
  Ɲ ɲ), ◌, soft-dotted ccmp, family-wide metrics, STAT/meta, name table cleanup; Ϝ and U+00AD removed.
  Build on Windows: `python -m venv .venv`, `.venv/Scripts/python sources/buildx.py` (no make).
- **v1.200** — GF_Latin_African complete (70 letters/modifiers, tone marks U+1DC4–1DC7, U+035F),
  Ǥ ǥ; marks at `MARK_X = -299` so shapers never see a (0, 0) attachment. fontspector: 0 FAIL.
- **v1.300** — hinted: ttfautohint strongest settings, Bold referenced to Regular, box drawing
  unhinted-scaled, accent-gap deltas; `hint.py`, `hintqa.py`, `make hint`/`hintqa`. fontspector: 0 FAIL.
- **v1.400** — Italic and Bold Italic: cursive lowercase, 10° slant with italic centring and GPOS anchor transport,
  upright box drawing; all four styles hinted. fontspector (4 styles): 0 FAIL.
- **v1.500** — terminal-first review (docs/terminal-design-research.md): lower contrast (C/Hb/HC/T up),
  r with a centred foot, new 2 (curved spine), sturdier &, italic stem compensation, `termproof.py`;
  design review: flush ball terminals (all hooks), r from the n arch, geometric comma and quotes, gentler t,
  redrawn & @ % ℵ ϑ ≺ ≻ ∞ φ, ∡ arc restored, italic r and x; `sheet.py` review tool.
- **v2.000** — Jaspara, the proportional family (four styles): text proportions, computed spacing, class
  kerning, f-ligatures, tabular figures; mono italic exit strokes refined for Bold.
- **v2.100** — renamed **Jaspera Mono** / **Jaspera** (formerly Arbor). Curved joins redrawn: b d p q þ ɑ ɡ bowls and u as
  pen strokes springing from the stem as hairlines (acute crotches, no butted ovals), a's bowl joins
  buried in the stem, rounded Bold counters (`close_ink` / `open_ink`), Bold Italic exit-stroke cracks. fontspector:
  0 FAIL in both families (`sh check.sh googlefonts jasperamono|jaspera`); hintqa pedantic: 0 errors.
  Masters' review (`docs/masters-review.md`, `audit.py`): m counters equalised, K leg from the arm,
  6/9 joins flush, braces redrawn, straight head-serif tops, Bold n/m crotches closed.
  Defect pass (`defects.py`): 1 redrawn (one straight edge from stem to flag), stroke-engine cracks
  fixed (? ¿ ʔ £ α ả and others), double-struck inlines sized from the stroke, ₹ ª º gaps, below-marks
  follow overshoot (ḷ) and sit beside descenders (ỵ), `clean_field` before tracing.
  Last items: ℘ redrawn as a script p (ball-ended curl, `bowl_right` bowl); φ's loop laid out on an
  ellipse with exact tangents (hand-placed nodes made the inside wobble) and a straight stem; ϕ wider
  loop and lighter stem in Bold (two open counters); the apostrophe of ť ľ Ľ stands clear of the
  stem in Bold and the italics. Still open: stacked-accent capitals (Ẩ Ể Ổ …) touch at 14/16 px
  (lifting them would clip at the line box); œ is two narrow letters sharing a stroke.
- **v2.200** — Jaspara Mono advance 573 (Noto Serif Mono's), wide letters narrowed with stems restored (§5.7).
  fontspector (jasperamono, 4 styles): 0 FAIL / 47 WARN; hintqa pedantic: 0 errors; defect scan unchanged.
- **v2.300** — family renamed **Jaspara Mono** / **Jaspara** (owner decision, 2026-12-03). Live production
  fonts keep their outlines, metrics, kerning and hinting; only the name table, file names and the
  build constants changed. Old files are kept in `build/rename-2026-12-03/`.
- **2026-12-05** — family renamed **Arboryx Mono** / **Arboryx** (owner decision); repository renamed
  `arboryx`. Only the name tables, file names, build constants and references changed: every other
  font table is identical to the Jaspara release. Old files: `build/rename-arboryx-2026-12-05/`.
- **v3.000** (2026-12-14) — every outline refitted with few points (`fit.py`); hand-drawn N and R.
- **v3.100** (2026-12-16, installed) — Bold, Italic and Bold Italic harmonized (curved serifs, hand capitals, new R); serif @; Regulars' lowercase and capitals (except A, R) drawn by hand with curved serifs; capital
  spacing refitted (`capkern.py`); accents kept a clear pixel row up to 24 px; e's tail matches the c.
- **v3.101** (2026-12-22) — hint repairs for %, g, ©, fractions, superiors and small capitals (`hintedges.json`, `hintnudges.json`); version bump only otherwise.
- **v3.102** (2026-12-24, installed) — Mono Regular and Bold w and v redrawn (wider feet, new vertex); edge repairs for ŵ and ẁ.
- **v3.103** (2026-12-25, installed) — drawn curves kept in Bold and the italics; heavier Bold Italic joins; Regular u; wider Mono italic i and l.
- **v3.104** (2026-12-25, installed) — lighter Mono Bold Italic a b d p q bowls.
- **v3.300** (2026-12-28, installed) — accents clear of their letters at small sizes, last broken small sizes repaired (hinting only).
- **v3.200** (2026-12-28, installed) — 3.112 renumbered.
- **v3.112** (2026-12-28, installed) — 31 older characters redrawn (`copies.py`), Mono fg closer (`cellfit.py`), small-size repairs by hand (`handheights.json`).
- **v3.111** (2026-12-28, installed) — more even Bold Italic a b d p q (Mono c s); signs, fractions, arrows, double-struck letters.
- **v3.110** (2026-12-27, installed) — new C, Greek capitals as their Latin twins (`twins.py`), 36 Cyrillic letters, ∬ ∭, vulgar fractions, Greek hinting widths (`hintmodel.py`).
- **v3.109** (2026-12-27, installed) — kerning for every letter group (`morekern.py`), no touching pairs (`pairgap.py`).
- **v3.108** (2026-12-27, installed) — hint repairs for 439 glyphs, written into the finished fonts (`hintpatch.py`).
- **v3.107** (2026-12-27, installed) — smoother, shorter y.
- **v3.106** (2026-12-26, installed) — the c of the four bold faces heavier in its turns, to match b and d.
- **v3.105** (2026-12-26, installed) — coherent Bold Italic set; round hooks and Greek lowercase redrawn in all faces.
