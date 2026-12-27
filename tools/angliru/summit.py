"""The meadows above the cloud and the top: shepherds' huts, folds, ponies, the pond; from the line the camera flies out over the rim to the road one has climbed and the sea of cloud."""
from britain import walls as BW
from . import plan as P, way as W
from .base import adder, kit, people, putter


def apply(S, api):
    it = adder(S); put = putter(S); T = kit(S)
    for i, (m, sd) in enumerate(((8780, 'left'), (9060, 'right'), (9420, 'right'), (9830, 'right'), (10230, 'left'), (12140, 'right'), (12380, 'right'), (12720, 'right'), (12860, 'left'))):
        q = put('an_teito', m, sd, 10, 4.5, 3.0, 60, 14, either=True)
        if q and i in (1, 4, 7): it('an_quesos', q[0] + 7, q[2], max(5.4, q[1] - 4.5)); people(S, (q[0] + 7, q[2], [5.2, 7], 4, 2, 'talk', 'around'))
    for a, b, sd, l in ((8980, 9180, 'right', 5.6), (9300, 9470, 'left', 5.8), (12460, 12700, 'right', 6.4), (12740, 12930, 'left', 6.4)): BW.beside(T, W, a, b, sd, l, kinds=('an_murc', 'an_murd'), gates=[], ruin=True, top=-.12)
    S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': s, 'walk': .2, 'scale': 1.15, **o} for m, sd, l, k, n, s, o in ((8940, 'left', 15, ['sheep'], 24, 12, {'flock': True}), (9360, 'right', 14, ['goatBrown', 'goatWhite'], 9, 9, {}), (P.MAJADA - 8, 'left', 24, ['brownSwiss'], 7, 10, {}), (12380, 'left', 16, ['tolterBlack', 'tolterBlack', 'icehorse'], 6, 9, {}), (12660, 'right', 20, ['brownSwiss'], 7, 14, {}), (12800, 'right', 16, ['tolterBlack'], 5, 9, {}))]
    # ---- a low pale wall on the falling side of the legs below the Cueña: from above the road is a line drawn in the grass
    for a, b, sd in ((8780, 9060, 'right'), (9190, 9290, 'right'), (9480, 9545, 'right'), (9575, 9640, 'left'), (9760, 9905, 'left'), (9930, 10060, 'right'), (10190, 10285, 'right')): BW.beside(T, W, a, b, sd, 3.9, kinds=('an_murc', 'an_murd'), gates=[], ruin=False, top=-.12)
    # ---- the lookout at 12.2: telescopes and a rail of stones, people who look out
    sd = W.fall(12200); [it('sv_fernrohr', m, sd, 6.6, rot=180) for m in (12186, 12200, 12214)]; it('an_bandera0', 12176, sd, 7, face='along')
    # ---- a summer village between the last towers: huts, cattle, cheese on a table, a fire's smoke
    for i, (d, s, l) in enumerate(((-38, 'left', 10), (-20, 'left', 15), (-4, 'right', 10), (14, 'left', 10), (30, 'right', 12), (-26, 'right', 17))):
        q = put('an_teito', P.MAJADA + d, s, l, 4.2, 3.4, 16, 10)
        if q and i in (0, 2): it('an_quesos', q[0] + 7, q[2], max(5.4, q[1] - 4.5)); people(S, (q[0] + 7, q[2], [5.2, 7], 5, 4, 'talk', 'around'))
    # ---- the finish
    e = round(W.END); it('an_puestu0', e - 84, 'right', 12); it('an_puestu2', e - 76, 'right', 12); it('an_escanciador', e - 66, 'right', 10); [it('sv_tisch', e - 100 + 7 * i, 'right', 16 + 4 * (i % 3), rot=41 * i) for i in range(10)]; [it('tm_tente', e - 60 + 11 * i, 'left', 18 + 4 * (i % 2), rot=50 * i) for i in range(6)]
    for i, (m, s, l) in enumerate(((e - 118, 'left', 9), (e - 96, 'right', 9.5), (e - 52, 'left', 10), (e - 24, 'right', 10), (e - 6, 'left', 10.5), (e - 40, 'right', 16), (e - 70, 'left', 15))): it(f'an_bandera{(0, 1, 0, 2)[i % 4]}', m, s, l, face='along', rot=(i * 31) % 50 - 25)
    people(S, (e - 80, 'right', [12, 20], 40, 20, 'talk', 'around'), (e - 40, 'left', [13, 20], 50, 16, 'mixed', 'around'))
    S['paving'] = [q for q in S['paving'] if q['fromM'] > 1e9]; S['raceDay']['crowd'].append({'fromM': e - 236, 'toM': e, 'perM': 1.1, 'rows': 2, 'cheer': .95, 'name': 'L’Angliru'}); S['raceDay']['barriers'].append({'fromM': e - 200, 'toM': e}); S['roadStub'] = {'lengthM': 4}
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'bearingDeg': 345, 'pushDeg': 33, 'pushM': 820, 'liftM': 4, 'pitchDeg': -16, 'wideDeg': 4, 'swingS': 8, 'holdS': 6, 'clearM': 260}      # (off the line, over the rim and out: the gate, the towers, the Cueña and the road one has climbed, above the cloud; from the line itself the land hides all of it)
    S['sights'] = [{'name': 'Cueña les Cabres', 'lat': W.at(10540)[0], 'lon': W.at(10540)[1], 'topM': W.ele(10700) + 8, 'footM': W.ele(10360), 'wideM': 300}]
