#!/usr/bin/env python3
"""[kigali treatment, 25 Dec 2026] The lap's line west of the KN 5 roundabout, once: the first trace rode down the cobbles of Kimihurura and back up the same stretch. Now it goes as the race did: down KN 5, round at the
bottom, and up the whole of KN 14 Avenue's setts (1.3 km). Where the lap comes home along KN 5 it has the other carriageway, 10.5 m from the way out. Streets (c) OpenStreetMap contributors, ODbL.
  python3 tools/kigali/line.py      → routes/catalog.json (kigali: routing.legs); then python3 tools/build_park_routes.py kigali. It refuses to do it twice."""
import json, math, os, re
import numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LA, LO = -1.95, 30.085; KY, KX = 111319.5, 111319.5 * math.cos(math.radians(LA)); APART = 10.5
# the road's height at the bottom of KN 5 and up the setts: the survey smooths the dip away; this is the climb as raced, 1.27 km at 5.9 per cent, its first half the steeper      [m, height]
CLIMB = [[11900, 1432.8], [12100, 1418], [12300, 1402.5], [12420, 1396], [12540, 1393.6], [12660, 1393], [12740, 1393.6], [12840, 1399.5], [12940, 1408], [13040, 1416.5], [13140, 1424.5], [13240, 1431.5], [13340, 1437.6], [13440, 1443.2], [13540, 1448.4], [13640, 1453.6], [13740, 1459]]
xy = lambda P: np.c_[(np.array(P)[:, 1] - LO) * KX, (np.array(P)[:, 0] - LA) * KY]; ll = lambda q: [[round(float(LA + y / KY), 6), round(float(LO + x / KX), 6)] for x, y in q]


def smooth(q, step=2., sigma=4.):
    D = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; m = np.arange(0, D[-1], step); p = np.c_[np.interp(m, D, q[:, 0]), np.interp(m, D, q[:, 1])]; return np.c_[gaussian_filter1d(p[:, 0], sigma / step, mode='nearest'), gaussian_filter1d(p[:, 1], sigma / step, mode='nearest')]


def main():
    path = os.path.join(ROOT, 'routes/catalog.json'); text = open(path).read(); a = text.index('  {\n    "id": "kigali"'); b = text.index('\n  }', a) + 4; park = json.loads(text[a:b]); r = park['routing']; w = r['legs'][0]['waypoints']; assert len(w) > 1370, 'already done'
    J = json.load(open(os.path.join(ROOT, 'tools/kigali/streets.json'))); q = xy(w); i = lambda la, lo, a=0, b=None: a + int(np.hypot(*(q[a:b] - xy([(la, lo)])[0]).T).argmin())
    out = i(-1.95089, 30.084963, 1000, 1100); top = i(-1.951884, 30.084002, 1180, 1260); join = i(-1.95252, 30.09125, 1280)      # (where the way out leaves KN 5's roundabout, the head of the cobbles, where the two ways part again)
    kn5 = xy(J['kn5']); kn14 = xy(J['kn14']); foot = kn5[:, 1] > (-1.94790 - LA) * KY; W_, E_ = kn5[foot][-1], kn14[kn14[:, 1] > (-1.94785 - LA) * KY][0]      # (…to the junction at the bottom, and round it: a half circle between the two streets)
    mid = (W_ + E_) / 2; a0 = math.atan2(*(W_ - mid)[::-1]); R0 = max(13.5, float(np.hypot(*(W_ - E_))) / 2) * 1.03; turn = np.array([mid + R0 * np.array([math.cos(a0 + t), math.sin(a0 + t)]) for t in np.linspace(0, math.pi, 15)]); up = kn14[kn14[:, 1] > turn[-1][1] + 14]; up = up[int(np.hypot(*(up - turn[-1]).T).argmin()):] if len(up) else kn14
    print('the turn at the bottom', W_, E_, R0); west = np.r_[q[out - 3:out - 2], xy([(-1.95072, 30.08468)]), kn5[foot], turn, up]
    home = q[top:join + 1]; d = np.gradient(home, axis=0); d /= np.hypot(*d.T)[:, None]; D = np.r_[0, np.cumsum(np.hypot(*np.diff(home, axis=0).T))]; e = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    k = e((D - 60) / 70) * e((D[-1] - D) / 90); home = home + np.c_[d[:, 1], -d[:, 0]] * (k * APART)[:, None]      # (to its right)
    new = np.r_[q[:out - 3], smooth(np.r_[west, home])[::4], q[join + 1:]]; s = lambda p: float(np.hypot(*np.diff(p, axis=0).T).sum())
    print(f'lap {s(q):.0f} m -> {s(new):.0f} m; cobbles from {s(np.r_[q[:out - 3], smooth(west)]) - s(up):.0f} to {s(np.r_[q[:out - 3], smooth(west)]):.0f}'); r['legs'][0]['waypoints'] = ll(new)
    r['ele_lap'] = [CLIMB]; park['expectedKm'] = r['expect_km'] = [15.0, 16.5]; new = json.dumps(park, indent=2, ensure_ascii=False); open(path, 'w').write(text[:a] + '\n'.join('  ' + l for l in new.split('\n')) + text[b:])


if __name__ == '__main__': main()
