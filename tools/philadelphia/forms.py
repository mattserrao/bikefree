"""Forms for Philadelphia's kits, on top of Venice's and Monaco's: red brick, white marble steps, painted cornices, sash windows, letters. A front looks along -z and stands at z 0; y 0 is the pavement. Metres. [philadelphia, 30 Dec 2026]"""
import math
import numpy as np
from venice.forms import V, tint, rgb, head, outline, window, door, rail, dome
from paris.street_kit import write
MARBLE, MARBLE2, LIME, LIME2, SLATE, IRON, TIN, WOOD, WOOD2, GLASS, LIT, SNOW, RUST, DARK = '#e6e2d8', '#cfcabd', '#d6cdb8', '#bfb49c', '#4a4d52', '#2a2d2f', '#8e9496', '#7a5636', '#5a3f28', '#2c3840', '#ffc070', '#e9eef5', '#7a4630', '#191a1c'
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f
N8 = lambda v: np.array(v, float) / (np.linalg.norm(v) + 1e-9)
def slant(m, x0, x1, za, ya, zb, yb, col, thick=.05, **k):
    """a flat board from the near edge (za, ya) to the far edge (zb, yb), seen from above and below"""
    m.quad((x1, ya, za), (x0, ya, za), (x0, yb, zb), (x1, yb, zb), col, **k); m.quad((x0, ya - thick, za), (x1, ya - thick, za), (x1, yb - thick, zb), (x0, yb - thick, zb), tint(col, .9), **k); m.quad((x1, ya - thick, za), (x0, ya - thick, za), (x0, ya, za), (x1, ya, za), tint(col, .95), **k)
def cap(m, x, y, z, r, col, sy=1.0, up=(0, 1, 0), n=6):
    """the upper half of a round thing in a heap: 18 triangles"""
    a = np.arange(n) / n * 2 * math.pi + m.R.random() * 6; u = N8(up); s = N8(np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0))); t = np.cross(s, u); P, Q, c0, c1 = [np.array((x, y, z)) + u * r * sy], [u], rgb(tint(col, 1.08)), rgb(tint(col, .78)); C = [c0]
    for h, w in ((.62, .80), (-.05, 1.0)):
        for b in a: d = s * math.cos(b) * w + t * math.sin(b) * w; P.append(np.array((x, y, z)) + d * r + u * h * r * sy); Q.append(N8(d + u * max(.05, h))); C.append(c0 * .35 + rgb(col) * .65 if h > 0 else c1)
    I = [j for i in range(n) for j in (0, 1 + (i + 1) % n, 1 + i)] + [j for i in range(n) for j in (1 + i, 1 + (i + 1) % n, 1 + n + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i)]
    v = [np.dot(np.cross(P[I[1]] - P[0], P[I[2]] - P[0]), u)]; I = I if v[0] > 0 else [I[k + e] for k in range(0, len(I), 3) for e in (0, 2, 1)]; m.add(P, Q, np.array(C), I)
def bulb(m, x, y, z, far, shade=True, r=.055, wire=.35, col='#ffd9a0'):
    if shade: m.lathe(x, y + .04, z, [(.17, 0), (.05, .10), (.03, .15)], 5 if far else 9, '#3f5a4a', 0, .2)
    m.ball(x, y, z, r * (1.5 if far else 1), col, 4 if far else 7, 1.0)
    if wire and not far: m.rod((x, y + .15, z), (x, y + .15 + wire, z), .008, .008, 3, '#1c1c1c')
def sash(m, x, y, w, h, far, lit=0, z=0, head_=LIME, frame='#e4ddd0', snow=True, blind=True):
    """a sash window in a brick wall: a stone lintel and sill, two panes, a roller blind half down"""
    R = m.R.random(); c = tint(LIT, .8 + .25 * R) if lit else GLASS
    if far: m.F(x - w / 2, x + w / 2, y, y + h, z - .03, c, lit, 0 if lit else .45); m.F(x - w / 2 - .1, x + w / 2 + .1, y + h, y + h + .22, z - .03, head_); m.F(x - w / 2 - .08, x + w / 2 + .08, y - .12, y, z - .03, SNOW if snow else head_); return
    m.F(x - w / 2, x + w / 2, y, y + h, z - .02, c, lit, 0 if lit else .5)
    if blind and R < .75: b = h * (.25 + .4 * R); m.F(x - w / 2 + .03, x + w / 2 - .03, y + h - b, y + h, z - .03, '#c9b88e' if not lit else '#e8b468', lit * .8)
    f = .055; [m.box(x + s * (w / 2 - f / 2), y, z - .06, f, h, .06, frame) for s in (-1, 1)]; [m.box(x, y + q, z - .06, w, f, .06, frame) for q in (0, h * .5 - f / 2, h - f)]
    m.box(x, y + h, z - .05, w + .28, .24, .14, head_); m.box(x, y - .13, z - .08, w + .2, .13, .22, head_); snow and m.box(x, y, z - .1, w + .16, .045, .17, SNOW)
def cornice(m, W, H, far, col, z=0, big=.55):
    """the wooden cornice under a flat roof: a frieze, brackets, a crown that sticks out; snow on it"""
    m.box(0, H - .75, z - .06, W, .55, .16, col); m.box(0, H - .2, z - big / 2 + .05, W + .06, .24, big, tint(col, 1.08)); m.box(0, H + .04, z - big / 2 + .06, W + .06, .07, big + .1, SNOW)
    if far: return
    m.box(0, H - .80, z - .10, W, .08, .22, tint(col, 1.12)); n = max(3, round(W / .62))
    for i in range(n): x = -W / 2 + W * (i + .5) / n; m.box(x, H - .66, z - .2, .13, .46, .30, tint(col, .92)); i < n - 1 and m.F(x + .14, x + .48, H - .58, H - .30, z - .145, tint(col, .82))
def steps(m, x, w, n, far, col=MARBLE, z=0, rise=.18, run=.27, snow=True):
    """white marble steps before a door"""
    for i in range(n): d = run * (n - i); m.box(x, i * rise, z - d / 2, w, rise, d, tint(col, 1 - .03 * (i % 2))); snow and i < n - 1 and m.box(x - w * .36, (i + 1) * rise, z - d + run * .5, w * .22, .02, run * .7, SNOW)
def aerial(m, x, y, z, far, h=2.0):
    """a television aerial of the seventies"""
    m.rod((x, y, z), (x, y + h, z), .02, .015, 3, '#8a8d8f'); far or [m.rod((x - w, y + h - .1 - .16 * i, z + (i - 2) * .05), (x + w, y + h - .1 - .16 * i, z + (i - 2) * .05), .009, .009, 3, '#9a9da0') for i, w in enumerate((.30, .38, .46, .54, .62))]
def chimney(m, x, z, y, far, h=1.3): m.paint(lambda: m.box(x, y - .4, z, .62, h + .4, .9, '#ffffff')); m.box(x, y + h, z, .74, .12, 1.02, LIME2); m.box(x, y + h + .12, z, .70, .05, .98, SNOW); far or [m.lathe(x, y + h + .12, z + e, [(.11, 0), (.10, .34), (.12, .38)], 6, '#a8603e') for e in (-.22, .22)]
