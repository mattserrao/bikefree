"""The helpers all parts share: a thing beside the road or on the map, and which side the hill is on."""
import math
import numpy as np
from citylib.grid_edit import Grid
from . import way as W
KIT = 'models/sacalobra/street.json'
LONG = 8.06
_h = None


def ground(x, z):
    """the shaped land (ground.py) at places on the plan"""
    global _h
    if _h is None: from .ground import PATH, sampler; _h = sampler(Grid(PATH))
    return _h(np.asarray(x, float), np.asarray(z, float))


def over(m, right): x, z = W.plan(m, right); return float(ground([x], [z])[0]) - W.ele(m)      # metres of the land over the road there
def hill(m, r=14.): return 'right' if over(m, r) > over(m, -r) else 'left'


def items(S):
    return S.setdefault('roadKit', {'kit': KIT, 'items': [], 'fade': .5, 'shadow': {'none': ['sc_ombra']}})['items']


def put(S, asset, m, side, lat, **o): q = {'asset': asset, 'atM': round(float(m), 1), 'side': side, 'lat': round(lat, 2), **o}; items(S).append(q); return q


def pin(S, asset, x, z, y, front, **o):
    """on the map: x, z on way's plan, its own height, the compass heading its front looks out to"""
    q = {'asset': asset, 'll': list(W.latlon(x, z)), 'y': round(float(y), 3), 'yaw': round(-front % 360, 1), **o}; items(S).append(q); return q


def clear(x, z, r):
    """is a thing r metres round clear of every leg of the road"""
    return float(W.near(np.array([x]), np.array([z]))[0][0]) - r > 4.6


def row(a, b, every, lat, side, kinds, k=1., to=None, gap=.2): return {'fromM': a, 'toM': b, 'everyM': every, 'lateralM': lat, **({'latToM': to} if to else {}), 'sides': side, 'species': kinds, 'scale': k, 'gap': gap}
