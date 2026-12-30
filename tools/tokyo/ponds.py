#!/usr/bin/env python3
"""[fidelity budget, 30 Dec 2026] Two garden ponds under the cherries of Chidorigafuchi, where only a dark bank lay behind the fence: km 3.31-3.42 on the right and km 3.70-3.98 on the left. Outlines from the lap's own metres → tools/data/tokyo-ponds.json, which tools/japan_ground.py digs like the moats; of what it digs only the ponds' own surroundings are taken, on the ground as one pinned commit had it (run again on its own result it moves other banks too).
  python3 tools/tokyo/ponds.py"""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PIN = '3efc83d'
# name, side, from, to, the near shore (m from the road's middle), the far one, how far the far shore wanders
PONDS = (('花見池', 1, 3308, 3424, 17.5, 58, 6), ('桜雲池', -1, 3700, 3984, 17.5, 60, 8))

if __name__ == '__main__':
    from tokyo import M
    out = []
    for name, sd, a, b, n, f, w in PONDS:
        near = [(m, n) for m in range(a, b + 1, 8)]; far = [(m, f + w * math.sin((m - a) / 31) + w * .5 * math.sin((m - a) / 13)) for m in range(b, a - 1, -8)]; mid = (n + f) / 2
        far = [(a + (m - a) * .9 + (b - a) * .05, l) for m, l in far]; ends = lambda m0, k: [(m0 + k * 7, mid)]
        out.append({'name': name, 'ring': [M.ll(*M.off(m, sd * l))[:2] for m, l in [*near, *ends(b, 1), *far, *ends(a, -1)]]})
    open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data/tokyo-ponds.json'), 'w').write('[' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in out) + ']\n'); print(len(out), 'ponds')
    import numpy as np, japan_ground as J
    from build_terrain_grid import pack, pack_terrain_grid
    open(J.GRID, 'wb').write(subprocess.check_output(['git', 'show', f'{PIN}:routes/scenes/tokyo-terrain.grid.bin.gz'], cwd=J.ROOT)); old = J.open_grid(); J.main(); new = J.open_grid()
    F, C = old['fine'], old['coarse']; R_ = [np.array([M.xy(*p) for p in q['ring']], float) for q in out]
    la = lambda j: old['north'] - j / (F['ny'] - 1) * (old['north'] - old['south']); lo = lambda i: old['west'] + i / (F['nx'] - 1) * (old['east'] - old['west']); x0, z0 = M.xy(la(0), lo(0)); dx, dz = M.xy(la(0), lo(1))[0] - x0, M.xy(la(1), lo(0))[1] - z0
    def near(j, i): x, z = x0 + i * dx, z0 + j * dz; return np.min([np.hypot(x[..., None] - r[:, 0], z[..., None] - r[:, 1]).min(-1) for r in R_], 0) < 34
    for k, b in enumerate(F['blocks']): j, i = np.mgrid[0:F['block'] + 1, 0:F['block'] + 1]; w = near(j + b // F['bnx'] * F['block'], i + b % F['bnx'] * F['block']); F['h'][k] = np.where(w, new['fine']['h'][k], F['h'][k])
    j, i = np.mgrid[0:C['ny'], 0:C['nx']] * C['step']; C['h'] = np.where(near(j, i), new['coarse']['h'], C['h'])
    un = lambda L: np.repeat(L['rle'][0::2], L['rle'][1::2]); a, b = un(old['lakes']), un(new['lakes']); ids = np.where(b >= len(J.MOATS) - 1, b, a); ed = np.flatnonzero(np.diff(ids)) + 1; st = np.concatenate([[0], ed]); run = np.diff(np.concatenate([st, [len(ids)]]))
    old['lakes'] = {**old['lakes'], 'rle': [int(v) for p in zip(ids[st], run) for v in p], 'list': [*old['lakes']['list'], *new['lakes']['list'][-2:]]}
    for q in (C, F): q['h'] = pack(q['h'], old['floorM'])
    open(J.GRID, 'wb').write(pack_terrain_grid(old)); print('ponds dug, the rest as it was')
