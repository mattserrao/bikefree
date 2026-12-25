"""Every house from the map in Kigali's own kinds (js/world/toolbox/city/kinds-rwanda.js), and rows of new ones where a street stood open: shops along the avenues, small houses shoulder to shoulder up Kimihurura."""
from . import VIEWS, viewed, GARDENS, MARKET, VILLAS, VALLEY, GOLF, TOP, KABC, KN5, LEAVE, FOOT, COB, HEAD, BACK, PART
from .road import at, edge, kerb, shared, walk

Z = [(0, GARDENS, None, 'kg-office', (14, 30)), (GARDENS, 1500, None, 'kg-villa', (5, 8)), (1500, MARKET[0], None, 'kg-villa', (5, 8)), (MARKET[0], VILLAS, None, 'kg-shop', (7, 12)), (VILLAS, GOLF, None, 'kg-villa', (4.6, 8)), (GOLF, TOP, None, 'kg-villa', (4.6, 8)),
     (TOP, 8450, None, 'kg-shop', (7, 14)), (8450, 9300, None, 'kg-office', (12, 26)), (9300, KABC, None, 'kg-shop', (7, 15)), (KABC, LEAVE, None, 'kg-office', (11, 24)), (LEAVE, FOOT, None, 'kg-house', (4, 7)), (FOOT, COB, None, 'kg-shop', (6, 10)), (COB, HEAD, None, 'kg-house', (4, 7)),
     (HEAD, PART, None, 'kg-shop', (8, 15)), (PART, 99999, None, 'kg-office', (13, 26))]
DOME = (-1.9542, 30.0930)


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; street = S['avenue']['streets']; mouth = lambda a, b, sd: any(q['side'] == sd and a - q['hw'] - 1.4 < q['s'] < b + q['hw'] + 1.4 for q in street)
    for k in ('buildingKit', 'homes', 'frontRow', 'buildings', 'farCity'): S.pop(k, None)
    import finish; finish.HOMES_ON.discard('kigali')      # (for this run of the script: the city engine draws the map's houses)
    fill = []
    def houses(a, b, sd, kind, widths, gap, back=.4):      # one after another, none over a street's mouth
        s, k = a, 0
        while s < b:
            w = widths[k % len(widths)]; k += 1; e = s + w + .6
            if e > b: break
            if not mouth(s, e, sd) and not viewed(s, sd, 3) and not viewed(e, sd, 3): fill.append({'fromM': round(s, 1), 'toM': round(e + 6.8, 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(edge(s, sd) + (back(k) if callable(back) else back), 2), 'kind': kind, 'widths': [w, 99]}); s = e + gap(k)
            else: s += 3
    for sd in (1, -1):
        houses(2372, 2512, sd, 'kg-shop', [11, 14, 9, 12], lambda k: 0 if k % 3 else 3)
        houses(7705, 8440, sd, 'kg-shop', [13, 10, 16, 12, 11], lambda k: (0, 0, 6, 0, 11)[k % 5], 5.0); houses(9310, 9425 if sd > 0 else 9900, sd, 'kg-shop', [14, 11, 17, 12], lambda k: (0, 5, 0, 12)[k % 4], 5.0)
        houses(COB + 16, HEAD - 14, sd, 'kg-house', [8.5, 7, 10, 7.6, 9.2, 8], lambda k: (0, 0, 2.2, 0, 0, 4.5)[k % 6], lambda k: (.25, .25, 1.1)[k % 3])
    houses(2196, 2360, 1, 'kg-shop', [12, 10, 14, 11], lambda k: 0 if k % 3 else 2.5); houses(KN5 + 30, LEAVE - 20, 1, 'kg-shop', [16, 13, 19, 14], lambda k: (0, 4, 0, 9)[k % 4], .5); houses(BACK + 24, 14235, 1, 'kg-shop', [15, 18, 13, 16], lambda k: (0, 4, 9)[k % 3], .5)
    houses(FOOT + 30, COB - 20, -1, 'kg-shop', [11, 13, 10], lambda k: 1)
    ring = lambda la, lo, r, n=20: [[la + r / 111320 * __import__('math').cos(i / n * 6.2832), lo + r / 111257 * __import__('math').sin(i / n * 6.2832)] for i in range(n)]
    box = lambda s, lat, w, d: [M.spot(s + a, lat + b) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    drop = [{'drop': True, 'pts': ring(*DOME, 118)}, {'drop': True, 'pts': box(370, -150, 190, 180)}, {'drop': True, 'pts': box(2270, -46, 190, 78)}]
    drop += [{'drop': True, 'pts': box(s, -95, 62, 170)} for s in range(5600, 6210, 60)]      # (the lake)
    def strip(a, b, l0, l1, sd=1):      # everything between two distances from the road goes off the map: the dome is to be seen over it
        s = a
        while s < b: e = min(b, s + 40); drop.append({'drop': True, 'pts': [M.spot(s, sd * l0), M.spot(e, sd * l0), M.spot(e, sd * l1), M.spot(s, sd * l1)]}); s = e
    strip(9430, 9790, 8, 86); strip(9790, 10060, 8, 40); strip(14990, 15040, 8, 90); strip(15040, 15440, 8, 84); strip(14240, 14720, 8, 60)
    for a, b, sd, *_ in VIEWS: strip(a - 8, b + 26, 6, 150, sd)
    S['cityBlocks'] = {'seat': True, 'fine': True, 'live': True, 'dusk': 1, 'streetLight': .9, 'nightGlow': .22, 'treeLight': .9, 'litK': 1.35, 'lightCellM': 5, 'lightHighM': [1380, 130], 'roadFill': {'min': .20, 'r': 13, 'color': '#ffe6c4'}, 'keepStreets': True, 'boards': 'kgl', 'reliefM': 40, 'chunkM': 420, 'reachM': 900,
                       'sky': {'top': '#22406e', 'horizon': '#e0a888'}, 'otherwise': 'kg-hill', 'zones': [{'fromM': a, 'toM': b, 'kind': k, **({'side': sd} if sd else {}), 'minM': h[0], 'maxM': h[1]} for a, b, sd, k, h in Z],
                       'split': [{'fromM': 0, 'toM': GARDENS, 'widthM': 26}, {'fromM': GARDENS, 'toM': TOP, 'widthM': 16}, {'fromM': TOP, 'toM': LEAVE, 'widthM': 20}, {'fromM': LEAVE, 'toM': HEAD, 'widthM': 11}, {'fromM': HEAD, 'toM': END, 'widthM': 20}],
                       'infill': fill, 'areas': drop, 'open': [{'fromM': 5560, 'toM': 6260, 'side': 'left', 'outM': 170}],
                       'sights': [{'atM': m, 'lat': DOME[0], 'lon': DOME[1], 'halfDeg': 3.4 if m < 9600 else 6, 'underDeg': .2} for m in (4500, 4650, 4800, 4950, 5050, *range(8660, 10060, 70), *range(14240, 15000, 60))]}
