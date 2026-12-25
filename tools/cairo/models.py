"""[cairo, 25 Dec 2026] The registry of Cairo's models and the forms they share. A thing: name, how far off it is drawn (from 1,600 m on it never fades), its lamp [reach, colour, power, height]. Fronts look along −z, y 0 is the ground, metres. Built on tools/venice/forms.py's V."""
import json, math, os
import numpy as np
from venice.forms import V, head, outline
from pittsburgh_kit import rgb
from paris.street_kit import tint
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
THINGS, REACH, GLOW, FOOT, SIZE, KIT = {}, {}, {}, {}, {}, {}
WHITE, LIME, LIME2, SAND, WARM, WOOD, WOOD2, DARK, LIT, BRASS, GOLD, LEAD, MUD, MUD2, REED = '#ffffff', '#e6d3ae', '#d2b98e', '#dcc196', '#c99a66', '#6b4428', '#4a2f1e', '#241c18', '#ffb45a', '#c98f3a', '#e8b63c', '#a9aca6', '#a9805a', '#93694a', '#b59a5e'
GLASS4 = ['#ff9a3a', '#e0483a', '#3aa0c8', '#5ab86a', '#f0c040']


def thing(name, kit, W=0, D=0, reach=300, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot; KIT[name] = kit
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f
def fire(m, x, y, z, r, h, far, k=1.0):
    """flames: a few tongues, each bright at the root"""
    n = 3 if far else 8
    for i in range(n): a = i * 2.4; q = .55 * r * (i > 0); u = 1 - .085 * i + .10 * (i % 2); m.lathe(x + q * math.cos(a), y, z + q * math.sin(a), [(r * .42, 0, '#fff0b8'), (r * .46, h * .16 * u, '#ffd070'), (r * .30, h * .42 * u, '#ff9a34'), (r * .12, h * .72 * u, '#f8701e'), (.01, h * u, '#e04a14')], 5 if far else 7, '#ffb04a', k)
def lantern(m, x, y, z, k, far, col=None, i=0):
    """a pierced brass lantern, its glass coloured: y is its hook"""
    c = col or GLASS4[i % 5]; s = 5 if far else 8
    if far: m.lathe(x, y - .62 * k, z, [(.05 * k, 0), (.20 * k, .12 * k), (.20 * k, .36 * k), (.02 * k, .60 * k)], s, c, .95); return
    m.lathe(x, y - .70 * k, z, [(.02 * k, 0), (.09 * k, .07 * k), (.20 * k, .13 * k)], s, BRASS, .15, .5); m.lathe(x, y - .57 * k, z, [(.19 * k, 0), (.225 * k, .10 * k), (.19 * k, .27 * k)], s, c, .95); m.lathe(x, y - .30 * k, z, [(.21 * k, 0), (.10 * k, .13 * k), (.03 * k, .20 * k), (.012 * k, .30 * k)], s, BRASS, .15, .5)
    for j in range(4): a = j * 1.5708 + .39; m.rod((x + .215 * k * math.cos(a), y - .58 * k, z + .215 * k * math.sin(a)), (x + .205 * k * math.cos(a), y - .29 * k, z + .205 * k * math.sin(a)), .012 * k, .012 * k, 3, WOOD2)
def cloth(m, P, n, k, cols, sag=.3, glow=0):
    """a cloth between four corners (a b along the front, d c along the back), sagging, in stripes from front to back"""
    a, b, c, d = (np.array(p, float) for p in P); at = lambda u, v: a * (1 - u) * (1 - v) + b * u * (1 - v) + c * u * v + d * (1 - u) * v - np.array((0, sag * 4 * v * (1 - v) * (.6 + .4 * 4 * u * (1 - u)), 0))
    for i in range(n):
        for j in range(k): m.quad(at(i / n, j / k), at((i + 1) / n, j / k), at((i + 1) / n, (j + 1) / k), at(i / n, (j + 1) / k), cols[i % len(cols)], glow, both=True)


# ---- Arabic, letter by letter from the font's own outlines: shaped (joined, right to left) by HarfBuzz, then cut into triangles
FONT = os.environ.get('CAIRO_FONT', os.path.expanduser('~/work/cairo/Cairo_700Bold.ttf'))      # (the open Cairo font, OFL; only needed to build the models)
def shaped(text):
    """polygons of a word one unit high, middle at 0"""
    import uharfbuzz as hb
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.ttLib import TTFont
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    T = TTFont(FONT); gs = T.getGlyphSet(); order = T.getGlyphOrder(); u = T['head'].unitsPerEm; b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); assert not any('\u0600' <= ch <= '\u06ff' for ch in text) or b.direction == 'rtl'; f = hb.Font(hb.Face(hb.Blob.from_file_path(FONT))); hb.shape(f, b, {}); x = 0; G = None
    for g, p in zip(b.glyph_infos, b.glyph_positions):
        assert g.codepoint, f'no letter for {text}'; pen = DecomposingRecordingPen(gs); gs[order[g.codepoint]].draw(pen); R, c = [], []
        for op, a in pen.value:
            if op == 'moveTo': c = [a[0]]
            elif op == 'lineTo': c.append(a[0])
            elif op == 'qCurveTo':
                pts = list(a); q0 = c[-1]
                for i in range(len(pts) - 1):
                    q1 = pts[i]; q2 = pts[-1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
                    for t in (.34, .67, 1): c.append(((1 - t) ** 2 * q0[0] + 2 * t * (1 - t) * q1[0] + t * t * q2[0], (1 - t) ** 2 * q0[1] + 2 * t * (1 - t) * q1[1] + t * t * q2[1]))
                    q0 = q2
            elif op == 'curveTo':
                q0, (q1, q2, q3) = c[-1], a
                for t in (.25, .5, .75, 1): c.append(tuple((1 - t) ** 3 * q0[i] + 3 * t * (1 - t) ** 2 * q1[i] + 3 * t * t * (1 - t) * q2[i] + t ** 3 * q3[i] for i in (0, 1)))
            elif op in ('closePath', 'endPath') and len(c) > 2: R.append(c); c = []
        for r in R:
            q = Polygon([(x + p.x_offset + a, p.y_offset + b_) for a, b_ in r]).buffer(0); sg = sum(a[0] * b_[1] - b_[0] * a[1] for a, b_ in zip(r, r[1:] + r[:1])); r_ = q; G = r_ if G is None else (G.union(r_) if sg < 0 else G.difference(r_))
        x += p.x_advance
    x0, y0, x1, y1 = G.bounds; from shapely.affinity import affine_transform; s = 1 / (y1 - y0); return affine_transform(G.simplify(u * .006), [s, 0, 0, s, -(x0 + x1) / 2 * s, -(y0 + y1) / 2 * s])
_W = {}
def write(m, text, x, y, z, h, col, glow=0, wmax=None):
    """a word on a board that looks along −z: read from the front, its first letter at the reader's right"""
    import mapbox_earcut as ec
    G = _W.setdefault(text, None) or _W.__setitem__(text, shaped(text)) or _W[text]; x0, _, x1, _ = G.bounds; k = min(h, wmax / (x1 - x0)) if wmax else h
    for g in getattr(G, 'geoms', [G]):
        rings = [np.array(r.coords)[:-1] for r in (g.exterior, *g.interiors)]; P = np.concatenate(rings); T = ec.triangulate_float64(P, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3); Q = np.c_[x - P[:, 0] * k, y + P[:, 1] * k, np.full(len(P), z)]      # (seen from −z, +x lies at the left)
        a = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])[:, 2]; T = np.where(a[:, None] < 0, T, T[:, ::-1]); m.add(Q, [(0, 0, -1)] * len(Q), rgb(col), T.ravel().tolist(), glow)
