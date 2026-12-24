"""[chalten treatment, 24 Dec 2026] Fitz Roy and Cerro Torre as pillars of granite: every spire is a bundle of closed, sharp-edged columns that stand deep in the mountain's foot, so nothing can gape.
They stand six kilometres nearer than life (the owner's choice), on the line the road takes towards them: from km 1 to km 21 the wall comes three times nearer.
Metres: u to the right and v away, as the rider sees them; z above the sea. foot(u, v) is the snow and rock they stand in, a surface; ground.py raises the land under it."""
import math
import numpy as np

HERE = (-49.2990, -72.9725); K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(HERE[0])); BEAR = math.radians(300)
R_, F_ = (-math.cos(BEAR + math.pi), math.sin(BEAR + math.pi)), (math.sin(BEAR), math.cos(BEAR)); R_ = (math.cos(BEAR), -math.sin(BEAR))      # (across to the right; straight ahead)
HEAD, TORRE = 3010, 2800; LOW, DOWN = 1130, 290      # (the heads below are drawn at their true heights and stand DOWN lower)
xy = lambda la, lo: ((lo - HERE[1]) * KX, (la - HERE[0]) * K)
latlon = lambda x, y: (HERE[0] + y / K, HERE[1] + x / KX)
uv = lambda x, y: (x * R_[0] + y * R_[1], x * F_[0] + y * F_[1])
en = lambda u, v: (u * R_[0] + v * F_[0], u * R_[1] + v * F_[1])
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
tri = lambda v: np.abs((v / math.pi) % 2 - 1) * 2 - 1

# the outline of Fitz Roy from the road: a long left shoulder that climbs in steps, a blunt slanting head, a sheer right side
FITZ = ((-860, 1850), (-740, 2130), (-640, 2350), (-560, 2470), (-450, 2790), (-350, 2960), (-285, 2990), (-215, 3110), (-120, 3285), (95, 3318), (165, 3185), (235, 3070), (310, 2990), (380, 2760), (450, 2520), (530, 2330), (610, 2090), (700, 1850))
U0, Z0 = np.array(FITZ).T
# (across, away), head, how thick at its foot, how many columns, how sharp (1: a needle)
SPIRES = {'poincenot': (-1190, 40, 3010, 300, 13, 1.), 'rafael': (-1560, 150, 2360, 190, 8, .9), 'exupery': (-1840, 40, 2570, 230, 9, .97), 'ese': (-2130, 170, 2120, 190, 7, .75), 'vois': (930, 170, 2150, 230, 7, .5), 'mermoz': (1360, 110, 2500, 420, 13, .42), 'guillaumet': (1960, 170, 2360, 330, 11, .7), 'este': (2330, 280, 2060, 250, 8, .6),
          'torre': (-3560, 200, 3090, 165, 9, .28), 'egger': (-3150, 270, 2640, 165, 7, .9), 'standhardt': (-2830, 330, 2350, 165, 6, .75), 'adela': (-4200, 420, 2080, 330, 9, .72), 'adelas': (-4600, 500, 2060, 380, 8, .66)}


