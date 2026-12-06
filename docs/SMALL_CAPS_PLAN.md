# Small caps for Arboryx and Arboryx Mono: plan (2026-12-06)

Status (2026-12-06): Latin small caps for the four Arboryx faces are built and checked in an isolated folder
(`build/smallcaps-2026-12-06/pipeline/ttf/`); nothing is installed or committed. See section 7 for what was found.
Mono, Greek, Cyrillic and the rest of the cased letters are not done.

## 1. Where things stand

- No `smcp` or `c2sc` feature and no `.sc` glyphs in any face.
- 16 encoded small capitals exist (U+0262 ɢ, U+026A ɪ, U+0274 ɴ, U+0280 ʀ, U+028F ʏ, U+0299 ʙ, U+029C ʜ,
  U+029F ʟ, U+1D00 ᴀ, U+1D07 ᴇ, U+1D0B ᴋ, U+1D0D ᴍ, U+1D1B ᴛ, U+1D1C ᴜ, U+A7AE Ɪ, and U+0281 ʁ, which is an
  inverted R). They are scaled capitals from `xlatin.smallcap` and carry deferred defects (ʏ spacing, ʜ and ʟ
  pads, ʙ counters; see `docs/glyph-deferred-problems.md`).
- Capitals are Bézier drawings in `sources/companions/uc.py`, each a function of the face parameters `kit.P`
  (stems, bars, serifs) in a 700-unit cap-height frame. The Mono faces fit the same drawings to the 573 cell
  (`mono.py`). Accented letters are composed (`compose.py`, `marks.py`) and get mark anchors.
- New glyphs reach the Regulars through `regular.py`, as the Cyrillic did, and hinting reproduces the base
  Regular's instructions. ttfautohint chooses its style by GSUB coverage (see the comment in `hintit.py`), so
  where the `smcp` feature enters the build matters.

## 2. Decisions for the owner (recommended answer first)

1. **Which families.** Arboryx (all four styles) first; Arboryx Mono after the proportional design is approved.
   Mono small caps have to fit the 573 cell, and are narrower than capitals, so they fit more easily.
2. **Height.** About 560 units: 40 above the x-height of 520, the usual small-cap proportion (0.8 of cap height).
   Alternatives: 520 (exactly x-height, simplest to hint, reads small) or 600.
3. **Scope.** Phase A: a-z and every accented Latin letter; Phase B: Greek and Cyrillic; Phase C: the figures
   stay as they are. Small caps for Vietnamese and the African set follow Phase A for free, because the
   composer builds them from the same marks.
4. **The 16 encoded small capitals.** Recommended: point them at the new glyphs, so the deferred defects
   disappear with one drawing. They would change in the released fonts, so this needs approval when installing.
5. **Letterspacing.** Small caps are normally spaced a little wider than capitals scaled down; recommended: yes,
   a fixed 20 to 30 units of sidebearing, tuned by eye. In Mono there is nothing to set.

## 3. Design approach

Not scaled capitals (too light, and too tight). Each small cap is the capital drawing run with different
parameters, then reduced:

- A `sc.py` module builds a parameter set from `kit.P`: stems between the lowercase stem and the capital stem
  (Regular about 92, so the colour matches running lowercase), bars and hairlines heavier than a scaled capital's
  by 1 / (vertical scale), serifs and brackets likewise.
- Draw the capital with those weights, then scale vertically to the small-cap height (about 0.80) and
  horizontally by about 0.90, so that proportions are wider than a plain reduction. Round letters keep their
  overshoot.
- Per-letter corrections where reduction misbehaves: A, M, N, W, K, X (diagonals and vertices), S and G
  (curve tension), Q and J (tails), R. Same review rules as `CLAUDE.md` section 6 (pen angle, one stress axis,
  counters open in Bold, `defects.py` scan).
- Italic and Bold Italic: draw upright, shear by 10° as the other glyphs do (`kit.finish`). Check x, v, w, y and
  z for confusion with Greek.
- Mono: fit through `Mono(HAND)` with the small-cap drawings registered as extra characters; check W, M and
  Æ against the 573 cell with `bounds.py` style checks.

## 4. Build and layout work

