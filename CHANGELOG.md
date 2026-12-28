# Changelog

Dates are the days the work was done. The family was named Arbor, Jaspera and Jaspara before Arboryx; older entries use
the name of the day. Every release is installed from a build the owner has reviewed; the sources are in `sources/`.

## Version 3.300 (2026-12-28): accents clear of their letters

Version 3.3. Only the pictures at small sizes change: letter shapes, widths and kerning are as in 3.200.

- Accents, dots and marks below no longer rest on their letter at small sizes, wherever the line has room for them: about 11,900
  cases of one character at one size (9 to 36 pixels), among them É Ñ Ä Å at 9 to 15 pixels, and ḵ ṉ ẹ ṣ.
- 255 of the 257 cases where a character lost strokes or gaps at one size are repaired, among them @ ® ℗ ≈ № at 9 pixels, Ħ at 11 to
  13, ⊉, Ø, and small capitals. Letters that share a shape share the repair.

## Version 3.200 (2026-12-28): cleaner small sizes, older characters redrawn

Version 3.2. It also brings everything listed under 3.109, 3.110 and 3.111 below, which were not published separately.

- Small sizes: 256 cases remain in the eight fonts where one character at one size (9 to 36 pixels) loses a stroke or a
  gap; there were 860. At 13 pixels and larger 44 remain, from 426. No character lost a stroke at a size where 3.111 was sound.
- The double-struck letters (ℕ ℤ ℚ ℝ …) of the Regular and Italic fonts have a clear white line inside.
- 31 older characters are redrawn from the present letters in the styles where they no longer matched, among them ℃ ℉ ₸ κ ẞ ⓐ
  ℓ ŉ ⁇ Ⅱ Ⅲ, the Kelvin sign, and ¥ € in the Regulars. Accents typed separately follow the new shapes.
- Arboryx: some of these characters, mostly ℃ ℉ ⁇ Ⅱ Ⅲ ŉ, are wider than before. In Arboryx Mono every width is unchanged.
- Arboryx Mono: f and g stand closer together in "fg".

## Version 3.111 (2026-12-28): signs, fractions, arrows and a more even Bold Italic

- Arboryx Bold Italic and Arboryx Mono Bold Italic: a b d p q are a little lighter, and the Mono c and s a little heavier,
  so that the letters look even together. Accented and related letters follow; widths are unchanged.
- All eight fonts: the raised and lowered figures and the 18 vulgar fractions are one matched set, and the figures no longer
  run into the slash.
- Arrows have open heads. ≪ ≫ ≮ ≯, the currency signs ₦ ₩ ₿ ₴ ₫ ₹ ₺ ₪ and the letterlike ℵ ℘ are redrawn on the fonts' own
  letters and weights.
- The double-struck ℂ ℍ ℕ ℙ ℝ ℤ follow one rule: the heavy stroke is two lines with white between them.
- Ʒ ʒ Ƹ ƹ ʋ Ʋ ϱ ϖ ʊ ɒ, the phonetic small capitals and the Roman numerals match the present letters.
- Arboryx: the Greek capital Φ has the same drawing as the Cyrillic Ф; it was narrower and darker than its neighbours.
- Arboryx Mono: Æ Œ æ œ use the whole cell, without the dark joins.
- Small sizes: the changed characters are repaired again. Some, such as ⅝, ⅜, ǯ and ắ, lose a little more detail at one to
  three sizes than in 3.110. All other letters, the spacing and the Mono widths are as in 3.110.

## Version 3.110 (2026-12-27): a new C, matching Greek capitals, more Cyrillic

- All eight fonts: the capital C is redrawn, with the end of its lower curve closer to the upper one. Ç, the other accented
  forms, the Cyrillic С and Є, Ɔ, № and © follow.
- Greek capitals that share a Latin shape (Α Β Ε Ζ Η Ι Κ Μ Ν Ο Ρ Τ Υ Χ) now have the Latin drawing in every style, also with
  accents, and the small omicron is the Latin o.
- 36 more Cyrillic letters, with small capitals, so that Google Fonts' Cyrillic Plus set is complete: Ҕ Ҙ Ҝ Ҡ Ҥ Ҫ
  Ҹ Ӏ Ӕ and accented letters such as Ӑ Ӗ Ӝ Ӟ Ӥ Ӧ Ӱ Ӳ Ӵ. No Cyrillic reader has reviewed them yet.
- ∬ and ∭ are redrawn with curled ends like ∫. In the Bold, Italic and Bold Italic fonts the fractions such as ⅖, ⅜ and ⅚ have
  larger figures.
- Small sizes: repairs for the redrawn characters. A few fractions, such as ↉ and ⅘, are more crowded at the smallest sizes.