def columns():
    """The rock as closed prisms, one for each pillar: at (u, v), ring (its outline at the foot of the wall), foot, top, wide (how much of the outline is left at its rings, foot to head), cut (how far its head slants, a share of its height), to (which way the high edge lies), tint, name, ice."""
    R = np.random.default_rng(3405); out = []
    def col(u, v, w, d, top, wide, cut, name, to=0., n=None, foot=None, ice=False, jit=.16, lean=None):
        n = n or int(R.integers(5, 8)); t = R.uniform(0, math.tau); P = [(math.cos(t + math.tau * (i + R.uniform(-jit, jit)) / n) * w / 2, math.sin(t + math.tau * (i + R.uniform(-jit, jit)) / n) * d / 2) for i in range(n)]
        out.append(dict(at=(u, v), ring=P, foot=foot if foot is not None else LOW - 520, top=top, wide=wide, cut=cut, to=to, tint=R.uniform(-1, 1), name=name, ice=ice, lean=R.uniform(-.03, .03) if lean is None else lean))
    U, Z = np.array(FITZ).T; line = lambda u: float(np.interp(u, U, Z)) - DOWN
    # Fitz Roy: five great pillars make the wall, their heads cut to the mountain's outline (kit.py wall), leaning in on each other; thinner ones close its steep sides
    for u, w, d, top, lean in ((-10, 400, 620, 0, 0), (-255, 330, 560, 0, .05), (215, 300, 560, 0, -.05), (-450, 280, 470, 0, .09), (385, 220, 460, 0, -.09), (-600, 260, 400, 0, .12), (510, 210, 390, 0, -.12), (-735, 240, 340, 0, .15), (610, 200, 320, 0, -.15)):
        col(u - lean * 500, 70, w * 1.12, d * 1.1, max(line(u - .3 * w), line(u), line(u + .3 * w)), (1.30, 1.14, 1.0, .90, .82), 0, 'fitz', lean=lean, n=8 if w > 390 else None, jit=.20)
    for u, v, w, top in ((-640, -150, 330, 2060), (-400, -300, 380, 2150), (-90, -360, 360, 2330), (210, -330, 340, 2120), (450, -220, 320, 2010), (-250, -470, 420, 1880), (60, -500, 380, 1830), (650, -60, 330, 1900), (-880, -40, 360, 1930)):
        col(u, v, w * 1.15, w * 1.3, top - DOWN, (1.8, 1.45, .92, .46, .10), .20, 'fitz', to=math.pi / 2 + R.uniform(-.9, .9), n=int(R.integers(4, 6)), jit=.22)
    # the needles: one body, broad at its foot and drawn to a point, two to five blades leaning on it
    for name, (u, v, head, thick, n, sharp) in SPIRES.items():
        head -= DOWN
        if name == 'torre':
            col(u, v, 350, 340, head, (1.7, 1.12, .82, .64, .47), .05, name, n=6, ice=True)
            for du, dv, w, top in ((-190, -40, 230, 2330), (150, -70, 210, 2460), (-40, -190, 240, 2180), (240, 20, 200, 2090), (-290, 30, 220, 1980)): col(u + du, v + dv, w, w * 1.2, top - DOWN, (1.6, 1.25, .74, .34, .08), .12, name, to=math.pi if du > 0 else 0, n=5)
            continue
        w = thick * 1.75; tip = .04 + .40 * (1 - sharp); col(u, v, w, w * .72, head, (2.1, 1.45, .70 + .1 * (1 - sharp), .27 + .3 * (1 - sharp), tip), .06, name, n=int(R.integers(4, 6)), lean=R.uniform(.06, .16) * (1 if R.uniform() < .5 else -1), jit=.27)
        for k in range(2 if n > 10 else 1):
            a = math.tau * (k + .5 + R.uniform(-.22, .22)) / (2 if n > 10 else 1) + math.pi; q = R.uniform(.42, .74); col(u + thick * .95 * math.cos(a) * (1.25 if sharp < .8 else 1), v + thick * .8 * math.sin(a), w * .74, w * .84, LOW + (head - LOW) * q, (2.0, 1.45, .74, .30, .05), .10, name, to=a + math.pi, n=int(R.integers(4, 6)), lean=-.10 * math.cos(a))
    # the wall the needles grow out of, and the crest between them: broad, low, broken
    for a, b, z in ((-2350, -930, 1500), (820, 2250, 1460), (-3950, -2720, 1520)):
        for u in np.arange(a, b, 215): col(u + R.uniform(-50, 50), 90 + R.uniform(-50, 60), R.uniform(330, 440), 330, z + R.uniform(-70, 260), (1.6, 1.3, .92, .62, .26), .20, 'crest', to=R.uniform(0, math.tau), n=5, lean=R.uniform(-.12, .12), jit=.24)
    for u in np.arange(-2700, 3350, 300):
        if -1000 < u < 760: continue
        col(u + R.uniform(-60, 60), 230 + R.uniform(-60, 60), R.uniform(420, 560), 420, 1320 + 330 * R.uniform() ** 1.4 - 330 * max(0, (abs(u) - 1900) / 1500), (1.7, 1.4, .8, .36, .06), .08, 'crest', n=5, lean=R.uniform(-.2, .2))
    for u in np.arange(-5400, -2600, 310): col(u + R.uniform(-60, 60), 400 + R.uniform(-60, 60), R.uniform(420, 580), 420, 1330 + 330 * R.uniform() ** 1.3 - 420 * max(0, (-u - 4100) / 1300), (1.7, 1.4, .8, .36, .06), .08, 'crest', n=5, lean=R.uniform(-.2, .2))
    return out


def noise(x, y, cell, seed):
    """smooth noise, −1 to 1        pure"""
    i, j = np.floor(x / cell), np.floor(y / cell); f, g = x / cell - i, y / cell - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    def h(a, b): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + seed * 1442695041) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def foot(u, v):
    """→ (height, how deep in a gully 0–1). The apron: spurs of dark rock, no two alike, with hanging glaciers between them, from the feet of the spires down to the hills; it dies away to both sides."""
    u, v = np.asarray(u, float), np.asarray(v, float); end = S(-7000, -3900, u) * S(4600, 900, u); front = np.maximum(0, -v - 220 - 160 * noise(u, v * 0, 700, 1)); back = np.maximum(0, v - 420); w = u + 170 * noise(u, v, 900, 2) + 60 * noise(u, v, 260, 3)
    ridge = lambda c, k: 1 - np.abs(noise(w, v * .22, c, k)) * 1.7; rib = np.clip(.60 * ridge(520, 4) + .28 * ridge(210, 5) + .12 * ridge(90, 6), 0, 1); deep = S(-60, 420, front) * S(3300, 1700, front)
    crest = 1250 + 210 * np.exp(-((u + 60) / 800) ** 2) + 120 * noise(u, v * 0, 520, 7) + 90 * np.exp(-((u + 3500) / 500) ** 2) + 60 * np.exp(-((u + 1300) / 300) ** 2); h = crest - .50 * front ** .985 + 330 * (rib - .52) * (.35 + .65 * deep) + 26 * noise(u, v, 60, 8) * deep - .8 * back
    return 420 + (h - 420) * end, (1 - rib) * (.4 + .6 * deep)
