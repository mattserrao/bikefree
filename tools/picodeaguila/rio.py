"""The Río Pance's line, for the ground, the water and who bathes in it: as mapped at both ends (rio.json, OpenStreetMap, ODbL), brought to the road between km 5.0 and 6.9, where it runs 50 to 100 m off and out of sight below the bank (owner: the default of the plan, 23 Dec 2026)."""
import json, math, os
A, B, WIDE = 5000, 6880, 13; PICNIC = (5130, 5960, 6330, 6455, 6750)
off = lambda m: 24.5 + 3.5 * math.sin((m - A) / 118) + 2 * math.sin(m / 53)      # (metres left of the road's middle, by metres along it)


def path(W):
    p = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rio.json')))['path']; q = [(W.near([a], [b])[1][0], a, b) for a, b in p]
    k = next(i for i, v in enumerate(q) if v[0] < 6935); up = [[a, b] for _, a, b in q[:k]]; down = [[a, b] for m, a, b in q if m < 4870 and q.index((m, a, b)) > k]
    mid = [list(W.at(m, -off(m))) for m in range(B, A - 1, -20)] + [list(W.at(4960, -40)), list(W.at(4915, -72))]; return [[round(float(a), 6), round(float(b), 6)] for a, b in up + mid + down]
