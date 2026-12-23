"""The next regions' houses, third batch: Rio, the Serra Catarinense, the Yorkshire Dales, the Lake District, the Highlands, London. [new regions, 22 Dec 2026]
    python3 tools/blender/homes/homes_new3.py [set …]      → models/homes/homes-<set>.json
From general knowledge of how these places are built, not from a survey."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from homelib import *
from homelib import T
from homes_new import less, dark, posts_gate, gwin, tank, drystone, bellg
TILE, TIN, SLT = '#a5694a', '#9aa0a1', '#55595f'
KEYS = ('rj', 'sc', 'ds', 'lk', 'hl', 'ln')
n3 = lambda m, a, b, c: (a, b, c)[m.l]
KIND.setdefault('cal', (W_, IR, 1, None))
def shift(m, dx=0, dy=0, dz=0): return moved(m, lambda q: (q[0] + dx, q[1] + dy, q[2] + dz), lambda n: n)
def pots(m, x, y, z, n=2, col='#b8765a', s=.42): m.l < 2 and [m.bar((x + (i - (n - 1) / 2) * s, y, z), (x + (i - (n - 1) / 2) * s, y, z + .42), .13, col, 7 if m.l == 0 else 5, .1) for i in range(n)]
def stack(m, x, y, z0, z1, w=.9, d=.6, kind='stone', n=2, cap='#8a8478'):
    """a chimney stack on the gable, its cap and pots"""
    c, mat, paint, _ = KIND[kind]; m.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1, c, mat, paint=paint, skip='u'); m.box(x - w / 2 - .07, x + w / 2 + .07, y - d / 2 - .07, y + d / 2 + .07, z1, z1 + .12, cap, GR); pots(m, x, y, z1 + .12, n)
def ends(W, D, H, h, y=0, kind='stone', up=1.1, d=.9, which=(-1, 1)):
    """a stack on each gable end of a roof whose ridge runs along x"""
    return lambda m: [stack(m, s * (W / 2 - .42), y - D / 2, H + h - .7, H + h + up, .7, d, kind) for s in which]

def fieldwall(m, cols, h=1.05, dp=.5, cope=True, moss=None):
    """3 m of dry stone wall, stone by stone: courses that thin as they rise, a batter, copes on edge"""
    R = m.r; J = n3(m, 5, 3, 1); z = -.3; H = [.30, .27, .24, .20, .18] if J == 5 else [.5, .42, .35] if J == 3 else [1.35]; k = (h + .3) / sum(H)
    for j, q in enumerate(H):
        q *= k; w = dp / 2 * (1.12 - .24 * j / max(1, J)); x = -1.5
        while x < 1.49:
            a = min(1.5, x + (R.uniform(.2, .48) if J == 5 else R.uniform(.5, .9) if J == 3 else 3)); a = 1.5 if 1.5 - a < .1 else a; g = R.uniform(-.02, .03); m.box(x, a - (.012 if m.l == 0 else 0), -w - g, w + g, z, z + q * (R.uniform(.94, 1.03) if j < J - 1 else R.uniform(.9, 1.1)), R.choice(cols), GR, skip='u'); x = a
        z += q
    N = n3(m, 17, 7, 0) if cope else 0
    for i in range(N): a, b = -1.5 + 3 * i / N, -1.5 + 3 * (i + 1) / N; t = R.uniform(-.03, .03); m.box(a + .01, b - .01, -dp * .42 + t, dp * .42 + t, h - .03, h + R.uniform(.16, .26), R.choice(cols), GR, skip='u')
    m.l == 2 and cope and m.box(-1.5, 1.5, -dp * .4, dp * .4, h, h + .2, cols[1], GR, skip='u'); moss and m.leaves(60, lambda R: (R.uniform(-1.5, 1.5), R.gauss(.05, .15), h + .15 + abs(R.gauss(0, .06))), moss, .07, (0, .4, 1), .5)
DALE, LAKE, TORR = ('#a39b88', '#b0a894', '#958d7b', '#8a8373', '#a8a498'), ('#6b7276', '#7a8185', '#5f666b', '#7f8478', '#6f7468'), ('#8f7a70', '#9a857a', '#7f7069', '#8a8580', '#75706a')
def bellcote(m, x, H, col, w=1.5, h=2.0, mat=BL):
    """a small stone bell gable on the front's peak, its arch open, a little pitched cap"""
    m.box(x - w / 2, x + w / 2, -.55, 0, H, H + h, col, mat); m.face([(x - w / 2 - .1, .06, H + h), (x + w / 2 + .1, .06, H + h), (x, .06, H + h + .7)], (0, 1, 0), col, mat); m.face([(x - w / 2 - .1, -.61, H + h), (x + w / 2 + .1, -.61, H + h), (x, -.61, H + h + .7)], (0, -1, 0), col, mat); [m.face([(x + s * (w / 2 + .1), .06, H + h), (x + s * (w / 2 + .1), -.61, H + h), (x, -.61, H + h + .7), (x, .06, H + h + .7)], (s, 0, 1), '#5a656a', SL) for s in (-1, 1)]; n = 6 if m.l == 0 else 3; a = w * .24
    for y, s in ((.01, 1), (-.56, -1)): m.face([(x - a, y, H + .6), (x + a, y, H + .6)] + [(x + a * math.cos(math.pi * i / n), y, H + 1.3 + a * math.sin(math.pi * i / n)) for i in range(n + 1)], (0, s, 0), '#1e1c1a')
    m.l < 2 and m.ball((x, .02, H + 1.25), .2, '#8a6f42', 1.15, 7, 4, gloss=.4)

# ---------------------------------------------------------------------------------------------- Rio de Janeiro
region('rj', 'rio', native=['rio'], walls=['#f2ece0', '#e8dcc4', '#d8e0dc', '#f0d8b8', '#e8c8b0', '#c8d4d8', '#f4f0e8', '#e0d0a8'], trims=[['#4a3a2e', '#a8553c'], ['#e8e4da', '#a8553c'], ['#3a4a52', '#8a4a38'], ['#5a6a5a', '#a8553c']], farm=['fm_platanos', 'fm_bambu', 'fm_agrumi'], wear=.2, under={'color': '#b0694a', 'surface': 10})
RJ = dict(wall='cal', roof_='flat', ws='case', sur='#e8e4da', trim=W_, tp=2, door='panel', dc=W_, base=.3, bk='#a8a094', par=.8, ww=1.5, wh=1.4)
def verandas(W, D, n, fh=3.0, bays=3, first=1, ground='#5a5048', glass='#3f5a62'):
    """a beachfront block: long balconies floor by floor, glass rails or painted ones, the dark rooms behind, a marble foot"""
    def f(m):
        b = (W - .8) / bays
        for i in range(first, n):
            z = i * fh; m.box(-W / 2 + .2, W / 2 - .2, -.02, 1.35, z - .16, z, '#efebe2', GR)
            for k in range(bays):
                x = -W / 2 + .4 + b * (k + .5); m.box(x - b * .44, x + b * .44, 1.24, 1.3, z, z + 1.0, W_ if (k + i) % 2 else glass, IR, paint=1 if (k + i) % 2 else 0, gloss=0 if (k + i) % 2 else .8)
            if m.l == 0: [m.box(-W / 2 + .4 + b * k - .07, -W / 2 + .4 + b * k + .07, 0, 1.3, z, z + fh - .16, '#efebe2', GR) for k in range(bays + 1)]
        m.box(-W / 2 - .02, W / 2 + .02, 0, .08, .3, fh - .3, ground, GR, skip='b'); m.box(-1.5, 1.5, .08, .12, .1, 2.6, '#22282c', IR, gloss=.9); m.box(-2.2, 2.2, 0, 1.8, fh - .35, fh - .15, '#efebe2', GR)
        m.box(-W * .2, W * .22, -D * .7, -D * .35, n * fh, n * fh + 3.2, W_, IR, paint=1, skip='u'); tank(m, W * .3, -D * .5, n * fh + .05, .7, 2.0)
    return f
def block(name, W, D, n, bays, cls='row', rare=.05, **kw):
    fh = 3.0
    def f(m):
        B = (-W / 2, W / 2, -D, 0); win_ = [O(-W / 2 + .4 + (W - .8) / bays * (k + .5), i * fh + .1, (W - .8) / bays * .72, 2.3, d=.15) for i in range(1, n) for k in range(bays)]; sd = [O(x, i * fh + 1.0, 1.0, 1.2, d=.1) for i in range(1, n) for x in ((-D * .25, D * .22) if m.l == 0 else (D * .22,))] if m.l < 2 else []
        vol(m, B, n * fh, 'cal', {'f': win_ if m.l < 2 else []}, base=.3, bk='#6a6258'); flat(m, B, n * fh, .9, kind='cal')
        for o in win_: m.face([(o.x0, -.14 if m.l < 2 else .01, o.z), (o.x1, -.14 if m.l < 2 else .01, o.z), (o.x1, -.14 if m.l < 2 else .01, o.z1), (o.x0, -.14 if m.l < 2 else .01, o.z1)], (0, 1, 0), GLASS, IR, 0, 1, .7 if m.r.random() < .12 else 0); m.l == 0 and m.box(o.x - .04, o.x + .04, -.13, -.08, o.z, o.z1, '#d8d8d2', IR, skip='b')
        for k in 'lr':
            with side(m, B, k): [m.face([(o.x0, .02, o.z), (o.x1, .02, o.z), (o.x1, .02, o.z1), (o.x0, .02, o.z1)], (0, 1, 0), GLASS, IR, 0, 1) for o in sd]
        verandas(W, D, n, fh, bays, **kw)(m)
    kit('rj', W, D + 1.4, n * fh + 3.6, n, cls, rare=rare)(nm(f, f'rj_{name}'))
