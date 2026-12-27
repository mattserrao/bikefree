"""[bealach treatment, 26 Dec 2026] The road goes on past the old finish on the hillside, as it does in life: down over the Applecross river to the shore, about 350 m more (the owner's choice, 26 Dec). Everything before is the mapped road, its
line untouched, its heights up to the last bend too (old.json).
  python3 tools/bealach/road.py          lengths and grades
  python3 tools/bealach/road.py write    into routes/catalog.json; then  python3 tools/build_park_routes.py bealach  and  python3 tools/bealach/way.py"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
OLD = json.load(open(os.path.join(HERE, 'old.json')))
MORE = [[57.4330008, -5.8116017], [57.4330604, -5.8118172], [57.4332624, -5.8124649], [57.4333900, -5.8128700], [57.4334700, -5.8132000], [57.4334800, -5.8135400], [57.4334300, -5.8139544], [57.4333548, -5.8143210], [57.4331630, -5.8150008], [57.4330370, -5.8154471], [57.4329049, -5.8157900], [57.4327657, -5.8160590]]      # (OpenStreetMap: the lane to the bridge, the junction eased, the main road to the corner of the shore)
DOWN = [(19300, 34.6), (19400, 26.8), (19500, 19.2), (19600, 12.4), (19680, 8.2), (19740, 6.2), (19800, 5.4)]      # heights from the last bend to the shore: an even slope (the old end was held level at 35 m)


def line():
    import build_park_routes as B
    W = OLD['line'] + MORE; P = B.resample([tuple(w) for w in W], 10.0); n = len(OLD['ele']); x = np.arange(len(P)) * 10.; keep = 1912
    k = [*DOWN]; k = [(q * 10., OLD['ele'][q]) for q in range(keep - 12, keep, 3)] + k; from_ = np.array(k); from scipy.interpolate import PchipInterpolator as C
    y = np.where(x < keep * 10, np.interp(x, np.arange(n) * 10., OLD['ele']), C(from_[:, 0], from_[:, 1])(np.clip(x, from_[0, 0], from_[-1, 0]))); s = y.copy(); w = np.hanning(9)[1:-1]; w /= w.sum(); z = np.convolve(np.pad(y, 3, mode='edge'), w, 'valid'); i = x > keep * 10 - 60; s[i] = z[i]; return W, P, x, s


if __name__ == '__main__':
    W, P, x, y = line(); g = np.diff(y) / 10 * 100; print('points', len(P), 'length', x[-1], 'last grades', g[-60::4].round(1), 'heights', y[-40::4].round(1), 'climb', np.clip(np.diff(y), 0, None).sum().round())
    if 'write' in sys.argv:
        p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p).read(); i = t.rindex('\n  {\n', 0, t.index('"id": "bealach",')) + 1; j = t.index('\n  }', i) + 4; r = json.loads(t[i:j]); assert t[i:j].count('"id"') == 1
        r['routing']['legs'] = [{'by': 'line', 'waypoints': W}]; r['routing']['waypoints'] = [W[0], W[-1]]; r['routing']['ele_line'] = [[int(a), round(float(b), 2)] for a, b in zip(x, y)]; r['routing']['expect_km'] = r['expectedKm'] = [19.2, 20.4]
        open(p, 'w').write(t[:i] + '  ' + json.dumps(r, separators=(',', ':'), ensure_ascii=False) + t[j:]); print('written')
