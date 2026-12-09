"""Be Gentle logo v2 (lively): lowercase two-tone wordmark + dipped-heart icon.
Text is outlined from Montserrat ExtraBold 800 / Light 300."""
import os, subprocess
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from glyphs import text_path, font
from icon2 import icon_group, CHOC, PINK, GOLD, CREAM

OUT = str(__import__('pathlib').Path(__file__).resolve().parent.parent / 'out' / 'lockups')
os.makedirs(OUT, exist_ok=True)

def ybounds(text, k, size):
    f = font(k); gs = f.getGlyphSet(); cmap = f.getBestCmap(); s = size / f['head'].unitsPerEm
    bp = BoundsPen(gs); x = 0
    for c in text:
        n = cmap[ord(c)]; gs[n].draw(TransformPen(bp, (1, 0, 0, 1, x, 0))); x += f['hmtx'][n][0]
    return -bp.bounds[3] * s, -bp.bounds[1] * s     # top (neg), bottom (pos) relative to baseline

S = 100.0
W1, W2 = 'be', 'gentle'
_, _ADV_B, _, _ = text_path(W1, 'xbold', S)
_, _ADV_SP, _, _ = text_path(W1 + ' ', 'xbold', S)
ADV_BE = _ADV_B + 0.72 * (_ADV_SP - _ADV_B)          # slightly tighter word space
NAME_TOP, NAME_BOT = ybounds('be gentle', 'xbold', S)     # -74.2, 20.3
_, _, _, (NX0, _) = text_path(W1, 'xbold', S)
_, _, _, (_, _gx1) = text_path(W2, 'xbold', S)
NAME_W = ADV_BE + _gx1 - NX0
X = -ybounds('b', 'xbold', S)[0]                           # X = height of the "b"  (74.2)

SUB_S = 26.0
TAG = 'CHOCOLATE ARRANGEMENTS'
_, _, _, (a, b) = text_path(TAG, 'light', SUB_S)
TRACK = (NAME_W - (b - a)) / 21 / SUB_S
_, _, SUB_CAP, (SX0, SX1) = text_path(TAG, 'light', SUB_S, tracking=TRACK)
GAP_TAG = X / 4                                             # from bottom of the g to the tagline
TEXT_H = -NAME_TOP + NAME_BOT + GAP_TAG + SUB_CAP          # ink box of the 2-line wordmark

IB = None   # icon ink box, measured below

COLORWAYS = {
    'color':   dict(icon=dict(), be=PINK, name=CHOC, tag=CHOC),
    'reverse': dict(icon=dict(coat=CREAM, shine=None), be=PINK, name=CREAM, tag=CREAM),
    'brown':   dict(icon=dict(one_color=CHOC), be=CHOC, name=CHOC, tag=CHOC),
    'white':   dict(icon=dict(one_color='#FFFFFF'), be='#FFFFFF', name='#FFFFFF', tag='#FFFFFF'),
}

def measure_icon():
    global IB
    d, b = icon_group('m')
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' width='2000' height='2000'><defs>{d}</defs>{b}</svg>"
    open(OUT + '/_m.svg', 'w').write(svg)
    subprocess.run(['rsvg-convert', OUT + '/_m.svg', '-o', OUT + '/_m.png'], check=True)
    from PIL import Image
    im = Image.open(OUT + '/_m.png'); x0, y0, x1, y1 = im.getchannel('A').getbbox()
    IB = (x0 / 20, y0 / 20, x1 / 20, y1 / 20)
measure_icon()
IW, IH = IB[2] - IB[0], IB[3] - IB[1]

def icon_at(uid, x, y, h, cw):
    k = h / IH
    defs, body = icon_group(uid, **cw['icon'])
    return defs, f"<g transform='translate({x - IB[0]*k:.3f} {y - IB[1]*k:.3f}) scale({k:.5f})'>{body}</g>", h * IW / IH

