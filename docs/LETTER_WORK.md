# Rules for changing letters

Agreed with the owner on 2026-12-25, after two Bold Italic drafts (59 and 64) made letters worse. Read before
touching any letter shape.

1. **The owner's eye decides.** Stroke measurements, hint counts, fontspector and gate scripts only catch breakage.
   Passing them does not mean a letter is better, and is never reported as "better".
2. **Letters that share a construction move together** (changed 2026-12-26; it was "one letter per round", which cannot give a
   coherent set, because proportion is between letters). Name the group first, draw it by one rule, and show released and new side
   by side at full size. Open and look at the picture before sending it. Judge the whole alphabet and words ("canoe", "Saturday"),
   not a letter alone. This is no licence to redraw letters that do not have the fault.
3. **Compare with the family.** Put the letter beside the same letter in Regular, Bold and Italic, and beside its
   neighbours. It keeps the family's features (the c has a ball terminal in every style).
4. **Change only what the owner named.** If other letters would change too, say which before doing it.
5. **A yes locks the drawing.** Pin the approved outline, as `sevens.json` and `nines.json` do for the 7, 9 and 6, so
   that a build that alters it fails.
6. **If a change makes it worse, go back** to the last approved version. Do not patch the worse one.
7. **No full build, hint search or helper agent until the shapes are approved.** State the cost first and wait for a yes.

A question from the owner gets an answer. It is not a request to start work.

## Where the Bold Italic stands (2026-12-26)

- 3.106 is installed in `fonts/ttf` (2026-12-26): 3.105 with a new c in the four bold faces. Its turns carry weight halfway between the o's and those of b
  and d (`bi_set._c`, `bi_soft.c`). Compare a round letter with its neighbours at the turns, not only at the middle of the side.
- a b c d f h j m n p q s u y and N W Z are redrawn as one set with the released e and o, for Arboryx and for Arboryx Mono:
  `sources/companions/bi_set.py`, pinned in `bi_set.json` and `bi_set_mono.json`. The owner approved all of them; the rest of Basic Latin was
  checked and stays as released. Installed with 3.105. Rule, failed attempts and next
  steps: skill `arboryx-bold-italic`.
- Drafts 59 and 64 are rejected. Draft 64's source changes were set aside on 2026-12-26 in
  `build/set-aside-draft64-2026-12-26/` and the sources are back at 3.104. Do not build on them, nor on the tailed page (`build/bi-fresh/`, `build/letter-a/fix2.py`), whose n is too thin.

## The rest of 3.105 (all eight faces, owner 2026-12-26: "Approve and build")

- Pinned in `sources/companions/agreed.json` (`agreed.py`: `settle` puts them in, `check` stops an install that differs). Drawing code:
  `bi_soft.py` (s j y f of Bold and Italic), `lc.italic_baseline_foot` (plain i l), `handlc._y` (Regular y), `greeklc.py` (17 Greek
  lowercase, called by `phonetic.apply`, so accented Greek follows), `hooks.py` (hooks, tails, ogoneks, cedillas; runs before the small
  capitals), `symbols.py` (brackets, arrows, star, fractions; runs after `fit.py`).
- Ŋ Ʈ ŋ (`hooks.tails`) were approved last and are pinned in all eight faces.
- Left alone: κ's foot in the Bolds, ₦ № ₹ ₴, a few small capitals. No Greek reader has checked the Greek.
- Quick work: `build/bi-build/trial.py OUT` draws all eight faces without hinting in about 90 seconds (fitted contours are remembered in
  `ARBORYX_FIT_CACHE`), `hardt.py` checks the outlines, `carryall.py` / `fixall.py` / `mergeall.py` move and repair the hinting,
  `full105c.py` is the full test build.
