"""[sleepy hollow, 28 Dec 2026] What stands beside the road, chapter by chapter, in the plan's own metres (plan.py): houses, farms, walls, tables, lanterns, graves; the people; the lamps' light. Every thing also keeps its ground free of trees (woods.py)."""
import math
import numpy as np
from . import land, plan, way
KEEP = []      # [x, y, r]: ground without trees
ITEMS, LIGHTS, PEOPLE = [], [], []
R = np.random.default_rng(1790)
FOOT = {'sh_stonehouse': 9, 'sh_whitehouse': 8, 'sh_redhouse': 8, 'sh_greyhouse': 9, 'sh_tanhouse': 8, 'sh_barn': 11, 'sh_manor': 12, 'sh_mill': 9, 'sh_school': 8, 'sh_churchlit': 13, 'sh_table': 4, 'sh_wagon': 3, 'sh_well': 3, 'sh_shock': 1.5, 'sh_tree': 9}
GLOW = {'sh_rope': (12, .8), 'sh_overroad': (13, .85), 'sh_stonehouse': (15, .8), 'sh_whitehouse': (15, .85), 'sh_redhouse': (14, .75), 'sh_greyhouse': (15, .8), 'sh_tanhouse': (14, .75), 'sh_barn': (19, 1.1), 'sh_manor': (20, .8), 'sh_mill': (17, .95), 'sh_school': (12, .6), 'sh_lantern': (9, .95), 'sh_handlamp': (6, .7), 'sh_jack': (3.6, .7), 'sh_jacks': (5.5, .8), 'sh_table': (6, .55)}
_x = lambda a, b: dict(zip(('lat', 'lon'), way.ll(a, b)))


def light(x, y, r, p=.8, color='#ffb765'): LIGHTS.append({**_x(x, y), 'r': r, 'color': color, 'p': p})
def yaw(v): return math.degrees(math.atan2(-v[0], v[1])) % 360      # a model's front (−z) towards the plan's vector v
def put(asset, m, right, face='road', turn=0, scale=1.0, up=0.0, lit=None, keep=None, **o):
    """a thing at plan metre m, so many metres right of the road's middle (− left); face: road | along | away | a point (x, y)"""
    p, u = plan.off(m, right), plan.way(m); n = np.array((u[1], -u[0])) * (-1 if right > 0 else 1); v = {'road': n, 'along': u, 'away': -n}.get(face) if isinstance(face, str) else np.array(face, float) - p; return at(asset, *p, yaw(v) + turn, scale, up, lit, keep, v, **o)
def at(asset, px, py, deg=0, scale=1.0, up=0.0, lit=None, keep=None, front=None, **o):
    ITEMS.append({'asset': asset, 'll': [round(q, 7) for q in plan.ll(px, py)], 'yaw': round(deg % 360, 1), **({'scale': scale} if scale != 1 else {}), **({'up': round(up, 2)} if up else {}), **o}); r = keep if keep is not None else FOOT.get(asset, 0) * scale
    if r: KEEP.append((px, py, r + 2.5))
    g = GLOW.get(asset) if lit is None else (lit if isinstance(lit, tuple) else None)
    if g:
        f = np.array((-math.sin(math.radians(deg)), math.cos(math.radians(deg)))) * (FOOT.get(asset, 0) * .72 if asset in FOOT and asset != 'sh_table' else .5 if asset == 'sh_lantern' else 0); light(px + f[0], py + f[1], g[0] * scale ** .5, g[1])
    return px, py
def run(asset, a, b, right, step, skip=(), lat=None, **o):
    """a fence or a wall along the road from a to b"""
    n = int((b - a) / step)
    for i in range(n):
        m = a + (i + .5) * step; r = right + (lat(m) if lat else 0)
        if any(q - w < m < q + w for q, w in skip): continue
        p, q = plan.off(m - step / 2, r), plan.off(m + step / 2, r); v = q - p; s = np.hypot(*v) / step; at(asset, *((p + q) / 2), yaw((v[1], -v[0]) if right < 0 else (-v[1], v[0])), round(float(min(1.25, max(.8, s))), 3), **o)
