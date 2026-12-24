"""The fishing hamlets: lone cabins on their stilts at the water's edge, two or three together, where the sea bed carries them (they stood far out in the fjord, or deep in a bank)."""

# (metres along, metres off the road: + right): the ground under each lies between 3.4 m under the sea and 0.7 m over it
CABINS = ((3800, 54), (3862, 40), (4600, 48), (4664, 62), (4722, 42), (5142, 45), (5200, 40), (6340, 38), (6404, 34), (6462, 38), (7702, 35), (7764, 36), (8582, 39), (8644, 53), (9182, 37), (9242, 39), (9300, 32), (9482, 35), (9542, 31),
          (10562, -53), (10622, -55), (10742, -39), (11922, -36), (11982, -40), (12402, -37), (13142, -37), (13382, -36), (14222, -33), (14282, -39), (22082, -39), (22262, -35), (22322, -35), (22622, -37), (22922, -45), (23202, -35), (23262, -37), (23422, -37), (24162, -43), (24222, -37), (24282, -37), (24642, 45))
OCHRE = ((20682, 33), (20742, 31), (20862, 43), (21284, 47), (21342, 64))

# Hamnøy, brought up to its bridge: rows of red cabins on the water between the rider and the tall peak (metres along, side, metres off, turned by, height over the sea)
HAMNOY = ((20338, 'right', 60, 24, .5), (20312, 'right', 96, 10, .5), (20392, 'right', 40, 40, .5), (19712, 'right', 96, -20, .5))


def apply(S, api):
    P, afloat = S['place'], api['afloat']
    P[:] = [p for p in P if not (p['asset'] == 'no_rorbuvik' and p.get('atM') == 20275)]
    P += [afloat('no_rorbuvik', m, sd, q, y, r, clearM=20) for m, sd, q, r, y in HAMNOY]
    P[:] = [p for p in P if p['asset'] not in ('no_rorbu', 'no_rorbub')]
    for L, kind in ((CABINS, 'no_rorbu'), (OCHRE, 'no_rorbub')): P += [afloat(kind, m, 'right' if q > 0 else 'left', abs(q), .55, (i * 37) % 25 - 12, unlessBuilt=3) for i, (m, q) in enumerate(L)]
