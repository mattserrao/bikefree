"""[lavaux treatment, 24 Dec 2026] The terraces: painted on the slopes at any distance by js/engine/vine-terraces.js (scene "vineTerraces"), walled rows modelled beside the road, no wood on them."""
from lavaux import VINES, way


def apply(S, api):
    W = way(); spots = []
    for a, b in VINES:
        m = a + 160
        while m < b - 60:
            for d, r in ((230, 260), (560, 300), (880, 240)): la, lo = W.at(m, d); spots.append([la, lo, r])
            m += 330
    S['vineTerraces'] = {'spots': spots, 'topM': 640, 'stepM': 2.6, 'leaf': '#6f8f2c', 'leaf2': '#a3a83a', 'wall': '#cfc3a6', 'soil': '#8a7450'}
    S['viewLanes'] = [q for q in S['viewLanes'] if q.get('fromM') != 11200] + [{'fromM': 11200, 'toM': 24000, 'widthM': 16}] + [{'lat': la, 'lon': lo, 'widthM': round(r * .8)} for la, lo, r in spots]
    # beside the road the modelled walls stay, the far rows of them give way to the painted ones
    S['place'] = [p for p in S['place'] if not (p['asset'] == 'al_rebef' and abs(p.get('lateralM', 0)) > 36) and not (p['asset'] in ('al_rebe', 'al_rebef', 'al_rebhaus') and 13930 < p.get('atM', 0) < 14400)]