def folk(m, right, count, pose='talk', wide=2.5, along=5, face='road', **o): PEOPLE.append({'atM': way.m(m), 'side': 'left' if right < 0 else 'right', 'lat': [round(max(4.6, abs(right) - wide), 1), round(abs(right) + wide, 1)], 'alongM': along, 'count': count, 'pose': pose, 'face': face, **o})
FIRES = []
def fire(p, size=2.4): at('sh_logpile', *p, 0, keep=5); FIRES.append(p); light(*p, 27, 1.25, '#ff9a48'); light(*p, 11, .7, '#ff8a3a')
def lamp(m, right, **o): put('sh_lantern', m, right, 'road', **o)


def party():
    """0–12 %: the harvest party in the last red light"""
    put('sh_stonehouse', 128, -19); put('sh_barn', 196, 26, scale=1.05); put('sh_well', 74, -13); put('sh_table', 96, 10.5, 'road'); put('sh_table', 112, 13.5, 'road', turn=4); put('sh_table', 158, -11.5, 'road'); put('sh_table', 172, -11.0, 'road', turn=-3); put('sh_wagon', 58, 12, 'along', 25); put('sh_wagon', 246, -13, 'along', 160)
    for m, r in ((22, -6.2), (48, 6.4), (84, -6.4), (120, 6.2), (150, -6.4), (186, 7.0), (222, -6.2), (262, 6.2)): lamp(m, r)
    folk(14, -7.6, 8, 'greet', 1.6, 7, kids=.25); folk(28, 7.8, 9, 'greet', 1.8, 8, kids=.2); folk(56, -7.6, 8, 'greet', 1.6, 8, kids=.2); folk(100, 8.6, 14, 'talk', 2.4, 10, 'around', kids=.2, lamps=.2); folk(142, 13.4, 15, 'dance', 3.6, 3, 'around', kids=.1); folk(140, 7.2, 8, 'talk', .9, 8, 'around'); folk(120, -8.6, 10, 'talk', 2.2, 8, kids=.2); folk(164, -7.6, 12, 'greet', 1.4, 9, kids=.2); folk(196, 8.0, 12, 'greet', 1.8, 9, kids=.2, lamps=.3); folk(228, -7.6, 9, 'greet', 1.4, 7, kids=.4); folk(250, 7.6, 5, 'greet', 1.2, 4, kids=.3)
    put('sh_overroad', 72, 0, 'along'); put('sh_overroad', 176, 0, 'along'); [put('sh_rope', m, r, 'road') for m, r in ((104, 15.8), (92, 8.2), (164, -14.2), (150, -9.2))]
    fire(plan.off(142, 13.4), 2.6)
    put('sh_jacks', 214, 7.4); put('sh_jack', 20, 6.6); put('sh_pumpkins', 64, -8.5); put('sh_pumpkins', 180, 8.2, scale=1.2); put('sh_pumpkins', 252, 8.4, scale=1.3); put('sh_shock', 30, -11); put('sh_shock', 32, 13); put('sh_shock', 218, 13, scale=1.15); put('sh_shock', 224, 16.5)
    run('sh_rail', 270, 474, -8.6, 6, skip=((372, 8),)); run('sh_rail', 276, 520, 8.8, 6); put('sh_gate', 372, -8.6)
    for i in range(34): m = 300 + (i % 12) * 17 + 5 * R.random(); put('sh_shock', m, 15 + (i // 12) * 13 + 4 * R.random(), 'road', turn=360 * R.random(), scale=round(.9 + .3 * R.random(), 2))      # stooks in rows over the field
    put('sh_scarecrow', 428, 13.5, plan.at(400), scale=1.7, keep=5)      # (find 1: he looks at the road; seen again he looks at you)
    # the orchard, its press and cart; a second farm
    run('sh_wall', 560, 790, -8.8, 5, skip=((640, 7),)); put('sh_gate', 640, -8.8); put('sh_wagon', 612, 11.5, 'along', 12); put('sh_pumpkins', 626, 9.6, scale=1.2); lamp(640, -7.6)
    put('sh_redhouse', 866, 21); put('sh_barn', 918, -30, scale=.92, turn=8); lamp(850, 7.2); lamp(898, -7.2); put('sh_well', 884, 14); put('sh_table', 876, 11, lit=(5, .4)); folk(858, 8.8, 6, 'greet', 1.8, 6, kids=.4); folk(906, -9.5, 5, 'talk', 2, 5, 'around'); put('sh_jack', 842, 6.8); run('sh_rail', 800, 844, 8.8, 6); run('sh_rail', 940, 1090, -9, 6); run('sh_rail', 930, 1060, 9, 6); put('sh_scarecrow2', 1012, 14, plan.at(985), scale=1.7, keep=5)
    for i in range(20): put('sh_shock', 952 + (i % 7) * 15 + 5 * R.random(), -(16 + (i // 7) * 13 + 4 * R.random()), turn=360 * R.random())


def hudson():
    """12–33 %: down to the river: a tenant farm, a landing with sloops at anchor, lamps on the water"""
    put('sh_tanhouse', 1246, -22); lamp(1232, -7.2); put('sh_shock', 1262, -12); folk(1240, -8.8, 3, 'greet', 1.4, 3); run('sh_rail', 1130, 1220, -8.8, 6); run('sh_wall', 1280, 1500, 8.6, 5); put('sh_milestone', 1392, 7.0, plan.at(1370), scale=1.0); run('sh_rail', 1540, 1720, -8.8, 6); put('sh_wagon', 1600, 12, 'along', -20); lamp(1760, 6.8)
    S = [(-1105, -2380, 200, 1.0), (-1260, -2150, 170, 1.0), (-1085, -1930, 185, 1.05), (-1330, -1700, 20, 1.0), (-1120, -1480, 190, 1.0), (-1230, -1190, 175, 1.0), (-1075, -1010, 200, .9), (-1500, -2420, 160, 1.05), (-1560, -1360, 190, 1.05)]
    for x, y, d, k in S: x += 88; at('sh_sloop', x, y, d, k, y=-.15); light(x, y, 26, .5)
    # the landing: a jetty from the bank, a storehouse, barrels, a lamp at its end
    y0 = -1905.; sx = float(np.interp(y0, *np.array(sorted((b, a) for a, b in land.RIVER)).T)); [at('sh_dock', sx - 4 - 18 * i, y0, 90, y=1.0) for i in range(2)]; at('sh_tanhouse', sx + 26, y0 + 20, yaw((-.2, -1)), .95); at('sh_lantern', sx + 9, y0 + 4, 40, 1.2); at('sh_wagon', sx + 22, y0 - 10, 70); PEOPLE.append({'atM': 0, 'at': way.ll(sx + 16, y0 + 1), 'yM': 1.7, 'faceDeg': 90, 'side': 'right', 'lat': [9, 15], 'alongM': 4, 'count': 4, 'pose': 'talk', 'face': 'around'})
    m = plan.find(-800, -1905); put('sh_whitehouse', m + 46, 24); lamp(m - 6, -6.6); lamp(m + 30, 6.8); folk(m + 36, 8.8, 5, 'greet', 1.6, 5); put('sh_jacks', m + 22, 7.6); put('sh_signpost', m - 14, -7.2, 'along')
    run('sh_rail', 2090, 2320, -8.4, 6); run('sh_wall', 2700, 2900, 8.4, 5); run('sh_rail', 2960, 3150, -8.4, 6); put('sh_wagon', 2830, -12, 'along', 170); put('sh_greyhouse', 3046, 25); lamp(3034, 7.0); put('sh_well', 3066, 13); folk(3040, 8.8, 3, 'greet', 1.2, 3)


def mill():
    """33–50 %: the manor by its brook, the mill and its pond, the church across the water"""
    at('sh_manor', -672, -566, yaw((.55, -.83))); lamp(3700, -7.0); lamp(3768, -7.0); run('sh_wall', 3560, 3860, 8.4, 5); run('sh_wall', 3640, 3850, -9.0, 5, skip=((3734, 6),)); folk(3742, -9.4, 6, 'greet', 1.8, 6)
    # the mill stands at the pond's western end, over the way out of the water; its wheel on the brook's side
    c = np.array((-498., -396.)); v = np.array((.30, -.954)); at('sh_mill', *c, yaw(v)); side = np.array((-v[1], v[0])); w = c + side * -6.9 * -1; a = yaw(side); at('sh_wheel', *w, a, 1.15, up=2.2, spin={'rpm': 5, 'up': 2.6}, keep=6); at('sh_wagon', *(c + v * 13 + side * 6), 120); at('sh_lantern', *(c + v * 11 - side * 3), a, 1.1)
    m = plan.find(-498, -500); folk(m, -13, 5, 'talk', 3, 5, 'around'); folk(m + 34, -9.2, 4, 'greet', 1.4, 4); lamp(m + 6, -7.2); lamp(m + 60, -7.0); put('sh_jack', m + 26, -7.0)
    run('sh_rail', m + 74, m + 330, -8.0, 6); run('sh_wall', 4060, 4420, 8.6, 5)
    put('sh_redhouse', 4560, 24); lamp(4548, 7.0); run('sh_rail', 4640, 4860, -8.6, 6); put('sh_shock', 4730, 13); put('sh_shock', 4742, 17); put('sh_shock', 4752, 12.5); put('sh_shock', 4766, 16); put('sh_wagon', 4820, 11.5, 'along', 8)


def village():
    """50–62 %: the lane goes to bed: lit windows, then fewer, then none; the schoolhouse"""
    H = ['sh_whitehouse', 'sh_stonehouse', 'sh_redhouse', 'sh_greyhouse', 'sh_tanhouse', 'sh_whitehouse', 'sh_stonehouse', 'sh_redhouse', 'sh_greyhouse', 'sh_whitehouse', 'sh_tanhouse', 'sh_stonehouse']
    for i, a in enumerate(H): m = 4940 + i * 58; s = -1 if i % 2 else 1; put(a, m, s * (17.5 + 3 * R01(i)), turn=6 * (R01(i + 4) - .5))
    for i in range(13): lamp(4914 + i * 54, (6.8 if i % 2 else -6.8))
    folk(4950, 8.6, 7, 'greet', 1.6, 6, kids=.2); folk(5004, -8.6, 5, 'talk', 1.6, 4, 'around'); folk(5118, 8.8, 5, 'greet', 1.6, 4, kids=.3); folk(5236, -8.8, 3, 'talk', 1.4, 3, 'around'); folk(5352, 8.8, 2, 'talk', 1.0, 2, 'around')
    put('sh_well', 5090, -13); put('sh_jacks', 5150, -7.8); put('sh_jack', 5024, 7.0); put('sh_pumpkins', 5210, 8.0); put('sh_wagon', 5290, 11.5, 'along', 6); put('sh_barn', 5416, -30, scale=.9)
    run('sh_rail', 4972, 5030, 8.6, 6); run('sh_rail', 5090, 5150, 8.6, 6); run('sh_wall', 5140, 5240, -8.6, 5, skip=((5150, 5),)); run('sh_wall', 5300, 5400, -8.6, 5); run('sh_rail', 5440, 5560, 8.6, 6)
    put('sh_wallfaces', 5668, 7.8, scale=1.0); put('sh_cat', 5604, -7.6, 'road', scale=1.0); run('sh_wall', 5610, 5640, -7.8, 5); run('sh_wall', 5574, 5600, -7.8, 5); put('sh_darkhouse', 5744, 19); put('sh_darkhouse', 5800, -20); run('sh_wall', 5650, 5790, 8.4, 5, skip=((5668, 6),)); run('sh_rail', 5820, 5900, -8.4, 6)
    put('sh_school', 5948, -17); lamp(5932, -7.0); put('sh_well', 5974, -12); run('sh_rail', 5990, 6110, -8.6, 6); run('sh_rail', 5880, 6060, 8.6, 6); put('sh_shock', 6010, 12); put('sh_shock', 6022, 15)


def hollow():
    """62–78 %: the great tree, the brook, the owl; nobody"""
    p = plan.off(6318, -15.5); at('sh_tree', *p, yaw(plan.way(6318)) + 78, 1.0, keep=13); put('sh_lantern', 6190, 6.8); put('sh_milestone', 6240, 6.8, plan.at(6214), scale=1.15)
    run('sh_wall', 6130, 6280, 8.6, 5); run('sh_broken', 6400, 6560, -8.4, 5); put('sh_signpost', 6600, 7.2, 'along'); run('sh_broken', 6660, 6820, 8.6, 5); run('sh_rail', 6880, 7010, -8.6, 6); put('sh_gate', 7022, -8.6); put('sh_ruin', 7090, 22, turn=-14); run('sh_broken', 7060, 7130, 8.8, 5); put('sh_wagon', 7204, -11, 'along', 24)
    run('sh_wall', 7290, 7420, 8.6, 5); run('sh_broken', 7440, 7560, -8.8, 5)
    # the old burying ground on the left, a low wall about it
    C = plan.CHASE
    for i in range(38):
        m, r = C - 118 + (i % 10) * 11.5 + 4 * R.random(), -(13.5 + (i // 10) * 6.5 + 2.4 * R.random()); put(f'sh_grave{i % 4}', m, r, 'road', turn=float(R.uniform(-14, 14)), scale=round(1.15 + .35 * R.random(), 2))
    run('sh_wall', C - 130, C - 6, -9.0, 5, skip=((C - 66, 4),)); put('sh_gate', C - 66, -9.0)


def chase():
    """78–95 %: walls, a broken gate, a cart left in haste, stooks under the moon, a ruin, and the white church ahead"""
    C, B = plan.CHASE, plan.BRIDGE
    run('sh_broken', C + 60, C + 230, 8.8, 5); run('sh_wall', C + 300, C + 470, 9.0, 5); put('sh_gate', C + 250, 8.8); put('sh_wagon', C + 392, -12.5, 'along', 150, tilt=False); put('sh_jack', C + 398, -9.6); run('sh_wall', C + 480, C + 660, -9.6, 5); put('sh_ruin', C + 560, 24, turn=12)
    for i in range(26): put('sh_shock', C + 720 + (i % 9) * 17 + 5 * R.random(), -(13 + (i // 9) * 12 + 4 * R.random()), turn=360 * R.random(), scale=round(.95 + .3 * R.random(), 2))
    run('sh_rail', C + 700, C + 880, -9.4, 6); put('sh_scarecrow2', C + 806, -12, plan.at(C + 770), scale=1.75, keep=5); put('sh_signpost', C + 930, -7.4, 'along')
    pass; run('sh_wall', C + 1230, C + 1330, 8.8, 5); run('sh_wall', C + 1360, B - 190, 8.8, 5); run('sh_rail', B - 130, B - 26, 8.2, 6); lamp(B - 34, 5.6)


def home():
    """95–100 %: over the bridge, a quiet lane, and everybody there with a lantern"""
    B, E = plan.BRIDGE, plan.END
    pass
    lamp(B + 30, 5.8); run('sh_rail', B + 34, B + 130, -7.6, 6); run('sh_wall', B + 40, B + 170, 7.8, 5); lamp(B + 104, -6.6); lamp(B + 166, 6.4)
    for m, r in ((B + 205, -6.0), (B + 228, 6.0), (B + 252, -6.0), (B + 276, 6.0), (B + 300, -6.0), (B + 324, 6.0), (B + 348, -6.0), (B + 372, 6.0), (B + 396, -6.0), (B + 420, 6.0), (B + 444, -6.0)): lamp(m, r)
    put('sh_whitehouse', B + 268, -21); put('sh_stonehouse', B + 330, -22); put('sh_redhouse', B + 392, -22); put('sh_greyhouse', B + 452, -21); put('sh_jacks', B + 296, -7.8); put('sh_pumpkins', B + 352, 8.0, scale=1.2); put('sh_jack', B + 402, 6.9); put('sh_table', B + 412, -11.5); put('sh_table', B + 430, -11.0); put('sh_well', B + 304, -12)
    for m, r, n in ((B + 212, -8.2, 5), (B + 236, 8.2, 6), (B + 262, -8.2, 8), (B + 288, 8.4, 9), (B + 318, -8.4, 9), (B + 346, 8.6, 11), (B + 372, -8.6, 11), (B + 400, 8.8, 13), (B + 424, -8.6, 14), (B + 446, 8.8, 14)): folk(m, r, n, 'greet', 2.2, 9, kids=.2, lamps=.42)
    folk(B + 418, -17, 13, 'dance', 3.4, 3, 'around'); fire(plan.off(B + 418, -17), 2.4); [put('sh_overroad', B + q, 0, 'along') for q in (226, 330, 434)]
R01 = lambda k: (k * .6180339 + .137) % 1


def graveyard():
    """the churchyard on its knoll: stones on the church's far and near side, well off the road, and lamps along the path up to the door"""
    for i in range(34):
        a, r = 2.399 * i, 19 + 13 * R01(i * 3); x, y = math.cos(a) * r, math.sin(a) * r * .9
        if y < -8 and x < 6 or np.min(np.hypot(plan.L[:, 0] - x, plan.L[:, 1] - y)) < 13: continue
        at(f'sh_grave{i % 4}', x, y, 90 + 20 * (R01(i) - .5), round(1.1 + .3 * R01(i + 7), 2))
    d = plan.at(plan.END - 30); n = d / np.hypot(*d); [at('sh_lantern', *(n * k + np.array((-n[1], n[0])) * (2.2 if j % 2 else -2.2)), yaw(-n), .95) for j, k in enumerate((17, 28, 39, 50, 61, 72))]; light(0, -9, 26, .8); light(-9, 0, 24, .8); light(9, 3, 22, .7); KEEP.append((0, 0, 46))


def apply(S):
    [f() for f in (party, hudson, mill, village, hollow, chase, home, graveyard)]
    S['roadKit'] = {'kit': 'models/sleepyhollow/street.json', 'items': ITEMS, 'lie': {'sh_rail': 6, 'sh_wall': 5, 'sh_broken': 5}, 'fade': True, 'shadow': {'none': ['sh_dock', 'sh_sloop']}}
    S['roadsidePeople'] = PEOPLE; hy = lambda p: round(float(land.heights(*np.meshgrid(np.array([p[0] - 5., p[0]]), np.array([p[1] + 5., p[1]])), 5)[1, 1]) + .25, 2); S['shoreFires'] = {'points': [[*(round(q, 7) for q in plan.ll(*p)), hy(p)] for p in FIRES], 'dry': True, 'fromM': -50, 'fullM': -10, 'sizeM': 2.1, 'farK': .004, 'smokeM': 20, 'smoke': .22, 'windDeg': 240}; S['people'] = {'region': 'colonial', 'tempC': 11}; S['lanternLight'] = {'points': LIGHTS, 'cellM': 3, 'k': 1}
