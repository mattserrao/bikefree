"""What people have left on the ledge: crosses at the bends, a shrine, decks over the drop, a lorry that never came home; and what lives there."""
from . import way

CROSSES = [(6040, 'dr_cruz'), (7380, 'dr_cruzb'), (9470, 'dr_cruz'), (12956, 'dr_cruz'), (13934, 'dr_cruzb'), (14712, 'dr_cruz'), (15922, 'dr_cruzc'), (17240, 'dr_cruz'), (17732, 'dr_cruzb'), (19116, 'dr_cruz'), (21046, 'dr_cruz'), (23130, 'dr_cruzc'), (24728, 'dr_cruz'), (25588, 'dr_cruzb')]      # just past the outside of a bend to the left: straight ahead of the rider, against the air
DECKS = [6236, 9012, 14018, 17268, 21062, 26132]      # the viewpoints on the map
BAYS = [(6378, 'an_camion'), (9112, 'an_minibus'), (14078, 'an_camion'), (17318, 'an_minibus'), (20016, 'an_camion'), (25930, 'an_camion')]      # where the wall stands back: the one that comes down waits


def edge(put, asset, m, lat, dy=0., side='right', **o):
    """beside the road at the road's own height"""
    return put(asset, m, side, lat, yAbs=round(way.ele(m) + dy, 2), keep=True, clearM=0, overRoad=True, **o)


def apply(S, api):
    put = api['put']; P = S['place']; S['kits'] = S['kits'] + ['models/deathroad/ledge.json']
    P[:] = [q for q in P if q['asset'] != 'an_mirador' and not (q['asset'] in ('an_camion', 'an_minibus') and 2100 < q.get('atM', 0) < 26800) and not (q['asset'] == 'as_frutas' and q['atM'] > 2000) and not (q['asset'] == 'an_choza' and 2000 < q.get('atM', 0) < 26800) and not (q['asset'] == 'an_izquierda' and q['atM'] > 2000)]
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 2000]
    P += [edge(put, a, m, 3.62, -.16, rot=(-14, 9, 0)[i % 3], scale=(1.12, 1.2, 1.05)[i % 3]) for i, (m, a) in enumerate(CROSSES)]
    P += [edge(put, 'dr_balcon', m, 3.45, .02, rot=180) for m in DECKS] + [edge(put, 'dr_bicis', m + 1.6, 6.1, .02, rot=180) for m in (DECKS[0], DECKS[2], DECKS[5])]
    P += [put(a, m, 'left', 7.0, facing='along', rot=180, clearM=0, keep=True, overRoad=True) for m, a in BAYS]
    P += [put('an_izquierda', m, 'left', 4.0, facing='along', rot=180, clearM=0, keep=True, overRoad=True) for m in (5205, 10405, 15605, 20805, 25005)]
    P += [edge(put, 'dr_gruta', 12330, 5.0, -.3, side='left', rot=0, scale=1.15), edge(put, 'dr_chatarra', 16440, 27, -30, rot=24, scale=1.5), edge(put, 'dr_oso', 20520, 7.6, 3.1, side='left', rot=20, scale=1.5)]
    S['ledgeRock']['bays'] = [[m - 8, m + 8, 9.0] for m, _ in BAYS] + [[12326, 12334, 6.0]]; S['niches'] = [{'atM': m, 'side': 'left', 'halfM': 9, 'deepM': 9.6} for m, _ in BAYS] + [{'atM': 12330, 'side': 'left', 'halfM': 5, 'deepM': 7}]
    S['ledgeRock']['bare'] += [[12327, 12333], [20516, 20524]]
