"""NYC's named skyline (user, 5 Dec 2026, item 1): what each building is — pure Python, shared by skyline_atlas.py (the
facade bake, PIL) and skyline.py (the Blender model). Local metres (x east, y north, z up) about each building's anchor.

  BUILDINGS[id] = { 'name', 'anchor': (lat, lon), 'cover': ring (local m, hides OSM's shells under it),
                    'blocks': [ {ring, z0, z1, style, body (kept in LOD 1), id} ],     the walls carry the baked facade
                    'orns':   [ {kind: prism|hip|pyramid|sign, ring, z0, z1, color, ...} ] }   solid-colour crowns, roofs, spires
Heights: published (Wikipedia/CTBUH) or the OSM outline's own; the supertalls are authored (OSM cuts them into fragments).
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
TH = math.radians(29)                                    # Manhattan's grid: avenues run N 29° E
AV = (math.sin(TH), math.cos(TH)); ST = (math.cos(TH), -math.sin(TH))   # (E, N) unit vectors: along an avenue / along a street
KY, KX = 111000.0, 111000.0 * math.cos(math.radians(40.77))
OSM = json.load(open(os.path.join(HERE, 'skyline_osm.json')))


def rect(cx, cy, w, d, ox=0, oy=0):
    """w along the street (E–W), d along the avenue, centred (cx, cy) + offset along (street, avenue): CCW ring."""
    cx += ox * ST[0] + oy * AV[0]; cy += ox * ST[1] + oy * AV[1]
    return [(cx + sx * w / 2 * ST[0] + sd * d / 2 * AV[0], cy + sx * w / 2 * ST[1] + sd * d / 2 * AV[1]) for sx, sd in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def ngon(cx, cy, r, n=8, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


def inset(ring, k):
    """Each vertex pulled toward the centroid by k metres (a crude shrink for crowns)."""
    cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
    out = []
    for x, y in ring:
        d = math.hypot(x - cx, y - cy) or 1
        out.append((x - (x - cx) / d * k, y - (y - cy) / d * k))
    return out


def extent(ring, c, ax):
    """Half the ring's length along the unit axis ax from c."""
    return max(abs((x - c[0]) * ax[0] + (y - c[1]) * ax[1]) for x, y in ring)


def area(r): return sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r))) / 2


def ccw(r): return r if area(r) > 0 else r[::-1]


def local_ring(key, anchor):
    o = OSM[key]
    return ccw([((lo - anchor[1]) * KX, (la - anchor[0]) * KY) for la, lo in o['ring']])


def axes_of(ring):
    """The ring's centre and its long axis (unit) by the principal direction of its vertices."""
    cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
    sxx = sum((p[0] - cx) ** 2 for p in ring); syy = sum((p[1] - cy) ** 2 for p in ring); sxy = sum((p[0] - cx) * (p[1] - cy) for p in ring)
    a = 0.5 * math.atan2(2 * sxy, sxx - syy)
    return (cx, cy), (math.cos(a), math.sin(a))


B = {}
def add(id, name, anchor, blocks=None, orns=None, cover=None):
    B[id] = {'name': name, 'anchor': anchor, 'blocks': [], 'orns': [], 'cover': cover}
    return B[id]
def blk(b, ring, z0, z1, style, body=True):
    b['blocks'].append({'ring': ring, 'z0': z0, 'z1': z1, 'style': style, 'body': body, 'id': f"{b['name']}/{len(b['blocks'])}"})
def orn(b, kind, ring, z0, z1, color, **kw):
    b['orns'].append({'kind': kind, 'ring': ring, 'z0': z0, 'z1': z1, 'color': color, **kw})
def tiers(b, steps, style, cx=0, cy=0, ox=0, oy=0):
    """steps: [(z0, z1, w, d)…] stacked setbacks."""
    for z0, z1, w, d in steps: blk(b, rect(cx, cy, w, d, ox, oy), z0, z1, style)
