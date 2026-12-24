"""[lavaux treatment, 24 Dec 2026] The sights and the camera's turns to them: Chillon at the start (1.4 times its size, on a higher rock), the terraces from Vevey, Glérolles under them, Ouchy's tower at the finish."""

import math


def apply(S, api):
    END = api['END']; from lavaux import way; W = way()
    for p in S['place']:
        if p['asset'] == 'al_chillon': la, lo = W.at(130, -84); p.update(lat=la, lon=lo, scale=1.4, yAbs=374.6, clearM=60)
    S['place'] = [p for p in S['place'] if not (p['asset'] in ('al_dampfer', 'al_segel', 'al_pedalo') and W.near(p['lat'], p['lon'])[0][0] < 95)]
    T = S['street']['items']; put = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, 'r': .5, 'foot': False, **o})
    put('glerolles', 14960, 'left', 62, y=372.4, rot=0); put('ouchy', END - 19, 'left', 150, y=373.4, rot=0, scale=1.25)
    c = W.at(130, -84); best = W.at(17150, 260)      # (the camera's turns: tools/sights/glances.json "lavaux")
    S['sights'] = [{'name': 'Chillon', 'lat': c[0], 'lon': c[1], 'heightM': 40, 'wideM': 90, 'minDeg': 4}, {'name': 'The terraces of Lavaux', 'lat': best[0], 'lon': best[1], 'topM': 640, 'wideM': 2500}, {'name': 'Ouchy', 'lat': W.at(END - 19, -150)[0], 'lon': W.at(END - 19, -150)[1], 'heightM': 42, 'wideM': 30, 'minDeg': 4}]
    S['noGantryM'] = [60, 14960, 17000]
    R = S['raceDay']; R['barriers'] = [{'fromM': 0, 'toM': 34}, {'fromM': END - 420, 'toM': END}]; R['crowd'] = [q for q in R['crowd'] if q['name'] != 'Chillon']
    S['finishView'].update(bearingDeg=196, side='left', pushM=2, liftM=7, turnDeg=60, pitchDeg=1, clearM=120)
    e = W.at(END - 1, 0); S['fireworks'] = {'atM': END - 60, 'side': 'left', 'lat': 190, 'reachM': 60, 'seconds': 30, 'from': [[round(e[0] + d * math.cos(math.radians(b)) / 111195, 7), round(e[1] + d * math.sin(math.radians(b)) / 111195 / math.cos(math.radians(e[0])), 7), 372] for b, d in ((186, 390), (195, 440), (204, 430), (213, 400))], 'high': [70, 150], 'sizeK': 3.2}      # (from rafts on the lake, before the camera)