def wordmark(x, y, cw):
    """(x, y) = top-left of the wordmark ink box."""
    base = y - NAME_TOP
    d_be, *_ = text_path(W1, 'xbold', S, x0=x - NX0, y0=base)
    d_gn, *_ = text_path(W2, 'xbold', S, x0=x - NX0 + ADV_BE, y0=base)
    ty = base + NAME_BOT + GAP_TAG + SUB_CAP
    d_tag, *_ = text_path(TAG, 'light', SUB_S, x0=x - SX0, y0=ty, tracking=TRACK)
    return (f"<path d='{d_be}' fill='{cw['be']}'/><path d='{d_gn}' fill='{cw['name']}'/>"
            f"<path d='{d_tag}' fill='{cw['tag']}'/>")

def horizontal(cw, uid):
    ih = 2.4 * X
    defs, ic, iw = icon_at(uid, 0, 0, ih, cw)
    ty = (ih - TEXT_H) / 2
    return defs, ic + wordmark(iw + X, ty, cw), iw + X + NAME_W, ih, dict(iw=iw, ih=ih, ty=ty)

def stacked(cw, uid):
    ih = 2.8 * X
    iw = ih * IW / IH
    W = max(NAME_W, iw)
    defs, ic, _ = icon_at(uid, (W - iw) / 2, 0, ih, cw)
    return defs, ic + wordmark((W - NAME_W) / 2, ih + X, cw), W, ih + X + TEXT_H, dict(iw=iw, ih=ih)

def icon_only(cw, uid):
    ih = 2.4 * X
    defs, ic, iw = icon_at(uid, 0, 0, ih, cw)
    return defs, ic, iw, ih, dict(iw=iw, ih=ih)

LOCKUPS = dict(horizontal=horizontal, stacked=stacked, icon=icon_only)

def svg_doc(w, h, inner, defs, label='Be Gentle Chocolate Arrangements logo'):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w:.2f} {h:.2f}' width='{w:.0f}' height='{h:.0f}' "
            f"role='img' aria-label='{label}'><defs>{defs}</defs>{inner}</svg>")

def write_logo_files():
    sizes = {}
    for lk, fn in LOCKUPS.items():
        for cwn, cw in COLORWAYS.items():
            defs, inner, w, h, _ = fn(cw, f'{lk}-{cwn}')
            pad = X
            doc = svg_doc(w + 2 * pad, h + 2 * pad, f"<g transform='translate({pad:.3f} {pad:.3f})'>{inner}</g>", defs)
            name = f'be-gentle-{lk}-{cwn}'
            open(f'{OUT}/{name}.svg', 'w').write(doc)
            subprocess.run(['rsvg-convert', '-w', '2400' if lk != 'icon' else '1200', f'{OUT}/{name}.svg', '-o', f'{OUT}/{name}.png'], check=True)
            sizes[lk] = (w + 2 * pad, h + 2 * pad, w, h)
    return sizes

# ---------- guides ----------
LINE = '#C9A99A'; MARK = CHOC

def label(txt, cx, cy, size=26):
    d, adv, cap, (a, b) = text_path(txt, 'light', size)
    d, *_ = text_path(txt, 'light', size, x0=cx - a - (b - a) / 2, y0=cy + cap / 2)
    return f"<path d='{d}' fill='{MARK}'/>"

def dim_h(x1, x2, y, txt, above=True):
    t = 9
    return (f"<g stroke='{MARK}' stroke-width='2' fill='none'><line x1='{x1}' y1='{y}' x2='{x2}' y2='{y}'/>"
            f"<line x1='{x1}' y1='{y-t}' x2='{x1}' y2='{y+t}'/><line x1='{x2}' y1='{y-t}' x2='{x2}' y2='{y+t}'/></g>"
            + label(txt, (x1 + x2) / 2, y - 26 if above else y + 26))

