"""The letters ttfautohint measures the Greek stroke widths from (2026-12-27).

ttfautohint reads the usual stroke widths of the Greek letters, and of the small capitals, from Ο and ο
(and the small capital ο), and uses them while it
works out the instructions of every glyph of those styles. Both letters are the Latin O and o since 3.110 (twins.py), whose
strokes differ by 5 to 25 units, and that alone moved the hinting of hundreds of letters nobody had touched: accents came out a
pixel flatter. Writing the old widths into the finished font (hintwidths.json) is too late for that. So the fonts are hinted with
the three letters of 3.109 in place (hintmodel.json), and these then get their own outlines back, hinted like the Latin ones.

on() switches this on for hint.autohint, so that the accent corrections are measured on the same hinting.
pin(DIR) wrote the data from the installed 3.109 fonts.
"""
import copy
import json
import os
import shutil
import sys
import tempfile

from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'hintmodel.json')
MODELS = {'Omicron': 'O', 'omicron': 'o', 'omicron.sc': 'o.sc'}
_data = None


def _models(path):
    global _data
    if _data is None:
        with open(DATA, encoding='utf-8') as f:
            _data = json.load(f)
    return _data.get(os.path.basename(path)[:-4].replace('ArboryxNew', 'Arboryx'), {})


def _outline(font, name):
    glyf = font['glyf']
    coords, ends, flags = glyf[name].getCoordinates(glyf)
    return {'xy': [list(p) for p in coords], 'ends': list(ends), 'on': [int(f & 1) for f in flags]}


def _glyph(d):
    from fontTools.pens.ttGlyphPen import TTGlyphPointPen
    pen, start = TTGlyphPointPen(None), 0
    for end in d['ends']:
        pen.beginPath()
        on = d['on'][start:end + 1]
        for i in range(start, end + 1):
            pen.addPoint(tuple(d['xy'][i]), ('qcurve' if not on[i - start - 1] else 'line') if on[i - start] else None)
        pen.endPath()
        start = end + 1
    return pen.glyph()


def prepare(src):
    """A copy of src to hint, with the measured letters in place; None where the face needs none."""
    models = _models(src)
    if not models:
        return None
    font = TTFont(src)
    for name, d in models.items():
        font['glyf'][name] = _glyph(d)
        advance = font['hmtx'][name][0]
        font['hmtx'][name] = (advance, min(p[0] for p in d['xy']))
    folder = tempfile.mkdtemp()
    out = os.path.join(folder, os.path.basename(src))
    font.save(out)
    font.close()
    return out


def _moved(d, dx):
    return dict(d, xy=[[x + dx, y] for x, y in d['xy']])


def restore(src, hinted, again):
    """The measured letters again as they are drawn. One that equals its Latin letter, or stands a little to its side, takes that
    letter's instructions, so the two look the same at every size; for another one again() hints src as it is."""
    font, drawn, other = TTFont(hinted), TTFont(src), None
    for name in _models(src):
        latin, d = MODELS[name], _outline(drawn, name)
        e = _outline(drawn, latin)
        dx = min(p[0] for p in d['xy']) - min(p[0] for p in e['xy'])
        if d == _moved(e, dx):
            g = copy.deepcopy(font['glyf'][latin])
            g.coordinates.translate((dx, 0))
            g.recalcBounds(font['glyf'])
        else:
            other = other or TTFont(again())
            g = copy.deepcopy(other['glyf'][name])
        font['glyf'][name] = g
        font['hmtx'][name] = drawn['hmtx'][name]
    font.save(hinted)
    for f in (font, drawn, other):
        if f:
            f.close()


def _without_models(text):
    """Control lines address points of the letters as drawn, so none may reach the measured ones."""
    return '\n'.join(l for l in text.split('\n') if l.split(' ')[0] not in MODELS)


def on():
    import hint
    if getattr(hint.autohint, 'models', False):
        return
    plain = hint.autohint

    def autohint(src, out, control='', reference=None, control_file=None):
        ready = prepare(src)
        if not ready:
            return plain(src, out, control, reference, control_file)
        folder = os.path.dirname(ready)
        try:
            file = control_file
            if file:
                file = os.path.join(folder, os.path.basename(control_file))
                with open(control_file, encoding='utf-8') as f, open(file, 'w', encoding='utf-8', newline='\n') as g:
                    g.write(_without_models(f.read()))
            plain(ready, out, _without_models(control), reference, file)

            def again():
                second = os.path.join(folder, 'second.ttf')
                plain(src, second, control, reference, control_file)
                return second
            restore(src, out, again)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
    autohint.models = True
    hint.autohint = autohint


def pin(folder):
    data = {}
    for file in sorted(os.listdir(folder)):
        if file.endswith('.ttf') and 'Regular' not in file:
            font = TTFont(os.path.join(folder, file))
            data[file[:-4]] = {name: _outline(font, name) for name in MODELS}
    with open(DATA, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in data.items()) + '\n}\n')


if __name__ == '__main__':
    pin(sys.argv[1])
