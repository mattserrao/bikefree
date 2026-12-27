"""Km 0.7 to 7.8: the marble guardians, Dionysus's vineyard with its feast, the sea with Poseidon, the nymphs' wood, the pines with old stones."""
import random
from olympus import plan, way as W


def apply(S, api):
    G = api['G']; R = random.Random(31); put = G.put
    # the colossal gate: two watchers, the palace between them
    for sd, a, r in (('left', 'fylax_l', 9), ('right', 'fylax_r', -9)): put(a, plan.GATE, sd, 17.5, face='back', rot=r, check=False, bare=13)
    for m in (1340, 1400, 1460, 1515): [put('fotia', m, sd, 6.8, gap=.1) for sd in ('left', 'right')]
    for m, sd in ((760, 'left'), (905, 'right'), (1060, 'left'), (1220, 'right')): put('erma', m, sd, 6.4)
    # Dionysus: the feast first, then his vines in rows round it
    F = 2330; put('dionysos', F, 'right', 44, bare=6); [put('trapezi', F + d, 'right', l, rot=q, bare=7) for d, l, q in ((-13, 19, 4), (2, 21, -3), (17, 19, -6), (-5, 31, 90), (10, 31, 90))]; put('amaxa', F - 24, 'right', 11, face='along', rot=20); put('pagkos', F + 29, 'right', 9.5); [put('amforeis', F + d, 'right', l) for d, l in ((-20, 24), (24, 26), (-2, 14), (13, 13.5))]
    for m, sd in ((1850, 'left'), (2090, 'right'), (2610, 'left'), (2820, 'right')): put('amaxa', m, sd, 7.6, face='along')
    for m, sd in ((1980, 'left'), (2440, 'left')): put('oikia1', m, sd, 21, rot=6, bare=9); put('amforeis', m + 9, sd, 14)
    vines = []
    for sd in ('left', 'right'):
        for l in (8.6, 11.4, 14.2, 17.0, 19.8, 22.6, 25.4):
            m = plan.VINES[0]
            while m < plan.VINES[1]:
                k = 1 / max(.55, 1 + 0 * l); m += 6.3
                if W.bend(m, 14) > 26 or any(abs(m - q) < 26 for q in (2110, 2950)): continue
                put('ampeli', m, sd, l, face='road', gap=-.4, lane=6.4) if not (F - 30 < m < F + 36 and sd == 'right') else None
    # old field walls
    for a, n, sd in ((720, 12, 'left'), (930, 14, 'right'), (1130, 14, 'left'), (3060, 12, 'right'), (3240, 14, 'right'), (3440, 12, 'right'), (3850, 12, 'left')): [put('toichos', a + 4.05 * i, sd, 7.6, gap=-.6, lane=6) for i in range(n)]
    # the nymphs' spring, small stones and herms in the wood
    put('nymfi', 5010, 'right', 18.5, bare=8, scale=1.7); [put('fotia', m, sd, 7) for m, sd in ((4985, 'right'), (5034, 'right'))]
    for m, sd, r_ in ((4330, 'right', 60), (4690, 'left', -40), (5470, 'right', 80), (5760, 'right', 20)): put('nymfi', m, sd, 11.5, rot=r_, scale=.42)      # her sisters among the oaks
    for m, sd in ((4180, 'right'), (4560, 'right'), (5330, 'right'), (5620, 'right'), (5880, 'left')): put('kionas2', m, sd, 11, rot=R.uniform(0, 90), scale=.8)
    # among the pines: what is left of an older road of the gods
    for m, sd, a in ((6240, 'right', 'kionas1'), (6330, 'right', 'kionas2'), (6420, 'left', 'kionas0'), (6480, 'right', 'kionas1'), (7060, 'left', 'kionas0'), (7100, 'left', 'kionas1'), (7150, 'left', 'kionas2'), (7480, 'left', 'kionas1'), (7620, 'left', 'kionas0'), (7960, 'right', 'kionas2')): put(a, m, sd, 9.5, rot=R.uniform(0, 90))
    # a spring by the road between the vines and the wood, a small shrine over it
    put('krini', 3500, 'right', 9.6, bare=7); put('naiskos', 3478, 'right', 22, bare=11, up=-.3); put('amforeis', 3509, 'right', 8.4); put('erma', 3466, 'right', 8.2); put('fotia', 3490, 'right', 9); put('naiskos', 7330, 'left', 21, bare=11, up=-.3); put('erma', 7312, 'left', 8.2)