1. Glyph names `a.sc` to `z.sc`, accented forms by the composer (`ccaron.sc` and so on), registered in
   `assemble.py` for the Bold, Italic, Bold Italic and in `regular.py` for the Regulars. New glyphs get mark
   anchors (`C.set_anchors`) so combining marks still attach.
2. GSUB: `smcp` maps lowercase to `.sc`; `c2sc` maps capitals to `.sc`. Add them as a late step like
   `cyrtables.layout`, for both latn and cyrl scripts, language-specific forms (Turkish i, Bulgarian) kept.
3. Kerning: add the `.sc` glyphs to the class kerning in `kern.py` (computed from outlines) so spacing is not
   left to sidebearings alone; check `liga` does not touch `.sc`.
4. Hinting (experiment done in the prototype, `build/smallcaps-2026-12-06/outcome.md`): add `smcp` and `c2sc`
   **before** ttfautohint, and give the Bold, Italic and Bold Italic a reference Regular that already has the small caps.
   All small caps then share one height. Added after hinting, tops scatter by up to a pixel. Consequence: the
   Regular's fpgm, prep and cvt change (a new blue zone), so `regular.py`'s "tables equal the base" assertion goes
   and the Regulars are re-hinted whole; existing glyphs stay pixel-identical except 13 GSUB-only ones (ligatures,
   dotless forms, five Cyrillic locl forms), to be checked. Height on the grid: 560 equals the x-height at 9 to 16 ppem;
   600 is one pixel taller at about half the sizes. Choose by eye, not by this table.
5. Coverage and fontspector: update `docs/COVERAGE.md`; run `sh check.sh` for both families; `hintqa.py pedantic`
   must stay at 0 errors; `defects.py` on every new glyph.
6. Proofs and review: specimen of the alphabet set in running text beside lowercase and capitals (display size
   and 11, 13, 16 px; light and dark), per the elegance gate in `AGENTS.md`. Isolated build in
   `build/smallcaps-<date>/`; install into `fonts/ttf` and Windows only with the owner's yes.

## 5. Milestones

1. Prototype: 26 letters in Regular only, hinting experiment, one proof sheet. Owner reviews height and weight.
2. All four proportional styles with accented Latin, features, kerning, fontspector and hinting QA. Owner review.
3. Mono set. Owner review.
4. Greek and Cyrillic (needs the same review as the Cyrillic; no reader review has happened yet).
5. Install, update Windows, commit and (private) push, each on the owner's approval.

## 6. Risks

- Hinting at small sizes: a height that fits no blue zone may jitter by a pixel between letters. Mitigated by
  the experiment in 4.4.
- Colour: if small caps look too light in Regular or too dense in Bold; mitigated by the weight parameters.
- Size of the font: roughly 250 to 400 extra glyphs per face; within limits, but the Regular carry-over path in
  `regular.py` has so far handled about 150 Greek and 124 Cyrillic letters.
- Scope creep into Greek and Cyrillic before the Latin set is right: keep Phase B behind approval of Phase A.

## 7. Result of the Latin set (2026-12-06) and what fontspector requires

Built with `ARBORYX_SMALLCAPS=1 python sources/companions/build.py` (output in `ARBORYX_COMPANION_DIR`; without the
variable the build is as before). Code: `sources/companions/sc.py` (drawings, spacing), `scfont.py` (glyphs, anchors,
GSUB, kerning), hooks in `hintit.py`, `regular.py` (the Regular is now hinted whole) and `build.py` (the Regular
draft is built first, because it is the reference the other faces are hinted against).

- 289 `.sc` glyphs per face: a-z, ı ȷ, æ œ ø đ ð þ ħ ł ŋ ŧ ĳ, ß, and every precomposed accented letter the composer can
  build (Latin-1, Latin Extended-A and Additional, Vietnamese, ď ľ ť). `smcp` and `c2sc` are the first lookups of GSUB
  (before `liga`, which fontspector checks), so ffi in small caps is three small capitals. ß sets as SS under `smcp`
  (the small sharp S read as B at text sizes). Base-to-mark anchors let typed letter + combining mark attach (the
  typed form lies within 0.03 em of the precomposed one in 28 test pairs). Class kerning between small caps from
  outlines (about 950 pairs per face). Small-cap tops are one height at every size and equal in the four styles.
