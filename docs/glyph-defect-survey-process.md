# Arboryx Glyph Defect Survey and Correction Process

## Purpose

The goal is to find and correct real, visible glyph defects across Arboryx and
Arboryx Mono, in Regular, Bold, Italic, and Bold Italic. The reference case is
the lowercase **e**: the Bold eye tightened where the crossbar met the right
shoulder, so the shared drawing was opened locally and its dependent e forms
were checked in all eight fonts. This is a defect survey and correction pass,
not an open-ended redesign of the typeface.

This document governs the current revision. Older experiment and candidate
workflows elsewhere in the runbook are historical; do not use them for this
goal.

## What counts as a defect

Look for a concrete failure in the current outlines or their rendering, such
as a counter or eye that nearly closes, a gap that disappears, strokes that
collide or fail to join, an unintended hole or spur, a lumpy junction, a broken
terminal, or spacing that visibly damages a word or symbol sequence. Compare
related glyphs and all relevant styles to distinguish a defect from an
intentional weight or slope difference.

Do not change a glyph just because a different shape could be drawn. An
observation must identify the affected glyphs and faces, show where the failure
occurs, and explain the practical effect on legibility, construction, or
consistency.

## No-experiment rule

- Do not make speculative variants, parameter sweeps, or isolated design
  studies.
- Do not change a source construction to see whether it might look better.
- Make a direct correction only when the defect is visible and the critique or
  accepted evidence gives a clear correction direction.
- If the cause or correction is not clear enough to implement directly, write
  the specific unresolved issue and evidence in
  `docs/glyph-deferred-problems.md`, leave its ledger row In progress, and move
  to the next concrete defect.
- Rendering, building, shaping, and scope checks after a direct correction are
  verification, not a license to explore alternatives.

## Survey and correction cycle

1. **Start from the live files.** Check the source, current production fonts,
   critique, `build/glyph-critique/revision-status.tsv`, deferred list, and
   workspace changes. Preserve existing edits. Use current-font proofs when
   they match the current source and font files; do not assume an older atlas
   is current.
2. **Survey for defects, not merely unfinished rows.** Work through the
   reviewed glyphs and their existing all-face proofs, grouped by related
   construction. Prioritize visible counter/eye closure, lost gaps, collisions,
   bad joins, and artifacts. Use the critique and ledger to avoid repeating
   already resolved work, but also flag a completed row if current evidence
   shows the defect is still present.
3. **Record a finding before editing.** Name the code points, affected faces,
   exact location, observed defect, relevant shared source, and its dependent
   forms. Keep subjective balance notes separate from demonstrated failures.
4. **Apply one direct correction per shared construction.** Make the smallest
   source change that follows the stated correction. Do not branch the source
   into candidates or adjust neighboring values to search for a preferred
   result. Group all genuinely affected forms and styles under that correction.
5. **Verify the correction in context.** Rebuild the affected fonts (all eight
   when shared source generation or the existing build workflow requires it),
   inspect the target and dependent forms at outline/display size, and check
   hinted text at 13, 17, and 24 px. Use words or symbol strings that expose
   the specific defect. Run the existing exact-scope/source-parity checks when
   available. A build passing is not visual acceptance.
6. **Close or defer promptly.** If the stated defect is gone and dependents
   remain sound, update the ledger, critique, and progress record once for the
   construction batch. If the direct correction does not fix the stated
   defect, revert only that unsuccessful change, record why the issue is
   unresolved, and move on. Do not follow failure with alternate variants.
7. **Report actual work.** For each batch, state defects reviewed, corrections
   made, ledger rows closed, remaining open rows, proof/audit location, and any
   deferred issue. Do not count rereading, candidate generation, or rejected
   work as completed corrections.

## Batch size and stopping rule

A batch is one shared source construction and the complete set of glyphs it
affects. Keep unrelated constructions separate. The number of code points may
vary with dependencies; do not split a shared correction merely to hit a
numerical target. Finish the direct correction, verification, and ledger update
before starting another batch.

At every proposed source edit, ask: **Which visible defect does this remove,
and what evidence says this direct change is the correction?** If either answer
is missing, do not edit; document and defer the issue. This gate prevents a
return to speculative work.

## Current checkpoint

The live ledger currently contains 1,323 Completed, 145 In progress, and 0
Pending rows (1,468 total). These are recommendation statuses, not a count of
new defects discovered in a full fresh visual sweep. U+0065 is Completed; its
record describes the Bold eye opening and the dependent e-based forms.

