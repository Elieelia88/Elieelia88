import sys, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FONTS_DIR = __import__('pathlib').Path(__file__).resolve().parent.parent / 'fonts'
FONTS = {
 'light': str(FONTS_DIR / 'Montserrat-Light.woff2'),
 'xbold': str(FONTS_DIR / 'Montserrat-ExtraBold.woff2'),
}
_cache = {}
def font(k):
    if k not in _cache:
        _cache[k] = TTFont(FONTS[k])
    return _cache[k]

def text_path(text, k, size, x0=0, y0=0, tracking=0.0, kern=True):
    """Return (svg path d, advance width, cap height) for text set at baseline y0. tracking in em."""
    f = font(k)
    upm = f['head'].unitsPerEm
    cmap = f.getBestCmap()
    gs = f.getGlyphSet()
    hmtx = f['hmtx']
    s = size / upm
    pen = SVGPathPen(gs)
    x = 0.0
    names = [cmap[ord(c)] for c in text]
    # simple GPOS kerning skipped; Montserrat caps spacing is fine for logo
    for i, n in enumerate(names):
        tp = TransformPen(pen, (s, 0, 0, -s, x0 + x * s, y0))
        gs[n].draw(tp)
        x += hmtx[n][0]
        if i < len(names) - 1:
            x += tracking * upm
    cap = f['OS/2'].sCapHeight * s
    # ink bounds
    bp = BoundsPen(gs)
    xx = 0.0
    for i, n in enumerate(names):
        tp = TransformPen(bp, (1, 0, 0, 1, xx, 0)); gs[n].draw(tp); xx += hmtx[n][0] + (tracking * upm if i < len(names)-1 else 0)
    xmin, ymin, xmax, ymax = bp.bounds
    return pen.getCommands(), x * s, cap, (xmin * s, xmax * s)

if __name__ == '__main__':
    d, adv, cap, ink = text_path('BE GENTLE', 'xbold', 100)
    print(adv, cap, ink)
    d, adv, cap, ink = text_path('CHOCOLATE ARRANGEMENTS', 'light', 100)
    print(adv, cap, ink)
