"""The ride's line in the app's own metres (the helper of the Linn Cove Viaduct, which matches the app within 0.1 m), and the scene's distances from points of the road file to metres ridden and back."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from linncove.way import Way
WAY = Way('wuling'); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEYS = ('atM', 'fromM', 'toM', 'finishM', 'positionM')
# which side the hill is on, written down (so that the scene builds offline): metres from which it lies on the right (1) or the left (-1)
UP = [(0, 1), (5030, -1), (5140, 1), (5360, -1), (5760, 1), (6380, -1), (6490, 1), (7070, -1), (7140, 1), (8710, -1), (8950, 1), (9800, -1), (10460, 1), (11440, -1), (12370, 1), (12840, -1), (14120, 1)]
WAY.up = lambda m: [s for a, s in UP if a <= m or a == 0][-1]


def _table():
    P = WAY.P; k = math.cos(math.radians(P[0, 0])); return np.r_[0, np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]) * k) * 111195)]      # (as true_metres() in tools/iconic_scenes.py adds them up)
T = _table(); N = np.arange(len(T)) * 10.
fix = lambda m: round(float(np.interp(m, N, T)) if m <= N[-1] else float(T[-1] + m - N[-1]), 1)
back = lambda m: round(float(np.interp(m, T, N)) if m <= T[-1] else float(N[-1] + m - T[-1]), 3)


def _walk(o, f):
    if isinstance(o, dict):
        for q, v in o.items():
            if q in KEYS and isinstance(v, (int, float)): o[q] = f(v)
            else: _walk(v, f)
    elif isinstance(o, list): [_walk(v, f) for v in o]


def ridden(S): _walk(S, fix); S['vegetation']['windows']['at'] = [fix(m) for m in S['vegetation']['windows'].get('at', [])]; return S
def points(S): _walk(S, back); S['vegetation']['windows']['at'] = [back(m) for m in S['vegetation']['windows'].get('at', [])]; return S
