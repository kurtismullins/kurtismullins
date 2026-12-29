"""Draw the profile banner (light and dark) as plain SVG with outlined text."""
import random, sys
from fontTools.ttLib import TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
W, H = 1200, 420
fonts = {f['name'].getDebugName(4): f for f in TTCollection('/System/Library/Fonts/Supplemental/Charter.ttc').fonts}
def text(s, font, size, x, y, fill, track=0):
    f = fonts[font]; gs = f.getGlyphSet(); cmap = f.getBestCmap(); k = size / f['head'].unitsPerEm; out = []
    for ch in s:
        g = gs[cmap[ord(ch)]]; p = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        g.draw(TransformPen(p, (k, 0, 0, -k, x, y))); out.append(p.getCommands()); x += g.width * k + track
    return f'<path fill="{fill}" d="{"".join(out)}"/>', x
def ridge(seed, base, amp, step=60):
    r = random.Random(seed); xs = range(-step, W + 2 * step, step); pts = [(x, base + r.uniform(-amp, amp)) for x in xs]
    d = f'M{pts[0][0]} {H}L{pts[0][0]} {pts[0][1]:.1f}'
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        m = (x0 + x1) / 2; d += f'C{m} {y0:.1f} {m} {y1:.1f} {x1} {y1:.1f}'
    def y_at(x):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0); t = t * t * (3 - 2 * t); return y0 + (y1 - y0) * t
    return d + f'L{W+step} {H}Z', y_at
def pine(x, y, h):
    d = ''
    for top, bot, w in ((0, .42, .17), (.22, .68, .25), (.46, 1.0, .33)):
        d += f'M{x:.1f} {y-h*(1-top):.1f}L{x+h*w:.1f} {y-h*(1-bot):.1f}L{x-h*w:.1f} {y-h*(1-bot):.1f}Z'
    return d + f'M{x-h*.03:.1f} {y-h*.1:.1f}h{h*.06:.1f}v{h*.14:.1f}h{-h*.06:.1f}Z'
def trees(seed, y_at, lo, hi, gap, skip=()):
    r = random.Random(seed); x = -10; d = ''
    while x < W + 20:
        if not any(a < x < b for a, b in skip): d += pine(x, y_at(max(0, min(W, x))) + 4, r.uniform(lo, hi))
        x += r.uniform(*gap)
    return d
def banner(c):
    far, _ = ridge(3, 292, 20, 150); mid, ym = ridge(8, 326, 14, 120); near, yn = ridge(5, 376, 8, 200)
    cx = 905; cy = yn(cx) + 6
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img"><title>Kurtis Mullins</title>',
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{c["sky"]}"/>']
    if c['stars']:
        r = random.Random(4)
        o += [f'<circle cx="{r.uniform(860,1185):.0f}" cy="{r.uniform(20,250):.0f}" r="{r.uniform(1,2.2):.1f}" fill="{c["ink"]}" opacity="{r.uniform(.3,.8):.2f}"/>' for _ in range(30)]
    o.append(f'<circle cx="1010" cy="{c["orb_y"]}" r="{c["orb_r"]}" fill="{c["orb"]}"/>')
    o.append(f'<path fill="{c["far"]}" d="{far}"/><path fill="{c["mid"]}" d="{mid}{trees(2, ym, 26, 48, (13, 30))}"/>')
    o.append(f'<path fill="{c["near"]}" d="{near}{trees(6, yn, 58, 104, (30, 62), ((820, 990),))}"/>')
    # cabin
    o.append(f'<path fill="{c["cabin"]}" d="M{cx-42} {cy}v-36h84v36Z"/><path fill="{c["roof"]}" d="M{cx-54} {cy-33}L{cx} {cy-70}L{cx+54} {cy-33}ZM{cx+20} {cy-76}h11v24h-11Z"/>')
    o.append(f'<path fill="{c["window"]}" d="M{cx-28} {cy-27}h18v15h-18ZM{cx+12} {cy-27}h16v27h-16Z"/>')
    t, _ = text('Kurtis Mullins', 'Charter Bold', 92, 64, 140, c['ink'], -1); o.append(t)
    t, _ = text('Backend engineer and lifelong tinkerer in Maine', 'Charter Roman', 36, 68, 200, c['soft']); o.append(t)
    o.append(f'<path fill="{c["accent"]}" d="M68 226h72v4h-72Z"/></g></svg>'); return ''.join(o)
light = dict(sky='#f1dfc0', ink='#2a251e', soft='#5c5040', accent='#8a4726', stars=False, orb='#d9824a', orb_y=112, orb_r=46,
             far='#dcc39a', mid='#a5a47f', near='#4c5a45', cabin='#8a4726', roof='#3a3128', window='#f6d79a')
dark = dict(sky='#1e2740', ink='#e9e1d2', soft='#c3bba9', accent='#d59263', stars=True, orb='#efe4cc', orb_y=96, orb_r=32,
            far='#2f3c5a', mid='#26364a', near='#142028', cabin='#7a4630', roof='#0c1216', window='#f5c46b')
for n, c in (('light', light), ('dark', dark)): open(f'banner-{n}.svg', 'w').write(banner(c))