def dim_v(y1, y2, x, txt, left=True):
    t = 9
    return (f"<g stroke='{MARK}' stroke-width='2' fill='none'><line x1='{x}' y1='{y1}' x2='{x}' y2='{y2}'/>"
            f"<line x1='{x-t}' y1='{y1}' x2='{x+t}' y2='{y1}'/><line x1='{x-t}' y1='{y2}' x2='{x+t}' y2='{y2}'/></g>"
            + label(txt, x - 28 if left else x + 30, (y1 + y2) / 2))

def dashed(x1, y1, x2, y2):
    return f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{LINE}' stroke-width='1.4' stroke-dasharray='6 6'/>"

def frame_lines(W, H, pad):
    return (f"<g fill='none' stroke='{LINE}' stroke-width='2'><rect x='1' y='1' width='{W-2}' height='{H-2}'/>"
            f"<rect x='{pad}' y='{pad}' width='{W-2*pad}' height='{H-2*pad}'/></g>"
            f"<g stroke='{LINE}' stroke-width='1.2' opacity='0.7'>"
            f"<line x1='{pad}' y1='0' x2='{pad}' y2='{H}'/><line x1='{W-pad}' y1='0' x2='{W-pad}' y2='{H}'/>"
            f"<line x1='0' y1='{pad}' x2='{W}' y2='{pad}'/><line x1='0' y1='{H-pad}' x2='{W}' y2='{H-pad}'/></g>")

def guide(lk):
    cw = COLORWAYS['color']
    defs, inner, w, h, m = LOCKUPS[lk](cw, f'g-{lk}')
    pad = X; W, H = w + 2 * pad, h + 2 * pad
    parts = [frame_lines(W, H, pad), f"<g transform='translate({pad} {pad})'>{inner}</g>"]
    parts.append(dim_h(0, pad, pad + h * 0.30, 'X'))
    extra = 0
    if lk == 'horizontal':
        gx0 = pad + m['iw']; gx1 = gx0 + X
        parts += [dashed(gx0, pad, gx0, H - pad), dashed(gx1, pad, gx1, H - pad)]
        parts.append(dim_h(gx0, gx1, pad + h - 22, 'X'))
        top = pad + m['ty']; bl = top + X
        parts += [dashed(gx1, top, W - pad, top), dashed(gx1, bl, W - pad, bl)]
        parts.append(dim_v(top, bl, W + 22, 'X', left=False))
        parts.append(dim_v(H - pad, H, pad + m['iw'] * 0.5, 'X', left=False))
        extra = 96
    elif lk == 'stacked':
        gy0 = pad + m['ih']; gy1 = gy0 + X
        parts += [dashed(pad, gy0, W - pad, gy0), dashed(pad, gy1, W - pad, gy1)]
        parts.append(dim_v(gy0, gy1, W + 22, 'X', left=False))
        _, _, _, (a, e) = text_path('CHOCOLATE', 'light', SUB_S, tracking=TRACK)
        bx = pad + (w - NAME_W) / 2 + (e - SX0) + 11
        parts.append(dim_v(H - pad, H, bx, 'X', left=False))
        extra = 96
    else:
        parts.append(dim_v(H - pad, H, pad + w * 0.5, 'X', left=False))
    return svg_doc(W + extra, H, ''.join(parts), defs, label=f'{lk} logo clear-space construction'), W + extra, H

def write_guides():
    out = {}
    for lk in LOCKUPS:
        doc, W, H = guide(lk)
        open(f'{OUT}/guide-{lk}.svg', 'w').write(doc)
        subprocess.run(['rsvg-convert', '-w', str(int(W * 2)), f'{OUT}/guide-{lk}.svg', '-o', f'{OUT}/guide-{lk}.png'], check=True)
        out[lk] = (round(W, 1), round(H, 1))
    return out

if __name__ == '__main__':
    print('X', X, 'NAME_W', NAME_W, 'TRACK', round(TRACK, 3), 'TEXT_H', TEXT_H, 'IB', IB)
    print(write_logo_files())
    print(write_guides())
