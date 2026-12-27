"""The rock and what grows round it: the sculpted buttes and walls in the place of the old map's (whose stone skin read as brickwork), trees kept off them, a dry June country without town maples."""
import json, os
from . import plan as P, way as W

ROCKS = os.path.join(W.ROOT, 'routes/scenes/rocks/buttevalley.json')


def apply(S, api):
    D = json.load(open(ROCKS)); keep = []
    for l in D['landmarks']:
        if l['model'] == 'ow_buttes': continue
        if l['model'] == 'ow_landforms': l = {**l, 'cliffs': []}
        if l['model'] == 'ow_frontier': l = {**l, 'church': False, 'wagon': [44, -34]}      # (the street has a chapel of its own)
        keep.append(l)
    json.dump({**D, 'landmarks': keep}, open(ROCKS, 'w'), separators=(',', ':'), ensure_ascii=False)
    S['sculptedRock'] = {'file': 'models/buttevalley/rock.bin.gz', 'nearM': 260, 'farM': 900, 'reachM': 14000, 'phone': {'_vrachosbeds': .24, '_vrachos': .24}}
    S['viewLanes'] = [q for q in S['viewLanes'] if 'lat' not in q or q['widthM'] < 60]      # (the old buttes' own clearings)
    for name, m, o, half, high, long_, *_ in (*P.BUTTES, (P.HERO[0], 0, 0, *P.HERO[3:])): la, lo = P.latlon(name); S['viewLanes'].append({'lat': la, 'lon': lo, 'widthM': round(half * long_ ** .5 + high * (.42 if half < 20 else .95))})
    for name, s, T, _ in P.WALLS:
        for m in range(int(T[0][0]) + 15, int(T[-1][0]), 26): la, lo = W.at(m, (-1 if s == 'left' else 1) * (float(P.side(m, T, 1)) + 5)); S['viewLanes'].append({'lat': la, 'lon': lo, 'widthM': 13})
    S['sights'] = [{'name': P.SPOT[n], 'lat': round(P.latlon(n)[0], 6), 'lon': round(P.latlon(n)[1], 6), 'wideM': w, 'heightM': h, 'minDeg': 8} for n, w, h in (('westmitten', 220, 190), ('eastmitten', 210, 178), ('merrick', 270, 168), ('totem', 28, 128), ('sundown', 310, 232))]
    F = ['geelgras', 'karoobos']; S['vegetation']['zones']['flowers'] = {z: F for z in ('east', 'alpine', 'subalpine', 'valley', 'creek')}      # (the pack "sonora" names no flowers: without a list the version phones use stopped building its ground cover)
    S['vegetation']['zones']['swap'].update(alpineflowers='karoobos', paintbrush='geelgras', glacierlily='geelgras', huckleberry='karoobos', lupine='karoobos', beargrass='geelgras', rock0='karoobos', rock1='geelgras')      # (no blue flowers and grey stones of the Cape in red sand)
    S['palette'].update(grass='#a8664a', meadow='#ab6b4c', soil='#a4604a', hay='#b57a52', farmland='#a86a4c', shrub='#9a7a58', forest='#8a5c42', canopy='#6d6440', sand='#b87552', rock='#a85a40', cliff='#a04e36', scree='#a8603f', village='#ab7050')
