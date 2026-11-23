# Arbor Mono

A serifed monospace for code, terminals and academic writing. Generous programming-font proportions
(600-unit cell, tall x-height, open counters) with the detailing of transitional book faces:
modulated strokes, bracketed serifs, ball terminals. Every outline is original.

![Academic specimen](specimens/ArborMono-academic-specimen.png)

- Regular and Bold, 1,339 glyphs each
- Extended Latin (incl. Vietnamese and scholarly transliteration), monotonic Greek, IPA,
  combining diacritics with mark positioning, mathematics, arrows, super/subscripts, fractions,
  currency, box drawing and block elements
- Slashed zero; distinct 1 l I |; operators on a common math axis
- OpenType features: `mark`, `mkmk`, `ccmp`, `sups`, `subs`, `sinf`

## Build

```bash
pip install -r requirements.txt
make build      # fonts/ttf/
make specimen   # specimens/
```

The fonts are generated entirely by Python in `sources/` (signed-distance-field glyph geometry,
traced and curve-fitted to TrueType). See `CLAUDE.md` for the full design and architecture notes,
and `docs/COVERAGE.md` for the character set.

## License

SIL Open Font License 1.1 — see `OFL.txt`.