def cover(b, rr): b['cover'] = rr

COPPER = '#7fa592'; SLATE = '#5d6670'; ROOF = '#8a8883'; ROOFD = '#6b6a66'

# ---- Central Park South and the 57th Street supertalls -------------------------------------------------------------------
b = add('central_park_tower', 'Central Park Tower', (40.76637, -73.98078))   # 472 m, 217 W 57th (Adrian Smith + Gordon Gill, 2020)
tiers(b, [(0, 36, 44, 50)], 'stone_light')
tiers(b, [(36, 215, 26, 46), (215, 330, 26, 40), (330, 405, 24, 34), (405, 450, 21, 28), (450, 472, 15, 20)], 'glass_cpt')
orn(b, 'prism', rect(0, 0, 3, 3), 472, 480, '#c9ccd0'); cover(b, rect(0, 0, 50, 56))

b = add('w111', '111 West 57th Street', (40.76497, -73.97745))   # 435 m, SHoP + Steinway Hall base (2021)
blk(b, rect(0, 0, 21, 28), 0, 26, 'brick_dark')
steps = [(26, 283, 17.5, 22)] + [(283 + i * 19, 283 + (i + 1) * 19, 17.5 - i * 1.15, 22 - i * 1.2) for i in range(8)]
steps[-1] = (steps[-1][0], 435, steps[-1][2], steps[-1][3])
tiers(b, steps, 'terra_fins'); cover(b, rect(0, 0, 24, 32))

b = add('park432', '432 Park Avenue', (40.76162, -73.97184))    # 425.5 m, Rafael Viñoly (2015): a 28.5 m concrete grid
zs = [0, 86, 94, 172, 180, 258, 266, 344, 352, 425.5]
for k in range(len(zs) - 1):
    open_ = k % 2 == 1
    blk(b, rect(0, 0, 28.5 - (1.6 if open_ else 0), 28.5 - (1.6 if open_ else 0)), zs[k], zs[k + 1], 'open_floor' if open_ else 'grid432', body=True)
cover(b, rect(0, 0, 34, 34))

b = add('one57', 'One57', (40.7657, -73.97901))     # 306 m, Christian de Portzamparc (2014)
tiers(b, [(0, 40, 36, 32)], 'glass_blue'); tiers(b, [(40, 220, 30, 28), (220, 262, 26, 26), (262, 288, 21, 23), (288, 306, 14, 20)], 'glass_blue')
orn(b, 'prism', rect(0, 0, 2, 2), 306, 312, '#aeb4ba'); cover(b, rect(0, 0, 40, 36))

b = add('plaza', 'The Plaza', (40.76445, -73.97455))   # 1907, Henry Hardenbergh: 20 floors, 76 m, a château in limestone and white brick
blk(b, rect(0, 0, 90, 78), 0, 52, 'plaza_stone')
blk(b, rect(0, 0, 66, 56), 52, 62, 'plaza_stone')
blk(b, rect(0, 0, 40, 38), 62, 72, 'plaza_stone')
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    blk(b, rect(0, 0, 20, 18, sx * 36, sy * 30), 52, 66, 'plaza_stone', body=False)
    orn(b, 'hip', rect(0, 0, 21, 19, sx * 36, sy * 30), 66, 78, COPPER, inset=7)
orn(b, 'hip', rect(0, 0, 41, 39), 72, 82, COPPER, inset=12)
for k in range(2): orn(b, 'hip', rect(0, 0, 66 - k * 2, 56 - k * 2), 62, 68, COPPER, inset=4)
cover(b, rect(0, 0, 96, 84))

