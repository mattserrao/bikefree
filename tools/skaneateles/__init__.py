"""[skaneateles treatment, 24 Dec 2026] Skaneateles Lake, part by part: each file has apply(S, api), called at the end of skaneateles() in tools/fingerlakes_scenes.py.
light.py · village.py (km 0-1.5) · lakeside.py (1.5-9.5: summer houses, the water's edge, vineyards) · hills.py (9.5-21.8: the gully, farms, Borodino, orchard, sunflowers, maple wood, Bacon Hill) · life.py (boats, fires, people).
Models: kit.py → models/skaneateles/. The land is changed once, in its built files: ground.py (heights), cover.py (what grows where, the map's own houses). layout.py: where each large thing stands, read by ground.py too."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAKE = 263.3      # the lake's height, m


def way(_c={}):
    if 'w' not in _c:
        from linncove.way import Way

        class W(Way):      # between two of its points too (they lie 2 m apart: too coarse for shops wall to wall)
            def xy(s, m, right=0.): q = min(max(m / 2, 0), len(s.m) - 1.001); i = int(q); f = q - i; a, b = s.q[i], s.q[i + 1]; d = s.d[i] * (1 - f) + s.d[i + 1] * f; return a[0] + (b[0] - a[0]) * f + d[1] * right, a[1] + (b[1] - a[1]) * f - d[0] * right
        _c['w'] = W('skaneateles')
    return _c['w']


def shore(m, _c={}):
    """how far right of the road the water begins at metre m (measured once on the map: tools/skaneateles/shore.json, every 20 m)"""
    if 's' not in _c:
        import json; _c['s'] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shore.json')))
    s = _c['s']; k = m / 20; i = min(int(k), len(s) - 2); return s[i] + (s[i + 1] - s[i]) * (k - i)


def dress(S, api):
    from . import light, village, lakeside, hills, life
    for p in (light, village, lakeside, hills, life): p.apply(S, api)
    return S
