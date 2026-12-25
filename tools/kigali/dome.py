"""The Convention Centre, twice its size on a level terrace of its own (tools/kigali/ground.py), its rings of light (scene "ringLights"), and the start and the finish under it: flags, flower beds, palms, the grandstands."""
from .city import DOME
from .road import edge, kerb


def apply(S, api):
    M, END = api['M'], api['END']; T = S['street']['items']; x, z = (float(v) for v in M.xy(*DOME))
    T.append({'asset': 'kg_dome', 'atM': 14996, 'side': 'right', 'lat': 167, 'r': .1, 'foot': False, 'keep': True, 'xz': [round(x, 2), round(z, 2)], 'y': 1499.0, 'yaw': 20.0})