- Existing glyphs: outlines, cmap, advances, names, OS/2 unchanged in all four faces. Mono faces rebuilt identical.
  Hinting of the Regular and its reference changed (new blue zone: fpgm, prep, cvt differ). FreeType renderings of
  21,948 glyph/size pairs: Latin, Greek and everything else identical to the release except 14 Cyrillic lowercase
  letters with descenders (р у ф ђ ѓ і ј ќ ѝ ў ү ұ ӯ, и in Italics), one pixel off at some sizes (for example р at
  11 ppem ends at -2 where Latin p ends at -3; at 24 ppem -5 and -6). Cause: the reference font must have the same
  scripts as the face (without Cyrillic in it, Cyrillic zones and the small caps both break), and with a reference
  the Cyrillic descender zone rounds differently. Choose: accept, or look for a better reference.
- Checks: `hintqa.py pedantic` 0 errors (2,119 glyphs x 66 sizes x 4 modes, four faces); `defects.py` finds only the
  acute crotches of M and Æ and the tilde tips (as in lowercase); fontspector googlefonts: the ordering check passes,
  one new FAIL per face remains (below), `font_copyright` was failing before.
- **fontspector `missing_small_caps_glyphs`**: a font with `smcp` must run every lowercase letter of its cmap through
  it, and every capital through `c2sc`. Missing in Regular: lowercase 308 (Greek polytonic 121, Cyrillic 62, IPA 48,
  Greek 42, Latin 20: µ ƴ ǯ ĸ ƈ ɂ ǥ ƭ ƥ ƀ ǝ ƹ ſ ɉ ŀ ƃ ƙ ƒ ŉ ɍ, phonetic extensions 7, other 7, Latin Extended
  Additional 1) and capitals 224 (Cyrillic 62, Greek polytonic 69, Greek 33, Latin 38, other 22). So the Google Fonts
  profile wants small caps for all scripts or none; Latin alone leaves this FAIL in the four faces.
- Open: Mono small caps; the Cyrillic descender difference above; review by a reader of the spacing and the accent
  heights at text size; hinted accents on small caps have no gap-control deltas (the control files only cover cmap
  letters).
- Without `ARBORYX_SMALLCAPS` the build still reproduces all eight released faces byte for byte (checked 2026-12-06).

## 8. Extension to Greek, Cyrillic and the other cased letters (2026-12-06)

Code: `sources/companions/scgen.py` (generator), `scfont.py` (`install`, `finish`, `fill_identity`, Turkish i), hooks in
`hintit.py` and `regular.py`. Isolated build: `build/smallcaps-2026-12-06/pipeline/` (the Latin-only build is kept in
`pipeline-latin/`).

- **Method for the letters sc.py has no drawing for.** Each small capital is made from the font's own capital as an
  outline operation: unshear (italics), scale to the small-cap height and width 0.90 of the capital's, thicken the
  outline by a stroke of 3.5 (Regular, Italic) or 5.0 (Bold, Bold Italic) per side with miter joins (stems about 0.96 and
  bars about 0.9 of the capital's, as in the Latin small capitals), union, clockwise. Sidebearings by the same optical
  rule as sc.small (depth-limited white against the small cap h, 0.65 share, limit 28). Accents and marks inside the
  capital shrink with it. Base-to-mark anchors are carried from the capital (the top anchor keeps its gap above the
  letter). About 240 glyphs per face: Greek (monotonic and polytonic), Cyrillic, Latin leftovers (ƀ ƃ ƈ ƙ ƥ ƭ ƴ ǝ ǯ ɂ ɉ
  ɍ ƒ ŀ µ ſ), the IPA letters that have capitals, İ.
- **Turkish, Azeri, Crimean Tatar:** `smcp` has a language-specific lookup that maps i to the small dotted İ.
- **Letters without a capital** (most IPA, modifiers, phonetic extensions) and symbols fontspector takes for capitals
  map to themselves in `smcp` and `c2sc`. The identity entries are added after hinting (`fill_identity`), because
  ttfautohint assigns styles by GSUB coverage and would hint those letters as small capitals.
- fontspector `missing_small_caps_glyphs` passes on the Regular; all other results equal the release's (the same
  `font_copyright` FAIL as before), apart from the language-shaping WARN for ʘ, which has no capital.

