"""Where the companion builder reads from.

BASE holds the pinned input fonts: the eight faces as they stood before the redesign was released. The
builder takes the glyphs it does not redraw from the Bold, Italic and Bold Italic there, and its metric
references and blue zones from the Regulars there. Nothing here reads or writes fonts/ttf. Their name
tables were rewritten when the family was renamed Arboryx; every other table is as it was.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.dirname(HERE)
ROOT = os.path.dirname(SOURCES)
BASE = os.path.join(HERE, 'base')

if SOURCES not in sys.path:
    sys.path.append(SOURCES)          # xkern, xfigures, hint
