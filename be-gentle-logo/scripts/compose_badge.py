#!/usr/bin/env python3
"""
Put the Be Gentle name on a generated badge artwork and apply the clear-space rule.

    python scripts/compose_badge.py out/art/<chosen-image>.png
    python scripts/compose_badge.py <art> --center-y 0.46 --text-width 0.58 --halo 0.6

What it does
1. Cuts the flat cream background out of the artwork (flood fill from the edges), so the
   badge sits on transparency. Use --keep-bg to skip this.
2. Finds the emptiest horizontal band in the middle of the emblem (or uses --center-y) and sets
   "Be Gentle" (Montserrat ExtraBold, all chocolate; --name, --be-color), a gold line with a pink heart,
   and "CHOCOLATE ARRANGEMENTS" (Montserrat Light, tracked to the name width) as vector outlines.
3. X = height of the first letter of the name ("B"). Adds X of clear space around the emblem.
4. Writes out/final/: be-gentle-badge.svg (+ .png), be-gentle-badge-guide.svg (+ .png),
   and be-gentle-badge-on-cream.png (quick preview).

PNG export needs rsvg-convert (macOS: brew install librsvg; Debian/Ubuntu: apt install librsvg2-bin)
or the cairosvg Python package. The SVG files are written either way.
"""
import argparse
import base64
import io
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glyphs import text_path, font  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CHOC, PINK, GOLD, CREAM = '#4A2A20', '#DE5A75', '#D9A441', '#FFF5EC'
LINE = '#C9A99A'
TAG = 'CHOCOLATE ARRANGEMENTS'
NAME = ['Be', 'Gentle']   # set by --name; X = height of the first letter


