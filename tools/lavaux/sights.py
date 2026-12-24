"""[lavaux treatment, 24 Dec 2026] The sights and the camera's turns to them: Chillon at the start (1.4 times its size, on a higher rock), the terraces from Vevey, Glérolles under them, Ouchy's tower at the finish."""


def apply(S, api):
    END = api['END']; from lavaux import way; W = way()
    for p in S['place']:
        if p['asset'] == 'al_chillon': la, lo = W.at(130, -84); p.update(lat=la, lon=lo, scale=1.4, yAbs=374.6, clearM=60)
    S['place'] = [p for p in S['place'] if not (p['asset'] in ('al_dampfer', 'al_segel', 'al_pedalo') and W.near(p['lat'], p['lon'])[0][0] < 95)]
    T = S['street']['items']; put = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, 'r': .5, 'foot': False, **o})
    put('glerolles', 14960, 'left', 62, y=372.4, rot=0); put('ouchy', END - 12, 'left', 58, y=372.6, rot=0, scale=1.15)
    G = lambda name, a, b, la, lo, **o: {'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'backM': 5, 'wideDeg': 5, **o}
    c = W.at(130, -84); far = W.at(16500, 420); best = W.at(17150, 260); gl = W.at(14960, -62)
    S['glances'] = [G('Chillon', 4, 128, *c, topM=402, maxDeg=62, easeM=26, clearM=70), G('Lavaux from Vevey', 9960, 10280, *far, topM=560, maxDeg=30, easeM=70, clearM=0), G('Glérolles', 14700, 14930, *gl, topM=388, maxDeg=34, easeM=60, clearM=60), G('The terraces', 16650, 17080, *best, topM=560, maxDeg=38, easeM=90, clearM=0)]
    S['sights'] = [{'name': 'Chillon', 'lat': c[0], 'lon': c[1], 'heightM': 40, 'wideM': 90, 'minDeg': 4}, {'name': 'The terraces of Lavaux', 'lat': best[0], 'lon': best[1], 'topM': 640, 'wideM': 2500}, {'name': 'Ouchy', 'lat': W.at(END - 12, -58)[0], 'lon': W.at(END - 12, -58)[1], 'heightM': 42, 'wideM': 30, 'minDeg': 4}]
    S['noGantryM'] = [60, 14960, 17000]
    R = S['raceDay']; R['barriers'] = [{'fromM': 0, 'toM': 34}, {'fromM': END - 420, 'toM': END}]; R['crowd'] = [q for q in R['crowd'] if q['name'] != 'Chillon']
    S['finishView'].update(bearingDeg=212, side='left', pushM=2, liftM=7, turnDeg=60, pitchDeg=1, clearM=120)
    S['fireworks'] = {'atM': END - 60, 'side': 'left', 'lat': 190, 'reachM': 240, 'seconds': 28}
