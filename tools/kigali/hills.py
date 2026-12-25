"""The hillsides across the valleys: some thousands of small houses along the contours (scene "hillHomes", js/world/toolbox/effects/hill-homes.js), and the order in which their lights come on, one of the evening's three great moments (the owner, 25 Dec 2026).
The houses' places are written once by  python3 tools/kigali/hills.py      → routes/scenes/kigali-homes-farcity.json      (after a change to the land or the line)"""
import json, math, os, sys
FILE = 'routes/scenes/kigali-homes-farcity.json'
ROOFS = ['#9c4f38', '#b0654a', '#8c4632', '#a85a40', '#7f8a90', '#8f6a56', '#3f6f86']; WALLS = ['#d9b27c', '#f1ece0', '#a8593c', '#e3c69a', '#b5664a', '#dcd5c6', '#c96f4a']
# the slopes in the order they come on as you ride down KN 5, climb Kimihurura and come home: [lat, lon, how far round it m]
ORDER = [(-1.9480, 30.0580, 1500), (-1.9250, 30.0350, 2000), (-1.9660, 30.0220, 3200), (-1.9620, 30.0720, 1100), (-1.9350, 30.0720, 1500), (-1.9150, 30.0590, 1700), (-1.9700, 30.0900, 1300), (-1.9930, 30.0900, 2100), (-1.9450, 30.1150, 1700), (-1.9400, 30.1310, 1700), (-1.9200, 30.0950, 1500), (-1.8980, 30.1090, 1900)]


def apply(S, api):
    S['hillHomes'] = {'file': FILE, 'keys': [[0, .36], [11330, .36], [12000, .50], [12700, .62], [13960, .86], [14700, 1], [16000, 1]], 'lampM': 1.7, 'k': 1.15}
    S['places'].setdefault('none', [])


def main():
    import numpy as np
    from scipy.interpolate import RegularGridInterpolator as RI
    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from citylib.grid_edit import Grid
    from kigali import way
    W = way(); G = Grid(os.path.join(ROOT, 'routes/scenes/kigali-terrain.grid.bin.gz')); H, F = G.H, G.H['fine']; c = G.coarse; st = H['coarse']['step']; la = H['north'] - np.minimum(np.arange(c.shape[0]) * st, F['ny'] - 1) / (F['ny'] - 1) * (H['north'] - H['south']); lo = H['west'] + np.minimum(np.arange(c.shape[1]) * st, F['nx'] - 1) / (F['nx'] - 1) * (H['east'] - H['west']); f = RI((la[::-1], lo), c[::-1], bounds_error=False, fill_value=1400.)
    R = np.random.default_rng(2509); L0 = W.at(9000); K, kx = 111319.5, 111319.5 * math.cos(math.radians(L0[0])); step = 24.; out = []; n = int(8200 / step)
    j, i = np.mgrid[-n:n + 1, -n:n + 1]; x = (i * step + (j % 2) * step / 2 + R.uniform(-6, 6, i.shape)).ravel(); y = (j * step + R.uniform(-6, 6, i.shape)).ravel(); lat, lon = L0[0] + y / K, L0[1] + x / kx; h = f(np.c_[lat, lon]); d = 20.; gx = (f(np.c_[lat, lon + d / kx]) - f(np.c_[lat, lon - d / kx])) / (2 * d); gy = (f(np.c_[lat + d / K, lon]) - f(np.c_[lat - d / K, lon])) / (2 * d); slope = np.hypot(gx, gy); r = W.near(lat, lon)[0]
    # which way the slope looks, and whether the ride can see it: a line from six places on the lap, over the land
    eyes = [(*W.xy(m), W.ele(m) + 4) for m in range(200, 15600, 330)]; X, Y = W.local(lat, lon); seen = np.zeros(len(x), bool); ok = (r > 640) & (slope > .055) & (slope < .62) & (h > 1345); idx = np.nonzero(ok)[0]
    for ex, ey, ez in eyes:
        q = idx[~seen[idx]]; dx, dy = X[q] - ex, Y[q] - ey; dist = np.hypot(dx, dy); t = np.linspace(.04, .985, 34)[:, None]; lt, ln = W.la0 + (ey + dy * t) / 111319.49, W.lo0 + (ex + dx * t) / W.kx; g = f(np.stack([lt, ln], -1)); line = ez + (h[q] + 5 - ez) * t; seen[q[(g < line).all(0) & (dist < 7400)]] = True
    near = np.array([[(X - W.local(a, b)[0]) ** 2 + (Y - W.local(a, b)[1]) ** 2 < R_ ** 2] for a, b, R_ in ORDER])[:, 0]; grp = np.where(near.any(0), near.argmax(0), len(ORDER)); patch = np.sin(X / 173.) * np.sin(Y / 211. + 1.3) + .5 * np.sin(X / 71. + Y / 93.)
    # quarters of houses with green between; thinner towards the ridge
    keep = seen & (patch > -.42) & (R.random(len(x)) < np.clip(.92 - np.maximum(0, h - 1640) / 420, .25, .92) * np.where(r > 3600, .55, 1)); q = np.nonzero(keep)[0]; q = q[np.argsort(np.hypot(X[q], Y[q]))]
    if len(q) > 7600: q = np.sort(R.choice(q, 7600, replace=False))
    # the evening: a third of the lights burn from the start; the rest slope by slope, each from its foot up
    for k in q:
        g = grp[k]; m = np.nonzero(keep & (grp == g))[0]; u = float((h[k] - h[m].min()) / max(20, h[m].max() - h[m].min())) if len(m) else .5; turn = R.uniform(0, .355) if R.random() < .36 else .37 + .62 * min(.999, (g + .15 + .8 * u + R.uniform(-.12, .12)) / (len(ORDER) + 1.1)); big = 1.0 + .45 * min(1, max(0, (r[k] - 900) / 2200)); w, dp = R.uniform(9.5, 15) * big, R.uniform(7.5, 10) * big; a = math.degrees(math.atan2(-gx[k], -gy[k]))      # (its front looks down the slope)
        a_ = math.degrees(math.atan2(-(-gx[k]), gy[k] * -1)) ; yaw = (math.degrees(math.atan2(gx[k], gy[k])) + R.uniform(-9, 9)) % 360; out += [int(round(x[k] * 10)), int(round(-y[k] * 10)), int(w * 10), int(dp * 10), int(R.uniform(3.2, 6.4) * 10), int(yaw), int(R.integers(len(ROOFS))), int(R.integers(len(WALLS))), int(max(0, min(999, turn * 1000)))]
    json.dump({'format': 'bikefree-hill-homes-1', 'note': 'tools/kigali/hills.py: invented houses on the hillsides the ride sees', 'at': [round(float(L0[0]), 6), round(float(L0[1]), 6)], 'roofs': ROOFS, 'walls': WALLS, 'homes': out}, open(os.path.join(ROOT, FILE), 'w'), separators=(',', ':')); print(len(q), 'houses of', int(seen.sum()), 'places seen')


if __name__ == '__main__': main()
