"""[lavaux treatment, 24 Dec 2026] The terraces: painted on the slopes at any distance by js/engine/vine-terraces.js (scene "vineTerraces"), walled rows modelled beside the road, no wood on them."""
from lavaux import VINES, way

STEEP = [(14226, 14514), (15686, 16314), (16346, 16374), (16546, 16694), (16726, 16774), (18226, 18394), (18586, 18654), (22406, 22494), (23746, 23814)]      # the slope is too steep for the modelled walls: the first row (within 14 m) …
STEEPER = [(13966, 14534), (15686, 17574), (17646, 17674), (17786, 18774), (22186, 22274), (22446, 22494), (23706, 23814)]      # … and the rows behind it; there the painted terraces come down to the road


def apply(S, api):
    W = way(); spots = []
    for a, b in VINES:
        m = a + 160
        while m < b - 60:
            for d, r in ((230, 260), (560, 300), (880, 240)): la, lo = W.at(m, d); spots.append([la, lo, r])
            m += 330
    S['vineTerraces'] = {'spots': spots, 'topM': 640, 'stepM': 2.6, 'leaf': '#50752a', 'leaf2': '#7f9236', 'wall': '#aca595', 'soil': '#6f6047'}
    S['viewLanes'] = [q for q in S['viewLanes'] if q.get('fromM') != 11200] + [{'fromM': 11200, 'toM': 24000, 'widthM': 16}] + [{'lat': la, 'lon': lo, 'widthM': round(r * .8)} for la, lo, r in spots]
    steep = lambda p: p['asset'] in ('al_rebe', 'al_rebef') and any(a < p['atM'] < b for a, b in (STEEP if abs(p['lateralM']) < 14 else STEEPER)); S['place'] = [p for p in S['place'] if not steep(p) and p['asset'] != 'al_zug']
    # beside the road the modelled walls stay, the far rows of them give way to the painted ones
    S['place'] = [p for p in S['place'] if not (p['asset'] == 'al_rebef' and abs(p.get('lateralM', 0)) > 36) and not (p['asset'] in ('al_rebe', 'al_rebef', 'al_rebhaus') and 13930 < p.get('atM', 0) < 14400)]