# ---------------------------------------------------------------- artwork
def cut_background(im: Image.Image, tol: int) -> Image.Image:
    rgb = np.asarray(im.convert('RGB')).astype(np.int32)
    h, w, _ = rgb.shape
    border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    bg = np.median(border, axis=0)
    near = (np.abs(rgb - bg).sum(axis=2) <= tol * 3).astype(np.uint8) * 255
    mask = Image.fromarray(near, 'L').copy()   # copy: Pillow 13 makes fromarray images read-only views
    step = max(1, min(w, h) // 120)
    seeds = [(x, 0) for x in range(0, w, step)] + [(x, h - 1) for x in range(0, w, step)] + \
            [(0, y) for y in range(0, h, step)] + [(w - 1, y) for y in range(0, h, step)]
    for s in seeds:
        if mask.getpixel(s) == 255:
            ImageDraw.floodfill(mask, s, 128, thresh=0)
    bgmask = np.asarray(mask) == 128
    alpha = Image.fromarray(np.where(bgmask, 0, 255).astype(np.uint8), 'L')
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert('RGBA')
    out.putalpha(alpha)
    return out


def emptiest_band(im: Image.Image, box, block_h_frac: float, text_w_frac: float) -> float:
    """centre (as a fraction of the emblem height) of the calmest band between 28% and 66%."""
    x0, y0, x1, y1 = box
    g = np.asarray(im.convert('L').resize((256, 256))).astype(float)
    gy, gx = np.gradient(g)
    busy = np.hypot(gx, gy)
    W, H = im.size
    sx, sy = 256 / W, 256 / H
    bw = (x1 - x0) * text_w_frac * 1.1
    cx = (x0 + x1) / 2
    best, best_c = None, 0.46
    for c in np.linspace(0.28, 0.66, 39):
        cy = y0 + (y1 - y0) * c
        bh = (y1 - y0) * block_h_frac
        r0, r1 = int((cy - bh / 2) * sy), int((cy + bh / 2) * sy)
        c0, c1 = int((cx - bw / 2) * sx), int((cx + bw / 2) * sx)
        r0, c0 = max(r0, 0), max(c0, 0)
        if r1 <= r0 or c1 <= c0:
            continue
        score = busy[r0:r1, c0:c1].mean() + abs(c - 0.46) * 6   # prefer near the optical centre
        if best is None or score < best:
            best, best_c = score, c
    return float(best_c)


# ---------------------------------------------------------------- type
def glyph_height(ch, k, size):
    f = font(k); gs = f.getGlyphSet(); n = f.getBestCmap()[ord(ch)]
    bp = BoundsPen(gs); gs[n].draw(TransformPen(bp, (1, 0, 0, 1, 0, 0)))
    return bp.bounds[3] * size / f['head'].unitsPerEm


def name_metrics(size):
    _, adv_b, _, (nx0, _) = text_path(NAME[0], 'xbold', size)
    _, adv_sp, _, _ = text_path(NAME[0] + ' ', 'xbold', size)
    adv_be = adv_b + 0.72 * (adv_sp - adv_b)
    _, _, _, (_, gx1) = text_path(NAME[1], 'xbold', size)
    return adv_be, nx0, adv_be + gx1 - nx0


def type_block(cx, cy, name_w, be_color=CHOC):
    """vector name + divider + tagline centred on (cx, cy). Returns svg, X, block box."""
    _, _, w100 = name_metrics(100)
    s = 100 * name_w / w100
    adv_be, nx0, nw = name_metrics(s)
    X = glyph_height(NAME[0][0], 'xbold', s)
    base = cy - 0.094 * s                    # keeps the block (top of b .. tagline baseline) centred
    x = cx - nw / 2
    d_be, *_ = text_path(NAME[0], 'xbold', s, x0=x - nx0, y0=base)
    d_gn, *_ = text_path(NAME[1], 'xbold', s, x0=x - nx0 + adv_be, y0=base)
    dy = base + 0.49 * s
    hs = 0.25 * s
    heart = heart_path(cx, dy, hs)
    lw = max(1.5, 0.025 * s)
    div = (f"<g stroke='{GOLD}' stroke-width='{lw:.2f}' stroke-linecap='round'>"
           f"<line x1='{x + 0.17*s:.1f}' y1='{dy:.1f}' x2='{cx - 0.25*s:.1f}' y2='{dy:.1f}'/>"
           f"<line x1='{cx + 0.25*s:.1f}' y1='{dy:.1f}' x2='{x + nw - 0.17*s:.1f}' y2='{dy:.1f}'/></g>"
           f"<path d='{heart}' fill='{PINK}'/>")
    ts = 0.22 * s
    tw = nw - 0.25 * s
    _, _, _, (a, b) = text_path(TAG, 'light', ts)
    tr = (tw - (b - a)) / 21 / ts
    _, _, _, (a, b) = text_path(TAG, 'light', ts, tracking=tr)
    d_t, *_ = text_path(TAG, 'light', ts, x0=cx - (b - a) / 2 - a, y0=base + 0.93 * s, tracking=tr)
    svg = (f"<path d='{d_be}' fill='{be_color}'/><path d='{d_gn}' fill='{CHOC}'/>{div}"
           f"<path d='{d_t}' fill='{CHOC}'/>")
    return svg, X, (x, base - X, x + nw, base + 0.93 * s), base


def heart_path(cx, cy, s):
    k = s / 100
    pts = [(50, 95), (22, 80), (7, 63), (7, 45), (7, 31), (17, 22), (30, 22), (39.5, 22), (46, 27), (50, 34),
           (54, 27), (60.5, 22), (70, 22), (83, 22), (93, 31), (93, 45), (93, 63), (78, 80), (50, 95)]
    P = [(cx + (x - 50) * k, cy + (y - 58) * k) for x, y in pts]
    d = f"M {P[0][0]:.1f} {P[0][1]:.1f} "
    for i in range(1, len(P), 3):
        a, b, c = P[i], P[i + 1], P[i + 2]
        d += f"C {a[0]:.1f} {a[1]:.1f}, {b[0]:.1f} {b[1]:.1f}, {c[0]:.1f} {c[1]:.1f} "
    return d + 'Z'


# ---------------------------------------------------------------- guide marks
def label(txt, cx, cy, size):
    d, _, cap, (a, b) = text_path(txt, 'light', size)
    d, *_ = text_path(txt, 'light', size, x0=cx - a - (b - a) / 2, y0=cy + cap / 2)
    return f"<path d='{d}' fill='{CHOC}'/>"


def dim(x1, y1, x2, y2, txt, size, lw):
    t = size * 0.35
    if y1 == y2:   # horizontal
        ticks = f"<line x1='{x1}' y1='{y1-t}' x2='{x1}' y2='{y1+t}'/><line x1='{x2}' y1='{y2-t}' x2='{x2}' y2='{y2+t}'/>"
        lab = label(txt, (x1 + x2) / 2, y1 - size, size)
    else:
        ticks = f"<line x1='{x1-t}' y1='{y1}' x2='{x1+t}' y2='{y1}'/><line x1='{x2-t}' y1='{y2}' x2='{x2+t}' y2='{y2}'/>"
        lab = label(txt, x1 + size * 1.1, (y1 + y2) / 2, size)
    return (f"<g stroke='{CHOC}' stroke-width='{lw}' fill='none'><line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}'/>{ticks}</g>{lab}")


# ---------------------------------------------------------------- export
def to_png(svg_path: Path, png_path: Path, width: int) -> bool:
    if shutil.which('rsvg-convert'):
        subprocess.run(['rsvg-convert', '-w', str(width), str(svg_path), '-o', str(png_path)], check=True)
        return True
    try:
        import cairosvg
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), output_width=width)
        return True
    except Exception:
        print(f"  (skipped {png_path.name}: install rsvg-convert or cairosvg for PNG export)")
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('art')
    ap.add_argument('--center-y', default='auto', help="'auto' or a fraction of the emblem height (e.g. 0.46)")
    ap.add_argument('--text-width', type=float, default=0.58, help='name width as a fraction of the emblem width')
    ap.add_argument('--halo', type=float, default=0.55, help='0-1 strength of the soft cream glow behind the type')
    ap.add_argument('--tol', type=int, default=16, help='background cut tolerance per channel')
    ap.add_argument('--name', default='Be Gentle', help="the two words of the name (default 'Be Gentle')")
    ap.add_argument('--be-color', default=CHOC, help="color of 'be' (default chocolate, same as 'gentle'; pink was #DE5A75)")
    ap.add_argument('--keep-bg', action='store_true', help='keep the artwork background (no cut-out)')
    ap.add_argument('--out', default=str(ROOT / 'out' / 'final'))
    args = ap.parse_args()

    NAME[:] = args.name.split(' ', 1)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    art = Image.open(args.art)
    art = art.convert('RGBA') if args.keep_bg else cut_background(art, args.tol)
    W, H = art.size
    box = art.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox() or (0, 0, W, H)
    ex0, ey0, ex1, ey1 = box
    ew, eh = ex1 - ex0, ey1 - ey0

    cxe = (ex0 + ex1) / 2
    if args.center_y == 'auto':
        _, _, w100 = name_metrics(100)
        size = 100 * ew * args.text_width / w100
        cf = emptiest_band(art, box, (1.67 * size * 1.35) / eh, args.text_width)
        print(f"auto centre: {cf:.3f} of the emblem height")
    else:
        cf = float(args.center_y)
    cy = ey0 + eh * cf
    type_svg, X, tb, base = type_block(cxe, cy, ew * args.text_width, args.be_color)

    buf = io.BytesIO(); art.save(buf, 'PNG')
    href = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    halo = ''
    if args.halo > 0:
        hx, hy = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2
        halo = (f"<defs><radialGradient id='halo'><stop offset='0' stop-color='{CREAM}' stop-opacity='{args.halo}'/>"
                f"<stop offset='0.65' stop-color='{CREAM}' stop-opacity='{args.halo*0.7:.2f}'/>"
                f"<stop offset='1' stop-color='{CREAM}' stop-opacity='0'/></radialGradient></defs>"
                f"<ellipse cx='{hx:.1f}' cy='{hy:.1f}' rx='{(tb[2]-tb[0])*0.66:.1f}' ry='{(tb[3]-tb[1])*1.05:.1f}' fill='url(#halo)'/>")
    vb = (ex0 - X, ey0 - X, ew + 2 * X, eh + 2 * X)
    head = (f"<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' "
            f"viewBox='{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}' width='{vb[2]:.0f}' height='{vb[3]:.0f}'")
    body = f"<image href='{href}' xlink:href='{href}' x='0' y='0' width='{W}' height='{H}'/>{halo}{type_svg}"

    logo = out / 'be-gentle-badge.svg'
    logo.write_text(f"{head} role='img' aria-label='Be Gentle Chocolate Arrangements badge logo'>{body}</svg>")

    # guide: clear-space frame + X markers
    lw = max(1.5, X * 0.025); fs = X * 0.32
    gx0, gy0, gw, gh = vb
    frame = (f"<g fill='none' stroke='{LINE}' stroke-width='{lw}'>"
             f"<rect x='{gx0+lw/2:.1f}' y='{gy0+lw/2:.1f}' width='{gw-lw:.1f}' height='{gh-lw:.1f}'/>"
             f"<rect x='{ex0}' y='{ey0}' width='{ew}' height='{eh}'/></g>"
             f"<g stroke='{LINE}' stroke-width='{lw*0.6:.2f}' opacity='0.7'>"
             f"<line x1='{ex0}' y1='{gy0}' x2='{ex0}' y2='{gy0+gh}'/><line x1='{ex1}' y1='{gy0}' x2='{ex1}' y2='{gy0+gh}'/>"
             f"<line x1='{gx0}' y1='{ey0}' x2='{gx0+gw}' y2='{ey0}'/><line x1='{gx0}' y1='{ey1}' x2='{gx0+gw}' y2='{ey1}'/></g>"
             f"<g stroke='{LINE}' stroke-width='{lw*0.6:.2f}' stroke-dasharray='{lw*4:.1f} {lw*4:.1f}'>"
             f"<line x1='{ex0}' y1='{base-X:.1f}' x2='{gx0+gw}' y2='{base-X:.1f}'/><line x1='{ex0}' y1='{base:.1f}' x2='{gx0+gw}' y2='{base:.1f}'/></g>")
    marks = (dim(gx0, ey0 + eh * 0.3, ex0, ey0 + eh * 0.3, 'X', fs, lw) +
             dim(cxe + ew * 0.18, ey1, cxe + ew * 0.18, gy0 + gh, 'X', fs, lw) +
             dim(gx0 + gw + fs * 0.6, base - X, gx0 + gw + fs * 0.6, base, 'X', fs, lw))
    extra = fs * 3
    ghead = (f"<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' "
             f"viewBox='{gx0:.1f} {gy0:.1f} {gw+extra:.1f} {gh:.1f}' width='{gw+extra:.0f}' height='{gh:.0f}'")
    guide = out / 'be-gentle-badge-guide.svg'
    guide.write_text(f"{ghead} role='img' aria-label='Badge clear-space guide'>"
                     f"<rect x='{gx0}' y='{gy0}' width='{gw+extra:.1f}' height='{gh}' fill='{CREAM}'/>{frame}{body}{marks}</svg>")

    to_png(logo, out / 'be-gentle-badge.png', 2400)
    to_png(guide, out / 'be-gentle-badge-guide.png', 2400)
    if (out / 'be-gentle-badge.png').exists():
        p = Image.open(out / 'be-gentle-badge.png').convert('RGBA')
        bgc = Image.new('RGBA', p.size, CREAM); bgc.alpha_composite(p)
        bgc.convert('RGB').save(out / 'be-gentle-badge-on-cream.png')
    print(f"X = {X:.1f}px (height of the {NAME[0][0]}). Files in {out}")


if __name__ == '__main__':
    main()