b = add('essex', 'Essex House', (40.76635, -73.97894))      # 1931, Art Deco: 44 floors, 143 m, the red rooftop sign
tiers(b, [(0, 96, 52, 34), (96, 118, 40, 28), (118, 136, 28, 22), (136, 143, 18, 14)], 'brick_buff')
orn(b, 'prism', rect(0, 0, 16, 12, 0, 0), 143, 146, ROOFD)
orn(b, 'sign', rect(0, -4.5, 30, 0.8), 146, 151.5, '#ff5a3c', text='ESSEX HOUSE', facing='N')
orn(b, 'sign', rect(0, -4.5, 30, 0.8), 146, 151.5, '#ff5a3c', text='ESSEX HOUSE', facing='S')
cover(b, rect(0, 0, 58, 40))

b = add('trump_intl', 'Trump International Hotel and Tower', (40.7691, -73.98158))   # 1997, 177 m, Columbus Circle
tiers(b, [(0, 30, 58, 44), (30, 150, 44, 34), (150, 171, 34, 28), (171, 177, 18, 14)], 'glass_teal')
cover(b, rect(0, 0, 64, 50))

# Deutsche Bank Center (the Time Warner Center): its OSM podium and twin 229 m towers (David Childs, 2003)
b = add('dbc', 'Deutsche Bank Center', (40.76817, -73.98267))
pod = local_ring('dbc_podium', b['anchor']); blk(b, pod, 0, 56, 'glass_dbc', body=True)
for la, lo in ((40.76885, -73.98309), (40.76828, -73.98311)):
    tx, ty = (lo - b['anchor'][1]) * KX, (la - b['anchor'][0]) * KY
    tiers(b, [(56, 150, 40, 36), (150, 192, 32, 30), (192, 229, 24, 24)], 'glass_dbc', cx=tx, cy=ty)
cover(b, [(x * 1.02, y * 1.02) for x, y in pod])

# ---- Fifth Avenue -----------------------------------------------------------------------------------------------------------
b = add('gm', 'General Motors Building', (40.76356, -73.97231))   # 767 Fifth, 1968 (Edward Durell Stone): 215 m, white marble
gm = local_ring('gm', b['anchor']); blk(b, gm, 0, 215, 'marble_gm'); orn(b, 'prism', inset(gm, 12), 215, 220, ROOF)
cover(b, [(x * 1.04, y * 1.04) for x, y in gm])

b = add('sherry', 'The Sherry-Netherland', (40.76433, -73.97260))   # 781 Fifth, 1927: 38 floors, a copper spire to 160 m (OSM's height)
tiers(b, [(0, 100, 38, 30), (100, 118, 28, 23), (118, 128, 20, 17)], 'brick_buff')
blk(b, rect(0, 0, 9, 9), 128, 140, 'brick_buff', body=False)
orn(b, 'hip', rect(0, 0, 10, 10), 140, 152, COPPER, inset=3.4); orn(b, 'pyramid', rect(0, 0, 3.4, 3.4), 152, 160, COPPER)
cover(b, rect(0, 0, 44, 36))

b = add('pierre', 'The Pierre', (40.76504, -73.97170))      # 2 East 61st, 1930: 41 floors, 160 m, a copper mansard
tiers(b, [(0, 120, 44, 36), (120, 138, 34, 27)], 'brick_pierre')
orn(b, 'hip', rect(0, 0, 35, 28), 138, 152, COPPER, inset=10); blk(b, rect(0, 0, 10, 9), 152, 156, 'brick_pierre', body=False)
orn(b, 'pyramid', rect(0, 0, 11, 10), 156, 164, COPPER); cover(b, rect(0, 0, 50, 42))

b = add('solow', 'Solow Building (9 West 57th)', (40.76409, -73.97529))   # 1974 (Gordon Bunshaft/SOM): 209 m, bronze glass
tiers(b, [(0, 209, 58, 40)], 'glass_solow'); cover(b, rect(0, 0, 64, 46))

