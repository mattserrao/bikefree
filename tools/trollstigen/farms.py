"""Isterdalen's farms made whole: a stone wall or a rail fence toward the road, a track in at the gate, birches in the yard, hay on the meadow; the summer farm with its goats."""
# (from, to, side, what stands along the road, how far out): the runs of houses beside the road (tools/polish/ride_check.mjs counts them)
YARDS = [(135, 320, 'right', 'fence', 8.2), (135, 330, 'left', 'wall', 8.2), (345, 470, 'left', 'wall', 7.6), (340, 480, 'right', 'wall', 8.6), (490, 600, 'left', 'fence', 7.6), (495, 590, 'right', 'fence', 8.6), (650, 760, 'right', 'wall', 8.6), (640, 750, 'left', 'fence', 8.6), (765, 1010, 'left', 'wall', 8.2), (870, 1090, 'right', 'fence', 8.6), (1030, 1250, 'left', 'fence', 8.4), (1105, 1260, 'right', 'wall', 8.6),      # (Åndalsnes' and Isfjorden's houses)
         (1900, 2190, 'right', 'wall', 9.5), (2262, 2690, 'right', 'fence', 8.6), (2770, 2830, 'left', 'fence', 8.6), (2885, 3030, 'right', 'fence', 8.6), (4735, 4975, 'right', 'wall', 8.8), (5000, 5185, 'right', 'fence', 8.8), (5200, 5300, 'right', 'wall', 8.8), (5268, 5296, 'left', 'fence', 7.6),
         (5400, 5470, 'right', 'wall', 9), (5560, 5665, 'left', 'fence', 9), (5815, 5900, 'left', 'wall', 8), (5905, 5965, 'right', 'wall', 9), (6040, 6190, 'left', 'fence', 8.6), (6450, 6590, 'right', 'wall', 7.4), (6620, 6780, 'right', 'fence', 9), (6945, 7130, 'left', 'wall', 9), (7520, 7560, 'right', 'fence', 9), (7690, 7730, 'right', 'fence', 9),
         (9110, 9160, 'right', 'fence', 9), (9605, 9660, 'left', 'fence', 9)]
# a gravel track in between the walls, about every seventy metres
GATES = [(m, sd) for a, b, sd, *_ in YARDS for m in ([a + (b - a) / 2] if b - a < 90 else [a + 35 + k * (b - a - 40) / max(1, round((b - a) / 75)) for k in range(max(1, round((b - a) / 75)))])]
ROWS = [(140, 315, 'right', 12), (140, 325, 'left', 11.5), (345, 475, 'right', 12.5), (495, 585, 'right', 12.5), (640, 750, 'left', 12.5), (655, 755, 'right', 12), (770, 1005, 'left', 12), (875, 1085, 'right', 13), (1035, 1245, 'left', 12.5), (1110, 1255, 'right', 13), (1905, 2185, 'right', 13.5), (2270, 2680, 'right', 12.5), (4740, 4970, 'right', 12.5), (5005, 5295, 'right', 12), (5560, 5660, 'left', 13), (5815, 5895, 'left', 10.5), (6040, 6185, 'left', 12.5), (6455, 6775, 'right', 12.5), (6950, 7125, 'left', 13)]


def apply(S, api):
    P, put, R = S['place'], api['put'], api['R']; near = lambda m, sd, d: any(g == sd and abs(m - a) < d for a, g in GATES)
    P[:] = [q for q in P if not (q['asset'] in ('no_steingard', 'no_skigard') and any(a - 8 < q.get('atM', -99) < b + 8 and q.get('side') == sd for a, b, sd, *_ in YARDS))]
    for a, b, sd, kind, off in YARDS:
        L = 6.35 if kind == 'wall' else 4.0; asset = 'tr_steingard' if kind == 'wall' else 'no_skigard'
        for k in range(int((b - a) / L)):
            m = a + (k + .5) * L
            if not near(m, sd, L * .5 + 2.6): P.append(put(asset, round(m, 1), sd, off, facing='along', rot=90, unlessBuilt=2))
    for m, sd in GATES:
        if not (4880 < m < 5110): P.append(put('no_postkasse', round(m - 4.4, 1), sd, 6.6, unlessBuilt=1))
    S['dryCreeks'] = [dict(atM=round(m, 1), widthM=3.0, reachM=24, bends=[[1.6, 9, R.random() * 6]], color='#4f4a3e', edge='#454a2c', roadM=4.2, turn=round(R.uniform(-9, 9)), sides=[1 if sd == 'right' else -1], liftM=.07) for m, sd in GATES]
    S['treeRows'] = [dict(fromM=a, toM=b, everyM=12 if a < 1300 else 19, lateralM=o, sides=sd, species=['bjork0', 'rogn0'], scale=.92, note='the birches round the farms') for a, b, sd, o in ROWS]; S['treeTileM'] = 640
    # white and pink bales, a tractor's worth of hay drying on its racks: on level meadow, seated in the grass
    for q in P:
        if q['asset'] == 'no_baller': q['y'] = -.35
        if q['asset'] == 'no_steingard': q['asset'] = 'tr_steingard'
