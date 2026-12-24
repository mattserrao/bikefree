"""Km 1.9 to 5.9: the cutting, the half-tunnel, crags over it. The same beds of rock run from piece to piece (kit.py BEDS)."""
import math
from . import drop

GAL, HANG = (2874, 3052), (3104, 3158)


def apply(S, api):
    M, R = api['M'], api['R']; P = S['place']
    drop(S, lambda a, m, sd: a in ('za_rockkransa', 'za_rockkransb', 'za_rockgala', 'za_rockgalb', 'za_rockhanga', 'za_net') or a == 'za_rockgranietb' and 1600 < m < 15000 and sd == 'right'); P = S['place']
    put = lambda asset, m, side, lat, **o: P.append({'asset': asset, 'atM': round(m, 1), 'side': side, 'lateralM': lat, 'keep': True, **o})
    dist = lambda a, b, l: float(math.hypot(*(M.off(a, l) - M.off(b, l))))
    # the half-tunnel: the road through the rock
    for k in range(21): put(('cp_kransroof_wornrocka', 'cp_kransroof_wornrockb')[k % 2], GAL[0] + 4.1 + 8.2 * k, 'right', 0, facing='along', rot=90, roadYM=0, lean=True, overRoad=True, clearM=0)
    for k in range(6): put('cp_kranshang_wornrock', HANG[0] + 4.1 + 8.2 * k, 'right', 0, facing='along', rot=90, roadYM=0, lean=True, overRoad=True, clearM=0)
    # the cutting, piece to piece by the length of its own line, not the road's
    s, k = 1986.0, 0
    while s < 5930:
        if GAL[0] - 6 < s < GAL[1] + 5 or HANG[0] - 6 < s < HANG[1] + 5: s += 2; continue
        put(f"cp_kranscut_wornrock{'abcd'[(k * 3 + k // 5) % 4]}", s, 'right', 6.6, roadYM=-.12, lean=True, clearM=8); k += 1; d = 10.4
        while dist(s, s + d, 7.4) < 10.35 and d < 16: d += .4
        while dist(s, s + d, 7.4) > 10.75 and d > 6: d -= .3
        s += d
    for m, l, k, c in ((1974, 11.5, .55, 'a'), (1962, 17, .7, 'b'), (5944, 11.5, .55, 'b'), (5960, 18, .7, 'a')): put(f'cp_kranstier_wornrock{c}', m, 'right', l, scale=k, clearM=5, overRoad=True)      # (the wall's two ends go down in steps)
    # crags further up, where the hill goes on in steps
    for i, m in enumerate(range(2030, 5900, 88)):
        if GAL[0] - 20 < m < HANG[1] + 20: continue
        put(('cp_kranstier_wornrocka', 'cp_kranstier_wornrockb')[(i * 5 // 3) % 2], m + R.uniform(-14, 14), 'right', round((25, 33, 28, 40)[i % 4] + R.uniform(-2, 3), 1), scale=round(R.uniform(.85, 1.2), 2), rot=round(R.uniform(-9, 9)), clearM=6)
    for g in S['ledge']: g.update(wall=2.3, wallM=12, benchM=max(9.2, g['benchM']))