def board(m, text, x, y, z, w, h, far, back='#2f5a4a', ink='#f6e6b8', glow=.35):
    """a painted shop board: an Arabic word in a frame"""
    m.box(x, y - h / 2, z, w, h, .08, WOOD2); m.F(x - w / 2 + .06, x + w / 2 - .06, y - h / 2 + .06, y + h / 2 - .06, z - .05, back, glow * .5)
    if not far: write(m, text, x, y, z - .062, h * .56, ink, glow, w * .82)
    else: m.F(x - w * .3, x + w * .3, y - h * .16, y + h * .16, z - .06, ink, glow * .6)
def awning(m, x, y, z, w, deep, drop, cols, far): n = max(3, round(w / .5)) if not far else 4; [m.quad((x + w / 2 - w * i / n, y, z), (x + w / 2 - w * (i + 1) / n, y, z), (x + w / 2 - w * (i + 1) / n, y - drop, z - deep), (x + w / 2 - w * i / n, y - drop, z - deep), cols[i % len(cols)], both=True) for i in range(n)]
def load():
    from . import town_kit, river_kit, desert_kit, giza_kit
    return THINGS
if os.environ.get('CAIRO_NOLOAD') != '1':
    try: load()
    except ModuleNotFoundError as e: print('  (not yet:', e, ')')
