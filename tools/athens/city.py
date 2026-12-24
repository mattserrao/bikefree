"""[athens treatment, 24 Dec 2026] Every house. From Gerakas on the map's own outlines in the styles of kinds-greece.js, each chapter its own; in the villages and the country between them only what is as large as a block of flats, the rest stays
with the region's homes (cityBlocks "leave"). The rows are closed where the map has gaps, but for parks and squares."""
from athens import lap
from athens.road import FAR, MESO, OPEN, WALK, at, divided

# from, to, kind, lowest, highest, side (0: both)
ZONES = [(0, 900, 'gr-coast', 6, 9.5, 0), (900, 7000, 'gr-suburb', 6.6, 10, 0), (7000, 13000, 'gr-coast', 7, 12.5, 0), (13000, 17440, 'gr-suburb', 7, 11, 0), (17440, 17760, 'gr-coast', 7, 12.5, 0), (17760, 20900, 'gr-suburb', 7, 11, 0), (20900, 22440, 'gr-flats', 8.5, 12.5, 0), (22440, 25950, 'gr-suburb', 7, 11, 0), (25950, 27960, 'gr-flats', 11, 16.5, 0),
         (27960, 29000, 'gr-suburb', 8, 12, 0), (29000, 30700, 'gr-flats', 10, 15, 0), (30700, 32560, 'gr-flats', 13, 18, 0), (32560, 34220, 'gr-flats', 15, 21, 0), (34220, 36260, 'gr-office', 20, 34, 0), (36260, 37640, 'gr-avenue', 18, 26, 0), (37640, 38680, 'gr-avenue', 20, 29, 0),
         (38680, 39690, 'gr-flats', 17, 24, 0), (39690, 40480, 'gr-avenue', 20, 27, 0), (40480, 41060, 'gr-flats', 19, 24, 0), (41060, 41262, 'gr-neo', 12, 16, 0), (41262, 41918, 'gr-neo', 9.5, 13, 0)]
CITY = (29000, 41918)
OWN = [(31996, 32028, 1), (39042, 39108, -1), (39802, 39900, 1)]      # (plots of our own things: no row there either)
# where the rows are closed: from, to, side
FILL = [(11480, 11680, 1), (11480, 11680, -1), (17450, 17750, 1), (17450, 17750, -1), (20940, 22400, 1), (20940, 22400, -1), (25980, 27940, 1), (25980, 27940, -1), (29010, 30540, 1), (29010, 30540, -1), (30560, 30640, 1), (30560, 30640, -1), (30745, 30862, 1), (30745, 30862, -1), (30880, 38550, 1), (30880, 38550, -1), (38690, 39680, 1), (38690, 39680, -1), (39700, 41250, 1), (39700, 41250, -1), (41304, 41720, -1)]
# rows behind a park or a square: from, to, side, how far out, kind, lowest and highest are the zone's own
BEHIND = [(37060, 37550, 1, 58, 'gr-avenue'), (37060, 37650, -1, 74, 'gr-avenue'), (40446, 40556, -1, 72, 'gr-flats'), (40620, 41180, -1, 76, 'gr-suburb'), (41738, 41890, 1, 44, 'gr-neo'), (41738, 41890, -1, 44, 'gr-neo')]


def cut(a, b, holes):
    out = [(a, b)]
    for u, v in holes: out = [(x, y) for p, q in out for x, y in ((p, min(q, u)), (max(p, v), q)) if y - x > 8]
    return out


def apply(S, api):
    M = lap(); END = api['END']
    for k in ('buildingKit', 'frontRow', 'buildings', 'farCity'): S.pop(k, None)
    kind = lambda s: next(z for z in ZONES if z[0] <= s < z[1])
    holes = lambda sd: [(a, b) for a, b, d in (*OPEN, *OWN) if d == sd]; infill = []
    for a, b, sd in FILL:
        for u, v in cut(a, b, holes(sd)):
            for z in ZONES:
                p, q = max(u, z[0]), min(v, z[1])
                if q - p < 9: continue
                w = at(p); lat = WALK[1] + .35 if sd < 0 and divided(p) else (w[2] + w[3] if sd < 0 else w[5] + w[6]) + .35
                infill.append({'fromM': p, 'toM': q, 'side': 'left' if sd < 0 else 'right', 'lat': round(lat, 2), 'kind': z[2], 'widths': [18, 14, 22, 16, 26, 15, 20] if z[3] > 9 else [13, 16, 11, 15]})
    for a, b, sd, l, k in BEHIND: infill.append({'fromM': a, 'toM': b, 'side': 'left' if sd < 0 else 'right', 'lat': l, 'kind': k, 'widths': [22, 18, 26, 20, 30, 17]})
    far_streets = [{'fromM': 0, 'toM': 0}]
    S['cityBlocks'] = {'seat': True, 'fine': True, 'live': True, 'dusk': 1, 'streetLight': 1, 'keepStreets': True, 'boards': 'gr', 'reliefM': 34, 'chunkM': 360, 'reachM': 700, 'sky': {'top': '#4f86cf', 'horizon': '#f6d9b4'}, 'otherwise': 'gr-flats',
                       'zones': [{'fromM': a, 'toM': b, 'kind': k, 'minM': lo, 'maxM': hi, **({'side': 'left' if sd < 0 else 'right'} if sd else {})} for a, b, k, lo, hi, sd in ZONES], 'split': [{'fromM': 20900, 'toM': 41060, 'widthM': 17}], 'infill': infill, 'leave': {'underM2': 230, 'outside': [list(CITY)]},
                       'open': [{'fromM': MESO[0], 'toM': MESO[1], 'side': 'left', 'outM': WALK[1]}] + [{'fromM': a, 'toM': b, 'side': 'left' if sd < 0 else 'right', 'outM': 62} for a, b, sd in OPEN],
                       'closeStreets': [[q['s'], q['side'], 'gr-flats'] for q in S['avenue']['streets'] if q['s'] > CITY[0] and q['s'] < 41250], 'areas': [{'drop': True, 'pts': [list(M.spot(s, l))[:2] for s, l in ((13030, -4), (13400, -4), (13800, -4), (14300, -4), (14860, -4), (14860, -1500), (13030, -1500))]}, {'drop': True, 'pts': [list(M.spot(s, l))[:2] for s, l in ((37040, 96), (37300, 96), (37560, 96), (37560, 260), (37300, 260), (37040, 260))]}], 'sights': [],
                       'far': {'file': 'routes/scenes/athens-farcity.json', 'kind': 'gr-flats', 'storeys': [4, 7], 'floorM': 2, 'maxBlocks': 5000, 'tallM': 5, 'tileM': 2600}}
