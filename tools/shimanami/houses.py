#!/usr/bin/env python3
"""[shimanami treatment, 24 Dec 2026] The islands' houses within 46 m of the road: the set they were drawn from has stone foundations, shutters and a plank roof like an alpine barn's. Each gives its place to a house of kit.py that fits it, looking at the road; the map's own goes from the built places.
Writes tools/shimanami/houses.json: [model, x, z (metres east and south, the ride's own frame), yaw, height of the ground, metre]. Run once after tools/build_places.py and ground.py:   python3 tools/shimanami/houses.py"""
import gzip, json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from shimanami import lap
from shimanami.kit import IE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = os.path.join(ROOT, 'routes/scenes/shimanami-places.bin.gz'); OUT = os.path.join(ROOT, 'tools/shimanami/houses.json')
SIZE = {**{k: v[:2] for k, v in IE.items()}, 'kura': (6.4, 5.4), 'naya': (7.5, 5)}


class Ground:
    def __init__(s): s.G = Grid(os.path.join(ROOT, 'routes/scenes/shimanami-terrain.grid.bin.gz')); s.i = {b: k for k, b in enumerate(s.G.H['fine']['blocks'])}
    def at(s, la, lo):      # between the four corners round it
        H = s.G.H; F = H['fine']; j = (H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1); J, I = int(j), int(i); k = s.i.get(J // 64 * F['bnx'] + I // 64)
        if k is None: return None
        q = s.G.fine[k]; a, b, u, v = J % 64, I % 64, j - J, i - I; return float((q[a, b] * (1 - v) + q[a, b + 1] * v) * (1 - u) + (q[a + 1, b] * (1 - v) + q[a + 1, b + 1] * v) * u)


def main():
    M = lap(); S = np.arange(0, M.end, 3.); W = np.array([M.at(s) for s in S]); g = Ground(); raw = gzip.decompress(open(F, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); body = raw[8 + n + (4 - (8 + n) % 4) % 4:]; keep, out, taken = [], [], []
    scene = json.load(open(os.path.join(ROOT, 'routes/scenes/shimanami.json'))); own = [M.off(q['atM'], (1 if q['side'] == 'right' else -1) * q['lateralM']) for q in scene['place'] if 'atM' in q and 8 < q.get('lateralM', 0) < 45]
    for b in H['buildings']:
        x, z = (float(v) for v in M.xy(b[0], b[1])); d = np.hypot(*(W - (x, z)).T); i = int(d.argmin()); s = float(S[i])
        if d[i] > 46 or s > 25150: keep.append(b); continue
        p = np.array(b[2], float).reshape(-1, 2) / 10; e = np.roll(p, -1, 0) - p; L = np.hypot(*e.T); u = e[L.argmax()] / (L.max() + 1e-9); v = np.array([-u[1], u[0]]); a, c = p @ u, p @ v; w, h = np.ptp(a), np.ptp(c); mid = np.array([x, z]) + u * (a.max() + a.min()) / 2 + v * (c.max() + c.min()) / 2
        to = W[i] - mid; to /= np.hypot(*to) + 1e-9; look = max((u, -u, v, -v), key=lambda q: float(q @ to)); front, deep = (h, w) if abs(look @ u) > .5 else (w, h)
        if front * deep < 26: m = 'naya' if len(out) % 2 else 'kura'
        elif front * deep < 52: m = ('ie0', 'kura', 'ie0')[len(out) % 3]
        else: m = min(IE, key=lambda k: abs(SIZE[k][0] - front) + abs(SIZE[k][1] - deep) * .6 + 1.7 * (k in [q[0] for q in out[-3:]]) + ((len(out) * 7 + len(k)) % 3) * .3)
        fw, fd = SIZE[m]; place = None
        for back in np.arange(0, 9, .75):
            f = mid + look * min(deep, fd) / 2 - look * back; r = np.array([-look[1], look[0]]); C = [f + r * fw * q - look * fd * t for q in (-.5, 0, .5) for t in (0, .5, 1)]
            if min(float(np.hypot(*(W - c).T).min()) for c in C) > 6.6: place = f, C; break
        if place is None: continue
        f, C = place; cen = f - look * fd / 2; hs = [g.at(*M.ll(*c)) for c in C]; before = [g.at(*M.ll(*(f + look * 4.5 + r * q))) for q in (-4, 0, 4)]
        if None in hs or None in before or max(hs[0], hs[3], hs[6]) - min(before) > .8 or max(hs) - min(hs) > 1.1 or min(hs) < .9 or any(np.hypot(*(cen - q)) < 15.5 for q in own) or any(np.hypot(*(cen - q)) < (fw + k) * .5 + .8 for q, k in taken): continue
        taken.append((cen, fw)); y = max(hs[0], hs[3], hs[6], min(hs) + .2); out.append([m, round(float(f[0]), 2), round(float(f[1]), 2), round(math.degrees(math.atan2(-look[0], -look[1])), 1), round(min(y, min(hs) + 1.5), 2), round(s)])
    if len(keep) == len(H['buildings']): print('nothing to take out'); return
    # level land beside the road with nothing on it, for paddies and rows of vegetables; and low walls before the gardens
    fields, walls = [], []; W3 = [M.at(s) for s in S]
    for a, b in ((10940, 12960), (24630, 24945)):
        for sd in (-1, 1):
            for s in range(a, b, 27):
                C = [M.off(s + u, sd * l) for u in (-12, 0, 12) for l in (10, 17, 25)]; hs = [g.at(*M.ll(*c)) for c in C]; mid = M.off(s, sd * 17.5)
                if None in hs or min(hs) < 1.15 or max(hs) - min(hs) > .7 or min(float(np.hypot(*(W - c).T).min()) for c in C) < 9 or any(np.hypot(*(mid - q)) < 37 for q in own) or any(np.hypot(*(mid - q)) < 22 for q, _ in taken): continue
                fields.append([s, sd])
    for m, x, z, yaw, y, s in out:
        if m in ('kura', 'naya'): continue
        n = np.array([-math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))]); r = np.array([-n[1], n[0]]); f = np.array([x, z]); d = float(np.hypot(*(W - f).T).min()); o = min(5.0, d - 6.2)
        if o < 2.2: continue
        for u in (-10.2, -7.2, -4.2, 2.4, 5.4, 8.4):
            c = f + n * o + r * u; h = g.at(*M.ll(*c)); e = [g.at(*M.ll(*(c + r * q))) for q in (-1.5, 1.5)]
            if h is None or abs(h - y) > .7 or abs(e[0] - e[1]) > .35 or float(np.hypot(*(W - c).T).min()) < 6 or any(np.hypot(*(c - q)) < k / 2 + 1.5 for q, k in taken if np.hypot(*(q - f)) > 9) or any(np.hypot(*(c - q)) < 14 for q in own): continue
            walls.append([round(float(c[0]), 2), round(float(c[1]), 2), yaw, round(min(e), 2)])
    json.dump({'houses': out, 'fields': fields, 'walls': walls}, open(OUT, 'w'), separators=(',', ':')); was = len(H['buildings']); H['buildings'] = keep; js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); open(F, 'wb').write(gzip.compress(head + body, 9, mtime=0)); print(was, '->', len(keep), 'on the map;', len(out), 'of our own,', len(fields), 'fields,', len(walls), 'walls')


if __name__ == '__main__': main()
