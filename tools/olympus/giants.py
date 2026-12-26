"""The great shapes kept as sculpted rock (models/olympus/rock.bin.gz), beside the mountain and its palace: Poseidon in the bay, the Titan's face, the rock of the forge, the slab that Atlas holds, the two halves of the rock that Zeus split. Names ending in _vrachosbeds wear the engine's weathered stone."""
import math
import numpy as np
from olympus import plan, way as W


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
