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


def light(x, y, r, p=.8, color='#ffc68a'): LIGHTS.append({**_x(x, y), 'r': r, 'color': color, 'p': p})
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
def fire(p, size=2.4): at('sh_logpile', *p, 0, keep=5); FIRES.append(p); light(*p, 26, .85, '#ffae6a'); light(*p, 11, .5, '#ff9a4a')
def lamp(m, right, **o): put('sh_lantern', m, right, 'road', **o)


def party():
    """0–12 %: the harvest party in the last red light"""
    put('sh_stonehouse', 128, -19); put('sh_barn', 196, 26, scale=1.05); put('sh_well', 74, -13); put('sh_table', 96, 10.5, 'road'); put('sh_table', 112, 13.5, 'road', turn=4); put('sh_table', 158, -11.5, 'road'); put('sh_table', 172, -11.0, 'road', turn=-3); put('sh_wagon', 66, 12.5, 'along', 25); put('sh_wagon', 246, -13, 'along', 160)
    for m, r in ((22, -6.2), (48, 6.4), (84, -6.4), (120, 6.2), (150, -6.4), (186, 7.0), (222, -6.2), (262, 6.2)): lamp(m, r)
    [folk(8 + 19 * i, s * 7.2, 7, 'greet', 1.5, 9, kids=.2, lamps=.15) for i in range(5) for s in (-1, 1)]; put('sh_whitehouse', 36, 18.5, turn=-6); put('sh_table', 22, -11.5); put('sh_table', 40, -11.0, turn=4); put('sh_rope', 31, -14.8, 'road'); folk(100, 8.6, 14, 'talk', 2.4, 10, 'around', kids=.2, lamps=.2); folk(142, 13.4, 15, 'dance', 3.6, 3, 'around', kids=.1); folk(140, 7.2, 8, 'talk', .9, 8, 'around'); folk(120, -8.6, 10, 'talk', 2.2, 8, kids=.2); folk(164, -7.6, 12, 'greet', 1.4, 9, kids=.2); folk(196, 8.0, 12, 'greet', 1.8, 9, kids=.2, lamps=.3); folk(228, -7.6, 9, 'greet', 1.4, 7, kids=.4); folk(250, 7.6, 5, 'greet', 1.2, 4, kids=.3)
    put('sh_overroad', 72, 0, 'along'); put('sh_overroad', 176, 0, 'along'); [put('sh_rope', m, r, 'road') for m, r in ((104, 15.8), (92, 8.2), (164, -14.2), (150, -9.2))]
    fire(plan.off(142, 13.4), 2.6)
    put('sh_jacks', 214, 7.4); put('sh_jack', 20, 6.6); put('sh_pumpkins', 64, -8.5); put('sh_pumpkins', 180, 8.2, scale=1.2); put('sh_pumpkins', 252, 8.4, scale=1.3);  put('sh_shock', 218, 13, scale=1.15); put('sh_shock', 224, 16.5)
    run('sh_rail', 270, 474, -8.6, 6, skip=((372, 8),)); run('sh_rail', 276, 520, 8.8, 6); put('sh_gate', 372, -8.6)
    for i in range(34): m = 300 + (i % 12) * 17 + 5 * R.random(); put('sh_shock', m, 21 + (i // 12) * 13 + 4 * R.random(), 'road', turn=360 * R.random(), scale=round(.9 + .3 * R.random(), 2))      # stooks in rows over the field
    [run('sh_corn', 316, 414, q, 6) for q in (12.0, 14.0, 16.0)]; [run('sh_corn', 470, 548, q, 6) for q in (-11.5, -13.5, -15.5)]; [run('sh_corn', 1134, 1212, q, 6) for q in (11.5, 13.5, 15.5)]; [put('sh_ladder', m, q, turn=40 * i) for i, (m, q) in enumerate(((590, 15), (668, 17), (706, 14), (742, 18)))]
    put('sh_scarecrow', 428, 13.5, plan.at(400), scale=1.7, keep=5)      # (find 1: he looks at the road; seen again he looks at you)
    # the orchard, its press and cart; a second farm
    run('sh_wall', 560, 790, -8.8, 5, skip=((640, 7),)); put('sh_gate', 640, -8.8); put('sh_wagon', 612, 11.5, 'along', 12); put('sh_pumpkins', 626, 9.6, scale=1.2); lamp(640, -7.6)
    put('sh_redhouse', 866, 21); put('sh_barn', 918, -30, scale=.92, turn=8); lamp(850, 7.2); lamp(898, -7.2); put('sh_well', 884, 14); put('sh_table', 876, 11, lit=(5, .4)); folk(858, 8.8, 6, 'greet', 1.8, 6, kids=.4); folk(906, -9.5, 5, 'talk', 2, 5, 'around'); put('sh_jack', 842, 6.8); run('sh_rail', 800, 844, 8.8, 6); run('sh_rail', 940, 1090, -9, 6); run('sh_rail', 930, 1060, 9, 6); put('sh_scarecrow2', 1012, 14, plan.at(985), scale=1.7, keep=5)
    for i in range(20): put('sh_shock', 952 + (i % 7) * 15 + 5 * R.random(), -(16 + (i // 7) * 13 + 4 * R.random()), turn=360 * R.random())


def hudson():
    """12–33 %: down to the river: a tenant farm, a landing with sloops at anchor, lamps on the water"""
    put('sh_tanhouse', 1246, -22); lamp(1232, -7.2); put('sh_shock', 1262, -12); folk(1240, -8.8, 3, 'greet', 1.4, 3); run('sh_rail', 1130, 1220, -8.8, 6); run('sh_wall', 1280, 1500, 8.6, 5); put('sh_milestone', 1392, 7.0, plan.at(1370), scale=1.0); run('sh_rail', 1540, 1720, -8.8, 6); put('sh_wagon', 1600, 12, 'along', -20); lamp(1760, 6.8)
    S = [(-1105, -2380, 200, 1.0), (-1260, -2150, 170, 1.0), (-1085, -1930, 185, 1.05), (-1330, -1700, 20, 1.0), (-1120, -1480, 190, 1.0), (-1230, -1190, 175, 1.0), (-1075, -1010, 200, .9), (-1500, -2420, 160, 1.05), (-1560, -1360, 190, 1.05)]
    for x, y, d, k in S: x += 122; k *= 1.2; at('sh_sloop', x, y, d, k, y=-.15); light(x, y, 26, .5)
    put('sh_wagon', 1652, -12, 'along', 12); lamp(1664, -6.8); folk(1658, -9.4, 3, 'greet', 1.2, 3, lamps=.4); [put('sh_shock', 1690 + 13 * i, 14 + 4 * (i % 2), turn=70 * i, scale=1.15) for i in range(6)]
    put('sh_barn', 2372, 25, turn=-8); lamp(2356, 6.8); put('sh_wagon', 2388, 12, 'along', 20); folk(2362, 8.6, 4, 'greet', 1.4, 4); put('sh_stonehouse', 2588, 22, turn=6); lamp(2572, 6.8); put('sh_jacks', 2600, 7.8); lamp(3176, 6.8); put('sh_wagon', 3196, 11.5, 'along', 172); put('sh_cordwood', 2296, 10.5); put('sh_boulders', 2640, -13); put('sh_boulders', 2920, 14); put('sh_fallen', 3230, 14, 'along', 10)
    put('sh_redhouse', 1986, 20, turn=10); lamp(1972, 7.0); run('sh_rail', 1900, 1960, 8.6, 6); put('sh_well', 2010, 12); folk(1978, 8.8, 4, 'greet', 1.3, 4); [put('sh_corn', 1800 + 6 * i, q) for i in range(12) for q in (11, 13, 15)]
    y1 = -1330.; s1 = float(np.interp(y1, *np.array(sorted((b, a) for a, b in land.RIVER)).T)); at('sh_dock', s1 - 4, y1, 90, y=1.0); at('sh_sloop', s1 - 16, y1 - 6.4, 84, 1.0, y=-.15); at('sh_lantern', s1 + 7, y1 + 3, 40, 1.2); light(s1 - 14, y1, 18, .5); at('sh_tanhouse', s1 + 20, y1 + 17, yaw((-.2, -1)), .85)
    # the landing: a jetty from the bank, a storehouse, barrels, a lamp at its end
    y0 = -1905.; sx = float(np.interp(y0, *np.array(sorted((b, a) for a, b in land.RIVER)).T)); [at('sh_dock', sx - 4 - 18 * i, y0, 90, y=1.0) for i in range(2)]; at('sh_sloop', sx - 34, y0 - 6.5, 90, 1.15, y=-.15); light(sx - 30, y0, 20, .6); at('sh_tanhouse', sx + 26, y0 + 20, yaw((-.2, -1)), .95); at('sh_lantern', sx + 9, y0 + 4, 40, 1.2); at('sh_wagon', sx + 22, y0 - 10, 70); PEOPLE.append({'atM': 0, 'at': way.ll(sx + 16, y0 + 1), 'yM': 1.7, 'faceDeg': 90, 'side': 'right', 'lat': [9, 15], 'alongM': 4, 'count': 4, 'pose': 'talk', 'face': 'around'})
    m = plan.find(-800, -1905); put('sh_whitehouse', m + 46, 24); lamp(m - 6, -6.6); lamp(m + 30, 6.8); folk(m + 36, 8.8, 5, 'greet', 1.6, 5); put('sh_jacks', m + 22, 7.6); put('sh_signpost', m - 14, -7.2, 'along')
    run('sh_rail', 2090, 2320, -8.4, 6); run('sh_wall', 2700, 2900, 8.4, 5); run('sh_rail', 2960, 3150, -8.4, 6); put('sh_wagon', 2830, -12, 'along', 170); put('sh_greyhouse', 3046, 25); lamp(3034, 7.0); put('sh_well', 3066, 13); folk(3040, 8.8, 3, 'greet', 1.2, 3)


def mill():
    """33–50 %: the manor by its brook, the mill and its pond, the church across the water"""
    # the way to the mill: cider pressed by a fire, carts of grain under lanterns, sacks and pumpkins at the wayside, a cottage of the miller's man
    fire(plan.off(3350, -13), 1.8); put('sh_wagon', 3338, -11, 'along', 14); put('sh_cordwood', 3364, -12); put('sh_table', 3352, -9.8); folk(3352, -10.5, 7, 'talk', 1.6, 6, 'around', lamps=.2); put('sh_pumpkins', 3372, -8.0, scale=1.3); lamp(3328, 6.6)
    put('sh_tanhouse', 3508, 19, turn=-5); put('sh_well', 3486, 12); lamp(3496, 6.8); folk(3500, 8.2, 4, 'greet', 1.2, 4, kids=.3); put('sh_jacks', 3522, 7.8); put('sh_overroad', 3560, 0, 'along')
    put('sh_wagon', 3604, -8.6, 'along', 178); put('sh_handlamp', 3608, -7.0, up=1.4); folk(3598, -7.2, 3, 'talk', .8, 2, lamps=.9); [put('sh_shock', 3560 + 9 * i, -14 - 3 * (i % 3), turn=50 * i, scale=1.15) for i in range(9)]; lamp(3632, 6.8); put('sh_overroad', 3690, 0, 'along')
    lamp(3930, 6.6); put('sh_cordwood', 3408, 10.5); put('sh_cordwood', 3416, 12.8, turn=6); fire(plan.off(3436, 13), 1.6); put('sh_wagon', 3452, 13, 'along', 200); put('sh_snag', 3530, -10.5, plan.at(3505)); put('sh_fallen', 3590, -13, 'along', -8)
    at('sh_manor', -672, -566, yaw((.55, -.83))); lamp(3700, -7.0); lamp(3768, -7.0); run('sh_rail', 3530, 3640, 8.6, 6); run('sh_wall', 3700, 3860, 8.4, 5); run('sh_wall', 3660, 3850, -9.0, 5, skip=((3734, 6),)); folk(3742, -9.4, 6, 'greet', 1.8, 6)
    # the mill stands at the pond's western end, over the way out of the water; its wheel on the brook's side
    c = np.array((-510., -476.)); v = np.array((.45, -.893)); at('sh_mill', *c, yaw(v)); side = np.array((-v[1], v[0])); w = c + side * -6.9 * -1; a = yaw(side); at('sh_wheel', *w, a, 1.15, up=2.2, spin={'rpm': 5, 'up': 2.6}, keep=6); at('sh_wagon', *(c + v * 13 + side * 6), 120); at('sh_lantern', *(c + v * 11 - side * 3), a, 1.1)
    m = plan.find(-480, -520); folk(m, -13, 5, 'talk', 3, 5, 'around'); folk(m + 34, -9.2, 4, 'greet', 1.4, 4); lamp(m + 6, -7.2); lamp(m + 60, -7.0); put('sh_jack', m + 26, -7.0)
    run('sh_rail', m + 74, m + 116, -8.0, 6); run('sh_wall', 4060, 4420, 8.6, 5)
    put('sh_redhouse', 4560, 24); lamp(4548, 7.0); put('sh_whitehouse', 4704, 23, turn=-6); lamp(4690, 6.8); put('sh_pumpkins', 4712, 8.4, scale=1.3); run('sh_rail', 4640, 4860, -8.6, 6); put('sh_shock', 4730, 13); put('sh_shock', 4742, 17); put('sh_shock', 4752, 12.5); put('sh_shock', 4766, 16); put('sh_wagon', 4820, 11.5, 'along', 8)


def village():
    """50–62 %: the lane goes to bed: lit windows, then fewer, then none; the schoolhouse"""
    F = ['sh_whitehouse', 'sh_stonehouse', 'sh_redhouse', 'sh_greyhouse', 'sh_tanhouse']
    for i in range(18): m = 4930 + i * 35.5; q = -1 if i % 2 else 1; put(F[(i * 3 + i // 5) % 5], m, q * (15.6 + 3.4 * R01(i)), turn=8 * (R01(i + 4) - .5), scale=.94)
    for i in range(13): lamp(4914 + i * 54, (6.8 if i % 2 else -6.8))
    folk(4918, -7.6, 6, 'greet', 1.4, 6, kids=.3); folk(4968, -8.0, 5, 'talk', 1.4, 4, 'around'); folk(5046, 7.8, 6, 'greet', 1.4, 5, kids=.2, lamps=.4); folk(5080, -7.8, 6, 'greet', 1.4, 5, lamps=.4); folk(5176, 7.8, 4, 'talk', 1.2, 3, 'around'); folk(4950, 8.6, 7, 'greet', 1.6, 6, kids=.2); folk(5004, -8.6, 5, 'talk', 1.6, 4, 'around'); folk(5118, 8.8, 5, 'greet', 1.6, 4, kids=.3); folk(5236, -8.8, 3, 'talk', 1.4, 3, 'around'); folk(5352, 8.8, 2, 'talk', 1.0, 2, 'around')
    put('sh_well', 5100, -10.5); put('sh_jacks', 5150, -7.8); put('sh_jack', 5024, 7.0); put('sh_pumpkins', 5210, 8.0); put('sh_wagon', 5268, -10.5, 'along', 6); put('sh_barn', 5416, -36, scale=.9)
    pass; pass; run('sh_wall', 5140, 5240, -8.6, 5, skip=((5150, 5),)); run('sh_wall', 5300, 5400, -8.6, 5); run('sh_rail', 5440, 5560, 8.6, 6)
    put('sh_wallfaces', 5668, 7.8, scale=1.0); put('sh_cat', 5604, -7.6, 'road', scale=1.0); run('sh_wall', 5610, 5640, -7.8, 5); run('sh_wall', 5574, 5600, -7.8, 5); put('sh_darkhouse', 5744, 19); put('sh_darkhouse', 5800, -20); run('sh_wall', 5650, 5790, 8.4, 5, skip=((5668, 6),)); run('sh_rail', 5820, 5900, -8.4, 6)
    put('sh_school', 5948, -17); lamp(5932, -7.0); put('sh_well', 5974, -12); run('sh_rail', 5990, 6110, -8.6, 6); run('sh_rail', 5880, 6060, 8.6, 6); put('sh_shock', 6010, 12); put('sh_shock', 6022, 15); put('sh_master', 6086, -7.2, plan.at(6060) + 0, scale=1.45, keep=5); light(*plan.off(6084, -6.4), 10, 1.5); put('sh_lantern', 6096, -6.4)


def hollow():
    """62–78 %: the great tree, the brook, the owl; nobody"""
    p = plan.off(6318, -15.5); at('sh_tree', *p, yaw(plan.way(6318)) + 78, 1.22, keep=44); put('sh_lantern', 6190, 6.8); put('sh_milestone', 6240, 6.8, plan.at(6214), scale=1.35); light(*plan.off(6236, 5.6), 7, 1.2); put('sh_jack', 6644, 7.6); put('sh_jack', 6990, -7.4)
    run('sh_wall', 6130, 6280, 8.6, 5); run('sh_broken', 6400, 6560, -8.4, 5); put('sh_signpost', 6600, 7.2, 'along'); run('sh_broken', 6660, 6820, 8.6, 5); run('sh_rail', 6880, 7010, -8.6, 6); put('sh_gate', 7022, -8.6); put('sh_ruin', 7090, 22, turn=-14); run('sh_broken', 7060, 7130, 8.8, 5); put('sh_wagon', 7204, -11, 'along', 24)
    run('sh_wall', 7290, 7420, 8.6, 5); run('sh_broken', 7440, 7560, -8.8, 5)
    put('sh_snag', 6552, 11.5, plan.at(6524)); put('sh_fallen', 6940, 13.5, 'along', 14); put('sh_boulders', 7010, 12); put('sh_snag', 7160, -11, plan.at(7130)); put('sh_boulders', 7196, 14, scale=1.3); put('sh_fallen', 7330, -14, 'along', -12); put('sh_boulders', 7378, -12.5); put('sh_well', 7500, 12.5, scale=1.1); put('sh_snag', 7590, 11, plan.at(7562)); put('sh_cordwood', 7250, 12)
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
    [run('sh_corn', C + 905, C + 1070, q, 6) for q in (-9.6, -11.6, -13.6, -15.6)]; put('sh_snag', C + 1150, 13.5, plan.at(C + 1120)); put('sh_boulders', C + 1205, -14.5, scale=1.2); put('sh_wallfaces', C + 1262, -9.6); put('sh_fallen', C + 1300, -15, 'along', 8); put('sh_boulders', C + 620, 13.5)
    run('sh_rail', C + 700, C + 880, -9.4, 6); put('sh_scarecrow2', C + 806, -12, plan.at(C + 770), scale=1.75, keep=5); put('sh_signpost', C + 930, -7.4, 'along'); put('sh_ruin', C + 1112, -20, turn=10); put('sh_jack', C + 1106, -9.0, scale=1.3); put('sh_fallen', C + 780, 21, 'along', 12)
    pass; run('sh_wall', C + 1230, C + 1330, 8.8, 5); run('sh_wall', C + 1360, B - 190, 8.8, 5); run('sh_rail', B - 130, B - 26, 8.2, 6); lamp(B - 34, 5.6)


def home():
    """95–100 %: over the bridge, a quiet lane below the churchyard, round its knoll, and everybody there with a lantern"""
    B, E = plan.BRIDGE, plan.END
    lamp(B + 30, 5.8); run('sh_rail', B + 34, B + 130, -7.6, 6); run('sh_wall', B + 40, B + 170, 7.8, 5); lamp(B + 110, -6.6); lamp(B + 190, 6.4); put('sh_milestone', B + 150, -6.8, plan.at(B + 126))
    # houses along the lane and round the green at its end
    F = ['sh_whitehouse', 'sh_stonehouse', 'sh_redhouse', 'sh_greyhouse', 'sh_tanhouse']
    for i, m in enumerate(np.arange(B + 214, E - 186, 37)): put(F[(i * 2) % 5], m, -(16 + 3 * R01(i)), turn=8 * (R01(i + 2) - .5)) if i != 7 else put('sh_barn', m, -26)
    put('sh_greyhouse', E - 196, -20); put('sh_whitehouse', E - 152, -22, turn=10); put('sh_redhouse', E - 112, -24, turn=14)
    for i, m in enumerate(np.arange(B + 236, E - 8, 26)): lamp(m, -6.0 if i % 2 else 6.0)
    for m in (B + 250, B + 400, B + 530, E - 118, E - 62, E - 34): put('sh_overroad', m, 0, 'along')
    put('sh_jacks', B + 300, -7.6); put('sh_pumpkins', B + 362, -8.0, scale=1.2); put('sh_well', B + 306, -12); put('sh_wagon', B + 440, 11, 'along', 10); put('sh_table', E - 96, -10.5); put('sh_table', E - 78, -10.2); put('sh_rope', E - 86, -14.4, 'road'); put('sh_wallfaces', E - 34, -8.6); put('sh_pumpkins', E - 50, 8.2, scale=1.3); put('sh_jacks', E - 24, 7.8)
    for i, m in enumerate(np.arange(B + 226, E - 2, 20.5)):
        for q in (-1, 1): folk(m + 5 * q, q * 7.3, int(4 + 6 * min(1, (m - B - 200) / 420)), 'greet', 1.4, 9, kids=.2, lamps=.45)
    folk(E - 128, 19, 13, 'dance', 3.4, 3, 'around'); fire(plan.off(E - 128, 19), 2.4)
    # the right-hand side before the line: a fire, tables, a cart full of pumpkins, everybody close
    fire(plan.off(E - 62, 15), 2.2); put('sh_table', E - 44, 11.5); put('sh_table', E - 26, 11.8, turn=-4); put('sh_rope', E - 35, 14.6, 'road'); put('sh_wagon', E - 80, 12, 'along', 170); put('sh_pumpkins', E - 74, 8.4, scale=1.3); put('sh_jacks', E - 10, 8.0); folk(E - 60, 13, 12, 'talk', 3, 6, 'around', kids=.2); folk(E - 36, 8.4, 12, 'greet', 1.6, 9, kids=.25, lamps=.4); folk(E - 14, 8.6, 10, 'greet', 1.6, 7, kids=.2, lamps=.5); folk(E - 30, 14.5, 8, 'talk', 1.4, 7, 'around')
    # past the line: a broad flagged path up to the door, and the whole village on both sides of it
    u, p = plan.way(E - 4), plan.at(E); n = np.array((u[1], -u[0])); g = lambda q: float(land.heights(*np.meshgrid(np.array([q[0] - 5., q[0]]), np.array([q[1] + 5., q[1]])), 5)[1, 1])
    u = np.array((-12., 0.)) - p; u /= np.hypot(*u); n = np.array((u[1], -u[0]))
    for i in range(-2, 16): q = p + u * (-1.4 + 3.2 * i); at('sh_steps', *q, yaw(-u), y=round(max(g(q), plan.height(E) - .1) + (.02 if i > 1 else -.05), 2))
    for i in range(7): [at('sh_lantern', *(p + u * (3 + 7 * i) + n * s * 3.6), yaw(-n * s), 1.0) for s in (-1, 1)]
    for s in (-1, 1):
        for k, c in ((4, 9), (11, 11), (20, 11), (31, 9)): q = p + u * k + n * s * 5.6; PEOPLE.append({'atM': 0, 'at': [round(v, 8) for v in plan.ll(*q)], 'yM': round(g(q) + .02, 2), 'faceDeg': round(math.degrees(math.atan2(*(-u * .8 - n * s))) % 360, 1), 'side': 'right', 'lat': [11, 13], 'alongM': 4.6, 'count': c, 'pose': 'greet', 'face': 'road', 'lamps': .5, 'kids': .2})


def country():
    """what makes the open land deep: fences and walls that run away from the road, ricks, farms far off with a light, beasts lying in the dew"""
    for i, m in enumerate(range(300, 5900, 104)):
        for s in (-1, 1):
            if (s < 0 and 1240 < m < 4620) or R01(i * 2 + s) < .22 or 4900 < m < 5600: continue
            a0 = 11 + 4 * R01(i + s); long = 70 + 90 * R01(i * 3 + s); kind = 'sh_wall' if R01(i * 5 + s) > .66 else 'sh_rail'; st = 5 if kind == 'sh_wall' else 6; p, u = plan.at(m), plan.way(m); v = np.array((u[1], -u[0])) * s; b = .25 * (R01(i * 7 + s) - .5); v = v * math.cos(b) + u * math.sin(b)
            if min(np.hypot(*(plan.L - (p + v * long)).T)) < 40: continue
            for k in range(int(long / st)): q = p + v * (a0 + st * (k + .5)); at(kind, *q, yaw((v[1], -v[0])))
    for i, (m, r) in enumerate(((330, 62), (352, -48), (560, -58), (742, 88), (1010, 74), (1100, -52), (1190, 60), (1660, 58), (2420, 66), (2660, 54), (3180, 70), (3330, -30), (3480, 46), (4660, 60), (4700, -44), (4870, 58), (5480, -56), (5850, 52), (6060, 48))): [put('sh_rick', m + 7 * j, r + (5 * j if r > 0 else -5 * j), scale=round(.85 + .35 * R01(i + j), 2), keep=4) for j in range(1 + i % 3)]
    F = ['sh_stonehouse', 'sh_whitehouse', 'sh_greyhouse', 'sh_redhouse', 'sh_tanhouse']
    for i, (m, r) in enumerate(((420, 150), (500, -170), (700, 170), (980, -120), (1330, 120), (1620, 150), (2080, 120), (2480, 140), (2860, 110), (3420, 130), (4120, 120), (4360, 160), (4690, -110), (4780, 130), (5560, 110), (5700, -120), (6020, -110))): put(F[i % 5], m, r, turn=30 * (R01(i) - .5)); put('sh_barn', m + 26, r * 1.12, scale=.85, turn=50 * R01(i + 2), lit=False) if i % 2 else None
    H = lambda m, r, kind, n, **o: HERDS.append({'atM': way.m(m), 'side': 'left' if r < 0 else 'right', 'lat': abs(r), 'kind': kind, 'count': n, 'spreadM': 11, **o})
    H(536, 24, ['sheep', 'sheepSuffolk'], 9); H(1060, 24, ['angus', 'jersey'], 5); H(1690, 22, ['sheep'], 10); H(2380, 22, ['angus', 'hereford'], 6); H(1840, -19, ['sheep', 'sheepSuffolk'], 9); H(2940, 24, ['sheepSuffolk', 'sheep'], 9); H(3360, 20, ['horseBay', 'horseChestnut'], 3); H(4250, -17, ['goose', 'gooseGrey'], 9, spreadM=6, scale=1.5); H(4600, -22, ['sheep'], 9); H(5520, 20, ['jersey', 'angus'], 4); H(236, -20, ['horseBay', 'horseGrey'], 3, spreadM=5)
HERDS = []
R01 = lambda k: (k * .6180339 + .137) % 1


def graveyard():
    """the churchyard on its knoll: stones on the church's north, south and east side, well off the road; its wall and gate"""
    for i in range(40):
        a, r = 2.399 * i, 20 + 13 * R01(i * 3); x, y = math.cos(a) * r + 4, math.sin(a) * r
        if x < -8 and abs(y) < 17 or np.min(np.hypot(plan.L[:, 0] - x, plan.L[:, 1] - y)) < 15: continue
        at(f'sh_grave{i % 4}', x, y, 90 + 20 * (R01(i) - .5), round(1.1 + .3 * R01(i + 7), 2))
    for x, y, r, p in ((-19, 0, 27, 1.7), (-4, -13, 22, 1.7), (-4, 13, 20, 1.2), (13, -9, 20, 2.2), (13, 9, 18, 1.8)): light(x, y, r, p)
    KEEP.append((0, 0, 46))


BARE = []
def trodden():
    """no tall grass where people stand and things are"""
    for p in PEOPLE:
        if p['atM']: s = -1 if p['side'] == 'left' else 1; BARE.append([p['atM'], round(s * sum(p['lat']) / 2, 1), round(p['alongM'] * .75 + 2.6, 1)])
    for q in ITEMS:
        if q['asset'] in ('sh_table', 'sh_jack', 'sh_jacks', 'sh_pumpkins', 'sh_wallfaces', 'sh_well', 'sh_wagon', 'sh_milestone', 'sh_cat', 'sh_shock', 'sh_logpile') or 'grave' in q['asset'] or 'house' in q['asset'] or q['asset'] in ('sh_barn', 'sh_mill', 'sh_school'):
            x, y = plan.xy(*q['ll']); m = plan.find(x, y); v = np.array((x, y)) - plan.at(m); u = plan.way(m); r = float(v[0] * u[1] - v[1] * u[0]); big = FOOT.get(q['asset'], 1.6)
            if abs(r) < 60: BARE.append([way.m(m), round(r - math.copysign(big * .5, r), 1), round(min(9, big + 1.4), 1)])
    BARE.extend([way.m(m), -11, 9] for m in np.arange(4130, 4420, 13))      # the pond's bank


def lights(S):
    """small lights that no distance swallows: the sloops' lamps, windows across the river, the church's own through the mist"""
    P = []
    for q in ITEMS:
        if q['asset'] == 'sh_sloop': P += [[*q['ll'], 6.2], [*q['ll'], 3.1]]
    for i in range(26): y = -3300 + 118 * i + 50 * R01(i); P.append([*way.ll(-2135 + 60 * R01(i + 5) - 40, y), 3 + 5 * R01(i * 3)])
    P += [[*way.ll(x, y), h] for x, y, h in ((-6, 0, 13.6), (11.5, -3, 4.5), (11.5, 3, 4.5), (4, -7.4, 4), (-3, -7.4, 4), (9, 0, 8))]; S['coastLights'] = {'points': [[round(a, 7), round(b, 7), round(h, 1)] for a, b, h in P], 'fromM': -9, 'fullM': -1, 'sizeM': .5, 'k': .9}
    V = []
    for i, m in enumerate(np.arange(6120, 9440, 46)):
        for s in (-1, 1): r = s * (13 + 46 * R01(i * 3 + s)); p = plan.off(m + 20 * R01(i), r); y = float(land.heights(*np.meshgrid(np.array([p[0] - 5., p[0]]), np.array([p[1] + 5., p[1]])), 5)[1, 1]); V.append([*(round(v, 7) for v in plan.ll(*p)), round(42 + 40 * R01(i + s)), round(2.6 + 2.2 * R01(i * 5 + s), 1), round(.34 + .3 * R01(i * 7 + s), 2), round(y - .3, 1)])
    for x, y, w in ((-300, -300, 120), (-170, -340, 140), (-60, -330, 110), (-420, -300, 80)): V.append([*(round(v, 7) for v in plan.ll(x, y)), w, 2.4, .5, land.POND_Y])
    S['waterMist'] = {'spots': V, 'color': '#566890', 'gold': '#8496bc', 'sunDeg': plan.MOON[0], 'reachM': 520, 'nearM': 12}


def apply(S):
    [f() for f in (party, hudson, mill, village, hollow, chase, home, graveyard, country, trodden)]; lights(S)
    S['roadKit'] = {'kit': 'models/sleepyhollow/street.json', 'items': ITEMS, 'lie': {'sh_rail': 6, 'sh_wall': 5, 'sh_broken': 5}, 'live': True, 'bare': BARE, 'fade': True, 'shadow': {'none': ['sh_dock', 'sh_sloop']}}
    S['roadsidePeople'] = PEOPLE; hy = lambda p: round(float(land.heights(*np.meshgrid(np.array([p[0] - 5., p[0]]), np.array([p[1] + 5., p[1]])), 5)[1, 1]) + .25, 2); S['shoreFires'] = {'points': [[*(round(q, 7) for q in plan.ll(*p)), hy(p)] for p in FIRES], 'dry': True, 'fromM': -50, 'fullM': -10, 'sizeM': 2.1, 'farK': .004, 'smokeM': 20, 'smoke': 0, 'windDeg': 240}; S['herdSpots'] = HERDS; S['people'] = {'region': 'colonial', 'tempC': 11}; S['lanternLight'] = {'points': LIGHTS, 'cellM': 3, 'k': 2.4, 'rider': {'fromM': 3300, 'k': .05, 'r': 6}}
