"""What people have built, chapter by chapter: the inn and garden walls of Carmel Highlands, the old barn at Soberanes, the mailboxes of Palo Colorado, the ranch and its school, the redwood valley with its cabins, the village and the River Inn at the turn."""
import os
from .coast import rel, LAND
from .ground import river, SLOPES


def apply(S, api):
    W, put, pinned, R = api['W'], api['put'], api['pinned'], api['R']; P = S['place']; K = dict(keep=True); on_bridge = lambda m, pad=6: any(b['fromM'] - pad < m < b['toM'] + pad for b in S['bridges'])
    run = lambda asset, a, b, side, lat, step, **o: [put(asset, round(a + step * (k + .5), 1), side, lat, facing='along', rot=90, lean=True, keep=True, overRoad=True, clearM=.5, **o) for k in range(int((b - a) / step)) if not on_bridge(a + step * k)]
    # ---- 0 to 2.1: Carmel Highlands
    P += [put('bs_highlands', 112, 'left', 31, clearM=24, roadYM=1.0, rideM=[-1, 52500], **K), put('bs_highlands_lit', 112, 'left', 31, clearM=24, roadYM=1.0, rideM=[52500, 1e6], **K)] + run('bs_wall', 0, 200, 'right', 6.3, 4) + run('bs_wall', 30, 74, 'left', 8.2, 4) + run('bs_wall', 146, 198, 'left', 8.2, 4) + run('bs_wall', 256, 420, 'left', 7.6, 4) + run('bs_wall', 540, 700, 'right', 7.0, 4) + run('bs_wall', 880, 1000, 'left', 7.4, 4) + run('bs_wall', 1280, 1400, 'left', 7.4, 4)
    LAMPS = [(m, sd, l) for sd, l, ms in (('right', 6.3, range(2, 200, 28)), ('left', 8.2, (30, 76, 144, 198)), ('left', 7.6, (256, 338, 420)), ('right', 7.0, (540, 620, 700)), ('left', 7.4, (880, 1000, 1280, 1400)), ('left', 7.4, (2606, 2614, 4112, 4120, 6712, 6720, 8502, 8510, 10962, 10970, 12566, 12574))) for m in ms]; P += [put('bs_lantern', m, sd, l, keep=True, overRoad=True, clearM=.5) for m, sd, l in LAMPS]; api['lamps'] = LAMPS
    S['homes'] = {'set': 'california', 'seed': 92, 'map': False, 'yards': True, 'lit': .8, 'villages': [], 'place': [{'asset': a, 'atM': m, 'side': sd, 'offM': o, 'turn': t} for a, m, sd, o, t in (('ca_craftsman', 475, 'left', 21, 6), ('ca_redwood', 800, 'left', 21, -8), ('ca_mission', 1180, 'left', 25, 0), ('ca_craftsman', 1560, 'left', 24, 10), ('ca_redwood', 1840, 'right', 24, 0), ('ca_redwood', 4150, 'left', 24, 4), ('ca_craftsman', 8540, 'left', 24, -6), ('ca_redwood', 11000, 'left', 24, 6), ('ca_redwood', 12600, 'left', 21, 0), ('ca_craftsman', 32390, 'right', 19, 0), ('ca_redwood', 32545, 'left', 18, 0), ('ca_craftsman', 32700, 'left', 18, 4))]}
    P += [put('vx_sedan', 66, 'left', 11.5, facing='along', rot=12, clearM=2, **K)] if 'models/vehicles' in str(S['kits']) else []
    P.append(put('bs_cabrio', 160, 'left', 12.5, facing='along', rot=24, clearM=2, **K)); P.append(put('bs_cabrio', 17428, 'right', 9.4, facing='along', rot=168, y=.7, clearM=2, **K))
    # ---- Soberanes: the barn under the cypresses
    P += [put('bs_barn', 5022, 'left', 24, clearM=16, y=-.1, **K), put('bs_windmill', 5052, 'left', 15.5, clearM=5, **K)] + run('bs_fence', 4900, 5000, 'left', 8.2, 6) + run('bs_fence', 5046, 5200, 'left', 8.2, 6) + run('bs_fence', 8860, 9300, 'left', 8.4, 6) + run('bs_fence', 10020, 10360, 'right', 8.4, 6) + run('bs_fence', 4460, 4800, 'right', 8.4, 6)
    # ---- Palo Colorado: the row of mailboxes, a cabin, tall trees in the canyon's mouth
    P += [put('bs_mailrow', 12392, 'left', 8.2, clearM=3, **K), put('bs_cabin', 12436, 'left', 15, rot=8, clearM=8, rideM=[-1, 50600], **K), put('bs_cabin_lit', 12436, 'left', 15, rot=8, clearM=8, rideM=[50600, 1e6], **K), put('bs_giant', 12352, 'left', 13.5, scale=.9, clearM=2, **K), put('bs_giantb', 12462, 'left', 11.5, clearM=2, **K), put('bs_log', 12330, 'left', 8.8, facing='along', rot=84, clearM=2, **K)]
    # ---- 23.4 to 28.8: the ranch
    for a, b, sd in ((23450, 24140, 'right'), (23500, 24160, 'left'), (24280, 25400, 'right'), (24240, 24840, 'left'), (25080, 25410, 'left'), (25500, 26380, 'right'), (25500, 26200, 'left'), (27100, 28100, 'left'), (26700, 28000, 'right')): P += run('bs_fence', a, b, sd, 8.0, 6)
    P += run('bs_fence', 21880, 22120, 'left', 8.2, 6)
    P += [put('bs_school', 24210, 'right', 21, clearM=9, **K), put('bs_ranch', 24900, 'left', 25, clearM=11, **K), put('bs_barnred', 24962, 'left', 27, rot=6, clearM=15, **K), put('bs_barn', 25026, 'left', 30, rot=-14, clearM=15, **K), put('bs_windmill', 24868, 'left', 13.5, clearM=5, **K), put('bs_windmill', 26120, 'right', 26, clearM=5, **K), put('bs_barn', 27420, 'right', 34, rot=20, clearM=15, **K), put('bs_windmill', 27480, 'right', 21, clearM=5, **K), put('bs_mailrow', 28560, 'left', 7.8, clearM=3, **K), put('bs_windmill', 21960, 'left', 17, clearM=5, **K), put('bs_barn', 22000, 'left', 30, rot=8, y=-.6, clearM=15, **K), put('bs_barnred', 23760, 'left', 34, rot=-10, clearM=15, **K)]
    row = lambda a, b, l, sd, sp, e, k=1., **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .08, 'sides': sd, 'scale': k, **o}; gum, cyp, red, oak = ('redgum0', 'redgum1'), ('mulga1',), ('giantredwood0', 'giantredwood1'), ('leccio0', 'leccio1')
    S['treeRows'] += [row(18222, 18340, 12.5, 'left', red, 29, .55), row(19254, 19372, 13, 'left', red, 27, .5), row(24040, 24160, 16, 'left', cyp, 12), row(24690, 24850, 13, 'left', cyp, 13), row(25100, 25260, 14, 'left', cyp, 14), row(25760, 26050, 13, 'left', gum, 17, 1.1), row(25780, 26030, 13, 'right', gum, 19, 1.0), row(26500, 26680, 12, 'left', oak, 21), row(26880, 27080, 13, 'right', cyp, 13), row(27200, 27400, 13, 'left', gum, 18, 1.1), row(27820, 28080, 12, 'left', oak, 20), row(28300, 28520, 12, 'right', oak, 18), row(28640, 28900, 12, 'left', oak, 19), row(29060, 29320, 12.5, 'right', oak, 19),
                      row(12240, 12330, 11, 'left', red, 12, .8), row(12470, 12550, 12, 'left', red, 12, .85), row(12250, 12540, 24, 'left', red, 14, .9), row(29560, 29900, 12, 'left', red, 17, .75), row(29700, 30420, 10.5, 'right', red, 21, .85), row(29940, 30420, 11, 'left', red, 19, .9), row(30520, 31320, 10, 'left', red, 34, 1.0), row(30520, 30900, 10, 'right', red, 38, .95), row(31020, 32260, 9.6, 'right', red, 41, 1.0), row(31420, 31880, 9.6, 'left', red, 33, 1.05), row(31980, 32480, 9.6, 'left', red, 31, 1.1)]
    # ---- 28.8 to 33: the redwood valley
    for i, m in enumerate((29980, 30260, 30640, 30860, 31130, 31290, 31520, 31700, 31820, 32040, 32160, 32250, 32450)):
        sd = ('left', 'right')[i % 2] if m < 32000 else 'left'
        if on_bridge(m) or rel(m, sd, 9) > 4: sd = 'right' if sd == 'left' else 'left'
        P.append(put(('bs_giant', 'bs_giantb')[i % 3 == 1], m, sd, round(8.4 + R.uniform(0, 1.6), 1), rot=R.randrange(-60, 60), y=-.2, scale=round(R.uniform(.85, 1.15), 2), clearM=2, **K))
    P += [put('bs_log', m, sd, 9.2, facing='along', rot=R.randint(80, 100), y=-.1, clearM=2, **K) for m, sd in ((30120, 'left'), (30760, 'right'), (31210, 'left'), (31600, 'right'), (32100, 'right'))]
    P += [put(a, m, sd, 17, rot=t, clearM=8, **K) for a, m, sd, t in (('bs_cabin', 30470, 'left', 8), ('bs_cabinb', 30960, 'right', -6), ('bs_cabinb', 31370, 'left', 0), ('bs_cabin', 31930, 'left', -8), ('bs_cabin', 32340, 'right', 6), ('bs_cabinb', 32590, 'right', 0), ('bs_cabin', 32625, 'right', 8), ('bs_cabinb', 32750, 'left', 0), ('bs_cabin', 32790, 'left', 6), ('bs_cabinb', 32935, 'left', 0))]
    P += [put('bs_store', 32690, 'right', 17.5, roadYM=-.22, clearM=9, **K), put('bs_riverinn', 32885, 'right', 20.5, roadYM=-.22, clearM=17, **K), put('bs_gate', 32966, 'right', 0, facing='along', rot=0, roadYM=0, overRoad=True, clearM=0, **K), put('bs_cabrio', 32708, 'right', 8.6, roadYM=.05, facing='along', rot=172, clearM=2, **K), put('bs_mailrow', 32660, 'left', 8.0, clearM=3, **K)]
    riv = river(); S['streams'] = [{'name': 'Big Sur River', 'path': [q[:2] for q in LAND['river']], 'widthM': 10, 'minRoadM': 16, 'belowRoadM': 2.6, 'bedM': .8, 'color': '#2f4f46', 'riffle': .5, 'roadKeepM': 9}] + creeks(S, api)
    chair = next(b for a, b in riv if a <= 32812); level = min(LAND['river'], key=lambda q: abs(W.off(q[0], q[1], 32812)[0] - chair))[2]; P.append(put('bs_chairs', 32812, 'right', round(chair - 2.6, 1), yAbs=round(level + .02, 2), scale=1.25, overRoad=True, clearM=0, **K)); api['chairs'] = (32812, chair - 2.6, level)
    P += run('bs_wall', 32500, 32560, 'left', 7.2, 4) + run('bs_wall', 32440, 32560, 'right', 7.2, 4); VL = [(m, sd, l) for sd, l, ms in (('right', 7.2, (32440, 32500, 32560, 32640, 32745, 32850, 32925)), ('left', 7.2, (32500, 32560, 32680, 32725, 32820, 32880))) for m in ms]; P += [put('bs_lantern', m, sd, l, keep=True, overRoad=True, clearM=.5) for m, sd, l in VL]; api['lamps'] = api['lamps'] + VL
    S['paving'] += [{'fromM': 60, 'toM': 150, 'reachM': 15, 'color': '#a2937c', 'pattern': 'plain', 'town': False}, {'fromM': 32670, 'toM': 32712, 'reachM': 12, 'color': '#8f8068', 'pattern': 'plain', 'town': False}, {'fromM': 32862, 'toM': 32912, 'reachM': 12, 'color': '#8f8068', 'pattern': 'plain', 'town': False}]
    S['placeReachM'].update({'bs_fence': 460, 'bs_wall': 420, 'bs_lantern': 420, 'bs_giant': 420, 'bs_giantb': 420, 'bs_log': 320, 'bs_highlands': 3000, 'bs_highlands_lit': 3000, 'bs_mailrow': 420, 'bs_cabrio': 420, 'bs_chairs': 320})
    boards = lambda *q: [{'atM': m, 'kind': k, 'style': 'us', 'title': t, 'lines': list(l), 'side': sd, 'front': True} for m, k, t, l, sd in q]
    S['boards'] = boards((268, 'town', 'Carmel Highlands', (), 'right'), (1950, 'info', 'Highway 1', ('Big Sur 19 mi',), 'right'), (4800, 'info', 'Soberanes Point', (), 'right'), (9250, 'info', 'Garrapata Beach', (), 'right'), (12290, 'info', 'Palo Colorado', (), 'right'), (14420, 'info', 'Rocky Creek', (), 'right'), (16980, 'info', 'Hurricane Point', ('Elevation 550 ft',), 'right'), (20820, 'info', 'Little Sur River', (), 'right'), (23380, 'info', 'Point Sur Light Station', (), 'right'), (28700, 'info', 'Andrew Molera', ('Big Sur River',), 'right'), (32270, 'town', 'Big Sur', (), 'right'))
    S['signs'] = [{'atM': 15330, 'side': 'inland', 'label': 'BIXBY CREEK BRIDGE', 'subtitle': 'BUILT 1932'}]; S['lookouts'] = [{'atM': 15230, 'side': 'ocean', 'widthM': 9, 'lengthM': 36}, {'atM': 17420, 'side': 'ocean', 'widthM': 9, 'lengthM': 44}, {'atM': 9620, 'side': 'ocean', 'widthM': 8, 'lengthM': 60}, {'atM': 23240, 'side': 'ocean', 'widthM': 8, 'lengthM': 36}, {'atM': 18930, 'side': 'ocean', 'widthM': 8, 'lengthM': 34}, {'atM': 3420, 'side': 'ocean', 'widthM': 8, 'lengthM': 44}, {'atM': 6590, 'side': 'ocean', 'widthM': 8, 'lengthM': 36}, {'atM': 11090, 'side': 'ocean', 'widthM': 8, 'lengthM': 40}]


