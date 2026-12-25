"""The fields and what grows round them (painted by fields.py; the engine's side: js/engine/hagiang.js)."""
from . import fields, way


def apply(S, api):
    S['landPaint'] = {'file': fields.OUT, 'box': fields.BOX, 'plots': True}
    spots = [(15700, 150, 120), (15760, -160, 110), (16050, 130, 110), (16500, 120, 110), (16800, -190, 120), (17150, 130, 100), (17350, -170, 120), (18450, -190, 100), (18900, -260, 130), (19300, -230, 120), (19420, 130, 110), (19900, 140, 120), (20150, 130, 110)]
    S['vineTerraces'] = {'spots': [[*way.at(m, (r + 48) * (1 if l > 0 else -1)), r] for m, l, r in spots], 'topM': 1160, 'stepM': 3.2, 'leaf': '#7c8f2f', 'leaf2': '#bca23a', 'wall': '#6d6a45', 'soil': '#6d5c3c'}
    S['treeRows'] = []
