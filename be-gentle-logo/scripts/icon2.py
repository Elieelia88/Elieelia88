"""Lively icon v2: strawberry-pink heart dipped in chocolate, gold bow, shine + sparkle, slight tilt."""
CHOC = '#4A2A20'; PINK = '#DE5A75'; GOLD = '#D9A441'; CREAM = '#FFF5EC'

HEART = ("M50 95 C 22 80, 7 63, 7 45 C 7 31, 17 22, 30 22 "
         "C 39.5 22, 46 27, 50 34 C 54 27, 60.5 22, 70 22 "
         "C 83 22, 93 31, 93 45 C 93 63, 78 80, 50 95 Z")
TILT = -8

def drip_edge():
    drips = [(79, 3.8, 62), (60, 5.0, 77), (38, 4.4, 70), (19, 3.4, 60)]
    bases = [50.5, 53.5, 52.0, 54.0, 51.0]
    f = 4.2
    d = f"M -5 -5 H 105 V {bases[0]} "
    for (cx, w, by), b_r, b_l in zip(drips, bases[:-1], bases[1:]):
        r = cx + w; l = cx - w
        d += (f"C {r+f*2:.2f} {b_r:.2f}, {r+f*0.2:.2f} {b_r:.2f}, {r:.2f} {b_r+f:.2f} "
              f"V {by-w:.2f} A {w} {w} 0 0 1 {l:.2f} {by-w:.2f} "
              f"V {b_l+f:.2f} C {l-f*0.2:.2f} {b_l:.2f}, {l-f*2:.2f} {b_l:.2f}, {l-f*2.6:.2f} {b_l:.2f} ")
    d += "H -5 Z"
    return d

def _mirror(d, cx=50):
    toks = d.replace(',', ' ').split(); res = []; ex = True
    for t in toks:
        if t.isalpha(): res.append(t); ex = True; continue
        v = float(t); res.append(f"{2*cx - v:.2f}" if ex else f"{v:.2f}"); ex = not ex
    return ' '.join(res)

def bow_parts():
    cx, cy = 50, 27
    loopL = (f"M {cx-3} {cy-2} C {cx-11} {cy-16}, {cx-31} {cy-22}, {cx-33} {cy-9} "
             f"C {cx-35} {cy+2}, {cx-24} {cy+8}, {cx-3} {cy+3} Z")
    holeL = (f"M {cx-9.5} {cy-1} C {cx-15} {cy-9}, {cx-25} {cy-13.5}, {cx-26.5} {cy-7} "
             f"C {cx-27.5} {cy-0.5}, {cx-21} {cy+2.5}, {cx-9.5} {cy+1.5} Z")
    knot = (f"M {cx-4.5} {cy-6} H {cx+4.5} Q {cx+7} {cy-6} {cx+7} {cy-3.5} V {cy+4.5} "
            f"Q {cx+7} {cy+7} {cx+4.5} {cy+7} H {cx-4.5} Q {cx-7} {cy+7} {cx-7} {cy+4.5} "
            f"V {cy-3.5} Q {cx-7} {cy-6} {cx-4.5} {cy-6} Z")
    return dict(loopL=loopL, holeL=holeL, loopR=_mirror(loopL), holeR=_mirror(holeL), knot=knot)

SHINE = "M 15.5 45 C 15 38.5, 18.5 33.5, 24.5 31.5"           # stroked arc on the left lobe
def sparkle(cx, cy, r):
    k = r * 0.28
    return (f"M {cx} {cy-r} C {cx+k*0.4} {cy-k}, {cx+k} {cy-k*0.4}, {cx+r} {cy} "
            f"C {cx+k} {cy+k*0.4}, {cx+k*0.4} {cy+k}, {cx} {cy+r} "
            f"C {cx-k*0.4} {cy+k}, {cx-k} {cy+k*0.4}, {cx-r} {cy} "
            f"C {cx-k} {cy-k*0.4}, {cx-k*0.4} {cy-k}, {cx} {cy-r} Z")
SPARK = sparkle(73, 38.5, 6.5) + ' ' + sparkle(82.5, 46.5, 3.2)

def icon_group(uid, coat=CHOC, base=PINK, bow=GOLD, shine=CREAM, spark=GOLD, gap=2.4, one_color=None):
    if one_color:
        coat = base = bow = one_color
    p = bow_parts()
    bow_shape = (f"<path d='{p['loopL']} {p['holeL']}' fill-rule='evenodd'/>"
                 f"<path d='{p['loopR']} {p['holeR']}' fill-rule='evenodd'/><path d='{p['knot']}'/>")
    bow_knock = f"<path d='{p['loopL']}'/><path d='{p['loopR']}'/><path d='{p['knot']}'/>"
    coat_d = drip_edge()
    # details that are cut out of the coating in one-color versions
    knock_details = ''
    paint_details = ''
    if one_color:
        knock_details = (f"<path d='{SHINE}' fill='none' stroke='black' stroke-width='3.6' stroke-linecap='round'/>"
                         f"<path d='{SPARK}' fill='black'/>")
    else:
        if shine:
            paint_details += f"<path d='{SHINE}' fill='none' stroke='{shine}' stroke-width='3.6' stroke-linecap='round'/>"
        if spark:
            paint_details += f"<path d='{SPARK}' fill='{spark}'/>"
    sw = gap * 2
    defs = f"""
    <clipPath id='{uid}-heart'><path d='{HEART}'/></clipPath>
    <mask id='{uid}-m-coat' maskUnits='userSpaceOnUse' x='-10' y='-10' width='120' height='120'>
      <rect x='-10' y='-10' width='120' height='120' fill='black'/>
      <path d='{coat_d}' fill='white'/>{knock_details}
      <g fill='black' stroke='black' stroke-width='{sw}' stroke-linejoin='round'>{bow_knock}</g>
    </mask>
    <mask id='{uid}-m-base' maskUnits='userSpaceOnUse' x='-10' y='-10' width='120' height='120'>
      <rect x='-10' y='-10' width='120' height='120' fill='white'/>
      <path d='{coat_d}' fill='black' stroke='black' stroke-width='{sw}' stroke-linejoin='round'/>
      <g fill='black' stroke='black' stroke-width='{sw}' stroke-linejoin='round'>{bow_knock}</g>
    </mask>"""
    body = f"""<g transform='rotate({TILT} 50 58)'>
    <g clip-path='url(#{uid}-heart)'>
      <rect x='0' y='0' width='100' height='100' fill='{coat}' mask='url(#{uid}-m-coat)'/>
      <rect x='0' y='0' width='100' height='100' fill='{base}' mask='url(#{uid}-m-base)'/>
    </g>
    <g clip-path='url(#{uid}-heart)'>{paint_details}</g>
    <g fill='{bow}'>{bow_shape}</g></g>"""
    return defs, body

if __name__ == '__main__':
    import subprocess
    tiles = []
    cfg = [(CREAM, {}), ('#FFFFFF', {}), (CHOC, dict(coat=CREAM, shine=None)), (CHOC, {'one_color': '#FFFFFF'}), (CREAM, {'one_color': CHOC})]
    for i, (bg, kw) in enumerate(cfg):
        d, b = icon_group(f'i{i}', **kw)
        tiles.append(f"<g transform='translate({i*120},0)'><rect width='120' height='120' fill='{bg}'/><defs>{d}</defs><g transform='translate(10,10)'>{b}</g></g>")
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 120' width='1500' height='300'>{''.join(tiles)}</svg>"
    open('icon2_test.svg', 'w').write(svg)
    subprocess.run(['rsvg-convert', 'icon2_test.svg', '-o', 'icon2_test.png'], check=True)
