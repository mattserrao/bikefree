"""Km 0–0.42: the cove. White port houses on the hill side of the start, a bar; on the other side nothing but the water: boats on the sand and at their moorings, parasols, a quay, an arch of rock in the mouth, divers from the cliff."""
import math
from . import build as B, land, way as W
from .build import pin, put, row


def apply(S, api):
    side = 'left'
    for m, n, l in ((9, 'sc_casa2', 9.6), (23.5, 'sc_casa7', 9.4), (37.5, 'sc_casa4', 9.8)): put(S, n, m, side, l, y=round(W.ele(m) + .02, 2))
    put(S, 'sc_bar', 57, side, 14.5, y=round(W.ele(57) + .10, 2)); put(S, 'sc_casa6', 78, side, 11, y=round(W.ele(78) + .02, 2))
    for m, n, l in ((14, 'sc_casa1', 24), (32, 'sc_casa6', 25), (50, 'sc_casa4', 27)): put(S, n, m, side, l, y=round(W.ele(m) + 1.4, 2))
    put(S, 'sc_bicis', 45.5, side, 7.4)
    # the beach on the far side of the bay: x, z on the plan
    x0, z0 = W.plan(110); on = lambda dx, dz: (x0 + dx, z0 + dz)
    for dx, dz, k in ((58, -52, 0), (86, -66, 1), (112, -92, 0), (142, -112, 1), (166, -140, 0)):
        x, z = on(dx, dz); y = float(B.ground([x], [z])[0])
        if y > .7: pin(S, 'sc_ombra', x, z, y + .02, 20 + 30 * k, foot=False)
    for i, (dx, dz, t) in enumerate(((36, -38, 20), (41, -36, 34), (47, -40, 8), (98, -74, 60), (104, -79, 75), (186, -150, 40))):
        x, z = on(dx, dz); y = float(B.ground([x], [z])[0])
        if y > .6: pin(S, f'sc_barca{i % 3}', x, z, y, t)
    x, z = on(20, -46); pin(S, 'sc_moll', x, z, .35, 200)
    boats = [(52, -92, 210, 1.3), (70, -112, 170, 1.15), (38, -120, 250, 1.25), (92, -138, 200, 1.4), (58, -150, 140, 1.2), (24, -160, 190, 1.35), (80, -176, 230, 1.25), (118, -196, 160, 1.5), (40, -205, 205, 1.3)]
    S['afloat'] = [{'asset': 'es_llaut', 'kind': 'boat', **dict(zip(('lat', 'lon'), W.latlon(*on(dx, dz)))), 'headDeg': h, 'heaveM': .08, 'pitchDeg': 1.2, 'rollDeg': 2.4, 'everyS': 4.8, 'phase': round((i * .37) % 1, 2), 'scale': k} for i, (dx, dz, h, k) in enumerate(boats)]
    S['life'].setdefault('movers', []).append({'kind': 'boats', 'kit': 'mv_sailboat', 'label': 'sails off the cove', 'center': [39.8568, 2.8010], 'count': 4, 'r': [110, 320], 'when': 'day'})
    ix, iz = land.ISLET; S['stillWater'] = [{'lat': W.latlon(x0 + 75, z0 - 130)[0], 'lon': W.latlon(x0 + 75, z0 - 130)[1], 'r': 170}]
    S['treeRows'] = S.get('treeRows', []) + [row(6, 96, 17, 21, 'left', ['palmizio0'], 1.0, 34), row(170, 420, 23, 13, 'right', ['pinocarrasco0', 'palmizio0'], 1.0, 30), row(160, 420, 27, 12, 'left', ['olivo0', 'pinocarrasco0'], .95, 34)]