## Version 3.109 (2026-12-27): kerning for every script

- Arboryx, all four styles: kerning for the letters that had none: Greek in the Regular, accented (polytonic) Greek,
  accented small capitals, and the accented and rarer Latin letters. The spacing of the basic Latin letters is unchanged.
- No two letters, figures or punctuation marks touch any more: about 9,600 pairs that touched or nearly touched are opened,
  such as ΥΤ, Tĩ, f}, %J and \j.
- Letter shapes and hinting are as in 3.108. Arboryx Mono is unchanged apart from the version number.

## Version 3.108 (2026-12-27): cleaner small sizes

- Hinting only, all eight fonts: 439 characters repaired at single pixel sizes, where a stroke or a gap was lost. Most are
  accented letters, Greek, small capitals and symbols such as © and ≈. Lost strokes and gaps at 9 to 36 pixels fall
  from 1,321 to 749, and no size that was sound is worse.
- Letter shapes, widths and kerning are as in 3.107.

## Version 3.107 (2026-12-26): a smoother y

- All eight fonts: the tail of the lowercase y now sweeps down in one curve from just below where the strokes meet, and the
  ball grows out of its end. The tail is shorter than before: it stops 180 units below the line, above the
  bottom of the g. The letters made from it follow (ý ÿ ŷ ẏ ẙ ỳ ỵ ỷ ỹ ȳ у ў ӯ ƴ ʎ).
- ỵ: the dot below sits clear of the tail, also in the two Bold Italics where they touched.
- Everything else is as in 3.106.

## Version 3.106 (2026-12-26): a c that matches b and d in the bold faces

- Bold and Bold Italic, both families: the c carries more weight where its curve turns, so it no longer looks thin between b
  and d. ç ć ĉ ċ č ḉ ¢ ɔ ƈ and the Cyrillic с э є follow.
- Arboryx Bold Italic and Arboryx Mono Bold Italic: the c also has a smaller, higher ball on a slightly thinner arm and a wider
  opening.
- ¢ keeps its top and bottom strokes at 9 to 12 pixels in these faces.
- Everything else is as in 3.105.

## Version 3.105 (2026-12-26): a more even Bold Italic, cleaner Greek and hooks

- Arboryx Bold Italic and Arboryx Mono Bold Italic: a b c d f h j m n p q s u y and N W Z redrawn as one set. The bowls
  are more open and lighter at top and bottom, so a, b, d, p and q no longer stand out as dark spots in words. The Mono
  letters are drawn for their own cell.
- The s has a heavier middle stroke and the upright cut ends of the capital S.
- The accented letters, small capitals, Cyrillic letters and ligatures built on these letters follow. Text in Arboryx Bold
  Italic runs about 2% wider; Arboryx Mono keeps its width.
- Bold and Italic, both families: s, j, y and f with the same round hooks and cut ends. The y of the two Regulars has a round
  hook too. In Arboryx Italic and Bold Italic, i and l end plain at the foot, like n, h and m.
- Greek lowercase, all eight faces: α β δ ζ θ ι ν ξ π ρ σ ς τ υ φ ψ ω redrawn as clean pen strokes in place of traced
  outlines, with every accented letter made from them. λ has a smoother head, and the small iota below ᾳ ῃ ῳ is redrawn.
- Letters with hooks and tails (ɖ Ƒ Ɠ ɠ ɡ ǥ ɑ Ƈ ƈ ɽ Ɽ ʈ Ʈ Ɲ ɲ Ŋ ƴ Ƴ ⱳ Ⱳ), ogoneks and cedillas drawn from the fonts' own letters.
- Notches and hairs removed from angle brackets, arrows, ☆, ℍ, ₱, some fractions and small capitals.
- Hinting repairs moved to the new outlines.

## Version 3.104 (2026-12-25): lighter Mono Bold Italic bowls

- Arboryx Mono Bold Italic: the bowls of a, b, d, p and q are a little lighter at their top and bottom, so they sit
  closer to the other letters. Hinting repairs moved to the new outlines.
- Everything else is as in 3.103.

## Version 3.103 (2026-12-25): smoother Bold and italics

- Bold, Italic and Bold Italic keep the curves of their hand-drawn letters; a clean-up step had flattened some of them.
- Bold Italic: the thin joins where curves meet the stems of a b d h m n p q u are heavier.
- Regular: the bottom right of the u is heavier.
- Arboryx Mono Italic and Bold Italic: i and l are wider and sit centred in their cells.
- Hinting repairs moved to the new outlines. 18 characters (among them the g of Arboryx Italic and some fractions) lose a
  stroke at one to three small sizes where 3.102 did not.

## Version 3.102 (2026-12-24): Mono w and v

