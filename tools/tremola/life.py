"""The fans at a few places only; brown cattle on the meadows; the mail coach that comes down the bends and passes at a trot; the cows with their crowns of flowers, on their way down from the high pasture."""
from . import way
from .things import people
COACH = {'fromM': 7440, 'headM': 10390, 'pace': 1.45, 'toM': 9420}


def apply(S, api):
    R = S['raceDay']; base = R['crowd'][0]; E = way.END; mk = lambda a, b, per, rows, cheer, name, **o: {**base, 'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'cheer': cheer, 'name': name, **o}
    R['crowd'] = [mk(2, 172, .8, 2, .8, 'Airolo'), mk(11690, 11782, .72, 2, .94, 'San Gottardo', sides='right'), mk(11782, 11946, 1.0, 2, .97, 'Arrivo', sides='right'), mk(11862, 11946, .8, 2, .97, 'Arrivo', sides='left')]; R['barriers'] = [{'fromM': 0, 'toM': 174}, {'fromM': 11690, 'toM': 11862, 'sides': 'right'}, {'fromM': 11862, 'toM': 11948}]
    R['flammeRouge'] = False; R['flags'] = [api.TI, api.CH, api.TI]; R['cheers'] = ['SU SU SU', 'DAI DAI', 'TREMOLA', 'FORZA', 'BRAVI']; R['paint'] = []; R['kom'] = [{**k, 'atM': 11890, 'arch': False} for k in R['kom']]
    S['noGantryM'] = [750, 5570, 10950, 11880, 11890, 11950, {'start': 0}]
    S['boards'] = [b for b in S['boards'] if b['atM'] < 5000] + [api.sign('ch')[0](5330, 'Motto Bartola', '1527 m'), api.sign('ch')[0](6900, 'Val Tremola', 'Selciato · 5 km'), api.sign('ch')[2](11680, 'Passo del San Gottardo', 2106)]; [b.update(front=True, postBehind=True) for b in S['boards']]
    S['noHerds'] = True; S['life'].update(cows=[], moments=[], marmots=[]); H = []
    for m, sd, l, k, n in ((960, 'left', 20, ['brownSwiss'], 7), (1700, 'left', 20, ['brownSwiss', 'jersey'], 7), (2380, 'left', 20, ['brownSwiss'], 7), (4180, 'left', 18, ['goatBrown', 'goatWhite'], 8), (5900, 'right', 16, ['brownSwiss'], 7), (7260, 'left', 20, ['brownSwiss'], 7), (10960, 'right', 20, ['brownSwiss'], 7), (11540, 'left', 22, ['goatBrown', 'goatWhite'], 8)):
        q = way.level(m, sd, l, 7, 80, 7, 16); q and H.append({'atM': q[0], 'side': sd, 'lat': round(q[1], 1), 'kind': k, 'count': n, 'spreadM': 9, 'walk': .25, 'scale': 1.2})
    S['herdSpots'] = H
    S['mailCoach'] = [{'asset': 'tr_carrozza', 'wheels': [[f'tr_ruota{w}', z, r, x] for w, z, r in (('a', -1.75, .62), ('p', 1.55, .86)) for x in (-.98, .98)], **COACH, 'lat': -1.75, 'scale': 1.08, 'team': {'kind': ['coachBay', 'coachChestnut', 'coachBay', 'coachGrey', 'coachBay'], 'at': [[4.6, -.62], [4.6, .62], [7.9, -1.12], [7.9, 0], [7.9, 1.12]], 'scale': 1.2}}]
    S['cattleDrove'] = [{'fromM': 9050, 'toM': 10560, 'headM': 10370, 'gapM': 5.2, 'pace': .14, 'side': 'left', 'lat': 3.45, 'kind': ['crownedCow', 'crownedCowGrey', 'crownedCowDark'], 'count': 30, 'roomM': 60, 'scale': 1.14, 'dogs': 2}]
