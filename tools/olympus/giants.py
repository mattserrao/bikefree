"""The great shapes kept as sculpted rock (models/olympus/rock.bin.gz), beside the mountain and its palace: Poseidon in the bay, the Titan's face, the rock of the forge, the slab that Atlas holds, the two halves of the rock that Zeus split. Names ending in _vrachosbeds wear the engine's weathered stone."""
import math
import numpy as np
from olympus import plan, way as W


TEETH = ((0, 9040, 15, 200), (1, 9360, -17, 160), (2, 10760, 19, 180), (0, 11080, 17, 0), (1, 11840, 16, 0), (2, 12210, 17, 0), (0, 12930, -17, 0), (1, 13130, 17, 0), (2, 13330, 16, 0), (1, 11290, 19, 0), (0, 11990, 18, 0), (2, 12430, 20, 0), (1, 12800, 19, 0), (1, 13010, -16, 0), (0, 13190, 19, 0), (0, 8720, -18, 0), (2, 9500, 19, 0))      # (which shape, metre, metres right, its turn: only the first copy's counts)


def lay(F, name, m, x, y, h, front):
    """a kit model (front −z) into the file at plan metres x, y, height h, its front looking the compass way front"""
    V, C, I = np.array(m.V, float), np.array(m.C, float), np.array(m.I); a = math.radians(front); f, g = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); e = V[:, 0] * g[0] - V[:, 2] * f[0]; n = V[:, 0] * g[1] - V[:, 2] * f[1]; r = F.rock(name, x, y, h); F.level(r, np.stack([e, V[:, 1], -n], 1), C, I=I); r['levels'] += [r['levels'][0], r['levels'][0]]


def by_road(m, right): la, lo = W.at(m, right); return plan.xy(la, lo)


def add(F):
    from olympus import kit as K
    from olympus.upper import look_at, SPOTS
    lay(F, 'poseidon', K.poseidon(), *plan.POSEIDON, 0, math.degrees(math.atan2(-1750 - plan.POSEIDON[0], 1500 - plan.POSEIDON[1])))
    x, y = by_road(plan.TITAN, plan.FACE); lay(F, 'titan_vrachos', K.titanas(), x, y, W.ele(plan.TITAN) - 2, look_at(plan.TITAN, plan.FACE, plan.TITAN - 190))
    for name, (fn, m, right, front, up) in SPOTS().items(): x, y = by_road(m, right); lay(F, f'{name}_vrachosbeds', fn(K), x, y, W.ele(m) + up, front)
    # crags along the storm road: three shapes, each used again from its first copy's own bytes
    from olympus import land
    first = {}
    for k, m, right, turn in TEETH:
        x, y = by_road(m, right); g = float(land.height(np.array([x]), np.array([y]))[0]); n = f'tooth{len([r for r in F.rocks if r["name"].startswith("tooth")])}_vrachosbeds'
        if k not in first: lay(F, n, K.tooth(k), x, y, g - 1.2, W.head(m) + turn); first[k] = F.rocks[-1]
        else: F.rock(n, x, y, g - 1.2)['levels'] += first[k]['levels']
