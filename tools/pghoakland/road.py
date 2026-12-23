"""[pittsburgh showcase, second polish, 22 Dec 2026] The road, its junctions, kerbs and snow, the whole lap. apply(S, api) after the area files: S the scene so far, api as theirs (tools/pittsburgh_oakland_scenes.py).

One carriageway from kerb to kerb (js/engine/one-road.js), damp, with stone sills where the surface changes; the streets that leave it, read off the map (junctions.py, junctions.json) and laid by
js/world/toolbox/roadside/side-streets.js; signals and name signs (road_kit.py)."""
import json, os


def apply(S, api):
    from pghoakland.road_kit import slug
    at, z, it, B, ROOT, END = api['at'], api['z'], api['it'], api['B'], api['ROOT'], api['END']; T, A, R = S['street'], S['avenue'], S['road']
    # ---- where one paving gives way to another: one metre for road, lanes, kerbs, pavements and Phipps' own floor (which begins and ends at a point of the route: they lie every ten metres)
    IN, OUT = 10250, 11310; CUT, FREW, MKT, SQ = 9176, at('Frew Street') - 22, 96, at('Market Square') - 13
    stone = lambda a, b, **o: {'fromM': round(a, 2), 'toM': round(b, 2), 'surface': 'cobble', 'tone': 1, 'warm': 0, 'edges': False, 'centre': 0, **o}
    R.update(one=1, damp=.85, zones=[stone(0, MKT), {'fromM': MKT, 'toM': SQ, 'surface': 'worn', 'tone': 1, 'warm': 0, 'edges': False}, stone(CUT, FREW), stone(IN, OUT), stone(SQ, END + 1)])
    S['glasshouses'][0]['pathM'] = [round(IN - .4, 2), round(OUT + .4, 2)]
    A.update(one=1, chunkM=640, stops=[round(IN, 2), round(OUT, 2)], sills=[round(q, 2) for q in (MKT + .5, CUT - .5, FREW + .5, IN - .5, OUT + .5, SQ - .5)])
    A['noPaint'] = [[CUT - 30, CUT + 2], [FREW - 2, FREW + 26], [MKT - 2, MKT + 6], [SQ - 6, SQ + 2]]
    A['rails'] = [{'fromM': a - 1, 'toM': b + 1} for n, (a, b) in B.items() if n not in ('clemente', 'warhol')]
    # the way in and out of the glass is as wide as its own floor: kerb to kerb the brick and its stone band, pavements the flags
    Z = A['stretches']; near = {'left': 3.6, 'right': 3.6, 'walkL': 2.4, 'walkR': 2.4, 'beyond': 'none'}; out = []
    for q in Z:
        if q['toM'] == api['GLASS'][0]: out += [{**q, 'toM': round(IN - 34, 1)}, {**near, 'fromM': round(IN - 34, 1), 'toM': round(IN, 2)}]
        elif q['fromM'] == api['GLASS'][1]: out += [{**near, 'fromM': round(OUT, 2), 'toM': round(OUT + 26, 1)}, {**q, 'fromM': round(OUT + 26, 1)}]
        else: out.append(q)
    # [third polish] the campus path begins past the bend off Forbes, and widens again before Frew Street: where the kerbs draw in no street leaves and nothing turns (they tore into sheets of snow there)
    for q in out:
        for k in ('fromM', 'toM'): q[k] = {at('The Cut'): CUT, at('Frew Street'): FREW - 11}.get(q[k], q[k])
    A['stretches'] = out; S['roadAlign']['loop'] = 1
    # ---- the streets that leave
    J = json.load(open(os.path.join(ROOT, 'tools/pghoakland/junctions.json'))); big = ('trunk', 'primary', 'secondary', 'tertiary'); st, last = [], -99
    LIT = [q['s'] for q in J if q['kind'] in big and (q['s'] < 6300 or q['s'] > 6300) and not (9560 < q['s'] < 10260)]; sig = []
    for s in LIT:      # (signals no closer than a block)
        if not sig or s - sig[-1] > 60 or s - sig[-1] < 12: sig.append(s)
    J = [q for q in J if q['s'] > 120]; sig = [s for s in sig if 120 < s < 19000]      # (the plaza and the market are for walking)
    for q in J: st.append({'s': q['s'], 'side': q['side'], 'name': q['name'], 'sign': slug(q['name']), 'hw': q['hw'], 'L': q['L'], 'way': q['way'], **({'one': 1} if q['one'] else {}), **({'signal': 1} if q['s'] in sig else {}), **({'yellow': 1} if q['kind'] in big and not q['one'] else {})})
    A['streets'] = st; T.setdefault('kits', []).append('models/pittsburgh/road.json')
    T['items'] = [q for q in T['items'] if q['asset'] != 'sidelamp']      # (each street has its own lamps now)
    for q in T['items']:      # (the market's gate stands before Wood Street, not in it)
        if q['asset'] == 'mk_gate': q['atM'] = SQ - 7
        elif q['asset'] == 'nutcracker' and SQ - 4 < q['atM'] < SQ + 14: q['atM'] = SQ - 11
    F = S['festive']; F.setdefault('clear', []); F['clear'] += [[round(s - 13), round(s + 13)] for s in sorted({round(s / 8) * 8 for s in sig})]
    # two unlit stretches: into the bend above Phipps, and where Second Avenue comes to the bridge
    T['items'] += [it('pghlamp', m, sd, lat=q, r=.5) for m, q in ((10118, 5.3), (10146, 5.4), (10172, 5.7), (B['hotmetal'][0] - 44, 6.5), (B['hotmetal'][0] - 22, 6.5), (B['hotmetal'][0] - 5, 6.9), (B['hotmetal'][1] + 6, 6.9)) for sd in ('left', 'right')]
    # no black holes in the road between two lamps (street-light.js even): enough to see the surface by, more where the ride comes to the tree, the steel's own orange on the Hot Metal Bridge
    H = B['hotmetal']; S['cityBlocks']['evenRoad'] = [{'fromM': a, 'toM': b, 'min': k, **({'color': c} if c else {})} for a, b, k, c in ((0, 60, .75, None), (120, IN - 40, .42, None), (OUT + 20, H[0] - 20, .42, None), (H[0] - 14, H[1] + 10, .56, '#ffb274'), (H[1] + 16, 18580, .42, None), (18586, 18650, .6, None), (18656, 19190, .42, None), (19196, END - 1, .75, None))]