def nm(f, n): f.__name__ = n; return f
block('orla', 15, 16, 11, 3); block('orla2', 12, 15, 9, 2); block('orla3', 19, 16, 12, 4, rare=.2)
@model('rj', 'deco', 'row', 13, 13, 17.5, 5)
def _(m):
    """the thirties: a rounded corner bay, bands of ribs, small round windows by the door"""
    house(m, 13, 12.2, y=-.8, floors=5, fh=3.1, win_=[1, 2, 2, 2, 2], side_win=1, back_win=1, **RJ); n = n3(m, 10, 6, 3); r = 1.9
    for i in range(1, 5):
        z = i * 3.1; P = [(r * math.cos(math.pi * k / n), -.8 + .8 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for (a, b), (c, d) in zip(P, P[1:]): m.face([(a, b, z - .15), (c, d, z - .15), (c, d, z + .95), (a, b, z + .95)], (a + c, b + d + 1.6, 0), W_, IR, 1); m.face([(0, -.8, z), (a, b, z), (c, d, z)], Z, '#c8c0b2', GR); m.face([(0, -.8, z - .15), (a, b, z - .15), (c, d, z - .15)], (0, 0, -1), '#c8c0b2', GR)
        m.l < 2 and [m.box(s * 4.6 - 1.7, s * 4.6 + 1.7, -.8, -.7, z + q, z + q + .07, '#e8e4da', GR, skip='b') for s in (-1, 1) for q in (-.35, -.2, -.05)]
    m.box(-2.4, 2.4, -.8, .3, 2.7, 2.9, '#e8e4da', GR); m.box(-1.6, 1.6, -.95, -.55, 15.5, 17.1, W_, IR, paint=1)
@model('rj', 'casarao', 'house', 13, 12, 9.4, 2)
def _(m):
    """a villa up in the gardens of Horto: two floors, a tiled hip roof, a deep arcaded porch, blue shutters"""
    house(m, 12, 9, y=-2.4, floors=2, fh=3.3, win_=[2, 4], roof_='hip', rk='tile', pitch=.45, out=.7, extras=('band',), **less(RJ, 'roof_', 'ws') | {'ws': 'plainsh', 'ww': 1.1}); m.box(-5.6, 5.6, -2.4, 0, 3.1, 3.35, '#e8e4da', GR); rail(m, -5.5, 5.5, -.1, 3.35, .85, '#f2efe6', .2 if m.l == 0 else .5); [m.bar((x, -.25, .2), (x, -.25, 3.1), .2, '#f2efe6', n3(m, 10, 7, 4), mat=GR) for x in (-5.3, -1.8, 1.8, 5.3)]; m.box(-5.7, 5.7, -2.4, .1, -.4, .2, '#b0a490', GR, skip='u')
def bricks(m, x, y, W, D, z, H, paint=None, wins=1, seed=0):
    k = 'hollow' if paint is None else ('#ffffff', IR, 1, None) if paint == 1 else (paint, IR, 0, None); B = (x - W / 2, x + W / 2, y - D, y); o = [O(-W / 2 + W * (i + .5) / wins + (.0 if wins > 1 else .5), z + .95, .95, 1.0, d=.12) for i in range(wins)]; vol(m, B, z + H, k, {'f': o}, base=0, z0=z - (1.2 if z == 0 else 0)); m.box(B[0] - .1, B[1] + .1, B[2] - .1, B[3] + .25, z + H, z + H + .16, CONC, GR)
    with side(m, B, 'f'):
        for q in o: win(m, q, '#d8d8d2', 0, 1, 2)
        m.l < 2 and [m.box(s * (W / 2 - .12) - .12, s * (W / 2 - .12) + .12, 0, .03, z, z + H, CONC, GR, skip='b') for s in (-1, 1)]
@model('rj', 'morro', 'house', 9, 9, 9.6, 3)
def _(m):
    """a hillside house built up floor by floor: hollow brick, one storey painted, an outside stair, rods left for the next one, a blue tank"""
    bricks(m, 0, -1.4, 7, 7, 0, 2.8, 1, 2); bricks(m, .3, -1.0, 6.6, 7, 2.96, 2.7, None, 2); bricks(m, -1, -2.4, 4.4, 5.4, 5.82, 2.5, None, 1); m.box(-.4, .55, -1.38, -1.3, .05, 2.1, '#3a5a7a', IR); n = n3(m, 10, 6, 3); [m.box(3.5, 4.4, -1.6 - 5.0 * i / n - 5.0 / n, -1.6 - 5.0 * i / n, -.4, 2.96 * (i + 1) / n, CONC, GR, skip='u') for i in range(n)]
    m.l < 2 and [m.bar((x, y, 5.9), (x, y, 6.9), .025, '#7a4a34', 4) for x in (1.8, 3.3) for y in (-1.3, -7.5)]; k = n3(m, 12, 8, 5); m.bar((2.5, -4, 5.82), (2.5, -4, 6.9), .62, '#3f78a8', k, .72, caps=True); m.bar((2.5, -4, 6.9), (2.5, -4, 7.1), .76, '#356a96', k, .3)
@model('rj', 'morro2', 'row', 6, 8, 6.4, 2)
def _(m): bricks(m, 0, -.6, 5.9, 7, 0, 2.9, 1, 1); bricks(m, 0, -.5, 5.9, 7, 3.06, 2.7, 1 if m.r.random() < .5 else None, 2); m.box(-2.4, -1.4, -.58, -.5, .05, 2.2, '#7a3a2a', IR); m.box(1.0, 2.6, -5, -3.4, 5.9, 6.3, '#3f78a8', IR)
@model('rj', 'boteco', 'centre', 9, 11, 8.6, 2)
def _(m):
    """the corner bar: tiled to the sill, three tall doors open to the pavement, an awning, tin tables"""
    house(m, 9, 9, y=-2, floors=2, fh=3.6, win_=[0, 3], roof_='gable', rk='tile', pitch=.4, out=.3, ws='plainsh', **{**less(RJ, 'roof_', 'ws'), 'ww': 1.1}); 
    for x in (-2.9, 0, 2.9): m.box(x - .95, x + .95, -1.99, -1.94, .1, 2.8, '#2a2420', IR, glow=.05)
    [m.box(a, b, -1.99, -1.93, .1, 1.1, '#e8ecea', GR, skip='b') for a, b in ((-4.5, -3.9), (-1.9, -1.0), (1.0, 1.9), (3.9, 4.5))]
    with shift(m, 0, -2): T.awning(m, -4.2, 4.2, 3.2, 1.6, .4)
    if m.l < 2: [(m.bar((x, y, 0), (x, y, .7), .03, '#c8a02a', 4), m.box(x - .35, x + .35, y - .35, y + .35, .7, .74, '#d9b52a', IR), [m.box(x + s * .62 - .18, x + s * .62 + .18, y - .18, y + .18, .4, .45, '#d9b52a', IR) for s in (-1, 1)]) for x, y in ((-2.8, -.9), (0, -.5), (2.8, -.9))]
@model('rj', 'igreja', 'centre', 11, 20, 18)
def _(m): church(m, 11, 20, 'cal', 'tile', tower='side', th=15, sur='#b8a890', dc='#3a5a4a', pitch=.5)
@model('rj', 'mercado', 'centre', 18, 12, 6)
def _(m): house(m, 18, 11, y=-1, win_=0, H=4.6, extras=('shop', 'awning'), side_win=1, **{**RJ, 'par': 1.2})
reg('rj', 'garagem', 'out', 6, 6, H=2.8, win_=0, side_win=0, back_win=0, dw=3.2, door='board', role='garage', _d=less(RJ, 'door'))
exec(posts_gate('rj', '#e8e4da', 'IR', 2.0, '#3a3e40'))
@model('rj', 'muro', 'yard', 3, .4, 2.2, role='wall')
def _(m): m.box(-1.5, 1.5, -.12, .12, -.4, 1.7, W_, IR, paint=1, skip='u'); m.box(-1.5, 1.5, -.16, .16, 1.7, 1.78, '#c8c0b2', GR); m.leaves(170, lambda R: (R.uniform(-1.5, 1.5), .14 + abs(R.gauss(0, .1)), R.uniform(1.0, 2.05)), ('#4a7a32', '#5a8a3a', '#d8488a', '#c23a7a', '#3f6a2a'), .1, (0, .8, .5), .6)
@model('rj', 'grade', 'yard', 3, .3, 2.0, role='fence')
def _(m): m.box(-1.5, 1.5, -.14, .14, -.4, .5, '#c8c0b2', GR, skip='u'); N = n3(m, 20, 10, 4); [m.bar((-1.45 + 2.9 * i / N, 0, .5), (-1.45 + 2.9 * i / N, 0, 1.95), .018, '#2f3638', 4) for i in range(N + 1)]; [m.box(-1.5, 1.5, -.025, .025, z, z + .05, '#2f3638', IR) for z in (.62, 1.75)]

# ---------------------------------------------------------------------------------------------- Santa Catarina (Lauro Müller, the Serra do Rio do Rastro)
region('sc', 'santacatarina', native=['rastro'], walls=['#c8a878', '#e8dcc0', '#7aa0a8', '#d8b070', '#b8c8a8', '#c87a5a', '#e8e4d8', '#a88a6a'], trims=[['#f0ece0', '#a8553c'], ['#4a3424', '#8a4a38'], ['#3a5a4a', '#a8553c'], ['#7a2a20', '#7a7268']], farm=['fm_mais', 'fm_vigna', 'fm_corral', 'fm_staccionata', 'fm_rotoballe'], wear=.3)
SC = dict(wall='board', rk='tile', rc='#a8553c', ws='plainsh', trim=W_, tp=2, door='board', dc=W_, base=.6, bk='#8a7f74', pitch=.75, out=.6, gab=.45, ww=.95, wh=1.25, sur='#e8e0cc')
reg('sc', 'colono', 'house', 11, 8, win_=2, H=3.1, extras=('veranda',), _d=SC)
@model('sc', 'sobrado', 'house', 11, 9, 11, 2)
def _(m):
    """an immigrant farmer's house: stone cellar, boards above, a steep tiled roof with rooms in it, a gallery"""
    house(m, 10, 8, y=-1.3, floors=2, fh=3.0, ground='rubble', win_=[1, 3], dx=2.8, extras=('wbalcony',), **{**SC, 'pitch': .95}); [(vol(m, (x - .8, x + .8, -4.6, -2.2), 8.0, 'board', {}, h=.7, axis='y', base=0, z0=6.4, rk='tile', rc='#a8553c', out=.2, gab=.2), gwin(m, 7.0, -2.2, .8, .85, x)) for x in ((-2.4, 2.4) if m.l < 2 else ())]
@model('sc', 'enxaimel', 'house', 11, 9, 9.8, 2)
def _(m):
    """the half-timbered house: dark posts and braces with brick laid between, white windows, a porch"""
    house(m, 10, 8, y=-.8, floors=2, fh=2.8, wall='brick', win_=[2, 3], dx=0, **{**less(SC, 'wall'), 'pitch': 1.0}); W, H = 10, 5.6; c = '#3f2c1e'
    for k in 'fblr':
        w = W if k in 'fb' else 8
        with side(m, (-5, 5, -8.8, -.8), k):
            if m.l == 2: [m.box(-w / 2, w / 2, 0, .05, z - .1, z + .1, c, WD, skip='b') for z in (2.8, 5.5)]; continue
            [m.box(-w / 2, w / 2, 0, .05, z - .1, z + .1, c, WD, skip='b') for z in (.7, 2.8, 5.5)]; N = 4 if w > 9 else 3; [m.box(-w / 2 + w * i / N - .1, -w / 2 + w * i / N + .1, 0, .055, .6, H, c, WD, skip='b') for i in range(N + 1)]
            for s in (-1, 1):
                for z in (.8, 2.9): a, b = s * (w / 2 - .1), s * (w / 2 - w / N + .1); m.face([(a - .1, .06, z), (a + .1, .06, z), (b + .1, .06, z + 1.85), (b - .1, .06, z + 1.85)], (0, 1, 0), c, WD)
@model('sc', 'pedra', 'house', 10, 8, 8.6, 2)
def _(m): house(m, 9, 7, y=-1, floors=2, fh=2.8, wall='rubble', win_=[2, 3], extras=('quoins',), **{**less(SC, 'wall'), 'sur': '#a89c8a', 'pitch': .7})      # the stone house of the Italian valleys
reg('sc', 'mineiro', 'row', 7, 9, win_=1, dx=-1.7, H=3.0, extras=('porch',), _d={**SC, 'pitch': .6, 'wall': 'cal'})      # the coal company's rows in Lauro Müller
reg('sc', 'moderna', 'house', 11, 10, win_=2, H=3.0, hip=3, _d={**SC, 'wall': 'cal', 'pitch': .4, 'ws': 'case', 'door': 'panel'})
@model('sc', 'galpao', 'out', 10, 9, 7, role='shed')
def _(m): barn(m, 10, 9, 3.6, 'wood', 'tile', '#a8553c', pitch=.7)
reg('sc', 'paiol', 'out', 5, 4, H=2.4, win_=0, side_win=0, back_win=0, role='woodshed', _d={**SC, 'wall': 'wood'})
@model('sc', 'igreja', 'centre', 10, 19, 21)
def _(m): church(m, 10, 19, 'brick', 'tile', rc='#a8553c', tower='front', th=14, spire=5.5, sur='#e8e0cc', dc='#5a3a26', pitch=.8)
@model('sc', 'cafe', 'centre', 16, 12, 9)
def _(m):
    """the roadside café below the climb: a wide chalet roof over stone and glass, flower boxes, a wooden terrace"""
    house(m, 13, 9, y=-2.8, axis='y', wall='stone', win_=0, H=3.6, extras=('shop',), **{**less(SC, 'wall'), 'pitch': .7, 'out': 1.3, 'gab': 1.2}); m.face([(-4.4, -2.7, 4.2), (4.4, -2.7, 4.2), (0, -2.7, 7.2)], (0, 1, 0), GLASS, IR, 0, 1); m.l < 2 and [m.box(x - .07, x + .07, -2.7, -2.6, 4.1, 4.2 + 3.0 * (1 - abs(x) / 4.4), '#5a4030', WD) for x in (-2.9, -1.4, 0, 1.4, 2.9)]; m.box(-7.6, 7.6, -2.8, 0, -.5, .3, '#7a5a3c', WD, skip='u'); rail(m, -7.5, -1.4, -.1, .3, .9, '#6a4a30', .2 if m.l == 0 else .6); rail(m, 1.4, 7.5, -.1, .3, .9, '#6a4a30', .2 if m.l == 0 else .6)
    m.l < 2 and [T.flowerbox(m, x, -.02, .95, 1.6) for x in (-5.8, -3.2, 3.2, 5.8)]
reg('sc', 'venda', 'centre', 10, 10, floors=2, fh=3.1, win_=[0, 3], extras=('shop', 'awning'), _d={**SC, 'wall': 'cal'})
exec(posts_gate('sc', '#8a7f74', 'BL', 1.3, '#7a5a3c'))
@model('sc', 'taipa', 'yard', 3, .7, 1.1, role='wall')
def _(m): fieldwall(m, ('#6a645c', '#7a746a', '#5a5650', '#6f7060'), 1.0, .65, False)
@model('sc', 'ripas', 'yard', 3, .2, 1.1, role='fence')
def _(m): N = n3(m, 18, 9, 1); [m.box(-1.5 + 3 * i / N + .035, -1.5 + 3 * (i + 1) / N - .035, 0, .03, .05, 1.05, '#d8d0bc', WD) for i in range(N)]; [m.box(-1.5, 1.5, -.05, 0, z, z + .08, '#b8ae98', WD) for z in (.25, .8)]

# ---------------------------------------------------------------------------------------------- the Yorkshire Dales (Hawes, Muker, Reeth)
KIND['dale'] = ('#a8a08c', BL, 0, None); KIND['lake'] = ('#6f757a', BL, 0, None); KIND['harl'] = ('#efece4', IR, 0, None)
ROOF['flag'] = ('#8a8272', BL, 0, .14); ROOF['lakeslate'] = ('#5a656a', SL, 0, .1)
region('ds', 'dales', native=['buttertubs'], walls=['#a8a08c', '#b4ac98', '#989080'], trims=[['#f2f0ea', '#8a8272'], ['#3a5a6a', '#8a8272'], ['#4a6a4a', '#7a7468'], ['#7a2a2a', '#8a8272'], ['#2f3a40', '#7a7468']], farm=['fm_muro', 'fm_muro', 'fm_rotoballe', 'fm_terraplen'], wear=.2)
DS = dict(wall='dale', rk='flag', ws='sash', trim=W_, tp=2, door='panel', dc=W_, base=0, sur='#c4bca8', pitch=.6, out=.15, gab=.05, ww=1.0, wh=1.25, edge='#8a8272')
def british(key, name, cls, W, D, n, fh=2.6, win_=None, K=DS, stacks=(-1, 1), kind='stone', up=1.0, fn=None, **kw):
    P = {**K, **kw}; h = P.get('pitch', .6) * D / 2; reg(key, name, cls, W, D, floors=n, fh=fh, win_=win_, fn=lambda m: (ends(W, D, n * fh, h, 0, kind, up, which=stacks)(m), lintels(m, W, D, n, fh, win_, P), fn and fn(m)), Hm=n * fh + h + up + .8, rare=P.pop('rare', .05), _d=P)
def lintels(m, W, D, n, fh, win_, P):
    """long stones over the door, a string of them over the windows"""
    if m.l < 2 and P.get('sur'): m.box(P.get('dx', 0) - .8, P.get('dx', 0) + .8, 0, .06, 2.3, 2.6, P['sur'], GR, skip='b')
british('ds', 'cottage', 'house', 9, 7, 2, win_=[2, 3]); british('ds', 'farmhouse', 'house', 13, 7.5, 2, 2.7, [4, 5], dx=-1.2); british('ds', 'terrace', 'row', 5.6, 7.5, 2, win_=[1, 2], dx=-1.6, stacks=(1,)); british('ds', 'small', 'house', 7, 6.5, 2, win_=[1, 2], dx=-1.8, stacks=(1,), extras=('porch',))
@model('ds', 'longhouse', 'house', 19, 8, 8.2, 2)
def _(m):
    """house and byre under one long roof, the barn's great arch at one end"""
    with shift(m, -4.5): house(m, 10, 7, floors=2, fh=2.6, win_=[3, 3], **DS); ends(10, 7, 5.2, 2.1, which=(-1, 1))(m)
    B = (.5, 9.5, -7, 0); a = O(0, .02, 2.8, 3.4, 1.0, d=.4, door=1); vol(m, B, 5.2, 'dale', {'f': [a, O(3.2, 3.6, .8, .8, d=.3)]}, h=2.1, axis='x', out=.15, gab=.05, rk='flag', base=0, edge='#8a8272')
    with side(m, B, 'f'): m.face([(a.x0, -.35, 0), (a.x1, -.35, 0), (a.x1, -.35, 3.4), (a.x0, -.35, 3.4)], (0, 1, 0), '#3a4a42', WD); T.surround(m, a, 0, .3, .05, '#c4bca8', sill=False); m.face([(2.8, -.25, 3.6), (3.6, -.25, 3.6), (3.6, -.25, 4.4), (2.8, -.25, 4.4)], (0, 1, 0), '#22201c')
@model('ds', 'laithe', 'out', 9, 7, 7.6, role='shed')
def _(m):
    """the field barn: rough stone with through-stones sticking out in rows, an owl hole, a low door"""
    B = (-4.2, 4.2, -6.4, 0); d = O(-1.4, .02, 1.2, 2.0, d=.35, door=1); q = O(1.9, 2.7, .9, 1.0, d=.35); vol(m, B, 4.4, 'dale', {'f': [d, q]}, h=2.1, axis='x', out=.12, gab=.05, rk='flag', base=0, edge='#8a8272')
    [m.face([(o.x0, -.3, o.z), (o.x1, -.3, o.z), (o.x1, -.3, o.z1), (o.x0, -.3, o.z1)], (0, 1, 0), '#4a4034' if o is d else '#22201c', WD) for o in (d, q)]; m.box(-2.3, -.5, 0, .06, 2.02, 2.3, '#c4bca8', GR, skip='b'); m.l == 0 and [m.box(x - .14, x + .14, 0, .14, z, z + .12, '#b8b09c', GR, skip='b') for z in (1.3, 2.45, 3.6) for x in [-3.8 + .95 * i for i in range(9)] if not (z < 2.2 and -2.2 < x < -.6) and not (z > 2.4 and 1.2 < x < 2.6)]
@model('ds', 'pub', 'centre', 14, 9, 9.4, 2)
def _(m):
    """the inn: cream walls, black window frames, a hanging board on its post, benches in front"""
    K = {**DS, 'wall': 'harl', 'tp': 0, 'trim': '#22262a', 'dc': '#22262a', 'sur': '#22262a'}; house(m, 13, 8, floors=2, fh=2.8, win_=[4, 5], extras=('porch',), **K); ends(13, 8, 5.6, 2.4, kind='stone')(m); m.bar((-7.2, 1.2, -.3), (-7.2, 1.2, 3.6), .07, '#22262a', 6); m.box(-7.25, -6.3, 1.17, 1.23, 3.4, 3.46, '#22262a', IR); m.box(-6.95, -6.35, 1.16, 1.24, 2.6, 3.35, '#7a2a2a', WD)
    m.l < 2 and [(m.box(x - .9, x + .9, .5, 1.0, .68, .74, '#7a5a3c', WD), [m.box(x - .9, x + .9, y, y + .22, .4, .45, '#7a5a3c', WD) for y in (.2, 1.1)], [m.box(x + s * .7 - .04, x + s * .7 + .04, .3, 1.2, 0, .68, '#5a4030', WD) for s in (-1, 1)]) for x in (-3.6, 3.4)]
@model('ds', 'chapel', 'centre', 9, 12, 9)
def _(m):
    """a Methodist chapel: a plain gable to the street, two tall round-headed windows and a door between"""
    B = (-4, 4, -11, 0); F = [O(-2.3, 1.4, 1.1, 2.9, .55, d=.3), O(2.3, 1.4, 1.1, 2.9, .55, d=.3)]; d = O(0, .2, 1.4, 2.7, .7, d=.35, door=1); S = [O(x, 1.4, 1.0, 2.6, .5, d=.3) for x in (-3.4, 0, 3.4)]; vol(m, B, 5.0, 'dale', {'f': F + [d], 'l': S, 'r': S}, h=2.7, axis='y', out=.15, gab=.05, rk='flag', base=0, edge='#8a8272')
    for k, L in (('f', F), ('l', S), ('r', S)):
        with side(m, B, k): [(T.surround(m, o, 0, .16, .04, '#c4bca8'), glazing(m, o, 0, '#f2f0ea', 2, 2, 0, False)) if m.l < 2 else m.face([(o.x0, .02, o.z), (o.x1, .02, o.z), (o.x1, .02, o.z1), (o.x0, .02, o.z1)], (0, 1, 0), GLASS, IR, 0, 1) for o in L]
    with side(m, B, 'f'): T.surround(m, d, 0, .22, .05, '#c4bca8', sill=False, key=True); T.door(m, d, 0, '#3a4a5a', True)
@model('ds', 'church', 'centre', 11, 22, 16)
def _(m): church(m, 11, 22, 'dale', 'flag', tower='front', th=13, sur='#c4bca8', dc='#4a3a2c', pitch=.6)
british('ds', 'shop', 'centre', 10, 8, 2, 2.9, [0, 3], extras=('shop',))
@model('ds', 'drystane', 'yard', 3, .6, 1.4, role='wall')
def _(m): fieldwall(m, DALE, 1.15)
@model('ds', 'drystane2', 'yard', 3, .6, 1.4, role='fence')
def _(m): fieldwall(m, DALE, 1.05)
exec(posts_gate('ds', '#a8a08c', 'BL', 1.4, '#8a8478'))

# ---------------------------------------------------------------------------------------------- the Lake District (Ambleside, Little Langdale, Boot)
region('lk', 'lakeland', native=['hardknott'], walls=['#6f757a', '#7a8084', '#646a70'], trims=[['#f2f0ea', '#5a656a'], ['#2f3a40', '#5a656a'], ['#3a5a4a', '#5a656a'], ['#5a2a2a', '#5a656a']], farm=['fm_muro', 'fm_muro', 'fm_terraplen', 'fm_rotoballe'], wear=.2)
LK = {**DS, 'wall': 'lake', 'rk': 'lakeslate', 'sur': '#8a9094', 'edge': '#5a656a', 'pitch': .7, 'out': .3, 'gab': .15}; LW = {**LK, 'wall': 'harl', 'sur': '#5f676c'}
def round_stacks(W, D, H, h, y=0, which=(-1, 1)):
    """the round chimneys of the Lakes, on a square foot, two slates leaning together on top"""
    def f(m):
        for s in which: x = s * (W / 2 - .6); z = H + h; m.box(x - .55, x + .55, y - D / 2 - .5, y - D / 2 + .5, z - .8, z + .35, '#6f757a', BL, skip='u'); m.bar((x, y - D / 2, z + .35), (x, y - D / 2, z + 1.35), .45, '#6f757a', n3(m, 12, 8, 5), .4, BL, caps=True); m.l < 2 and [m.face([(x - .3, y - D / 2 + t * .3, z + 1.35), (x + .3, y - D / 2 + t * .3, z + 1.35), (x + .3, y - D / 2, z + 1.8), (x - .3, y - D / 2, z + 1.8)], (0, t, .5), '#4a5256', SL) for t in (-1, 1)]
    return f
reg('lk', 'cottage', 'house', 9, 7, floors=2, fh=2.5, win_=[2, 3], fn=round_stacks(9, 7, 5, 2.45), extras=('porch',), Hm=9, _d=LW); reg('lk', 'farm', 'house', 13, 7.5, floors=2, fh=2.6, win_=[3, 4], dx=1.6, fn=round_stacks(13, 7.5, 5.2, 2.6), Hm=9.4, _d=LW); reg('lk', 'slate', 'house', 10, 8, floors=2, fh=2.7, win_=[2, 3], fn=ends(10, 8, 5.4, 2.8, kind='lake'), Hm=10, _d=LK)
@model('lk', 'gallery', 'house', 12, 8.5, 8.4, 2)
def _(m):
    """the farm with its spinning gallery: a roofed timber landing along the upper floor, reached by stone steps"""
    house(m, 11, 7, y=-1.5, floors=2, fh=2.6, win_=[2, 2], dx=-3.6, **LW); round_stacks(11, 7, 5.2, 2.45, -1.5)(m); c = '#4a3a2c'; m.box(-1.6, 5.3, -1.5, -.1, 2.5, 2.62, c, WD); rail(m, -1.5, 5.2, -.18, 2.62, .9, c, .16 if m.l == 0 else .5); [m.box(x - .08, x + .08, -.26, -.1, -.2, 4.7, c, WD) for x in (-1.5, 1.8, 5.2)]; slab(m, [(-1.9, .2, 4.65), (5.6, .2, 4.65), (5.6, -1.5, 5.5), (-1.9, -1.5, 5.5)], .1, *ROOF['lakeslate'][:3]); n = n3(m, 9, 5, 2); [m.box(5.3, 6.3, -.1 - 3.0 * (i + 1) / n - .4, -.1 - 3.0 * i / n - .4, -.4, 2.5 * (i + 1) / n, '#6f757a', BL, skip='u') for i in range(n)]
@model('lk', 'terrace', 'row', 5.6, 8.5, 10.6, 3)
def _(m):
    """Ambleside's slate terrace: three floors, a bay window, a gable with carved boards"""
    house(m, 5.6, 7.7, y=-.8, floors=2, fh=2.9, win_=[0, 1], dx=1.5, **LK); B = (-2.7, .5, -3.2, 0); S = [O(0, 1.0, 1.7, 1.6, d=.12), O(0, 4.0, 1.7, 1.4, d=.12)]; vol(m, B, 5.8, 'lake', {'f': S}, h=2.4, axis='y', out=.3, gab=.35, rk='lakeslate', base=0, edge='#f2f0ea')
    with side(m, B, 'f'): [win(m, o, W_, 2, 1, 3, head=1) for o in S]; gwin(m, 6.4, 0, .7, .9)
    stack(m, 2.3, -4.6, 7.6, 10.0, .7, 1.0, 'lake')
@model('lk', 'bankbarn', 'out', 12, 8, 8, role='shed')
def _(m):
    """the bank barn: beasts below, a cart door above under a canopy"""
    B = (-6, 6, -7.4, 0); L = [O(x, .02, 1.1, 2.0, d=.3, door=1) for x in (-4, -1.4, 1.2)]; c = O(3.4, 2.5, 2.4, 2.6, d=.3); vol(m, B, 5.4, 'lake', {'f': L + [c]}, h=2.6, axis='x', out=.25, gab=.1, rk='lakeslate', base=0, edge='#5a656a'); [m.face([(o.x0, -.25, o.z), (o.x1, -.25, o.z), (o.x1, -.25, o.z1), (o.x0, -.25, o.z1)], (0, 1, 0), '#3a2f26', WD) for o in L + [c]]; slab(m, [(-5.2, 1.1, 2.15), (2.0, 1.1, 2.15), (2.0, 0, 2.5), (-5.2, 0, 2.5)], .08, *ROOF['lakeslate'][:3])
@model('lk', 'inn', 'centre', 15, 9, 9.6, 2)
def _(m): house(m, 14, 8, floors=2, fh=2.8, win_=[4, 6], extras=('porch',), **{**LW, 'tp': 0, 'trim': '#22262a', 'dc': '#22262a'}); round_stacks(14, 8, 5.6, 2.8)(m); stack(m, 0, -4, 7.9, 9.5, 1.3, .7, 'lake', 3); m.box(-7.0, -6.94, .2, 1.1, 3.3, 4.1, '#2f5a4a', WD); m.box(-7.02, -6.92, 0, 1.2, 4.15, 4.2, '#22262a', IR)
@model('lk', 'church', 'centre', 10, 18, 13.2)
def _(m): church(m, 10, 18, 'lake', 'lakeslate', tower='none', sur='#8a9094', dc='#4a3a2c', pitch=.75, win_h=1.7); bellcote(m, 0, 10.3, '#6f757a')
british('lk', 'shop', 'centre', 10, 8, 2, 2.9, [0, 3], K=LK, kind='lake', extras=('shop',))
@model('lk', 'wall', 'yard', 3, .7, 1.4, role='wall')
def _(m): fieldwall(m, LAKE, 1.2, .56, True, ('#6a7a3a', '#7a8a44', '#5a6a30'))
@model('lk', 'flags', 'yard', 3, .2, 1.1, role='fence')
def _(m):
    x = -1.5      # a fence of slates set on edge
    while x < 1.4: w = m.r.uniform(.4, .65); h = m.r.uniform(.8, 1.1); m.box(x, min(1.5, x + w - .03), -.04, .04, -.3, h, m.r.choice(('#6a7278', '#5f676d', '#757d82')), SL, skip='u'); x += w if m.l < 2 else 1.0
exec(posts_gate('lk', '#6f757a', 'BL', 1.4, '#6a5a48'))

# ---------------------------------------------------------------------------------------------- the Highlands (Lochcarron, Kishorn, Applecross)
region('hl', 'highland', native=['bealach'], walls=['#f6f4ee', '#f6f4ee', '#f2eee2', '#eef0ee'], trims=[['#2f3a40', '#55595f'], ['#3a5a7a', '#55595f'], ['#7a2a2a', '#55595f'], ['#2f5a4a', '#55595f'], ['#f2f0ea', '#8a3a2e']], farm=['fm_muro', 'fm_terraplen', 'fm_rotoballe', 'fm_corral'], wear=.1)
HL = dict(wall='cal', rk='slate', ws='sash', trim=W_, tp=2, door='panel', dc=W_, base=.25, bk='#3a4046', sur='#3a4046', pitch=.85, out=.12, gab=.05, ww=.95, wh=1.25, edge='#55595f')
def eyes(m, xs, H, y=0, w=1.35, kind='cal', rk='slate', wc=None):
    """the dormers that break the eaves, each with its own small gable"""
    for x in xs:
        B = (x - w / 2, x + w / 2, y - 2.2, y + .03); o = O(0, H - .35, .8, 1.25, d=.1); vol(m, B, H + 1.05, kind, {'f': [o]}, h=.75, axis='y', base=0, z0=H - .6, rk=rk, out=.12, gab=.15, edge='#f2f0ea')
        with side(m, B, 'f'): win(m, o, wc or W_, 0 if wc else 2, 2, 1, head=1)
def croft(name, W, D, H, xs, cls='house', win_=2, **kw): reg('hl', name, cls, W, D, win_=win_, H=H, fn=lambda m: (eyes(m, xs, H), ends(W, D, H, .85 * D / 2, kind='cal', up=.8)(m)), Hm=H + .85 * D / 2 + 1.6, _d={**HL, **kw})
croft('croft', 10, 6.5, 3.0, (-2.9, 2.9)); croft('croft3', 13, 7, 3.1, (-4.2, 0, 4.2), win_=4, extras=('porch',)); croft('terrace', 7, 7, 3.0, (-1.7, 1.7), 'row', 1, dx=-1.6)
reg('hl', 'low', 'house', 10, 6, win_=2, H=2.6, fn=ends(10, 6, 2.6, 2.55, kind='cal', up=.7), Hm=6.2, _d=HL)
@model('hl', 'blackhouse', 'house', 12, 7, 4.6)
def _(m):
    """the old thatched house: thick round-cornered walls, the thatch roped down with stones hung on the ropes"""
    drys = '#7a766c'; n = n3(m, 5, 3, 1); B = (-5.4, 5.4, -6, -.4); r = 1.4; C = [(B[1] - r, B[3] - r, 0), (B[0] + r, B[3] - r, 90), (B[0] + r, B[2] + r, 180), (B[1] - r, B[2] + r, 270)]; P = [(x + r * math.cos(math.radians(a + 90 * i / n)), y + r * math.sin(math.radians(a + 90 * i / n))) for x, y, a in C for i in range(n + 1)]; q = lambda p, k, z: (p[0] * k, -3.2 + (p[1] + 3.2) * k, z)
    for a, b in zip(P, P[1:] + P[:1]):
        nn = (a[0] + b[0], a[1] + b[1] + 6.4, .1); [m.face([q(a, 1 - .012 * j, .45 * j - .4), q(b, 1 - .012 * j, .45 * j - .4), q(b, 1 - .012 * (j + 1), .45 * j + .05), q(a, 1 - .012 * (j + 1), .45 * j + .05)], nn, m.r.choice((drys, '#87837a', '#6d6960')), BL) for j in range(5)]
        rd = lambda p: (max(-3.6, min(3.6, p[0] * .72)), -3.2, 4.2); m.face([q(a, 1.0, 1.75), q(b, 1.0, 1.75), q(b, .62, 3.4), q(a, .62, 3.4)], (nn[0], nn[1], 6), m.r.choice(('#a0905e', '#94844f')), WD); m.face([q(a, .62, 3.4), q(b, .62, 3.4), rd(b), rd(a)], (nn[0] * .3, nn[1] * .3, 8), '#9a8a56', WD)
    m.box(-.5, .5, -.5, -.36, 0, 1.75, '#3a4a42', WD); [m.box(x - .3, x + .3, -.5, -.38, .8, 1.35, '#22262a', IR, gloss=1) for x in (-2.8, 2.8)]; m.l == 0 and [(m.line([(x, -.3, 1.6), (x * .98, -1.3, 3.35), (x * .72, -3.2, 4.28)], .025, '#5a5038', 4), m.box(x - .12, x + .12, -.38, -.2, 1.3, 1.6, '#8a867c', BL)) for x in [-4 + 1.0 * i for i in range(9) if i != 4]]
@model('hl', 'lodge', 'house', 14, 10, 11.6, 2)
def _(m):
    """a shooting lodge: harled white, crow-stepped gables, a round stair turret with a cone"""
    house(m, 12, 8, y=-1.6, floors=2, fh=2.9, win_=[3, 4], dx=1.4, **{**HL, 'pitch': .9}); ends(12, 8, 5.8, 3.6, -1.6, 'cal', .9)(m); m.l < 2 and [m.box(s * 6 - .22, s * 6 + .22, -9.6 + a * .571, -9.6 + a * .571 + .58, 5.8 + (a if a < 7 else 13 - a) * .52, 5.8 + (a if a < 7 else 13 - a) * .52 + .7, '#c8c2b4', GR) for s in (-1, 1) for a in range(14) if a not in (6, 7)]
    n = n3(m, 14, 8, 6); m.bar((-4.6, -1.4, -.4), (-4.6, -1.4, 7.4), 1.5, W_, n, mat=IR, paint=1); m.bar((-4.6, -1.4, 7.4), (-4.6, -1.4, 10.6), 1.75, SLT, n, .04, SL); [m.box(-4.6 - .3, -4.6 + .3, .06, .12, z, z + 1.0, GLASS, IR, gloss=1) for z in (2.2, 5.2)]
reg('hl', 'byre', 'out', 9, 5.5, wall='rubble', rk='tin', H=2.6, win_=0, side_win=0, back_win=0, door='board', role='shed', pitch=.6, out=.15, gab=.1, base=0)
reg('hl', 'boatshed', 'out', 5, 6, wall='board', rk='tin', H=2.5, axis='y', win_=0, side_win=0, back_win=0, dw=2.2, door='board', dc=W_, tp=2, role='woodshed', pitch=.7, out=.15, gab=.15, base=.2)
@model('hl', 'inn', 'centre', 18, 9, 9, 2)
def _(m):
    """the inn on the shore: a long white front, a line of small dormers, blue woodwork, tables outside"""
    house(m, 17, 7.5, y=-.6, floors=1, H=3.2, win_=5, side_win=1, **{**HL, 'tp': 0, 'trim': '#3a6a8a', 'dc': '#3a6a8a'}); eyes(m, (-6.6, -3.3, 0, 3.3, 6.6), 3.2, -.6, wc='#3a6a8a'); ends(17, 7.5, 3.2, 3.2, -.6, 'cal', .8)(m); stack(m, 1.6, -4.35, 6.0, 7.4, 1.2, .7, 'cal', 3)
@model('hl', 'kirk', 'centre', 9, 15, 12.5)
def _(m): church(m, 9, 15, 'harl', 'slate', tower='none', sur='#5f6468', dc='#7a2a2a', pitch=.85, win_h=1.9); bellcote(m, 0, 9.7, '#e4e0d6', mat=GR)
reg('hl', 'shop', 'centre', 11, 8, win_=0, H=3.2, extras=('shop',), fn=lambda m: (eyes(m, (-3.2, 3.2), 3.2), ends(11, 8, 3.2, 3.4, kind='cal', up=.8)(m)), Hm=8.6, _d=HL)
@model('hl', 'wire', 'yard', 3, .3, 1.2, role='fence')
def _(m): [m.bar((x, 0, -.3), (x, 0, 1.15), .055, '#7a7466', 5, mat=WD) for x in (-1.45, 0, 1.45)]; m.l < 2 and [m.bar((-1.5, .03, z), (1.5, .03, z), .011, '#9a9e9f', 3) for z in (.2, .42, .64, .86, 1.08)]
@model('hl', 'dyke', 'yard', 3, .7, 1.2, role='wall')
def _(m): fieldwall(m, TORR, .95, .6, False)
exec(posts_gate('hl', '#eeece4', 'IR', 1.3, '#8a8478'))

# ---------------------------------------------------------------------------------------------- London
KIND['stock'] = ('#b8a47c', BR, 0, None); KIND['redbrick'] = ('#a8583e', BR, 0, None); KIND['portland'] = ('#e4e0d4', GR, 0, None); KIND['stucco'] = ('#f4f1e8', IR, 0, None)
region('ln', 'london', native=['london'], walls=['#f4f1e8', '#f0ece0', '#b8a47c', '#e8e4d8', '#a8583e'], trims=[['#1e2226', '#55595f'], ['#22384a', '#55595f'], ['#5a1e22', '#55595f'], ['#1e3a2e', '#55595f'], ['#f2f0ea', '#55595f']], farm=['fm_staccionata'], wear=.05)
LN = dict(wall='stucco', roof_='flat', ws='sash', trim='#f6f4ee', tp=0, door='panel', dc=W_, base=0, sur='#f6f4ee', par=.9, ww=1.05, wh=1.9, side_win=0, back_win=1, edge='#e4e0d4')
def cornice(m, W, z, y=0, d=.45, h=.4, col='#e8e4d8'): m.box(-W / 2 - .02, W / 2 + .02, y, y + d, z - h * .5, z, col, GR); m.box(-W / 2 - .02, W / 2 + .02, y, y + d * .6, z - h, z - h * .5, col, GR)
def railings(m, x0, x1, y, z=0, h=1.1): N = max(2, int((x1 - x0) / (.16 if m.l == 0 else .5))); m.l < 2 and ([m.bar((x0 + (x1 - x0) * i / N, y, z), (x0 + (x1 - x0) * i / N, y, z + h), .016, '#1a1c1e', 4) for i in range(N + 1)], m.box(x0, x1, y - .02, y + .02, z + h - .16, z + h - .12, '#1a1c1e', IR), m.box(x0, x1, y - .12, y + .12, z - .4, z + .12, '#d8d4c8', GR))
def portico(m, x, y, w=1.9, h=3.1, d=1.3): n = n3(m, 12, 7, 4); m.box(x - w / 2 - .25, x + w / 2 + .25, y, y + d, h, h + .55, '#f4f1e8', IR); m.box(x - w / 2 - .35, x + w / 2 + .35, y, y + d + .1, h + .55, h + .7, '#e8e4d8', GR); [(m.bar((x + s * w / 2, y + d - .25, .45), (x + s * w / 2, y + d - .25, h), .19, '#f4f1e8', n, .16), m.box(x + s * w / 2 - .24, x + s * w / 2 + .24, y + d - .49, y + d - .01, .3, .5, '#e8e4d8', GR)) for s in (-1, 1)]; [m.box(x - w / 2 - .2, x + w / 2 + .2, y + (0 if i else 0), y + d + .3 * i, -.4, .32 - .15 * i, '#d8d4c8', GR, skip='u') for i in range(3)]
def rustic(m, W, z1, y=0, skip=()):
    if m.l == 0: [m.box(-W / 2, W / 2, y, y + .02, z, z + .05, '#c8c4b8', GR, skip='b') for z in [.5 + .5 * i for i in range(int(z1 / .5) - 1)]]
@model('ln', 'stucco', 'row', 7, 13, 18.5, 5)
def _(m):
    """the white terrace: a columned porch over the steps, a long balcony on the first floor, a heavy cornice, attics in slate"""
    house(m, 7, 11, y=-1.6, floors=4, fh=3.5, win_=[1, 3, 3, 3], dx=1.9, **{**LN, 'wh': 2.1}); rustic(m, 7, 3.3, -1.6); m.box(-3.5, 3.5, -1.6, -.75, 3.4, 3.6, '#f4f1e8', IR); railings(m, -3.4, 3.4, -.82, 3.6, .95); cornice(m, 7, 14.0, -1.6); portico(m, 1.9, -1.6); railings(m, -3.4, .5, -.1); W = 3.5
    m.face([(-W, -2.1, 14.9), (W, -2.1, 14.9), (W, -3.4, 17.6), (-W, -3.4, 17.6)], (0, 1, .5), SLT, SL); m.face([(-W, -11.9, 14.9), (W, -11.9, 14.9), (W, -10.6, 17.6), (-W, -10.6, 17.6)], (0, -1, .5), SLT, SL); m.face([(-W, -3.4, 17.6), (W, -3.4, 17.6), (W, -10.6, 17.6), (-W, -10.6, 17.6)], Z, '#8a8e90', ZN); [m.face([(s * W, -2.1, 14), (s * W, -11.9, 14), (s * W, -10.6, 17.6), (s * W, -3.4, 17.6)], (s, 0, 0), '#b8a47c', BR) for s in (-1, 1)]; [(m.box(x - .6, x + .6, -3.4, -2.2, 15.2, 16.9, '#f4f1e8', IR), m.box(x - .42, x + .42, -2.2, -2.17, 15.4, 16.7, GLASS, IR, gloss=1)) for x in (-1.6, 1.6)]; stack(m, -3.1, -7, 15.5, 19.3, .7, 2.6, 'stock', 2)
@model('ln', 'georgian', 'row', 6.4, 12, 15, 4)
def _(m):
    """a brick terrace: tall sashes growing shorter as they climb, a fanlight over the door, a stone string and iron railings"""
    house(m, 6.4, 11, y=-1, floors=4, fh=3.2, win_=[1, 2, 2, 2], dx=1.6, wall='stock', ground='stucco', **{**less(LN, 'wall'), 'wh': 1.9}); m.box(-3.2, 3.2, -1, -.9, 3.1, 3.35, '#e8e4d8', GR); m.box(-3.2, 3.2, -1, -.92, 12.5, 12.7, '#e8e4d8', GR); railings(m, -3.1, .7, -.05); m.box(1.0, 2.2, -.98, -.94, 2.35, 2.9, '#dfe6e6', IR, gloss=.6); [m.box(.8, 2.4, -1, .1 + .3 * i, -.4, .16 - .1 * i, '#d8d4c8', GR, skip='u') for i in range(2)]; stack(m, -2.9, -6, 12.6, 15.8, .6, 2.4, 'stock', 2)
@model('ln', 'mansion', 'row', 12, 14, 24, 6)
def _(m):
    """a mansion block: red brick banded with white stone, a stack of bays under Dutch gables"""
    house(m, 12, 13, y=-1, floors=5, fh=3.5, win_=[2, 1, 1, 1, 1], wall='redbrick', dx=0, dw=1.6, **{**less(LN, 'wall', 'dw'), 'wh': 1.8}); 
    for s in (-1, 1):
        B = (s * 3.9 - 1.5, s * 3.9 + 1.5, -3, 0); S = [O(0, 3.5 * i + .9, 1.9, 1.9, d=.12) for i in range(5)]; vol(m, B, 17.5, 'redbrick', {'f': S}, base=0)
        with side(m, B, 'f'): [win(m, o, '#f6f4ee', 0, 1, 3, head=1) if m.l < 2 else m.face([(o.x0, .02, o.z), (o.x1, .02, o.z), (o.x1, .02, o.z1), (o.x0, .02, o.z1)], (0, 1, 0), GLASS, IR, 0, 1) for o in S]; [m.box(-1.52, 1.52, 0, .06, 3.5 * i - .1, 3.5 * i + .3, '#e8e2d2', GR, skip='b') for i in range(1, 6)]; P = [(-1.5, 17.5), (1.5, 17.5), (1.5, 18.6), (1.0, 19.2), (.8, 20.2), (.3, 20.9), (-.3, 20.9), (-.8, 20.2), (-1.0, 19.2), (-1.5, 18.6)]; m.face([(x, .02, z) for x, z in P], (0, 1, 0), '#a8583e', BR); m.face([(x, -.35, z) for x, z in P], (0, -1, 0), '#a8583e', BR); [m.face([(a, .06, b), (c, .06, d), (c, -.4, d), (a, -.4, b)], (a + c, 0, 1.5), '#e8e2d2', GR) for (a, b), (c, d) in zip(P[2:], P[3:])]; m.box(-.35, .35, .02, .06, 18.4, 19.6, GLASS, IR, gloss=1)
    W = 6; m.face([(-W, -1.4, 17.6), (W, -1.4, 17.6), (W, -4.5, 21.4), (-W, -4.5, 21.4)], (0, 1, .8), SLT, SL); m.face([(-W, -13.6, 17.6), (W, -13.6, 17.6), (W, -10.5, 21.4), (-W, -10.5, 21.4)], (0, -1, .8), SLT, SL); m.face([(-W, -4.5, 21.4), (W, -4.5, 21.4), (W, -10.5, 21.4), (-W, -10.5, 21.4)], Z, '#8a8e90', ZN); [m.face([(s * W, -1.4, 17.4), (s * W, -13.6, 17.4), (s * W, -10.5, 21.4), (s * W, -4.5, 21.4)], (s, 0, 0), '#a8583e', BR) for s in (-1, 1)]; [stack(m, s * 5.5, -7.5, 19, 23.4, .8, 3.0, 'redbrick', 2) for s in (-1, 1)]; [m.box(-2.4, 2.4, -1, -.93, 3.5 * i - .1, 3.5 * i + .3, '#e8e2d2', GR, skip='b') for i in range(1, 6)]; portico(m, 0, -1, 2.2, 2.9, 1.0)
@model('ln', 'portland', 'row', 20, 18, 26, 6)
def _(m):
    """offices on Whitehall and the Embankment: pale stone, a rusticated foot with arches, giant columns, a balustrade and a slate attic"""
    W, H = 20, 21; B = (-W / 2, W / 2, -17, -1); n = 5; b = W / n; G_ = [O(-W / 2 + b * (i + .5), .6 if i != 2 else 0, 2.1, 3.6 if i != 2 else 4.2, 1.05, d=.5, door=1) for i in range(n)]; U = [O(-W / 2 + b * (i + .5), z, 1.6, h, d=.3) for i in range(n) for z, h in ((5.9, 2.7), (10.3, 2.4), (14.3, 2.1), (18.0, 1.5))]; vol(m, B, H, 'portland', {'f': G_ + U} if m.l < 2 else {}, base=.6, bk='#c8c4b8')
    with side(m, B, 'f'):
        for o in G_ + U: m.face([(o.x0, -.28 if m.l < 2 else .02, o.z), (o.x1, -.28 if m.l < 2 else .02, o.z), (o.x1, -.28 if m.l < 2 else .02, o.z1), (o.x0, -.28 if m.l < 2 else .02, o.z1)], (0, 1, 0), GLASS, IR, 0, 1); m.l == 0 and (m.box(o.x - .04, o.x + .04, -.26, -.2, o.z, o.z1, '#f2f0ea', WD, skip='b'), m.box(o.x0, o.x1, -.26, -.2, (o.z + o.z1) / 2 - .04, (o.z + o.z1) / 2 + .04, '#f2f0ea', WD, skip='b')); m.l < 2 and o in U and m.box(o.x0 - .2, o.x1 + .2, 0, .16, o.z - .22, o.z, '#d8d4c8', GR, skip='b')
        rustic(m, W, 5, .0); k = n3(m, 10, 7, 4); [(m.bar((-W / 2 + b * i + (.5 if i == 0 else -.5 if i == n else 0), .35, 5.6), (-W / 2 + b * i + (.5 if i == 0 else -.5 if i == n else 0), .35, 16.6), .42, '#e4e0d4', k, .36, GR), m.box(-W / 2 + b * i + (.5 if i == 0 else -.5 if i == n else 0) - .55, -W / 2 + b * i + (.5 if i == 0 else -.5 if i == n else 0) + .55, 0, .85, 16.6, 17.2, '#dcd8cc', GR)) for i in range(n + 1)]
    m.box(-W / 2, W / 2, -1, .05, 4.9, 5.6, '#dcd8cc', GR); cornice(m, W, 17.8, -1, 1.2, .6, '#dcd8cc'); cornice(m, W, H, -1, .6, .5, '#dcd8cc'); m.box(-W / 2, W / 2, -1.5, -1.1, H, H + .25, '#dcd8cc', GR); m.box(-W / 2, W / 2, -1.5, -1.1, H + .95, H + 1.15, '#dcd8cc', GR); m.l < 2 and [m.box(-W / 2 + .2 + i * .45, -W / 2 + .38 + i * .45, -1.4, -1.2, H + .25, H + .95, '#e4e0d4', GR) for i in range(int(W / .45)) if m.l == 0 or i % 3 == 0]
    w = W / 2; m.face([(-w, -2.4, H), (w, -2.4, H), (w, -5, H + 4), (-w, -5, H + 4)], (0, 1, .7), SLT, SL); m.face([(-w, -16, H), (w, -16, H), (w, -13, H + 4), (-w, -13, H + 4)], (0, -1, .7), SLT, SL); m.face([(-w, -5, H + 4), (w, -5, H + 4), (w, -13, H + 4), (-w, -13, H + 4)], Z, '#8a8e90', ZN); [m.face([(s * w, -2.4, H), (s * w, -16, H), (s * w, -13, H + 4), (s * w, -5, H + 4)], (s, 0, 0), '#dcd8cc', GR) for s in (-1, 1)]
@model('ln', 'glass', 'house', 26, 22, 43, 11, rare=.25)
def _(m):
    """a City office: glass between steel fins, chamfered at one corner, a stone foot, plant on the roof"""
    W, D, H = 24, 20, 40; P = [(-W / 2, 0), (W / 2 - 6, 0), (W / 2, -6), (W / 2, -D), (-W / 2, -D)]; 
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        L = math.hypot(c - a, d - b); q = Vector((c - a, d - b, 0)).normalized(); o = Vector((q.y, -q.x, 0)) * -1; m.face([(a, b, 5), (c, d, 5), (c, d, H), (a, b, H)], tuple(o), '#4a6a78', IR, gloss=.95); m.face([(a, b, -.6), (c, d, -.6), (c, d, 5), (a, b, 5)], tuple(o), '#d8d2c4', GR); N = max(2, round(L / (1.5 if m.l == 0 else 3 if m.l == 1 else 8)))
        for i in range(N + 1): p = Vector((a, b, 0)) + q * L * i / N; s = p + o * .3; m.face([(*p.xy, 5), (*s.xy, 5), (*s.xy, H), (*p.xy, H)], tuple(q), '#c8ccce', ZN); m.face([(*p.xy, 5), (*s.xy, 5), (*s.xy, H), (*p.xy, H)], tuple(-q), '#c8ccce', ZN)
        for i in range(1, 11 if m.l < 2 else 0): z = 5 + 3.5 * (i - 1) + 3.2; p, r = Vector((a, b, 0)) + o * .06, Vector((c, d, 0)) + o * .06; m.face([(*p.xy, z), (*r.xy, z), (*r.xy, z + .45), (*p.xy, z + .45)], tuple(o), '#2a3a42', IR)
    m.face([(x, y, H) for x, y in P], Z, '#9a9ea0', GR); m.box(-W / 2 + 3, W / 2 - 8, -D + 4, -5, H, H + 2.6, '#8a9094', ZN); m.box(-6, 2, .02, .1, 0, 4.2, '#22282c', IR, gloss=.9)
@model('ln', 'pub', 'centre', 9, 12, 14.5, 3)
def _(m):
    """the corner pub: a dark painted front with gold lines, flower baskets, brick above, a hanging board"""
    house(m, 9, 11, y=-1, floors=3, fh=3.4, win_=[0, 3, 3], wall='stock', **{**less(LN, 'wall'), 'wh': 1.8}); c = '#1e3a2e'; m.box(-4.5, 4.5, -1, -.8, 0, 3.4, c, WD); m.box(-4.6, 4.6, -1, -.65, 3.0, 3.5, c, WD); m.box(-4.4, 4.4, -.65, -.62, 3.1, 3.14, '#c8a040', IR); m.box(-4.4, 4.4, -.65, -.62, 3.36, 3.4, '#c8a040', IR); [m.box(x - .85, x + .85, -.8, -.77, .95, 2.7, '#3a3428', IR, gloss=.7, glow=.25) for x in (-3.2, 0, 3.2)]; [m.box(x - .45, x + .45, -.8, -.74, .1, 2.6, '#142620', WD) for x in (-1.6, 1.6)]
    if m.l < 2: [(m.ball((x, -.35, 3.75), .34, '#4a7a34', .8, 7, 4), m.leaves(46, lambda R, x=x: (x + R.gauss(0, .24), -.35 + R.gauss(0, .2), 3.75 + R.gauss(0, .18)), ('#c23a5a', '#d8486a', '#7a3a9a', '#e8c040', '#5a8a3a'), .13, (0, .6, .4), .8)) for x in (-3.9, -1.3, 1.3, 3.9)]
    m.box(-4.62, -4.55, -.9, .2, 5.6, 6.6, '#5a1e22', WD); m.box(-4.62, -4.55, -1, .35, 6.65, 6.72, '#1a1c1e', IR); stack(m, 4.0, -6, 10.4, 13.9, .7, 2.2, 'stock', 2)
@model('ln', 'shops', 'row', 7, 12, 14, 4)
def _(m): house(m, 7, 11, y=-1, floors=4, fh=3.2, win_=[0, 2, 2, 2], wall='stucco', extras=('shop',), **{**less(LN, 'wall'), 'wh': 1.7}); m.box(-3.5, 3.5, -1, -.75, 2.8, 3.4, W_, WD, paint=2); cornice(m, 7, 12.8, -1, .35)
@model('ln', 'church', 'centre', 14, 28, 44)
def _(m):
    """a City church after the Fire: Portland stone, round-headed windows, a square tower with a steeple of stages and columns"""
    K_ = 'portland'; B = (-6, 6, -27, -5); S = [O(x, 2.2, 1.5, 4.4, .75, d=.3) for x in (-8, -4, 0, 4, 8)]; vol(m, B, 9.5, K_, {'l': S, 'r': S} if m.l < 2 else {}, h=2.6, axis='y', out=.3, gab=.1, rk='slate', base=.6, bk='#c8c4b8', edge='#e4e0d4')
    for k in 'lr':
        with side(m, B, k): [(T.surround(m, o, 0, .2, .05, '#f0ece0'), glazing(m, o, 0, '#5a6064', 4, 2, 0, False)) if m.l < 2 else m.face([(o.x0, .02, o.z), (o.x1, .02, o.z), (o.x1, .02, o.z1), (o.x0, .02, o.z1)], (0, 1, 0), GLASS, IR, 0, 1) for o in S]
    TB = (-3, 3, -6, 0); d = O(0, .3, 1.9, 3.8, .95, d=.4, door=1); bl = O(0, 15.5, 1.5, 3.2, .75, d=.4); vol(m, TB, 21, K_, {'f': [d, O(0, 8, 1.3, 2.4, .65, d=.3), bl], 'l': [bl], 'r': [bl], 'b': [bl]}, base=.6, bk='#c8c4b8')
    for k in 'fblr':
        with side(m, TB, k): m.face([(bl.x0, -.36, bl.z), (bl.x1, -.36, bl.z), (bl.x1, -.36, bl.z1), (bl.x0, -.36, bl.z1)], (0, 1, 0), '#2a2c2e'); T.surround(m, bl, 0, .2, .06, '#f0ece0', sill=False) if m.l < 2 else None
    with side(m, TB, 'f'): T.surround(m, d, 0, .3, .08, '#f0ece0', sill=False, key=True); T.door(m, d, 0, '#3a2a20', True); m.face([(-.65, -.26, 8), (.65, -.26, 8), (.65, -.26, 10.4), (-.65, -.26, 10.4)], (0, 1, 0), GLASS, IR, 0, 1)
    [m.box(-3.3, 3.3, -6.3, .3, z, z + .5, '#dcd8cc', GR) for z in (14, 21)]; n = n3(m, 12, 8, 6); c = (0, -3); [m.box(sx * 2.7 - .3, sx * 2.7 + .3, -3 + sy * 2.7 - .3, -3 + sy * 2.7 + .3, 21.5, 23.6, '#e4e0d4', GR) for sx in (-1, 1) for sy in (-1, 1)]
    for z0, z1, r, col in ((21.5, 27, 1.9, 8), (27.6, 31.6, 1.35, 6)):
        m.bar((*c, z0), (*c, z1), r * .68, '#d8d4c8', n, mat=GR); [m.bar((c[0] + r * math.cos(math.tau * i / col), c[1] + r * math.sin(math.tau * i / col), z0), (c[0] + r * math.cos(math.tau * i / col), c[1] + r * math.sin(math.tau * i / col), z1), .2, '#e4e0d4', n3(m, 7, 5, 3), mat=GR) for i in range(col)] if m.l < 2 else None; m.bar((*c, z1), (*c, z1 + .6), r * 1.22, '#dcd8cc', n, mat=GR, caps=True)
    m.bar((*c, 32.2), (*c, 41), 1.0, '#e4e0d4', n, .08, GR); m.ball((*c, 41.2), .35, '#c8a040', 1, 8, 5, gloss=.5); m.bar((*c, 41.4), (*c, 43), .05, '#c8a040', 5)
@model('ln', 'kiosk', 'out', 3.4, 2.6, 3.1, role='garage')
def _(m): m.box(-1.5, 1.5, -2.2, -.2, -.1, 2.5, '#1e3a2e', IR); m.box(-1.3, 1.3, -.2, -.17, 1.0, 2.2, '#3a3428', IR); m.box(-1.4, 1.4, -.2, .2, .92, 1.0, '#8a6a48', WD); slab(m, [(-1.7, .5, 2.5), (1.7, .5, 2.5), (1.7, -2.4, 2.8), (-1.7, -2.4, 2.8)], .08, '#1e3a2e', IR, 0)
@model('ln', 'mews', 'out', 6, 7, 6.8, role='shed')
def _(m): house(m, 6, 7, floors=2, fh=2.8, win_=[0, 2], wall='stock', dw=2.4, dx=-1, door='board', dc=W_, tp=2, trim='#f6f4ee', rk='slate', pitch=.35, out=.1, gab=0, ws='sash', base=0, side_win=0, back_win=0)
@model('ln', 'iron', 'yard', 3, .3, 1.5, role='fence')
def _(m): railings(m, -1.5, 1.5, 0, .1, 1.3); m.l == 2 and m.box(-1.5, 1.5, -.02, .02, 0, 1.3, '#2a2c2e', IR)
@model('ln', 'balustrade', 'yard', 3, .4, 1.1, role='wall')
def _(m): m.box(-1.5, 1.5, -.16, .16, -.4, .25, '#e4e0d4', GR, skip='u'); m.box(-1.5, 1.5, -.16, .16, .85, 1.02, '#e4e0d4', GR); N = n3(m, 10, 5, 0); [m.bar((-1.35 + 2.7 * i / max(1, N - 1), 0, .25), (-1.35 + 2.7 * i / max(1, N - 1), 0, .85), .085, '#e4e0d4', n3(m, 7, 5, 4), .06, GR) for i in range(N)]; m.l == 2 and m.box(-1.5, 1.5, -.08, .08, .25, .85, '#c8c4b8', GR)
exec(posts_gate('ln', '#e4e0d4', 'GR', 1.7, '#1a1c1e'))

if __name__ == '__main__':
    only = sys.argv[1:]; NOTE = 'tools/blender/homes/homes_new3.py'
    for k in KEYS:
        if not only or k in only: write(k, f'{INFO[k]["name"]}: {NOTE}')
    listed()
