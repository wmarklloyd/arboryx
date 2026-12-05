"""Resolve any supported codepoint to a field: drawn glyphs, or decomposition-based composites."""
import unicodedata
import xcore as X

# per-codepoint overrides: replacement marks / anchors
SPECIAL = {}


def decomp(cp):
    """Return (base_cp, [mark cps]) if cp decomposes into supported parts, else None."""
    if cp in SPECIAL:
        return SPECIAL[cp]['parts']
    d = unicodedata.normalize('NFD', chr(cp))
    if len(d) < 2:
        return None
    base = ord(d[0])
    marks = [ord(c) for c in d[1:]]
    if base not in X.UNI or any(m not in X.MARKS for m in marks):
        return None
    return base, marks


def get(cp, p):
    if cp in X.UNI:
        return X.field(cp, p)
    d = decomp(cp)
    if d is None:
        raise KeyError(hex(cp))
    ov = SPECIAL.get(cp, {}).get('ov')
    if cp in (0x1E36, 0x1E38, 0x1E3A):
        # Screen additional separation below the L foot.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(40, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1ECB:
        # Separate the lower dot from i's foot without shifting its upper dot.
        ov = dict(ov or {})
        ov['bottom_gap'] = 20 if p.bold else 12
    if cp == 0x1EC6:
        # Keep the E-dot below visibly clear of its baseline foot in every weight.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1EC7:
        # Give the lowercase e dot below a stable gap beneath the curved bowl.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1ECA:
        # Keep the capital I dot visibly clear of the foot across weights.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1ECC:
        # Separate the O dot below from the overshoot while retaining its italic anchor.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1ECD:
        # Keep the lowercase o dot clear of the bowl without separating it from the letter.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1E5B and p.bold:
        # Open only the Bold r-dot-below interval while retaining the upright alignment.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(20, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1E5D and p.bold:
        # Carry the r-dot-below clearance into the stacked dot-and-macron form.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(20, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1ED8:
        # Clear the O dot below of the overshoot without shifting its center.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1ED9 and p.bold:
        # Open the lowercase o dot gap in Bold while leaving the roof placement unchanged.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int((ov or {}).get('bottom_gap', 0)))
    if cp == 0x1EDA and p.prop:
        # Join the proportional O horn to its shoulder without moving the acute.
        ov = dict(ov or {})
        ov['horn_inset'] = 66
    if cp in (0x01A0, 0x1EE0) and p.prop:
        # Carry the proportional O horn into the bowl on the plain and tilde forms.
        ov = dict(ov or {})
        ov['horn_inset'] = 66
    if cp == 0x1EDC:
        ov = dict(ov or {})
        if p.prop:
            # Join the proportional O horn to its shoulder without moving the grave.
            ov['horn_inset'] = 66
        if p.bold and p.italic and not p.prop:
            # Keep the grave's low end clear of the upper turn in Mono Bold Italic.
            ov['grave_dx'] = -24
    if cp == 0x1EDE:
        # Attach the O horn while leaving the hook centered on the round.
        ov = dict(ov or {})
        ov['horn_inset'] = 66 if p.prop else 15
    if cp == 0x1EDF and p.bold and p.italic:
        # Ease the hook throat where its rounded head crowds the joined horn.
        ov = dict(ov or {})
        ov['hook_inner_turn_factor'] = 0.90
    if cp in (0x0154, 0x1E58) and p.bold:
        # Clip the raised R cap only on precomposed R accents and retain the original mark anchor.
        ov = dict(ov or {})
        ov['clip_cap'] = True
        ov['top'] = X.anchors(X.field(ord('R'), p), 'uc', p)['top']
        if cp == 0x0154:
            # Ease the lower bowl-to-leg weld only on precomposed R-acute.
            ov['lower_join_factor'] = 0.8
    if cp == 0x1EE2:
        ov = dict(ov or {})
        if p.prop:
            # Join the proportional O horn at its upper shoulder.
            ov['horn_inset'] = 66
        # Open the dot gap below the overshoot without changing its centering.
        ov['bottom_gap'] = max(24, int(ov.get('bottom_gap', 0)))
    if cp == 0x1EE3:
        # Open the lowercase o horn-dot gap without shifting the dot off axis.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int(ov.get('bottom_gap', 0)))
    if cp == 0x1EE4:
        # Lower the capital U dot optically while preserving its centered anchor.
        ov = dict(ov or {})
        ov['bottom_gap'] = max(24, int(ov.get('bottom_gap', 0)))
    if cp == 0x1EE5 and p.italic:
        # Bring the italic lowercase-u dot closer to the curved foot to balance the roman gap.
        ov = dict(ov or {})
        ov['bottom_gap'] = min(-12, int(ov.get('bottom_gap', 0)))
    if cp == 0x1EE6 and p.bold:
        # Smooth the Bold capital U-hook inside turn without lowering its centered placement.
        ov = dict(ov or {})
        ov['hook_inner_turn_factor'] = 0.90
    if cp == 0x1EE7 and p.bold:
        # Ease the Bold lowercase u-hook inside turn while keeping it centered between the flags.
        ov = dict(ov or {})
        ov['hook_inner_turn_factor'] = 0.90
    if cp == 0x1EE9 and p.bold:
        # Ease the heavy lower-u horn root while preserving its ball and the acute interval.
        ov = dict(ov or {})
        ov['horn_root_factor'] = 0.92
    if cp == 0x1EF1:
        # Embed the u-horn root farther into the right flag to smooth their shared shoulder.
        ov = dict(ov or {})
        ov['horn_inset'] = 50
    if cp == 0x01AF and p.bold:
        # Slim the Bold capital U-horn root to ease its attachment at the right shoulder.
        ov = dict(ov or {})
        ov['horn_root_factor'] = 0.92
    if cp == 0x01B0:
        # Carry the accepted u-horn inset into the base horn glyph to smooth its flag join.
        ov = dict(ov or {})
        ov['horn_inset'] = 50
    if cp == 0x1EEC and p.bold:
        # Slim the Bold capital U-horn root without shifting the tone hook over the bowl.
        ov = dict(ov or {})
        ov['horn_root_factor'] = 0.92
    if cp == 0x1EED and p.bold and p.italic and not p.prop:
        # Open the Mono Bold Italic horn-hook interval by easing only the hook's lower cut.
        ov = dict(ov or {})
        ov['hook_lower_cut_factor'] = 0.90
    if cp in (0x1EEE, 0x1EEF) and p.bold and p.italic and not p.prop:
        # Open the Mono Bold Italic tilde-to-horn interval without shifting its center or rise.
        ov = dict(ov or {})
        ov['tilde_span_factor'] = 0.90
    return X.compose(d[0], d[1], p, ov)


def supported(cp):
    return cp in X.UNI or decomp(cp) is not None
