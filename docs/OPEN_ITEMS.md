# Arboryx: open items (surveyed 2026-12-05, when the family was named Jaspara)

Inputs: the v51 fonts. Since the survey the project address in their name tables changed, and the J
and ampersand were redrawn, and the family was renamed Arboryx (current hashes:
`build/rename-arboryx-2026-12-05/released.sha256`).
Proofs: `build/open-items-2026-12-05/`. Nothing was changed by this survey. This is a list, not a
review of every glyph.

## 0. Drawing faults (found 2026-12-05 after the survey; these come first)

Report with proofs: `build/curve-report-2026-12-05/curve-report.html`.

- Regular and Mono Regular: rough traced outlines in most letters. At the report, wobbling edges in 61
  and 64 of 69 basic characters (623 and 754 wobbles); the redrawn Bold had none, the Italics 1 or 2
  characters.
- Fixed 2026-12-05 in all eight faces: J (with J circumflex and IJ) and the ampersand. Still rough: the
  accent of J circumflex in both Regulars and the I inside the Mono Regular IJ. U+0248 and U+A7B2 keep
  the earlier J drawing.
- Fixed 2026-12-05 in both Regulars: A r b y x and the glyphs carrying their outlines (60 proportional,
  61 Mono). Their accents were not redrawn. The other letters are still rough.
- Redrawn styles also: flat shelf and kink inside Bold G, nub on the Italic f tail.
- The quality gates never tested the Regulars and excused some glyphs from the curve-reversal check.
- Proposed next, awaiting the owner: redraw the Regulars as authored curves in small groups.


Character review against Noto Serif and Georgia (2026-12-05):
`build/noto-review-2026-12-05/REPORT.md`. Largest items: stacked Greek accents cut off at the drawing
grid (up to 91 per face), wrong or broken characters, Greek capitals and derived letters left on older
drawings, italic math symbols sheared.

- Fixed and installed 2026-12-05: cut-off and misplaced Greek accents, and the tonos capitals of section 2
  (`build/polytonic-2026-12-05/`). The new letters have no kerning; the narrowed Mono capitals with several
  accents are weak. The other items are not fixed.
- Found 2026-12-05 after that install: in all four bold faces (both families) the eta with iota subscript
  showed no iota, only a nub on the right leg (U+1F90-1F97, 1FC2-1FC4, 1FC7). The fault predated the repair.
  Fixed and installed 2026-12-05 in `fonts/ttf` and in the Windows user fonts (`build/eta-iota-2026-12-05/`).
  At 14 px in Windows the bold iota is faint.

## Cyrillic (installed in `fonts/ttf` and the Windows user fonts 2026-12-05)

`build/cyrillic-2026-12-05/`. Open: review by a Cyrillic reader; the Bashkir forms (unverified); letters
outside GF_Cyrillic_Core (U+0498-0499, U+04A0-04A1, U+04AA-04AB; yat and big yus U+0462/0463/046A/046B were drawn 2026-12-06 and need the reader too); not tried in Windows applications.
See `PROJECT_BASELINE.md`.

Evaluated against established Cyrillic fonts 2026-12-05 (`build/cyrillic-review/REPORT.md`): not yet at their
standard. Italic U+0432, Serbian italic U+0442 (Mono) and the U+0457 and U+02BC collisions were fixed and
installed in `fonts/ttf` and the Windows user fonts 2026-12-05 (`build/cyrillic-fix/`).
Still open: the non-cursive italics, the breve, narrow letters and kerning. The Latin pairs with U+00EF,
U+00CF and U+02BC that collided the same way were opened in the Regular (the other three styles had them already);
2026-12-06 build, not yet installed.

## 1. Repository

- On 2026-12-05 the fonts, the sources that build them and the main notes went into the private
  repository now named `github.com/wmarklloyd/arboryx`.
- Old study scripts, process logs, `AGENTS.md` and the `build/` folder exist only on the owner's PC.

## 2. Visible faults in the live fonts

- Fixed in the 2026-12-06 build (`build/smallcaps-2026-12-06/open-build/ttf/`), awaiting the owner's approval to
  install: Greek capitals with tonos and polytonic capitals (accent room on the left); won, naira, subscript m
  and the Roman numerals now have their natural advance (they exceeded 560 and overlapped neighbours).
- Proportional Regular capital Y and its accented forms: sidebearings 1 and -47 (Bold: -4 and -6).
  Five of the nine Regular pairs closer than 10 units begin with Y. Changing the Regular needs the owner.

## 3. Spacing

- The kerning pattern fixed in the Italic remains in the other three proportional styles:
  er pr tr dh dk kr yr hr qf are +24 to +50. (The pairs after r were reset in all four styles on
  2026-12-05; pairs before r were left as they were.)

## 4. Design

- Companion faces still carry earlier outlines: 954 of 1689 glyphs per proportional face, 941 of 1670
  per Mono face (v51 ledgers). Proportional Bold by block: box drawing and shapes 190, polytonic Greek
  217, math 107, Greek 79, IPA and modifiers 72, Latin Extended-B 53, letterlike 45, currency 35,
  punctuation 29, phonetic extensions 25, arrows 22, combining 15; in Latin-1 and Extended-A only
  the currency sign, not sign, L with middle dot (two) and n with apostrophe.
- Greek capital Alpha differs from Latin A (earlier drawing). AE upper triangle tight. Mono m w AE OE
  remain dense.

## 5. Verification not done for v51

- Windows GDI dark, DirectWrite, word processors, print. Composed glyphs not individually viewed.

## 6. Release and records

- Version string is still 2.100.
- `docs/COVERAGE.md` is generated from the fonts (`sources/coverage.py`, 2026-12-06). Out of date: parts of `CLAUDE.md`, and the 2026-12-02 work queue in
  `docs/PROJECT_BASELINE.md`, whose owner decision 1 (upright italic O/o) conflicts with `AGENTS.md` and
  the released fonts (italic O/o lean).
- fontspector: one FAIL per family (copyright wording, owner's choice). WARN: vendor ID NONE, missing
  U+2029 (proportional), code points outside the METADATA subsets, soft-dotted, overlap flag, alt caron,
  contour count, jaggy and semi-vertical segments; Mono also numberOfHMetrics and overlapping segments.
- Google Fonts: the repository is private; AUTHORS, CONTRIBUTORS and CHANGELOG added 2026-12-06 (not yet committed); no CI. No source redraws
  the Regulars or the carried glyphs; they exist only as pinned binary base fonts.
- Variable fonts: dropped by the owner on 2026-12-05. Old variable drafts and `sources/variable_*.py`
  remain on disk.
  The 16 variable folders in build/ are about 0.3 GB, there are 19 scripts, and 6 [wght] fonts are
  installed for the Windows user. The whole git-ignored build/ folder measures 208 GB.

## 7. Outside the project

- The Windows user fonts were updated on 2026-12-05 to the redrawn J and ampersand, under the old name
  Jaspara; Arboryx is not installed. Until Windows has been restarted and rechecked, programs built on
  WPF cannot load the installed Jaspara fonts (stale system font cache).
- `MarkdownVision/typefaces/jaspara` still holds the Jaspara-named v51 fonts (earlier J and ampersand).
  Markdown Vision's built packages were not checked.
- 17 old "Jaspera" font entries are still registered for the Windows user.
