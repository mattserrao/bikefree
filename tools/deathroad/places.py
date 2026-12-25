"""What people have left on the ledge: crosses at the bends, a shrine, decks over the drop, a lorry that never came home; and what lives there."""
from . import way

CROSSES = [(6040, 'dr_cruz'), (7380, 'dr_cruzb'), (9470, 'dr_cruz'), (12956, 'dr_cruz'), (13934, 'dr_cruzb'), (14712, 'dr_cruz'), (15922, 'dr_cruzc'), (17240, 'dr_cruz'), (17732, 'dr_cruzb'), (19116, 'dr_cruz'), (21412, 'dr_cruz'), (23130, 'dr_cruzc'), (24728, 'dr_cruz'), (25588, 'dr_cruzb')]      # just past the outside of a bend to the left: straight ahead of the rider, against the air
DECKS = [6236, 9012, 14018, 17268, 21306, 26132]      # the viewpoints on the map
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
    P += [edge(put, 'dr_gruta', 12330, 5.0, -.3, side='left', rot=0, scale=1.15), put('dr_chatarra', 4108, 'right', 12.0, rot=24, scale=1.6, y=-.25, clearM=5, keep=True), put('dr_oso', 22304, 'left', 5.5, y=.05, rot=70, scale=1.3, clearM=0, keep=True, overRoad=True)]
    P += [edge(put, 'dr_pretil_wornrock', m, 3.55, -.12, side=sd, rot=0) for sd in ('left', 'right') for m in range(22768, 22822, 3)]      # (the bridge over the Río Carmen: two low walls, the water under it)
    S['bridges'] = []
    S['ledgeRock']['bays'] = [[m - 8, m + 8, 9.0] for m, _ in BAYS] + [[12326, 12334, 6.0], [22299, 22309, 7.4]]; S['niches'] = [{'atM': m, 'side': 'left', 'halfM': 9, 'deepM': 9.6} for m, _ in BAYS] + [{'atM': 12330, 'side': 'left', 'halfM': 5, 'deepM': 7}, {'atM': 22304, 'side': 'left', 'halfM': 6, 'deepM': 8.2}]
    S['ledgeRock']['bare'] += [[12327, 12333], [22299, 22309]]
    S['boards'] = [b for b in S['boards'] if b['atM'] < 2000 or b['atM'] > 26900] + [{'atM': m, 'kind': 'info', 'style': 'co', 'title': t, 'lines': [l], 'side': 'left', 'lateralM': 6.2, 'front': True} for m, t, l in ((6370, 'Chicalulo', '1 553 m.s.n.m.'), (14070, 'Sacramento', '1 956 m.s.n.m.'), (17310, 'San Juan', '2 229 m.s.n.m.'), (25922, 'Balconcillo', '2 917 m.s.n.m.'))]      # (in the lay-bys: anywhere else they hung over the drop)
    S['verge']['debris'] = [{'fromM': 3000, 'toM': 26700, 'density': .22}]
    # Cedro Mayo's fruit stall and a hut in a lay-by, fallen blocks at the wall's foot, the roadhouse nobody keeps any more in the cloud
    P += [put('as_frutas', 2868, 'left', 6.4, clearM=0, keep=True, overRoad=True), put('an_choza', 2880, 'left', 8.6, clearM=0, keep=True, overRoad=True), put('dr_ruina_wornrock', 20004, 'right', 9.0, y=.1, clearM=13, keep=True)]
    P += [put(a, m, 'left', l, rot=r, scale=s, y=-.15, clearM=0, keep=True, overRoad=True) for a, m, l, r, s in (('dr_bloque_wornrock', 10596, 5.7, 20, 1.25), ('dr_bloqueb_wornrock', 10603, 6.4, 130, 1.7), ('dr_bloque_wornrock', 10609, 5.5, 250, .9), ('dr_bloqueb_wornrock', 19520, 5.6, 80, 1.2), ('dr_bloque_wornrock', 19527, 5.9, 200, 1.5))]
    P += [put('an_choza', 5560, 'right', 9.5, clearM=6, keep=True)]
    more = [(2874, 13, 11.5), (10602, 10, 8.4), (19524, 8, 7.8)]; S['ledgeRock']['bays'] += [[m - h, m + h, f] for m, h, f in more]; S['niches'] += [{'atM': m, 'side': 'left', 'halfM': h + 1, 'deepM': f + .6} for m, h, f in more] + [{'atM': 20004, 'side': 'right', 'halfM': 7, 'deepM': 13}, {'atM': 5560, 'side': 'right', 'halfM': 7, 'deepM': 14}]
    import math
    la, lo = way.at(way.END - 10, 0); S['places']['none'] = [[round(la + math.cos(math.radians(258)) * d / way.K, 6), round(lo + math.sin(math.radians(258)) * d / way.KX, 6), r] for d, r in ((45, 28), (95, 52), (170, 85))]      # (the pass beyond the finish; python3 tools/drop_houses.py deathroad)
    S['finishView'].update(bearingDeg=250, turnDeg=40)
