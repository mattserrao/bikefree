"""A few small things beside the road, one about every kilometre: a lookout, a milk stop, a muleteer, a nursery of palms, walkers, and parrots that go up. The sides are written down, so that the script needs no elevation tiles."""
THINGS = ('co_portadafinca', 'co_cantinas', 'co_renaultb', 'co_renault', 'co_willys', 'co_willysb', 'co_willysc', 'cc_', 'as_auto', 'as_moto')


def apply(S, api):
    put, FIN, HEB, FON = (api[k] for k in ('put', 'FIN', 'HEB', 'FON')); P = S['place']; S['kits'] = S['kits'] + ['models/cocora/roadside.json']
    P[:] = [q for q in P if not (q['asset'] == 'co_cantinas' and q['atM'] == 4930)]
    P += [put('cc_mirador', 1258, 'left', 9.5, clearM=9, unlessBuilt=4), put('cc_lechero', 4935, 'right', 8.6, clearM=6, unlessBuilt=3), put('cc_arriero', 3420, 'right', 8.8, clearM=6, unlessBuilt=3), put('cc_vivero', 6540, 'left', 13, clearM=8, unlessBuilt=4),
          put('cc_sendero', 8228, 'left', 9.2, clearM=6, unlessBuilt=3), put('cc_caminantes', 8258, 'left', 7.4, rot=35, clearM=2, unlessBuilt=2), put('co_willysb', 8334, 'left', 7, facing='along', clearM=2, unlessBuilt=1),
          put('cc_arriero', 9880, 'right', 9, clearM=5, unlessBuilt=3), put('cc_caminantes', 10330, 'left', 7.8, rot=-30, clearM=2, unlessBuilt=2), put('cc_caminantes', FON + 16, 'left', 7.3, rot=20), put('co_caballos', FON + 6, 'right', 11, clearM=5)]
    P += [put('co_muropiedra', m, 'left', 8.4, facing='along', rot=90, lean=True, unlessBuilt=2) for m in range(622, 662, 4)]
    # at the finish: what stood half in the bank or over the slope goes, or comes to the level side
    P[:] = [q for q in P if not (q['asset'].startswith('co_willys') and q['side'] == 'left' and FIN - 215 < q['atM'] < FIN - 145) and not (q['asset'] == 'as_mesas' and q['atM'] == HEB + 44) and not (q['asset'] == 'co_caballos' and q['atM'] == HEB + 60)]
    # yellow-eared parrots, which live in these palms and nowhere else: a small flock early on, the big one among the palms
    bird = {'spreadM': 8, 'riseM': 62, 'span': .85, 'body': '#b7cc3c', 'back': '#3f8a3a', 'wing': '#4c9a3e'}
    S['groundFlocks'] = [{'atM': 5180, 'side': 'left', 'lat': 15, 'count': 20, **bird}, {'atM': 10150, 'side': 'left', 'lat': 16, 'count': 46, **bird}]
    # no fence through a gate, a stand or a parked car
    hard = [(q['atM'], q['side'], 7.5 if q['asset'].startswith('cc_') else 4.6) for q in P if 'atM' in q and q['asset'].startswith(THINGS) and q['lateralM'] < 12]
    P[:] = [q for q in P if q['asset'] != 'co_cercaviva' or not any(sd == q['side'] and abs(m - q['atM']) < r for m, sd, r in hard)]
