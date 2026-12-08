"""Long Valley ride guard: the existing rides must not change when the map grows.

    python3 tools/longvalley/ride_guard.py --save     # record the rides as they are (tools/.cache/longvalley/ride_baseline.json)
    python3 tools/longvalley/ride_guard.py            # compare: exit 1 if any recorded ride moved

Edge ids change when a new junction splits an edge, so a ride is compared by its shape: its polyline resampled every
10 m (lat, lon, ele), its length and its climb. A ride passes when its length is within 3 m (the presets round to
10 m, so lengthM may move by one step), its climb within 2 m, and every sample lies within 1 m (position) and 0.5 m
(height) of the recorded line (nearest point on it: a new junction may shift where the samples fall, not the road).
"""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GRAPH = os.path.join(ROOT, 'routes/cities/longvalley.json')
BASE = os.path.join(ROOT, 'tools/.cache/longvalley/ride_baseline.json')
M_LAT = 110540.0


def edge_pts(e, unit):
    out, la, lo, el = [], 0, 0, 0
    for a, b, c in zip(e['lat'], e['lon'], e['ele']):
        la += a; lo += b; el += c
        out.append((la * unit['latlon'], lo * unit['latlon'], el * unit['ele']))
    return out


def ride_line(g, preset):
    E = {e['id']: e for e in g['edges']}
    pts = []
    for key in preset['path']:
        eid, fwd = key[:-1], key[-1] == '+'
        p = edge_pts(E[eid], g['unit'])
        if not fwd: p = p[::-1]
        pts.extend(p if not pts else p[1:])
    return pts


def resample(pts, step=10.0):
    lat0 = pts[0][0]; mx = 111320 * math.cos(math.radians(lat0))
    xy = [((p[1]) * mx, p[0] * M_LAT, p[2]) for p in pts]
    out, acc, nxt = [xy[0]], 0.0, step
    for a, b in zip(xy, xy[1:]):
        d = math.dist(a[:2], b[:2])
        while d > 0 and acc + d >= nxt:
            t = (nxt - acc) / d
            out.append(tuple(a[i] + (b[i] - a[i]) * t for i in range(3))); nxt += step
        acc += d
    return out, acc


def line_dev(B, C):
    """Max distance (plan, height) from C's samples to polyline B, each matched near its own place along the ride."""
    import numpy as np
    B = np.array(B); C = np.array(C)
    A0, A1 = B[:-1], B[1:]; D = A1 - A0; L2 = np.maximum((D[:, :2] ** 2).sum(1), 1e-9)
    dp = dz = 0.0
    for i, q in enumerate(C):
        k0 = max(0, int(i * len(B) / len(C)) - 30); k1 = min(len(A0), k0 + 60)
        t = np.clip(((q[:2] - A0[k0:k1, :2]) * D[k0:k1, :2]).sum(1) / L2[k0:k1], 0, 1)
        P = A0[k0:k1] + D[k0:k1] * t[:, None]
        d = np.hypot(*(P[:, :2] - q[:2]).T); j = int(np.argmin(d))
        dp = max(dp, float(d[j])); dz = max(dz, float(abs(P[j, 2] - q[2])))
    return dp, dz


def summary(g):
    res = {}
    for p in g['presets']:
        s, L = resample(ride_line(g, p))
        res[p['id']] = {'lengthM': p['lengthM'], 'climbM': p['climbM'], 'len': L, 'pts': [[round(v, 2) for v in q] for q in s]}
    return res


def main():
    g = json.load(open(GRAPH))
    cur = summary(g)
    if '--save' in sys.argv:
        os.makedirs(os.path.dirname(BASE), exist_ok=True)
        json.dump(cur, open(BASE, 'w'))
        print(f'saved {len(cur)} rides → {BASE}')
        return
    base = json.load(open(BASE))
    bad = 0
    for rid, b in base.items():
        c = cur.get(rid)
        if not c: print(f'✗ {rid}: missing'); bad += 1; continue
        issues = []
        # (lengthM: the app's corner rounding at a new straight-through junction moves it a step or two of 10 m)
        if abs(c['len'] - b['len']) > 3 or abs(c['lengthM'] - b['lengthM']) > 20: issues.append(f"length {b['len']:.0f} → {c['len']:.0f} m")
        if abs(c['climbM'] - b['climbM']) > 2: issues.append(f"climb {b['climbM']} → {c['climbM']}")
        dp, dz = line_dev(b['pts'], c['pts'])
        if dp > 1.0: issues.append(f'moved {dp:.1f} m')
        if dz > 0.5: issues.append(f'height {dz:.2f} m')
        print(('✗ ' if issues else '✓ ') + rid + (': ' + '; '.join(issues) if issues else f' (max {dp:.2f} m, {dz:.2f} m)'))
        bad += bool(issues)
    new = [r for r in cur if r not in base]
    if new: print('new rides:', ', '.join(f"{r} {cur[r]['lengthM']} m / {cur[r]['climbM']} m" for r in new))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
