"""[athens treatment, 24 Dec 2026] What one rides towards. Larger than life and in the clear on purpose (owner, 24 Dec: "Larger and in the clear"): the Acropolis's rock three times its size and its temples five times, the chapel hill a third
higher, both seen together from the square by the white footbridge at km 37, the one straight ahead on Vasilissis Sofias, the other over the park at km 40. Models: sights_kit.py."""
import math
import numpy as np
from athens import lap
from athens.road import WALK

ACRO, LYK = (37.97245, 23.72960), (37.98195, 23.74310); ROCK, TEMPLE = 3.0, 6.0      # (the Acropolis stands 350 m nearer than it is)


def apply(S, api):
    M = lap(); END = api['END']; T, CB = S['street'], S['cityBlocks']; items = T['items']; T['kits'].append('models/athens/sights.json'); name = {1: 'right', -1: 'left'}
    P = S['place']; P[:] = [q for q in P if q['asset'] not in ('gr_stadio', 'gr_akropoli', 'gr_lykavittos', 'gr_tymvos', 'gr_megaro', 'gr_xenia', 'gr_pyrgos', 'gr_nosokomeio', 'gr_periptero', 'gr_metro', 'gr_fanari', 'gr_taxi', 'gr_leoforeio', 'gr_evzonos', 'gr_dromeis', 'gr_kentro', 'gr_ampelia', 'gr_amaxi', 'gr_amaxib', 'gr_agrotiko', 'gr_floga', 'gr_laiki', 'gr_sintrivani', 'gr_mnimeio', 'gr_stili', 'gr_elies') and not (q['asset'] in ('gr_venzinadiko', 'gr_taverna') and q.get('atM', 0) > 29000)]
    put = lambda asset, x, z, yaw, y, s, k=1, **o: items.append({'asset': asset, 'atM': s, 'side': 'right', 'lat': 0, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': round(float(yaw), 2), 'y': round(float(y), 2), 'scale': k, 'foot': False, **o})
    def by(asset, s, lat, turn=0, k=1, **o): items.append({'asset': asset, 'atM': s, 'side': name[1 if lat > 0 else -1], 'lat': abs(lat), 'r': .5, 'rot': turn, 'scale': k, 'foot': False, **o})
    drop = lambda s, lat, w, d: CB['areas'].append({'drop': True, 'pts': [list(M.spot(s + a, lat + b))[:2] for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]})
    round_ = lambda x, z, r: CB['areas'].append({'drop': True, 'pts': [list(M.ll(x + math.sin(a) * r, z - math.cos(a) * r))[:2] for a in np.arange(0, 6.28, .4)]})
    # ---- the Acropolis: its rock, then the temples as they lie on it (metres east and south of its middle)
    x, z = (float(v) for v in M.xy(*ACRO)); y = 96; top = y + 45.6 * ROCK; put('vrachos', x, z, 0, y, 41000, ROCK); round_(x, z, 520)
    for a, dx, dz, yaw, k in (('parthenon', 112, 44, -77.5, TEMPLE), ('erechtheion', 96, -112, 12.5, 4.3), ('propylaia', -286, -34, -77.5, 3.6), ('nike', -338, 62, -77.5, 4.0), ('simaia_vrachou', 372, -34, 20, 3.6)): put(a, x + dx, z + dz, yaw, top, 41000, k)
    # ---- the chapel hill
    u, w = (float(v) for v in M.xy(*LYK)); put('lofos', u, w, 24, 172, 40000, 1.32); round_(u, w, 390)
    for q in S['sights']:
        if q['name'] == 'The Acropolis': q.update(lat=ACRO[0], lon=ACRO[1], topM=round(top + 17.8 * TEMPLE), wideM=700); q.pop('asset', None)
        if q['name'] == 'Lycabettus': q.update(topM=384, wideM=560); q.pop('asset', None)
        if q['name'].startswith('The soldiers'): la, lo = M.spot(4700, 46)[:2]; q.update(lat=la, lon=lo)
    CB['sights'] += [{'atM': 37220, 'lat': ACRO[0], 'lon': ACRO[1], 'halfDeg': 3, 'underDeg': 1.1}, {'atM': 37220, 'lat': LYK[0], 'lon': LYK[1], 'halfDeg': 4, 'underDeg': 1.5}, {'atM': 40430, 'lat': ACRO[0], 'lon': ACRO[1], 'halfDeg': 6, 'underDeg': 2.0}, {'atM': 41010, 'lat': ACRO[0], 'lon': ACRO[1], 'halfDeg': 14, 'underDeg': 1.6}, {'atM': 39960, 'lat': LYK[0], 'lon': LYK[1], 'halfDeg': 16, 'underDeg': 3},
                     {'atM': 41640, 'lat': ACRO[0], 'lon': ACRO[1], 'halfDeg': 20, 'underDeg': 2}, {'atM': 42080, 'lat': ACRO[0], 'lon': ACRO[1], 'halfDeg': 22, 'underDeg': 1.5}]
    # ---- the soldiers' mound, brought to the road, cypresses round it
    by('tymvos', 4700, 46, 0)
    for i in range(18): a = i / 18 * 2 * math.pi; p = M.off(4700, 46) + np.array([math.cos(a), math.sin(a)]) * 35.5; m, l = M.find(*p); abs(l) > 12 and items.append({'asset': 'kyparissi', 'atM': 4700, 'side': 'right', 'lat': 46, 'r': .5, 'xz': [round(float(v), 2) for v in p], 'yaw': i * 47, 'scale': round(.9 + .3 * (i * 7 % 5) / 5, 2)})
    # ---- Mesogeion and the avenues; the saint's church on its square
    S['place'] = [q for q in P if not (q['asset'] == 'gr_naos' and 'lat' in q and abs(M.find(*M.xy(q['lat'], q['lon']))[0] - 32680) < 120)] + [{**api['put']('gr_naos', 32684, 'left', 44, clearM=16), 'keep': True}]
    items.append({'asset': 'gefyra', 'atM': 30690, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False}); items.append({'asset': 'pezogefyra', 'atM': 37325, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'rot': 0, 'foot': False})
    by('thyrorio', 36560, 19); by('thyrorio', 36380, -30); by('pyrgos', 39075, -30, scale=None) if False else by('pyrgos', 39075, -32); drop(39075, -36, 62, 46)
    by('megaron', 39850, 47); drop(39850, 50, 84, 66); by('dromeas', 40500, -29, 180)
    for s, l in ((36560, 40), (36380, -46), (37240, 45)): drop(s, l, 60, 50)
    S['viewLanes'] = [{'fromM': 29000, 'toM': 41262, 'widthM': 24}, {'fromM': 37000, 'toM': 37600, 'widthM': 64}, {'fromM': 39800, 'toM': 41250, 'widthM': 30}, {'fromM': 4560, 'toM': 4790, 'widthM': 76}, {'fromM': 13050, 'toM': 13900, 'widthM': 26}, {'fromM': 13900, 'toM': 14700, 'widthM': 70}] + [{'lat': ACRO[0], 'lon': ACRO[1], 'widthM': 470}, {'lat': LYK[0], 'lon': LYK[1], 'widthM': 250}]
