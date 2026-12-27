# Arboryx: open items

Checked against the released fonts, version 3.108 (2026-12-27). What has been fixed is in [`CHANGELOG.md`](../CHANGELOG.md).
This is a list of known faults, not a review of every character.

## Letter pairs that touch (Arboryx, the proportional family)

Measured on about 114,000 pairs per style: Latin, Greek and Cyrillic letters, figures and punctuation, with kerning on.
Pairs whose outlines overlap: Regular 262, Bold Italic 119, Italic 90, Bold 42. Two plain Latin letters overlap only in
Bold Italic, where i and l just touch a following J.

- **Greek, Regular:** capital Υ runs into the next letter, as in ΥΤ, ΥΧ, ΥΣ, ΥΥ, so capitals such as ΑΥΤΟΣ show it. Υ before ϊ ΐ and λ too.
- **Y, T, V, F and f beside ï ĩ ĭ ī î, Regular:** for example Ýï, Tĩ, ïŤ.
- **j and J:** `\j` in all four styles; Ąj and Ęj in the Regular; ¿j in the bold styles; ¡j in Bold and the italics; `%J` in Bold and the italics.
- **f before a symbol or a tall sign:** `f\` in all four styles; `f%` in Bold and the italics; `f}` in Regular and Bold; `f]` and `f!` in the Regular.
- **Others in the Regular:** `k"`, `&*`, Ą and ľ before a closing bracket.
- **Ukrainian ї** before a capital in the italics, as in їУ and їЧ.
- **Ŧ, ŧ and ſ** beside several letters, in all styles.

## Drawings

- By a rough count, about 340 of the 1,801 characters in each Bold, Italic and Bold Italic font still have their earlier
  shapes. Most are mathematical signs, arrows and symbols; the rest are mainly phonetic and Greek letters. The Regulars
  have such characters too; they have not been counted reliably.
- The Greek capital Α is narrower than the Latin A in all four Arboryx styles, and drawn differently from it in every font
  but Arboryx Mono Regular.
- Arboryx Mono: Æ, Œ, æ and œ are narrow and dense, because each fits two letters into one cell. The Greek capitals with
  several accents are narrow for the same reason.
- Arboryx Bold Italic: a b d p q are a little darker than c e n o.
- Arboryx Mono Bold Italic: c and s look a little light beside their neighbours.
- Arboryx Mono: the pair fg looks open.

## Small sizes

- At 9 to 36 pixels, 750 cases remain in the eight fonts where one character at one size loses a stroke or a gap (1,322
  in version 3.107). Many are at the smallest sizes, in accented letters and symbols, where there are too few pixels.
- Not tested in a systematic way: word processors, printing, and light text on a dark background in Windows.

## Waiting for a native reader

- **Greek**, including polytonic: not yet reviewed by a Greek reader. The polytonic letters have no kerning.
- **Cyrillic**, including the Bulgarian, Serbian, Macedonian and Bashkir forms: not yet reviewed by a Cyrillic reader. The
  Bashkir forms are unverified.
- **Small capitals** in Greek and Cyrillic: not yet reviewed either.

## Google Fonts

- fontspector (googlefonts profile): no FAIL. The remaining warnings: vendor ID not registered, file size, contour counts, jaggy
  and nearly vertical segments, the overlap flag, the caron of ď ľ ť, characters outside the declared subsets and, in
  Arboryx Mono, the number of horizontal metrics.
- The fonts are built by Python scripts, not from UFO or Glyphs sources, which Google Fonts usually expects.
- There is no automatic build or check on GitHub.