- Arboryx Mono Regular and Bold: w and v redrawn with wider feet and a new vertex.

## Version 3.101 (2026-12-22): sharper at small sizes

- Hinting repaired where strokes vanished or gaps closed at 9-36 px: %, g and its accented forms, ©, ®, ¥, €, fractions,
  superscripts, ≡ ≧ ℃, the rings of å and ů, many accented letters, small capitals, Greek and Cyrillic. Broken strokes and
  closed gaps fall from 4,888 to 1,290 (counted per character and size over the eight faces); none got worse.
- A new release check stops an install when hinting breaks a character at more sizes than before.
- Letter shapes, widths and kerning are those of 3.100.

## 2026-12-11: figures, letter spacing, cleaner outlines

- The 9 has a smaller upper bowl and the 6 is the same drawing turned over; superscripts, subscripts and fractions with a 6 or 9
  follow. The agreed 7 (one unbroken sweep from bar to foot) is back and pinned, so a rebuild cannot lose it.
- The Regular 0 keeps its shape (within 4 units) and has points at its top and bottom, so hinting holds them: the bottom used to
  be nearly invisible from 11 to 24 px.
- Arboryx: letter spacing of a-z and A-Z reset, with the kerning of their pairs.
- Regulars: Q, a, c, B and C redrawn; notches and steps at joins closed. Serifs no longer bulge past the baseline, x-height and
  cap line (all faces).
- The download zip and the readme picture are made from these fonts (`sources/readme_specimen.py`).

## 2026-12-06 (later): Google Fonts preparation

- Copyright notice in the Google Fonts form, "Copyright 2026 The Arboryx Project Authors (URL)" (`OFL.txt`, name ID 0, METADATA
  drafts); the holder is named in `AUTHORS.txt`.
- Yat (Ѣ ѣ) and big yus (Ѫ ѫ), the Bulgarian auxiliary letters, in all eight faces; the Mono big yus has its own narrow drawing.
- Small capital of ʘ (Arboryx, Arboryx Mono) and of ß (Mono); ǰ ẖ ẗ ẘ ẙ take the small capital of their letter and the mark in the Mono.
- Arboryx: U+2028 and U+2029 map to the space glyph. The dot of i, j and the other soft-dotted letters goes under the
  breathing marks U+0312-0314 and U+0342 too.
- The overlap flag is set on the glyphs fontspector reports (`sources/companions/overlaps.json`).
- `sources/companions/polish.py` applies these table changes to all eight faces after hinting.
- Draft METADATA.pb files list the subsets cyrillic, cyrillic-ext, greek, greek-ext, latin, latin-ext, math, menu, symbols2
  and vietnamese; the descriptions mention Cyrillic, polytonic Greek and small capitals.

## 2026-12-06: small capitals, wider letterlike glyphs, Greek capitals with accents

- Small capitals (`smcp`, `c2sc`) in all eight faces: Latin, Greek (monotonic and polytonic), Cyrillic, the other cased
  letters; 532 `.sc` glyphs per Arboryx face, 524 per Arboryx Mono face. Turkish, Azeri and Crimean Tatar get a dotted small
  capital for i. See `docs/SMALL_CAPS_PLAN.md`.
- Won, naira, subscript m and the Roman numerals III, V, X, D, M, m (Arboryx) have their own widths; they were drawn wider
  than the 560 advance they had and overlapped their neighbours.
- Greek capitals with an accent standing to their left (tonos and polytonic capitals) have more room on the left, so the
  accent no longer touches the letter before.
- Kerning against the Latin ï and Ï and the Cyrillic ї, Ї and modifier apostrophe: pairs closer than the clearance are opened.
- `docs/COVERAGE.md` is generated from the fonts (`sources/coverage.py`); a zip of the fonts is in `dist/`.

## 2026-12-05

- Renamed Arboryx (monospace: Arboryx Mono). Cyrillic (GF_Cyrillic_Core and Bulgarian, Serbian, Macedonian and Bashkir
  forms) in all eight faces. Polytonic Greek rebuilt; iota subscript restored in the bold eta. Redrawn J, ampersand, and the
  Regular A r b y x. Repository `wmarklloyd/arboryx`, private.

## 2026-12-03 and earlier

- v2.200: Mono advance 573. v2.100: curved joins redrawn, masters' review, defect pass. v2.000: the proportional family with
  computed spacing and class kerning. v1.500: terminal-first review. v1.400: italics. v1.300: hinting. v1.200: GF_Latin_African,
  fontspector 0 FAIL. v1.100: fontspector pass. v1.0: extended Latin, Greek, IPA, maths, box drawing. v0.1 to v0.3: ASCII
  Regular and Bold. Details in `CLAUDE.md`, section 11.