# ---- Central Park West: the OSM outlines, the towers added --------------------------------------------------------------------
b = add('dakota', 'The Dakota', (40.77674, -73.97618))     # 1884 (Henry Hardenbergh): 9 floors, buff brick, gables and dormers
dk = local_ring('dakota', b['anchor']); blk(b, dk, 0, 40, 'dakota_brick')
orn(b, 'hip', dk, 40, 48.5, '#576760', inset=5); orn(b, 'prism', inset(dk, 2.4), 48.5, 50.9, ROOFD)
(cx, cy), ax = axes_of(dk)
E_ = extent(dk, (cx, cy), ax) - 4
for k, sgn in enumerate((-1, 1)): orn(b, 'pyramid', ngon(cx + ax[0] * sgn * E_, cy + ax[1] * sgn * E_, 3.2, 6), 40, 52, COPPER)
cover(b, [(x * 1.05, y * 1.05) for x, y in dk])

b = add('san_remo', 'The San Remo', (40.77804, -73.97522))   # 1930 (Emery Roth): 27 floors, twin towers with colonnaded temples, to 122 m
sr = local_ring('san_remo', b['anchor']); blk(b, sr, 0, 64, 'sanremo_stone')
(cx, cy), ax = axes_of(sr)
E_ = extent(sr, (cx, cy), ax) * .28
for sgn in (-1, 1):
    tx, ty = cx + ax[0] * sgn * E_, cy + ax[1] * sgn * E_
    blk(b, [(tx + r[0], ty + r[1]) for r in rect(0, 0, 11, 11)], 64, 106, 'sanremo_stone')
    orn(b, 'prism', ngon(tx, ty, 5.6, 12, 0.26), 106, 113, '#cfc6b0'); orn(b, 'prism', ngon(tx, ty, 4.2, 12, 0.26), 113, 116, '#a9a393')
    orn(b, 'pyramid', ngon(tx, ty, 4.4, 12, 0.26), 116, 122, '#8c8a82')
cover(b, [(x * 1.05, y * 1.05) for x, y in sr])

b = add('beresford', 'The Beresford', (40.78260, -73.97195))   # 1929 (Emery Roth): 22 floors, three copper-roofed corner towers
bf = local_ring('beresford', b['anchor']); blk(b, bf, 0, 62, 'beresford_stone')
(cx, cy), ax = axes_of(bf)
pn = (-ax[1], ax[0])
E_ = extent(bf, (cx, cy), ax) - 7
for sgn, off in ((-1, 0.0), (1, 0.0), (0, 1.0)):
    tx, ty = cx + ax[0] * sgn * E_ + pn[0] * off * 5, cy + ax[1] * sgn * E_ + pn[1] * off * 5
    blk(b, [(tx + r[0], ty + r[1]) for r in rect(0, 0, 11, 11)], 62, 84, 'beresford_stone', body=False)
    orn(b, 'hip', [(tx + r[0], ty + r[1]) for r in rect(0, 0, 12, 12)], 84, 94, COPPER, inset=4.2); orn(b, 'pyramid', ngon(tx, ty, 2.0, 8), 94, 99, COPPER)
cover(b, [(x * 1.05, y * 1.05) for x, y in bf])

b = add('eldorado', 'The El Dorado', (40.78841, -73.96776))   # 1931 (Margon & Holder): 30 floors, twin Art Deco towers, to 106 m
ed = local_ring('eldorado', b['anchor']); blk(b, ed, 0, 70, 'eldorado_stone')
(cx, cy), ax = axes_of(ed)
E_ = extent(ed, (cx, cy), ax) * .5
for sgn in (-1, 1):
    tx, ty = cx + ax[0] * sgn * E_, cy + ax[1] * sgn * E_
    for z0, z1, w in ((70, 92, 15), (92, 100, 11.5), (100, 105.5, 8)):
        blk(b, [(tx + r[0], ty + r[1]) for r in rect(0, 0, w, w)], z0, z1, 'eldorado_stone', body=False)
    orn(b, 'prism', [(tx + r[0], ty + r[1]) for r in rect(0, 0, 3.4, 3.4)], 105.5, 114, '#4a4c50')
cover(b, [(x * 1.05, y * 1.05) for x, y in ed])
