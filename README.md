# Arboryx

Arboryx is a serifed typeface family designed to be clear and elegant in documents, code and terminals.

![Arboryx and Arboryx Mono specimen](specimens/arboryx.png)

| Family | What it is | Styles |
|---|---|---|
| **Arboryx** | Proportional, with class kerning, f-ligatures and tabular figures | Regular, Italic, Bold, Bold Italic |
| **Arboryx Mono** | Monospaced on a 573-unit cell (UPM 1000), for code and terminals | Regular, Italic, Bold, Bold Italic |

## Download

[Arboryx-fonts.zip](https://github.com/wmarklloyd/arboryx/raw/main/dist/Arboryx-fonts.zip) holds
all eight faces (Arboryx and Arboryx Mono, four styles each) and the licence.

The fonts are in [fonts/ttf/](https://github.com/wmarklloyd/arboryx/blob/main/fonts/ttf), as static, hinted TrueType files.

## What they cover

About 1,800 code points per face: Latin with Vietnamese and scholarly transliteration, Greek including
polytonic, Cyrillic (the Google Fonts Core set, with Bulgarian, Serbian, Macedonian and Bashkir forms),
IPA, combining marks with mark positioning, mathematics, arrows, super- and subscripts, fractions,
currency signs, box drawing and block elements. All outlines are original.

OpenType features: `ccmp`, `locl`, `mark`, `mkmk`, `sups`, `subs`, `sinf`; in Arboryx also `kern`, `liga` and `zero` (slashed zero);
small capitals (`smcp`, `c2sc`: Latin, Greek, Cyrillic; Turkish i becomes a dotted small capital) in both families. Arboryx Mono has a slashed zero by default.

## Status

Arboryx is released and still being improved. Known faults, mainly some character pairs that touch in the
proportional family and older drawings among the symbols, are listed in
[`docs/OPEN_ITEMS.md`](docs/OPEN_ITEMS.md).

## Build

Developed on Windows with Python 3.12.

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # Linux, macOS: .venv/bin/python
.venv/Scripts/python sources/companions/build.py
```

This builds all eight faces into `build/companions/` and compares them with `fonts/ttf/`. It writes to
`fonts/ttf/` only with `--install`.

| Folder | Contents |
|---|---|
| `sources/companions/` | The current Bold, Italic and Bold Italic drawings, spacing, kerning and hinting |
| `sources/companions/base/` | Pinned input fonts: the builder takes the Regulars and the glyphs not yet redrawn from these |
| `sources/*.py` | The earlier distance-field builder (`buildx.py`, writes `build/fields-ttf/`) and proof tools |
| `docs/` | Design research, coverage, open items and Google Fonts drafts |

Design and architecture notes are in [`CLAUDE.md`](CLAUDE.md).

## License

SIL Open Font License 1.1; see [`OFL.txt`](OFL.txt).
