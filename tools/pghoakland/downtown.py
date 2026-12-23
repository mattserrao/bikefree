"""[pittsburgh showcase, 22 Dec 2026] What only the downtown part of the Oakland lap has. apply(S, api): S the scene so far, api: at, B, GLASS, END, Z, z, it, N, ROOT, road, district (tools/pittsburgh_oakland_scenes.py).
The river under the Three Sisters, the towers after hours, the bridges dressed, the courthouse and the plazas of Grant Street, the market. Its things: tools/pghoakland/downtown_kit.py."""
import math, os, re
R_ = 6371000 * math.pi / 180
MARKET = ('chalet1', 'chalet2', 'chalet3', 'xarch', 'nutcracker', 'firepit', 'nativity')

# the courthouse: its outline on the map, its middle, turned so its front looks on Grant Street
COURT = [[40.439229, -79.996723], [40.438879, -79.995769], [40.43837, -79.996097], [40.438726, -79.997051]]


def court():
    """[(asset, x, y, z, rot)] about the middle: twelve bays to Grant Street, eighteen to Forbes, a round turret at each corner, four wings of roof about a court, the great tower over the front doors."""
    out, B = [], 5.0; W, D = 60, 90
    for s, (L, H) in enumerate(((12, D), (18, W), (12, D), (18, W))):
        a = math.radians((0, -90, 180, 90)[s]); c, q = math.cos(a), math.sin(a)
        for k in range(L): x, z = (k - (L - 1) / 2) * B, -H / 2; out.append(('ch_door' if s in (0, 3, 1) and k in (L // 2 - 1, L // 2) else 'ch_bay', x * c + z * q, 0, z * c - x * q, (0, -90, 180, 90)[s]))
        for x in ((-17.5, 17.5) if L == 12 else (-30, -10, 10, 30)): out.append(('ch_gable', x * c - H / 2 * q, 0, -H / 2 * c - x * q, (0, -90, 180, 90)[s]))
    out += [('ch_turret', x * W / 2, 0, z * D / 2, 0) for x in (-1, 1) for z in (-1, 1)] + [('ch_roof', x * 18, 0, 0, 90) for x in (-1, 1)] + [('ch_roofs', 0, 0, z * 33, 0) for z in (-1, 1)] + [('ch_tower', 0, 0, -D / 2 + 5.6, 0)]
    return out


def apply(S, api):
    at, z, it, B, ROOT = api['at'], api['z'], api['it'], api['B'], api['ROOT']; F, CB = S['street'], S['cityBlocks']; items, every, fences = F['items'], F['every'], F['fences']
    pts = [tuple(map(float, m)) for m in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(os.path.join(ROOT, 'routes/parks/pghoakland.gpx')).read())]; la0, lo0 = [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in (0, 1)]; kx = R_ * math.cos(math.radians(la0))
    XZ = lambda la, lo: [round((lo - lo0) * kx, 2), round(-(la - la0) * R_, 2)]; D = [0]
    for a, b in zip(pts, pts[1:]): D.append(D[-1] + math.hypot((b[0] - a[0]) * R_, (b[1] - a[1]) * kx))
    LAP = D[-1]      # (the lap's true length: the scene's END counts ten metres a point)
    def ele(s):
        s = max(0, min(LAP - .1, s)); i = min(len(D) - 2, int(s / LAP * (len(D) - 1)))
        while D[i] > s: i -= 1
        while D[i + 1] < s: i += 1
        return pts[i][2] + (pts[i + 1][2] - pts[i][2]) * (s - D[i]) / (D[i + 1] - D[i])
    F.setdefault('kits', []).append('models/pittsburgh/downtown.json')
    put = lambda asset, la, lo, yaw, parts=(), **o: items.append({'asset': asset, 'atM': 3600, 'side': 'left', 'lat': 0, 'r': .1, 'xz': XZ(la, lo), 'yaw': yaw, 'parts': [[a, *(round(q, 2) for q in p), r] for a, *p, r in parts], **o})
    deck = lambda asset, s, lat, up=0, **o: items.append(it(asset, round(s, 1), 'left' if lat < 0 else 'right', lat=abs(lat), r=.1, y=round(ele(s) + up, 2), **o))      # (on a bridge: its height is the road's, not the river's)
    row = lambda a, b, sd, lat, step, assets, scales=(.85, 1.05), spread=0, **o: every.append(z(a, b, assets=assets, side=sd, lat=lat, everyM=step, r=o.pop('r', 1), turn=o.pop('turn', 360), scales=list(scales), spread=spread, **o))
    folk = lambda a, b, sd, n, lo, hi: S['streetPeople']['zones'].append(z(a, b, side=sd, per100=n, walk=[lo, hi]))

    # ---- the Allegheny: the map's own point for its pool lies in a back channel too, so the river under the Three Sisters had stayed dry land; one of its own, mid-stream between the bridges
    S['terrainBuild']['riverPools'].append([40.4465, -80.0025, 216.6])
    # ---- the towers after hours: floors dark and at work, crowns in one colour each, awnings and a line of light over the shops; all of it mirrored in the rivers
    CB['downtown'] = {'at': [40.4412, -80.0000], 'rM': 1150}; S['festive']['tall'] = 1
    CB['riverLights'] = {'box': [40.4530, -80.0230, 40.4290, -79.9830], 'cellM': 6, 'level': 216.6, 'sky': ['#24457f', '#8c7d9e'], 'k': 1}
    # heights the map lacks: Liberty Avenue and Firstside are streets of six and eight storeys, not of narrow towers; the hotel is a great one; the churches are churches
    for q in CB['zones']:
        if q['fromM'] in (149, at('Liberty Avenue', 1)): q.update(kind='pgh-downtown', minM=15, maxM=46)
    CB['special'] = [{'lat': 40.440605, 'lon': -79.996588, 'h': 79, 'type': 8, 'wall': '#8a4a38', 'shop': 1, 'shopId': 5}, {'lat': 40.443267, 'lon': -79.995701, 'h': 21, 'type': 1, 'shop': 0}, {'lat': 40.441636, 'lon': -80.004102, 'h': 8.5, 'type': 1, 'shop': 0}] + [{'lat': la, 'lon': lo, 'h': h, 'type': 7, 'wall': '#8d8178', 'trim': '#cfc3ab', 'shop': 0} for la, lo, h in ((40.441381, -79.995827, 13.5), (40.4398, -80.004577, 14), (40.441592, -79.999068, 17), (40.441399, -79.998633, 15), (40.441927, -79.997077, 16))]

    # ---- the Three Sisters: a standard under every lantern, riveted plates and lattice, the towers in lights, bulbs along the chains, stone where they come ashore
    for n, a0, t0, t1, a1, gap in (('clemente', 1145.5, 1218.7, 1357.9, 1431.2, ()), ('warhol', 1908.3, 1978.5, 2111.8, 2182.0, (3,))):
        d0, d1 = B[n]; k = 0
        while a0 + 13.2 + k * 26.37 < a1 - 6:
            s = a0 + 13.2 + k * 26.37; k += 1
            if min(abs(s - t0), abs(s - t1)) < 5: continue
            for q in (-1, 1): deck('sis_lamp', s, q * 9.57)
        for j in range(int((a1 - a0) / 6.6)):
            s = a0 + 3.4 + j * 6.6
            for q in (-1, 1): deck('sis_panel', s, q * 6.74); deck('sis_rail', s, q * 10.47)
        for q in (-1, 1):
            for t in (t0, t1): deck('sis_tower', t, q * 6.95)
            deck('sis_chain1' if n == 'clemente' else 'sis_chain2', (t0 + t1) / 2, q * 6.8)
            for a, b in ((d0 - 4, a0 - 1), (a1 + 1, d1 + 4)):
                for i in range(int((b - a) / 4)): deck('abut', a + 2 + i * 4, q * 7.0, .06)
            for s in (d0 - 6, d1 + 6): deck('pylon', s, q * 7.5, .06)
    for s in (B['warhol'][1] - 14, B['warhol'][0] + 12):
        for q in (-1, 1): deck('sis_lamp', s, q * 7.6)
    # ---- Smithfield Street: the trusses drawn in lights, tall standards the whole way over, pylons at each end
    b0, b1 = B['smithfield']
    for q in (-1, 1):
        for i in (0, 1): deck('smi_lens', (SPAN[i] + SPAN[i + 1]) / 2, q * 7.05)
        for k in range(int((b1 - b0) / 26)): deck('smi_lamp', b0 + 13 + k * 26, q * 8.1, .1)
        for s in (b0 - 8, b1 + 8): deck('pylon', s, q * 8.0, .06)

    # ---- Grant Street: the courthouse, a church's spire, the steel tower's plaza with its crèche, trees and spheres of light
    CB.setdefault('areas', []).append({'pts': COURT, 'drop': True}); CB['baked']['skip'] += ['allegheny-county-jail-and-courthouse']
    mid = [sum(p[i] for p in COURT) / 4 for i in (0, 1)]; put('ch_bay', *mid, 63.6, court(), y=round(ele(at('Forbes Avenue') - 45) + .1, 2)); items[-1]['scale'] = 1; put('dt_spire', 40.441336, -79.995718, -116.4)
    g = at('Grant Street'); items[:] = [q for q in items if q['asset'] not in MARKET or q['atM'] < 3000 or 4000 < q['atM'] < at('Market Square') - 20]
    a, b = 3386, 3484
    items += [it('nativity', a + 74, 'left', lat=17, r=4), it('greattree', a + 34, 'left', lat=31, r=5, scale=.95), it('dt_star', a + 58, 'left', lat=27, r=2), it('dt_orb', a + 14, 'left', lat=17, r=1.6), it('dt_orb', a + 19, 'left', lat=20.5, r=1.6, scale=.7), it('dt_cone', a + 48, 'left', lat=40, r=3), it('dt_cone', a + 8, 'left', lat=38, r=3), it('dt_cone', a + 88, 'left', lat=38, r=3), it('mk_hut', a + 46, 'left', lat=18, r=3)] + [it('mk_table', a + 40 + k * 3.2, 'left', lat=14.6 + k % 2 * 1.4, r=.6) for k in range(5)]
    items += [it('dt_planter', m, 'left', lat=13.4, r=1.6) for m in range(a + 5, b, 11) if not 30 < m - a < 58]; fences.append(z(a - 2, b, side='left', asset='dt_wall', back=.3, gates=[a + 26, a + 50, a + 74], gateM=5, stepM=4)); row(a, b, 'left', 24, 11, ['baretree1', 'baretree3', 'spruce2'], (.95, 1.2), 5); folk(a, b, 'left', 34, 5, 16)
    row(g + 60, 3240, 'left', 15.5, 12, ['spruce2', 'baretree1'], (.9, 1.1), 1); row(3496, 3606, 'left', 13.2, 12, ['dt_planter'], (.95, 1), turn=0, r=1.6); items += [it('dt_cone', 3622, 'left', lat=13.5, r=2, scale=.62), it('dt_orb', 3236, 'left', lat=16, r=1.6)]

    # ---- Gateway: the lawns between the steel-clad towers by the Point, on both sides of Liberty and Penn
    a, b = at('Liberty Avenue') + 28, 768; row(a, b, 'right', 17, 13, ['baretree1', 'baretree3', 'baretree2'], (.95, 1.15), 2); row(a + 7, b, 'right', 26, 16, ['spruce2', 'baretree1', 'spruce1'], (1, 1.3), 5); row(a + 3, b, 'right', 13, 24, ['dt_planter'], (1, 1), turn=0, r=1.6); folk(a, b, 'right', 14, 5, 14)
    items += [it('dt_cone', a + 26 + k * 34, 'right', lat=31 + k % 2 * 7, r=3) for k in range(5)] + [it('dt_orb', a + 44 + k * 52, 'right', lat=16.5, r=1.6) for k in range(3)] + [it('dt_star', a + 70, 'right', lat=23, r=2)]; fences.append(z(a, b, side='right', asset='dt_wall', back=.3, gates=[a + 30, a + 82, a + 134], gateM=5, stepM=4))
    c = at('Commonwealth Place'); row(c + 14, c + 80, 'left', 15, 11, ['baretree1', 'spruce2', 'baretree3'], (.95, 1.2), 4); row(c + 14, c + 80, 'right', 14.5, 11, ['baretree3', 'spruce2'], (.9, 1.1), 3); items += [it('dt_cone', c + 30, 'left', lat=26, r=3), it('dt_cone', c + 62, 'left', lat=30, r=3)]
    for m in (200, 330): items.append(it('dt_orb', m, 'left', lat=14.5, r=1.6, scale=.8))
    for sd in ('left', 'right'):      # (where the Sisters land: trees down to the water)
        for s in (B['clemente'][0] - 34, B['warhol'][1] + 10): items.append(it('dt_cone', s, sd, lat=17, r=2, scale=.75))
        row(B['warhol'][1] + 6, B['warhol'][1] + 60, sd, 16, 11, ['baretree1', 'spruce2'], (.9, 1.1), 3)

    # ---- plots the map leaves empty beside the road: a grove in lights on each, a tree of light in its middle, so that no dark snowfield stands at the pavement
    for a, b, sd in ((286, 436, 'right'), (690, 812, 'left'), (768, 806, 'right'), (1700, 1860, 'left'), (1468, 1500, 'left'), (3232, 3296, 'left'), (3694, 3712, 'right'), (106, 176, 'left'), (17985, 18030, 'left'), (17985, 18030, 'right')):
        row(a, b, sd, 15.5, 11, ['baretree1', 'baretree3', 'spruce2'], (.9, 1.15), 3); row(a + 5, b, sd, 24, 13, ['spruce2', 'baretree3', 'spruce1'], (1, 1.3), 5)
        items += [it('dt_cone', a + (b - a) * (i + .5) / n, sd, lat=20 + 4 * (i % 2), r=2, scale=.85) for n in (max(1, round((b - a) / 45)),) for i in range(n)]
    # ---- the North Shore: the street of bars by the ballpark, out on the pavement in the cold; its name over the road, strings of light from side to side, stalls and fire pits, a tree in lights at the bend
    a, b = B['clemente'][1], B['warhol'][0]; items.append(it('gate-shore', a + 26, 'right', lat=0, face='along', r=.1))
    for q in CB['zones']:
        if a - 1 <= q['fromM'] < b - 1: q['kind'] = 'pgh-ballpark'
    S['festive']['zones'] = [{**q, 'schemes': ['gold', 'warm', 'gold', 'multi'], 'everyM': 24} if a - 1 <= q['fromM'] < b - 1 else q for q in S['festive']['zones']]
    for k, (m, sd) in enumerate(((1498, 'right'), (1534, 'left'), (1568, 'right'), (1586, 'left'), (1668, 'right'), (1696, 'left'), (1722, 'right'), (1812, 'left'), (1838, 'right'), (1862, 'left'))):
        items += [it(('mk_hut', 'pretzels', 'hotdogs')[k % 3], m, sd, lat=9.0 if k % 3 == 0 else 8.3, r=1.6, **({'scale': .8} if k % 3 == 0 else {})), it('firepit', m + 5.5, sd, lat=8.4, r=.6)] + [it('mk_table', m + 8.5 + j * 2.6, sd, lat=8 + j % 2 * .9, r=.6) for j in range(3)]
    items += [it('nutcracker', m, sd, lat=6.6, r=.5, scale=1.3) for m in (a + 24, b - 20) for sd in ('left', 'right')] + [it('greattree', 1752, 'left', lat=15, r=3, scale=.8), it('dt_orb', 1742, 'left', lat=11, r=1.4, scale=.8), it('dt_orb', 1764, 'left', lat=11.5, r=1.4), it('carriage', 1636, 'right', lat=4.3, face='along', r=2.4)]
    for sd in ('left', 'right'): folk(a + 14, b - 14, sd, 34, 1, 3.4)
    CB['baked']['lit'] = .72; every[:] = [q for q in every if not (104 <= q['fromM'] < 149 and q['side'] == 'right' and q['lat'] < 9)]      # (the glass tower stands at the kerb there)
    # ---- the market: a gate, chalets shoulder to shoulder, roofs of light over the way, huts and tables among them, a pyramid where the street bends; then the square, the tree and the line
    m0 = at('Market Square'); m1, bend = LAP - 62, m0 + 152; k = 0; s = m0 + 7
    while s < m1:
        for sd in ('left', 'right'):
            if sd == 'right' and bend - 9 < s < bend + 15: continue
            j = int(k * 7 + (sd == 'left') * 3) % 9
            if j == 4 and k: items += [it('mk_table', s - 1.3, sd, lat=6.3, r=.6), it('mk_table', s + 1.2, sd, lat=7.3, r=.6), it('firepit', s + .2, sd, lat=8.8, r=.6)]
            elif j == 8: items += [it('mk_hut', s, sd, lat=8.6, r=2.4, scale=.82)]
            else: items.append(it(f'chalet{(k * 2 + (sd == "left")) % 3 + 1}', round(s, 1), sd, lat=7.1 + .35 * (k % 2), r=1.9))
        s += 4.75; k += 1
    items += [it('mk_gate', m0 - 7, 'right', lat=0, face='along', r=.1), it('xarch', m1 + 4, 'right', lat=0, face='along', r=.1), it('mk_pyramid', bend + 3, 'right', lat=11.6, r=3)] + [it('nutcracker', q, sd, lat=5.1, r=.5, scale=1.25) for q in (m0 - 12, m1 + 2) for sd in ('left', 'right')] + [it('dt_orb', bend - 6, 'right', lat=9, r=1.4, scale=.7), it('mk_table', bend + 9, 'right', lat=7, r=.6), it('mk_table', bend + 6.5, 'right', lat=6.2, r=.6)]
    items += [it('mk_canopy', q, 'right', lat=0, face='along', r=.1) for q in range(m0 + 12, int(m1) - 4, 15)]
    items += [it('mk_canopy', q, 'right', lat=0, face='along', r=.1) for q in (LAP - 40, LAP - 26, LAP - 12, 14)]      # (and on past the glass towers to the line: the last corner had stood in the dark)
    P = S['streetPeople']['zones']; P[:] = [q for q in P if not (q['fromM'] >= m0 - 6 or q['fromM'] == 0)]
    for a, b, n in ((m0 - 4, m1, 70),): [folk(a, b, sd, n, .5, 1.5) for sd in ('left', 'right')]
    folk(20, 96, 'right', 60, 4, 17); folk(20, 96, 'left', 30, 1, 5)
    for q in items:
        if q['asset'] in ('greattree', 'rink') and q['atM'] < 100: q['lat'] = 21.5; q['atM'] = 58; q.update({'scale': 1.5} if q['asset'] == 'greattree' else {})
    items += [it('dt_cone', m, sd, lat=q, r=2, scale=.6) for m, sd, q in ((30, 'right', 13), (92, 'right', 15), (86, 'right', 41), (36, 'right', 40))] + [it('mk_hut', 80, 'right', lat=12.5, r=2.4, scale=.85), it('dt_star', 42, 'right', lat=13, r=1.5, scale=.8)] + [it('mk_table', 74 + k * 2.6, 'right', lat=10.5 + k % 2, r=.6) for k in range(3)]
    RD = S['raceDay']; RD['tentSide'] = 'left'; RD['crowd'][1].update(fromM=round(m1 + 8), toM=round(LAP)); RD['barriers'][1:] = [z(round(m1 + 10), round(LAP - 22)), z(round(LAP - 22), round(LAP), sides='left')]; RD['paint'][1].update(fromM=round(m1 + 8), toM=round(LAP))


SPAN = (18181.4, 18261.3, 18341.2)      # Smithfield Street's piers and portals
