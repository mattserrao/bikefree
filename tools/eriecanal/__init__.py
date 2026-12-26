"""[eriecanal treatment, 25 Dec 2026] Erie Canal, part by part: each file has apply(S, api), called at the end of eriecanal() in tools/fingerlakes_scenes.py.
light.py · water.py (canal, basin, creek, the aqueduct) · village.py (km 0-1.9) · towpath.py (1.9-5.3 the canal festival, 15.8-19 the aqueduct and the canal park) · farms.py (5.3-15.8 and 19-22) · forest.py (22-24) · life.py (people, animals, boats, race day).
Models: kit.py → models/eriecanal/. The land is changed once, in its built files: ground.py (heights), cover.py (what grows where, the map's own houses). layout.py: where each large thing stands, read by ground.py too."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WATER = 124.2      # the canal's level, m
AQ = 17127         # the middle of the aqueduct (its creek), metres of the ride
SPAN = 58          # half the aqueduct with its ends


def way(_c={}):
    if 'w' not in _c:
        from linncove.way import Way

        class W(Way):      # between two of its points too (they lie 2 m apart)
            def xy(s, m, right=0.): q = min(max(m / 2, 0), len(s.m) - 1.001); i = int(q); f = q - i; a, b = s.q[i], s.q[i + 1]; d = s.d[i] * (1 - f) + s.d[i + 1] * f; return a[0] + (b[0] - a[0]) * f + d[1] * right, a[1] + (b[1] - a[1]) * f - d[0] * right
        _c['w'] = W('eriecanal')
    return _c['w']


def ahead(m, d, r=0., turn=0.):
    """a place d metres straight on from metre m, r to the right of that line, and the turn that makes a model there look back at the rider → ((lat, lon), yaw)"""
    w = way(); h = math.radians(w.head(m)); x, y = w.xy(m); s, c = math.sin(h), math.cos(h); return w.ll(x + s * d + c * r, y + c * d - s * r), round((math.degrees(math.atan2(s, -c)) + turn) % 360, 1)


def frame():
    """the aqueduct's own frame: (x, y) of its middle, unit along the ride, unit to its right"""
    w = way(); h = math.radians(w.head(AQ)); return w.xy(AQ), (math.sin(h), math.cos(h)), (math.cos(h), -math.sin(h))


def dress(S, api):
    from . import light, water, village, towpath, farms, forest, life
    for p in (light, water, village, towpath, farms, forest, life): p.apply(S, api)
    return S