### Results of the extended build (2026-12-06, `build/smallcaps-2026-12-06/pipeline/ttf/`)

- 532 `.sc` glyphs per proportional face (289 hand-drawn Latin plus 243 generated); `smcp` 598 entries, `c2sc` 1,102 (with identity entries).
  Outlines, cmap, advances, names of all existing glyphs unchanged; the four Mono faces are identical to the release.
- FreeType renderings (21,948 glyph/size pairs per mode, normal, LCD, mono): only the same 14 Cyrillic descender letters
  as before differ from the release (р у ф ђ ѓ і ј ќ ѝ ў ү ұ ӯ, д in Italics), at some sizes by one pixel.
- `hintqa.py pedantic`: 0 bytecode errors, 2,362 glyphs x 66 sizes x 4 modes, all four faces.
- fontspector googlefonts, four faces: no new FAIL (the old `font_copyright` FAIL stays); `missing_small_caps_glyphs` passes;
  new WARN: `file_size` in Bold, Bold Italic and Italic (the fonts grew); ʘ has no small capital (shaperglot WARN).
- `defsc.py` (defect scan of the small capitals): only the acute crotches of M, N, Æ, И, ж-type joins, as in the capitals.
- Proofs: `build/smallcaps-2026-12-06/proofs-ext/greek-cyrillic-<style>.png` (small caps / lowercase for Greek, polytonic,
  Cyrillic, Latin leftovers, IPA). Weights and heights match the hand-drawn Latin small caps in all four styles.
- Not done: kerning between Greek/Cyrillic small capitals is the class kerning computed in the build (checked only in the
  proofs, not by a Greek or Cyrillic reader); hinted accent gaps of small caps (no control-file deltas); Mono; no review
  at 11 to 16 px of the generated letters yet. Nothing installed, committed or pushed.

- Installed into fonts/ttf on 2026-12-06 with the owner's approval; the default build now reproduces the installed faces (checked).

## 9. Arboryx Mono small caps (2026-12-06), built and checked, not yet installed

Build: `build/smallcaps-2026-12-06/mono-build4/ttf/` (the default build; the four Arboryx faces in it equal `fonts/ttf`).
- Every small capital is made by `scgen.py` from the Mono capital (`install_mono` in `scfont.py`): reduced to 560 high and
  about 0.87 to 0.90 wide, outline offset 3.5 (Regular, Italic) / 5.0 (Bold, Bold Italic), union; it keeps the capital's centre in
  the 573 cell, so every `.sc` advances exactly 573. 524 `.sc` glyphs per face (a-z included), `smcp` (598 entries) and
  `c2sc` (1,094 with identity entries), anchors carried from the capitals, no kerning and no ligature lookup in Mono. ß stays
  as it is (the small sharp S reads as B).
- Slivers: the outline operation can leave a 4-unit speck (found in Ἢ-type letters in Bold); contours whose smaller side is
  under 8 units are dropped (`scgen._extent`, measured on the curve, not on control points).
- Checks: all four Arboryx faces unchanged; FreeType renderings equal to the release except the same 14 Cyrillic descender
  letters; `hintqa.py pedantic` 0 errors (2,335 glyphs x 66 sizes x 4 modes, four faces); fontspector googlefonts: no new FAIL,
  `missing_small_caps_glyphs` passes, new WARNs `file_size` (4 faces) and `outline_jaggy_segments` (Regular, 5 to 6 degree kinks
  in the feet of ṃ-type small caps); defect scan: only the acute crotches of M, N, W, Æ, И, Ж. Accent pieces merged by
  hinting: Regular 17.7 % of multi-piece glyph/size pairs against 16.2 % for the capitals, Italic 17.0 % against 13.6 %.
- The narrow Bold and Bold Italic Greek Μ is as clotted as the Mono capital it comes from.
- Proofs: `build/smallcaps-2026-12-06/proofs-mono/` (Latin text with smcp, Greek/Cyrillic, narrow letters against capitals).