The current-production basic Latin survey U+0041-U+005A and U+0061-U+007A has
been completed across all eight fonts. Proofs and outcomes are in
`build/glyph-critique/current-lowercase-survey/`. It found no new, definite
basic-Latin counter/eye closure; it confirmed the already tracked U+0041 Bold
foot and U+004E Bold join issues. A current-production screen of six ring
forms also confirms that the Bold Italic ring counter loses its white center
at small sizes; this is already tracked with its full 14-form dependency set,
and remains deferred because no direct correction is established. Its proofs
are in `build/glyph-critique/current-ring-survey/`. No source edits or ledger
closures resulted. Continue with the remaining Latin extended/precomposed
letters and shared accents, then Greek, symbols, and the remaining reviewed
glyphs. Keep U+0065 closed unless current-font evidence shows regression.

The next screen covered 58 precomposed A/E/O forms in all eight fonts:
U+00C0-U+00C5, U+0100/U+0102/U+0104, U+01CD and lowercase counterparts;
U+00C8-U+00CB, U+0112/U+0114/U+0116/U+0118, U+011A and lowercase
counterparts; U+00D2-U+00D6/U+00D8/U+014C/U+014E/U+0150/U+01D1 and lowercase
counterparts. No new definite eye/counter closure, accent collision, or broken
join appeared at the 194 px outline screen. Proofs are the A/a, E/e, and O/o
pages in `build/glyph-critique/current-lowercase-survey/`. Continue through the
remaining precomposed Latin forms and shared marks. The following B/b, C/c, and
D/d screen covered 48 forms in all eight faces (384 instances); it confirmed
the already deferred heavy C/c and D/d cedilla-neck defects, with no direct
safe correction, and found no other new clear closure, collision, or broken
join. Evidence: `build/glyph-critique/current-latin-extended-survey/outcome.md`.
The E/e, G/g, and H/h screen then covered 82 forms (656 instances) and found
no new clear defect; heavy H/h cedilla repeats the same deferred shared-mark
issue. Evidence: `build/glyph-critique/current-latin-extended-survey/ef-gh-outcome.md`.
The I/i, J/j, K/k, and L/l screen covered 73 forms (584 instances); it found
no new actionable defect and reconfirmed the completed L-below spacing across
all faces. Evidence: `build/glyph-critique/current-latin-extended-survey/ijk-l-outcome.md`.
The M/m, N/n, O/o, and P/p screen covered 59 forms (472 instances), with no
new clear defect; it keeps the already tracked small-size Bold Italic ring
counter issue separate. Evidence: `build/glyph-critique/current-latin-extended-survey/mnop-outcome.md`.
The R/r, S/s, and T/t screen covered 56 forms (448 instances) and found no
new actionable defect. Evidence: `build/glyph-critique/current-latin-extended-survey/rst-outcome.md`.
The U/u, V/v, W/w, Y/y, and Z/z screen covered 88 forms (704 instances),
with no new actionable defect. Evidence:
`build/glyph-critique/current-latin-extended-survey/uvwxyz-outcome.md`.

The current Greek screen reviewed 75 shared Greek letter codepoints (600 instances across eight fonts). Its 154 px overview sheets and 600 px details for beta, kappa, and beta symbol are in `build/glyph-critique/current-greek-survey/`. It found no new actionable defect. The known beta/beta-symbol and gamma topology concerns remain deferred; no source or ledger edits were made.

The current-production cmap screen is now complete for all eight TTFs. The shared cmap contains 1,450 codepoints: 851 assigned alphabetic characters, 598 marks/numbers/punctuation/symbols/separators, and one unassigned codepoint (U+A7CB), which has no Unicode character to inspect. The 851 letters were covered by the basic Latin, targeted accented Latin, Greek, extended-alphabet, and remaining-Latin sheets. The 598 nonletters were screened on 25 sheets. Each view shows the corresponding glyph from all eight current production fonts. The 149 uncovered Latin-range letters were reconciled and reviewed on `remaining-latin-01.png` through `remaining-latin-07.png`; the 313 extended alphabet forms are on `extended-alpha-01.png` through `extended-alpha-14.png`; Greek is on the Greek sheets; nonletters are on `nonletters-01.png` through `nonletters-25.png`, all in `build/glyph-critique/current-greek-survey/`. The durable outcome is recorded in `docs/glyph-current-cmap-survey.md`.

This pass found no new definite defect with a clear direct correction, so it made no source/font changes and closed no ledger rows. Existing tracked issues with unclear topology or shared-mark consequences remain deferred as already documented. The isolated mark views do not substitute for a separate contextual mark-placement review, and the broad codepoint screen is a defect-finding pass rather than proof that every glyph pair or word has been optically reviewed. The recommendation ledger remains 1,323 Completed, 145 In progress, and 0 Pending; those statuses are distinct from the completed current-cmap visual screen.
