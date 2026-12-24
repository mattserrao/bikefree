"""Sydney's landmarks: where they stand and what is cleared for them. What stands here is a street kit, tools/sydney/kit.py → models/sydney/sights.json. Larger than life and in the clear on purpose (owner, 23 Dec: "Larger and cleared"):
the cathedral a sixth larger, moved to the street and turned so that its two towers look at who comes down from the Domain; the Opera House larger, nothing in front of it; the market building's domes over the row of its arches (ground.py OLD "market")."""
import math
import numpy as np
from . import C, END, M
rot = lambda nx, nz: math.degrees(math.atan2(-nx, -nz))      # a front that looks towards (nx, nz)
CATH = dict(s=4232, lat=-43, look=(-.60, -.80), k=1.16)
TOWNHALL = dict(s=4935, lat=-37, k=1.12)
PIERS = [(-752, -306), (-654, -318), (-556, -350), (-466, -424)]      # the finger wharves: their land ends; they run out north-north-west, as the map has them
QUAY = [-196, -150, -104, -58, -12]      # the ferry wharves' middles (x)
QUAY_Z = 196

_f = np.array(M.off(CATH['s'], CATH['lat'])); _n = np.array(CATH['look']) / np.hypot(*CATH['look'])
CLEAR = [(*M.ll(*p)[:2], r) for p, r in ((_f + _n * 25, 34), (_f + _n * 62, 34), (_f - _n * 20, 34), (_f - _n * 70, 40), ((288, -274), 150), ((190, -110), 70), ((215, 0), 60), (M.off(4262, 36), 24))]      # no wild tree here: before the cathedral, round the Opera House and the finish


