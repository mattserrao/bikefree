"""[lavaux treatment, 24 Dec 2026] The terraces: painted on the slopes at any distance by js/engine/vine-terraces.js (scene "vineTerraces"), walled rows modelled beside the road, no wood on them."""
from lavaux import VINES, way
from lavaux.towns import COUNTRY

STEEP = [(14226, 14514), (15686, 16314), (16346, 16374), (16546, 16694), (16726, 16774), (18226, 18394), (18586, 18654), (23746, 23814)]      # the slope is too steep for the modelled walls: the first row (within 14 m) …
STEEPER = [(13966, 14534), (15686, 17574), (17646, 17674), (17786, 18774), (22186, 22274), (22446, 22494), (23706, 23814)]      # … and the rows behind it; there the painted terraces come down to the road


def apply(S, api):
    W = way(); spots = []
    for a, b in VINES:
        m = a + 160
        while m < b - 60:
            for d, r in ((230, 260), (560, 300), (880, 240)): la, lo = W.at(m, d); spots.append([la, lo, r])
            for q in (m - 82, m + 82): la, lo = W.at(q, 95); spots.append([la, lo, 125])      # (no gaps between the circles beside the road)
            m += 330
    S['vineTerraces'] = {'spots': spots, 'topM': 640, 'stepM': 2.6, 'leaf': '#50752a', 'leaf2': '#7f9236', 'wall': '#8f8a7c', 'soil': '#6f6047'}
    S['viewLanes'] = [q for q in S['viewLanes'] if q.get('fromM') != 11200] + [{'lat': W.at(26540, -34)[0], 'lon': W.at(26540, -34)[1], 'widthM': 75}, {'fromM': 11200, 'toM': 24000, 'widthM': 16}] + [{'lat': la, 'lon': lo, 'widthM': round(r * .8)} for la, lo, r in spots]
    steep = lambda p: p['asset'] in ('al_rebe', 'al_rebef') and any(a < p['atM'] < b for a, b in (STEEP if abs(p['lateralM']) < 14 else STEEPER)); S['place'] = [p for p in S['place'] if not steep(p) and p['asset'] != 'al_zug' and not (p['asset'] == 'al_rebe' and p['atM'] in (22745, 22770) and p['lateralM'] < 12) and not (p['asset'] == 'al_rebef' and 22330 < p['atM'] < 22790)]
    # … and the modelled rows go on where the first build left a bare meadow
    like = {n: next(p for p in S['place'] if p['asset'] == n) for n in ('al_rebe', 'al_rebef')}; homes = [m for m, sd, *_ in COUNTRY if sd == 'right']
    for a, b in ((11260, 11390), (19455, 19700), (20290, 20550)):
        for n, l, e in (('al_rebe', 9.5, 25), ('al_rebe', 20.5, 25), ('al_rebef', 33, 51)): S['place'] += [{**like[n], 'atM': m, 'lateralM': l} for m in range(a, b, e) if all(abs(m - q) > 24 for q in homes) and not any(p['asset'] == n and abs(p['atM'] - m) < e - 1 and abs(p['lateralM'] - l) < 5 for p in S['place'])]
    # beside the road the modelled walls stay, the far rows of them give way to the painted ones
    S['place'] = [p for p in S['place'] if not (p['asset'] == 'al_rebef' and abs(p.get('lateralM', 0)) > 36) and not (p['asset'] in ('al_rebe', 'al_rebef', 'al_rebhaus') and 13930 < p.get('atM', 0) < 14400)]
