# Arboryx: open items

Checked against the fonts of version 3.200 (2026-12-28). What has been fixed is in [`CHANGELOG.md`](../CHANGELOG.md).
This is a list of known faults, not a review of every character.

## Spacing (Arboryx, the proportional family)

- The kerning of Greek in the Regular, polytonic Greek and the rarer Latin letters is computed by a rule fitted to the basic
  Latin letters (version 3.109). It has not been judged by a Greek reader.

## Drawings

- Some characters in every font still have their earlier shapes (about 340 in each Bold, Italic and Bold Italic font by a
  rough count in version 3.110, fewer since 3.111 and 3.200). Those that clearly did not match the present letters have
  been redrawn. Most of the rest are mathematical signs and symbols, or phonetic and Greek letters. The Regulars
  have such characters too; they have not been counted reliably.
- Arboryx Mono: Æ, Œ, æ and œ are narrow, because each fits two letters into one cell. The Greek capitals with
  several accents are narrow for the same reason.

## Small sizes

- At 9 to 36 pixels, 256 cases remain in the eight fonts where one character at one size loses a stroke or a gap (860
  in version 3.111). Most are at 9 to 12 pixels, in accented small capitals, small raised letters and Greek capitals with
  several marks, where there are too few pixels. The 44 at 13 pixels and larger include Ħ and the small-capital þ at 13,
  and the small-capital w of Arboryx Mono Italic at 33.
- Not tested in a systematic way: word processors, printing, and light text on a dark background in Windows.

## Not checked by a native reader

The scripts below were checked by eye against other typefaces, not by people who read them.

- **Greek**, including polytonic: not yet reviewed by a Greek reader.
- **Cyrillic**, including the Bulgarian, Serbian, Macedonian and Bashkir forms: not yet reviewed by a Cyrillic reader. The
  Bashkir forms and the 36 letters added in version 3.110 are unverified.
- **Small capitals** in Greek and Cyrillic: not yet reviewed either.

## Google Fonts

- fontspector (googlefonts profile): no FAIL. The remaining warnings: vendor ID not registered, file size, contour counts, jaggy
  and nearly vertical segments, the overlap flag, the caron of ď ľ ť, characters outside the declared subsets and, in
  Arboryx Mono, the number of horizontal metrics.
- The fonts are built by Python scripts, not from UFO or Glyphs sources, which Google Fonts usually expects.
- There is no automatic build or check on GitHub.
