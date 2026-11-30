# Current production cmap glyph screen

## Scope

Screened the shared cmap of the eight current Jaspera and Jaspera Mono TTFs:

- 851 assigned alphabetic codepoints (6,808 face/glyph instances)
- 598 marks, numbers, punctuation, symbols, and separators (4,784 instances)
- U+A7CB is the only additional shared cmap entry; it is unassigned in the Unicode database and has no character form to critique.

The alphabet screen combines the basic Latin pages, the targeted accented Latin groups, 75 Greek letters, 313 extended alphabet forms, and the 149 Latin-range letters missed by those earlier targeted sheets. The latter are shown in `build/glyph-critique/current-greek-survey/remaining-latin-01.png` through `remaining-latin-07.png`. The 313 extended forms are on `extended-alpha-01.png` through `extended-alpha-14.png`. The 598 nonletters are on `nonletters-01.png` through `nonletters-25.png`. Each page compares all eight current production faces.

## Finding

No new unequivocal counter/eye closure, lost gap, collision, failed join, stray spur, or rendering artifact was apparent in the reviewed sheets. Distinctive IPA, modifier, and letterlike forms were judged in their encoded character context rather than treated as malformed versions of ordinary Latin letters. The already documented beta/gamma topology and cedilla-neck concerns remain unresolved because no direct correction is established.

No production source or font was changed, and no recommendation-ledger entries were closed in this screen. The existing ledger count remains 1,323 Completed, 145 In progress, and 0 Pending. This result means the broad current-cmap screen found no additional direct-fix candidate; it does not resolve the separate open critique recommendations.

## Limits

The proofs compare individual glyphs. They do not constitute a new contextual review of every combining-mark placement, glyph pair, word, or hinted size. Previously captured lowercase/capital context sheets and defect-specific proofs remain the evidence for those contexts. A future direct correction still needs the focused context and all-face verification required by `docs/glyph-defect-survey-process.md`.
