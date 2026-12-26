"""The Pic du Midi with its observatory, and the pass below it: the stone inn, stalls, tables, the forge, flags; at the line the eye goes to the Pic."""
import math
from . import plan, way
from .peak import K, MIDY, PEAK
from .village import adder, people

INN = (18688, 18715)
def apply(S, api):
    it = adder(S); la, lo, top = PEAK; S['kits'] = ['models/tourmalet/summit.json']
    S['place'] = [{'asset': 'tm_pic_wornrock', 'lat': round(la, 7), 'lon': lo, 'rot': 0, 'pinned': True, 'overRoad': True, 'yAbs': MIDY, 'scale': K, 'clearM': 0}, {'asset': 'tm_observatoire', 'lat': round(la + 4 / way.K, 7), 'lon': lo, 'rot': 0, 'pinned': True, 'overRoad': True, 'yAbs': top - 2, 'scale': 4, 'clearM': 0}]; S['place'] += [{'asset': 'al_marmot', 'atM': m, 'side': 'right', 'lateralM': l, 'rot': r, 'scale': 1.9, 'clearM': 1} for m, l, r in ((13152, 7.2, 40), (13156, 8.4, -30), (13161, 7.4, 100))]; S['placeReachM'] = {'tm_pic_wornrock': 30000, 'tm_observatoire': 30000}
    S['landPaint'] = {'file': 'textures/land/tourmalet.webp', 'box': [42.94, 42.885, .088, .172], 'nearM': 5}; S['sights'] = [{'name': 'Pic du Midi de Bigorre', 'lat': round(la, 7), 'lon': lo, 'topM': top + 60, 'wideM': 1500}]; S['placeLodM'] = [5200, 9000]
    e = way.END; it('tm_auberge', 18682, 'right', 13, foot=False); it('tm_borne', 18727, 'left', 7.2)
    [it('tm_buvette', m, 'left', 11) for m in (18606, 18617, 18628)]; [it('sv_tisch', 18600 + 6 * i, 'left', 16 + 3 * (i % 2), rot=25 * i) for i in range(9)]; it('sv_fernrohr', 18668, 'left', 25, rot=180); it('sv_fernrohr', 18676, 'left', 25, rot=180); [it('sv_wimpel', m, 'right', 9.6) for m in (18660, 18702)]
    [it(f'tm_drapeau{i % 3}', m, sd, l) for i, (m, sd, l) in enumerate(((18592, 'left', 24), (18612, 'left', 27), (18634, 'left', 28), (18590, 'right', 11), (18610, 'right', 12), (18716, 'right', 10), (18730, 'right', 12)))]
    people(S, (18617, 'left', [12.5, 20], 34, 16, 'talk', 'around'), (18672, 'left', [21, 26], 12, 6, 'talk', 'away'), (18640, 'right', [7, 9.5], 10, 7, 'mixed', 'around'))
    [it('tm_buvette', m, 'left', l, rot=r) for m, l, r in ((18690, 24, -10), (18733, 20, 12))]; [it('sv_tisch', 18698 + 5 * i, 'left', 17 + 4.5 * (i % 3), rot=31 * i) for i in range(8)]; [it(f'tm_drapeau{i % 3}', m, 'left', l) for i, (m, l) in enumerate(((18694, 34), (18708, 38), (18722, 41), (18736, 38), (18702, 13)))]; people(S, (18714, 'left', [12, 20], 40, 22, 'mixed', 'away'), (18712, 'left', [22, 34], 36, 16, 'talk', 'around'), (18716, 'left', [8.5, 11], 34, 16, 'cheer', 'road'))
    S['herdSpots'].append({'atM': 18716, 'side': 'left', 'lat': 62, 'kind': ['sheep'], 'count': 46, 'flock': True, 'spreadM': 24, 'walk': .1, 'scale': 1.3})
    b = math.degrees(math.atan2(plan.PIC[0] - way.XY[-1][0], plan.PIC[1] - way.XY[-1][1])) % 360
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'bearingDeg': round(b, 1), 'pushM': -13, 'liftM': 5.5, 'pitchDeg': 7, 'arcM': 8, 'arcUpM': 4, 'wideDeg': 6, 'clearM': 260}