def apply(S, api):
    T, CB, A = S['street'], S['cityBlocks'], S['avenue']; items, movers = T['items'], T['movers']; T['kits'].append('models/sydney/sights.json')
    put = lambda asset, x, z, yaw, y, s, k=1, **o: items.append({'asset': asset, 'atM': s, 'side': 'left', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': round(float(yaw), 2), 'y': round(float(y), 2), 'scale': k, **o})
    drop = lambda *P: CB['areas'].append({'pts': [M.ll(*p)[:2] for p in P], 'drop': True})
    def box(x, z, w, d, a=0): c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x + c * i * w / 2 + q * k * d / 2, z - q * i * w / 2 + c * k * d / 2) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    # ---- the cathedral and its forecourt
    q = CATH; x, z = M.off(q['s'], q['lat']); n = np.array(q['look']) / np.hypot(*q['look']); y = M.y(q['s']) + .12; a = rot(*n); k = q['k']; put('sy_cathedral', x, z, a, y + 1.45, q['s'], k); put('sy_steps', *(np.array([x, z]) + n * 3.4 * k), a, y, q['s'], k)
    c = np.array([x, z]) - n * 54 * k; drop(*box(*c, 62, 150, a)); drop(*box(126, 1337, 74, 150)); drop(*box(96, 1310, 70, 130))
    la, lo = M.ll(*(np.array([x, z]) + n * 30))[:2]; S['terrainBuild'].setdefault('levels', []).append([la, lo, round(math.degrees(math.atan2(-n[0], n[1])) % 360, 1), 165, 44, round(y - .25, 2)])      # (level ground under it, from the street to the choir)
    o, u = M.at(END - 60), M.dir(END - 40); S['terrainBuild']['levels'].append([*M.ll(*o)[:2], round(math.degrees(math.atan2(u[0], -u[1])) % 360, 1), 96, 34, round(M.y(END) - .5, 2)])      # (the forecourt past the line: its flags lay over the road's last metres)
    # ---- the fountain in the park, opposite
    x, z = M.off(4262, 36); put('sy_fountain', x, z, 0, M.y(4262) + .28, 4262, 1.15)
    # ---- Town Hall, the market's domes, the tower
    q = TOWNHALL; x, z = M.off(q['s'], q['lat']); n = np.array(M.at(4790)) - (x, z); n = n / np.hypot(*n); n = n + M.right(q['s']) * .55; n /= np.hypot(*n); a = rot(*n); put('sy_townhall', x, z, a, M.y(q['s']) + .3, q['s'], q['k']); drop(*box(*(np.array([x, z]) - n * 30 * q['k']), 58, 84, a)); drop(*box(-544, 1552, 50, 70))
    s0, s1 = MARKET; f = lambda s: M.off(s, 5.5 + 4.4 + 9.4); m = (s0 + s1) / 2; put('sy_dome', *f(m), rot(*-M.right(m)), M.y(m) + 20.6, m, 1.12); put('sy_dome', *f(s0 + 9), 0, M.y(s0 + 9) + 20.6, s0 + 9, .55); put('sy_dome', *f(s1 - 9), 0, M.y(s1 - 9) + 20.6, s1 - 9, .55)
    for i in range(9): s = s0 + (s1 - s0) * i / 8; put('sy_cupola', *M.off(s, 5.5 + 4.4 + .6), 0, M.y(s) + 21.3, s) if abs(s - m) > 2 else None
    put('sy_tower', *M.xy(-33.87045, 151.20885), 0, 25, 5300, 1.0); drop(*box(*M.xy(-33.87045, 151.20885), 24, 24))
    # ---- the finger wharves, the ferry wharves
    d = np.array([-.335, -.942])
    for i, (x, z) in enumerate(PIERS): put('sy_pier', x, z, rot(*-d), -.35, 11790 + i * 105, 1.0)
    for i, x in enumerate(QUAY): put('sy_wharf', x, QUAY_Z, 180, .4, 13440 + 45 * i)
    CB['open'] += [{'fromM': 11700, 'toM': 12640, 'side': 'left', 'outM': 420}, {'fromM': 13396, 'toM': 13800, 'side': 'left', 'outM': 150}, {'fromM': 12196, 'toM': 12640, 'side': 'right', 'outM': 60}, {'fromM': 12640, 'toM': 12846, 'side': 'left', 'outM': 90}, {'fromM': 11600, 'toM': 11762, 'side': 'right', 'outM': 70}, {'fromM': 1090, 'toM': 1200, 'side': 'left', 'outM': 90}, {'fromM': 1090, 'toM': 1200, 'side': 'right', 'outM': 60}, {'fromM': 3860, 'toM': 3965, 'side': 'left', 'outM': 90}]
    # ---- the Opera House: larger, and nothing between it and the finish; the bridge as it is
    for p in S['place']:
        if p['asset'] == 'au_opera': p.update(scale=1.72, clearM=170)
    drop((60, -250), (420, -420), (420, -120), (250, 60), (150, 70), (134, 20), (112, -30))
    top = np.array([236, -168]); o = M.at(END) + M.dir(END - 4) * 12      # (two rows of lamps from the line to the foot of the great stairs)
    for i in range(1, 8):
        p = o + (top - o) * i / 8; w = np.array([-(top - o)[1], (top - o)[0]]) / np.hypot(*(top - o)); [put('sy_lamp', *(p + w * e), rot(*(top - o)), 5.75, END) for e in (-13, 13)]
    S['place'][:] = [p for p in S['place'] if p['asset'] in ('au_opera', 'au_bridge', 'au_brfence')]
    CB['sights'] += [dict(zip(('atM', 'lat', 'lon', 'halfDeg', 'underDeg'), (m, *M.ll(*p)[:2], h, u))) for m, p, h, u in ((3990, M.off(CATH['s'], CATH['lat']), 7, 3), (4760, M.off(TOWNHALL['s'], TOWNHALL['lat']), 7, 3), (14040, (288, -274), 9, 1.5), (14150, (288, -274), 12, 1.5))]


MARKET = (5056.3, 5181.2)
