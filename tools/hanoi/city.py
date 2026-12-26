"""[hanoi treatment, 23 Dec 2026] Hanoi: every house. The map's own outlines cut into fronts five metres wide (city-blocks.js "split"), its empty lots filled (infill), all in the paints of tube-houses.js; the city beyond as a skyline.
  python3 tools/hanoi/city.py      → routes/scenes/hanoi-farcity.json, the roofs across the water, from the map's buildings"""
import json, math, os, sys
import numpy as np
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hanoi import lap
from hanoi.road import ST, at
from old_town import cut

ZONES = [(0, 250, 'vn-mid-row', None), (250, 1250, 'vn-row', None), (1250, 2100, 'vn-mid-row', (9, 17)), (2100, 3440, 'vn-row', (9, 16)), (3440, 7950, 'vn-mid-row', (10, 19)), (7950, 9880, 'vn-mid-row', None), (9880, 11000, 'vn-office', None), (11000, 12080, 'vn-row', None),
         (12080, 16240, 'vn-mid-row', (10, 20)), (16240, 16840, 'vn-row', None), (16840, 17680, 'vn-villa-home', None), (17680, 19300, 'vn-row', None)]
# where the lots are filled: from, to, side
FILL = [(60, 330, 1), (260, 330, -1), (330, 2560, -1), (330, 2090, 1), (3440, 5980, -1), (4900, 5980, 1), (6830, 7950, -1), (7950, 12080, -1), (7950, 8960, 1), (9800, 12080, 1), (12080, 16840, 1), (16240, 16840, -1), (16840, 17680, -1), (17270, 17680, 1), (17680, 18990, -1), (17680, 18990, 1)]
OWN = [(957, 1009, 1), (17098, 17218, 1), (494, 540, 1), (494, 540, -1), (18578, 18622, 1), (18578, 18622, -1), (16010, 16440, 1), (16010, 16440, -1)]      # (kept free of them: our own houses, and where the lap meets itself)
FAR = 'routes/scenes/hanoi-farcity.json'


def apply(S, api):
    M = lap(); END = api['END']; F, V = M.at(19204), math.radians(258)      # (where the finish looks: tools/finish.py FINISH_LOOK)
    for k in ('homes', 'buildingKit', 'frontRow', 'buildings'): S.pop(k, None)
    walk = lambda s, sd: sum(at(s)[2:4]) if sd < 0 else sum(at(s)[5:7]); infill = []
    for a, b, sd in FILL:
        for q in ST:      # (where the pavement changes its width the row steps with it)
          for u, v in cut(max(a, q[0]), min(b, q[1]), [o[:2] for o in OWN if o[2] == sd]):
            if v - u > 8: kind = next(z[2] for z in ZONES if z[0] <= u < z[1]); infill.append({'fromM': u, 'toM': v, 'side': 'left' if sd < 0 else 'right', 'lat': round(walk(u, sd) + .35, 2), 'kind': kind, 'widths': [4.6, 5.8, 4.2, 6.6, 5.1, 4.8, 7.2] if kind == 'vn-row' else [13, 11, 15] if kind == 'vn-villa-home' else [12, 16, 10, 19] if kind == 'vn-office' else [6.2, 5.2, 8.4, 5.6, 10.5, 6.0, 7.4]})
    def lot(s, right, w, d):      # a plot cleared for a thing of our own
        return {'drop': True, 'pts': [list(M.spot(s + a, right + b)) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]}
    S['cityBlocks'] = {'seat': True, 'fine': True, 'live': True, 'dusk': 1, 'streetLight': 1, 'keepStreets': True, 'boards': 'vn', 'reliefM': 26, 'chunkM': 420, 'sky': {'top': '#22417c', 'horizon': '#e6a27c'}, 'otherwise': 'vn-low-row',
                       'zones': [{'fromM': a, 'toM': b, 'kind': k, **({'minM': h[0], 'maxM': h[1]} if h else {})} for a, b, k, h in ZONES], 'split': [{'fromM': a, 'toM': b, 'widthM': 5.2 if k == 'vn-row' else 7.2} for a, b, k, h in ZONES if k not in ('vn-villa-home', 'vn-office')], 'infill': infill,
                       'closeStreets': [[q['s'], q['side'], 'vn-low-row'] for q in S['avenue']['streets']],
                       'areas': [*(lot(s, -40, 72, 66) for s in range(2670, 3330, 60)), lot(983, 40, 60, 62), lot(17120, 26, 46, 34), lot(17197, 31, 44, 46), {'drop': True, 'pts': json.load(open(os.path.join(api['ROOT'], 'tools/hanoi/guom.json')))}, lot(3070, -90, 120, 130), *({'drop': True, 'pts': q['pts']} for q in json.load(open(os.path.join(api['ROOT'], 'tools/hanoi/onwalk.json')))), {'drop': True, 'pts': [list(M.geo(*(F + np.array([math.sin(a), -math.cos(a)]) * r))) for a, r in ((V - 1.1, 14), (V - .42, 150), (V + .42, 150), (V + 1.1, 14))]}],      # (the last: what stands between the finish and the lake)
                       'far': {'file': FAR, 'kind': 'vn-mid-row', 'storeys': [3, 6], 'floorM': 8, 'maxBlocks': 3000}, 'reachM': 520}


# tools/hanoi/onwalk.json [26 Dec 2026]: the map's houses that stood on the pavement or in the road (s: metre, d: metres from the road's middle, less than the kerb + .9); infill closes the row behind them


def skyline():
    """the map's houses beyond the first streets gathered to blocks of 70 m, and the towers that stand over the lake's west and south"""
    P = lambda *a: os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), *a)
    import numpy as np
    M = lap(); C = {}; line = np.array([M.at(s) for s in range(0, int(M.end), 25)])
    for b in json.load(open(P('tools/.cache/osm-hanoi/features.json')))['buildings']:
        r = b.get('ring') or b.get('outer'); la, lo = np.mean([q[0] for q in r]), np.mean([q[1] for q in r]); x, z = M.xy(la, lo); C.setdefault((round(float(x) / 74), round(float(z) / 74)), []).append((float(x), float(z)))
    out = []
    for (i, j), L in sorted(C.items()):
        x, z = np.mean(L, 0); d = float(np.hypot(*(line - [x, z]).T).min())
        if d < 170 or len(L) < 5: continue
        h = (i * 73 + j * 151) % 97 / 97; out.append([*M.geo(float(x), float(z)), round(44 + 16 * h), 3 + round(3 * h)])
    for k, (la, lo, n) in enumerate(((21.0765, 105.8010, 9), (21.0700, 105.7985, 8), (21.0460, 105.7990, 9), (21.0385, 105.8060, 7), (21.0330, 105.8130, 5), (21.0830, 105.8125, 6))):      # (Ciputra, Võ Chí Công, Cầu Giấy, Đào Tấn)
        for i in range(n): a = i * 2.4 + k; r = 60 + 62 * i ** .8; out.append([round(la + r * math.sin(a) / 111320, 6), round(lo + r * math.cos(a) / 103900, 6), 30, 17 + (i * 7 + k * 5) % 19])
    out.sort(key=lambda q: -q[3]); json.dump({'format': 'bikefree-farcity-1', 'note': 'Hanoi: tools/hanoi/city.py, from OpenStreetMap (ODbL)', 'blocks': out}, open(P(FAR), 'w'), separators=(',', ':')); print(len(out), 'blocks,', os.path.getsize(P(FAR)) // 1024, 'KB')


if __name__ == '__main__': skyline()
