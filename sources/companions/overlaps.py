"""Rebuild overlaps.json from fontspector (googlefonts profile) markdown reports of fonts without the overlap flag.

python sources/companions/overlaps.py build/fontspector/arboryx/report-googlefonts.md build/fontspector/arboryxmono/report-googlefonts.md
"""
import json
import os
import re
import sys

out = {}
for path in sys.argv[1:]:
    cur, collecting = None, False
    for line in open(path, encoding='utf-8'):
        m = re.search(r'\] [^<]*/([A-Za-z]+-[A-Za-z]+)\.ttf</summary>', line)
        if m:
            cur = m.group(1)
            continue
        if 'have overlaps but the overlaps bit is not set' in line:
            collecting = True
            continue
        if collecting:
            m = re.match(r'\* (\S+)', line)
            if m:
                out.setdefault(cur, []).append(m.group(1))
            if '[code' in line:
                collecting = False
here = os.path.dirname(os.path.abspath(__file__))
target = os.path.join(here, 'overlaps.json')
if os.path.exists(target):                      # the glyphs found earlier stay: a font that has the flag no longer reports them
    for k, v in json.load(open(target, encoding='utf-8')).items():
        out.setdefault(k, []).extend(v)
json.dump({k: sorted(set(v)) for k, v in sorted(out.items())}, open(target, 'w'), indent=1)
print({k: len(v) for k, v in out.items()})