def creeks(S, api):
    """The creeks under the white bridges, followed down the shaped ground to the beach (the engine's own tracing ran on over the bay)."""
    import math
    from .ground import GRID, Grid, ROOT, sampler
    W = api['W']; h = sampler(Grid(os.path.join(ROOT, GRID))); out = []
    for name, a, b, up, wide in (('Granite Canyon', 7672, 7770, 200, 4), ('Garrapata Creek', 9898, 9990, 380, 5), ('Malpaso Creek', 2030, 2096, 160, 4), ('Little Sur River', 20964, 21084, 520, 13), ('Rocky Creek', 14536, 14664, 260, 5), ('Bixby Creek', 15604, 15796, 620, 7)):
        m0 = min(range(a, b, 3), key=lambda m: h(*W.at(m, 0))); x0, y0 = W.xy(*W.at(m0, 0)); hx, hy = (lambda p: (p[0] - x0, p[1] - y0))(W.xy(*W.at(m0, 10)))

        def trace(sg, L, down):
            x, y = x0, y0; t = math.atan2(hy * sg, hx * sg); P = []
            for _ in range(int(L / 9)):
                best = min((h(*W.ll(x + 9 * math.cos(t + k * .17), y + 9 * math.sin(t + k * .17))) + abs(k) * .12, k) for k in range(-6, 7)); t += best[1] * .17; x += 9 * math.cos(t); y += 9 * math.sin(t); P.append((x, y))
                if down and h(*W.ll(x, y)) < .5: break
            return P
        P = trace(-1, up, False)[::-1] + [(x0, y0)] + trace(1, 700, True); P = [P[0]] + [tuple((P[i - 1][j] + 2 * P[i][j] + P[i + 1][j]) / 4 for j in (0, 1)) for i in range(1, len(P) - 1)] + [P[-1]]
        out.append({'name': name, 'path': [[round(v, 6) for v in W.ll(*p)] for p in P[::2] + ([P[-1]] if len(P) % 2 == 0 else [])], 'widthM': wide, 'minRoadM': 0, 'belowRoadM': 12, 'bedM': .5, 'color': '#3b5a50', 'riffle': .9, 'foam': .5, 'wild': .5, 'roadKeepM': 9})
    return out
