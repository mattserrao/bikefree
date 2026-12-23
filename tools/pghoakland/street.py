"""[pittsburgh, third polish, 23 Dec 2026] The street once more, after every other area: what hangs over it stands clear of signals and lamps, things swallowed by walls come out, the bare lots get a tree sale, a churchyard,
a playground, hedges and firs. Its things: street_kit.py. apply(S, api) as the others."""
import json, os


def apply(S, api):
    T, A, F = S['street'], S['avenue'], S['festive']; it, z, B, END = api['it'], api['z'], api['B'], api['END']; items, fences = T['items'], T['fences']; T.setdefault('kits', []).append('models/pittsburgh/streets.json')
    # ---- stone piers where the yellow bridges come ashore: the chain's end was a bare box
    a, b = B['clemente']; items += [it('br_pier', m, sd, lat=6.95, r=.1, y=None) for m in (a - .7,) for sd in ('left', 'right')]
    for q in items:
        if q['asset'] == 'br_pier': q.pop('y')
    # ---- a horse for the carriage
    c = next(q for q in items if q['asset'] == 'carriage'); c['lat'] = 4.45; items.append(it('horse_on', c['atM'] + 3.0, 'right', lat=4.45, face='along', r=.1))
    # ---- the cookie table stands free: no barrels before it
    items[:] = [q for q in items if not (q['asset'] == 'mk_table' and 19156 < q['atM'] < 19164 and q['side'] == 'left')]
    for q in items:
        if q['asset'] == 'firepit' and 19156 < q['atM'] < 19164: q['atM'] = 19164.2
        if q['asset'] == 'cm_lamp' and 9800 < q['atM'] < 10080: q['foot'] = False      # (set in the slope: its dark disc lay over the snow)
    # ---- light on who stands along the last hundred metres
    S['cityBlocks']['evenRoad'] += [{'fromM': 19226, 'toM': END - 1, 'min': .95, 'lat': l, 'r': 9} for l in (-7.5, 7.5)]
    firs = lambda L, sd: [items.append(it(f'spruce{k}', m, sd, lat=q, r=1.4, rot=int(m * 37) % 360, scale=c)) for m, q, k, c in L]
    hedge = lambda a, b, sd, back=1.0, asset='ok_hedge', step=4.1, gates=(): fences.append(z(a, b, side=sd, asset=asset, back=back, gates=list(gates), gateM=4, stepM=step))
    folk = lambda a, b, sd, n, lo, hi: S['streetPeople']['zones'].append(z(a, b, side=sd, per100=n, walk=[lo, hi]))
    # ---- 6790-6830 right: a Christmas-tree sale
    m0 = 6791; items += [it('ts_line', m0 + k * 9, 'right', lat=l, r=.2) for k in range(4) for l in (11.9, 16.2, 20.5)] + [it('ts_post', m0 + 36, 'right', lat=l, r=.2) for l in (11.9, 16.2, 20.5)]
    items += [it('ts_firs', m0 + 9 + (j % 2) * 3 + k * 13, 'right', lat=l, r=.3, rot=180 * (k % 2)) for j, l in enumerate((13.9, 17.9, 22.0)) for k in range(2)]
    items += [it('ts_board', m0 + 1.4, 'right', lat=12.6, r=.3, rot=-28), it('ts_nets', m0 + 30.5, 'right', lat=13.0, r=.3), it('mk_hut', m0 + 32, 'right', lat=19.0, r=2.4, scale=.72), it('firepit', m0 + 25.5, 'right', lat=12.6, r=.6), it('sled1', m0 + 34.6, 'right', lat=12.6, r=.5, rot=70)]; folk(m0 + 3, m0 + 33, 'right', 26, 10.9, 12.6)
    # ---- 14216-14254 left: a churchyard behind its wall; 14219-14239 right: a playground
    hedge(14217, 14255, 'left', .7, 'ok_wall', 4, [14236]); items += [it('cy_gate', 14236, 'left', lat=10.0, r=.3)] + [it('cy_stones', m, 'left', lat=l, r=.3, rot=r) for m, l, r in ((14226, 13.6, 180), (14246, 13.6, 176), (14227, 20.6, 183), (14246, 20.4, 180))]; items[:] = [q for q in items if not (q['asset'] == 'ladle' and 14205 < q['atM'] < 14230)]
    firs(((14219.5, 13, 2, .9), (14253, 17, 2, 1.0), (14220.5, 19.5, 1, 1.1), (14236.5, 25.5, 2, 1.15), (14251, 24.5, 1, 1.0)), 'left'); items += [it('baretree2', 14236, 'left', lat=17.0, r=1, scale=.95), it('pghlamp', 14232.6, 'left', lat=11.4, r=.3)]
    hedge(14220, 14240, 'right', 1.0, gates=[14230]); items += [it('pl_swings', 14224.5, 'right', lat=15.4, r=1), it('pl_slide', 14234.6, 'right', lat=16.6, r=1, rot=90), it('pl_dome', 14228.8, 'right', lat=20.4, r=1), it('parkbench', 14221.6, 'right', lat=12.2, r=.5, rot=-60), it('parkbench', 14238, 'right', lat=12.6, r=.5, rot=60), it('snowman', 14230.4, 'right', lat=13.4, r=.6), it('snowman', 14231.7, 'right', lat=14.2, r=.5, scale=.62), it('pghlamp', 14226.6, 'right', lat=11.9, r=.3), it('pghlamp', 14236.6, 'right', lat=20.8, r=.3)]
    firs(((14221.4, 20.5, 2, .9), (14239, 23.5, 2, 1.05), (14225, 25, 1, 1.15), (14233, 25.5, 2, 1.0)), 'right')
    # ---- the rest: a hedge or a wall along the pavement, firs in a group behind it
    hedge(6478, 6500, 'right'); firs(((6483, 15.4, 2, .95), (6488.4, 18.5, 1, 1.25), (6492, 14.8, 1, .95), (6497, 19.5, 2, 1.1)), 'right')
    hedge(7128, 7166, 'left', gates=[7146]); firs(((7133, 14.4, 1, 1.05), (7139.5, 16.4, 2, .95), (7147.5, 15.0, 1, 1.15)), 'left')
    hedge(9664, 9706, 'right', 1.3); firs(((9671, 14, 2, 1.0), (9677, 18, 1, 1.3), (9681.5, 13.4, 1, .95), (9699, 15, 2, 1.05), (9704.6, 19.4, 1, 1.2), (9752, 15.5, 2, 1.05), (9757.4, 19.2, 1, 1.25), (9761, 14.2, 1, .9)), 'right')
    hedge(10158, 10212, 'left', .9); firs(((10168, 11.4, 1, 1.0), (10173.6, 13.8, 2, .95), (10181.6, 11.8, 2, .9), (10203, 12.4, 1, 1.1)), 'left')
    hedge(13396, 13442, 'left', .8, 'ok_wall', 4); firs(((13402, 12.6, 2, .95), (13426, 14.6, 1, 1.25), (13438, 12.8, 2, .9)), 'left')
    hedge(17924, 17964, 'right', .35, 'ironrail', 3.9); firs(((17936, 13.6, 2, .95), (17942.4, 16.4, 1, 1.2), (17952, 13.2, 1, 1.0), (17975, 13.8, 2, 1.0), (18033, 14, 2, .95)), 'right'); items += [it('parkbench', 17931, 'right', lat=8.5, r=.5, rot=180), it('parkbench', 17959, 'right', lat=8.5, r=.5, rot=180)]
    # ---- what stood in a wall (found by check_things.py --fix in the running scene): out towards the kerb, or gone
    fix = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'street_fix.json')
    for a, m, sd, lat in json.load(open(fix)) if os.path.exists(fix) else []:
        for q in [q for q in items if q['asset'] == a and abs(q['atM'] - m) < .05 and q['side'] == sd]:
            if lat is None: items.remove(q)
            else: q['lat'] = lat
    for q in fences:      # (where the land falls away behind the pavement a hedge stands on the pavement's edge, not in the air beyond it)
        if q['asset'] == 'ok_hedge' and next((s['beyond'] for s in A['stretches'] if s['fromM'] <= q['fromM'] < s['toM']), '') == 'none': q['back'] = -.42
    clear_over(S)


def clear_over(S):
    """What hangs over the street stands clear of a lamp's post; a district's sign and the light arches clear of a signal's arm, before and behind."""
    T = S['street']; lamps = sorted(s for q in T['lamps'] for s in frange(q['fromM'] + 6, q['toM'] - 4, q.get('everyM') or 28))
    for q in T['items']:
        if q['asset'].startswith(('ov_', 'gate-')) or q['asset'] == 'xarch':
            for k in (0, 2.4, -2.4, 4, -4, 5.5):
                if all(abs(q['atM'] + k - s) > 2.1 for s in lamps): q['atM'] = round(q['atM'] + k, 1); break


def frange(a, b, d):
    while a < b: yield a; a += d
