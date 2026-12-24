"""[patios treatment, 23 Dec 2026] The road: one asphalt from kerb to kerb, level pavements with the streets that leave it; in the hills the bare road between its verges."""
import json, os

# from, to, kerb left, pavement left, kerb right, pavement right
ST = [
    (3, 760, 5.0, 3.4, 5.0, 3.4),            # Carrera Séptima (not from 0: the far end's last metre reads the first one's width)
    (760, 1240, 4.4, 2.8, 4.4, 2.8),         # up out of Chicó
    (1240, 2150, 4.0, 2.4, 4.0, 2.2),
    (2150, 2640, 3.7, 1.5, 3.7, 1.5),        # the hill road: a footpath to each side
    (2640, 2790, 3.9, 3.2, 3.7, 1.5),        # the first look-out
    (2790, 2856, 3.7, 1.5, 3.7, 1.5),
    (2856, 3010, 3.9, 6.2, 3.7, 1.5),        # Mirador La Paloma: a terrace
    (3010, 3218, 3.7, 1.5, 3.7, 1.5),
    (3218, 3326, 3.9, 3.0, 3.7, 1.5),          # the great look-out: a walk along the edge, so that the plain below shows
    (3326, 3430, 3.9, 9.0, 3.7, 1.5),          # and its terrace on the bend
    (3430, 4500, 3.7, 1.5, 3.7, 1.5),
    (4500, 4600, 3.9, 3.4, 3.7, 1.5),        # the last look-out, in the wood
    (4600, 4985, 3.7, 1.5, 3.7, 1.5),
    (4985, 6880, 3.9, 2.2, 3.9, 2.2),        # San Luis
    (6880, 7466, 4.0, 3.0, 4.0, 3.0),        # the top (the last metres, under the toll's roof, are bare road: the line folds back there)
]
SKIP = {0.0, 260.0, 308.8, 781.2, 851.1, 1277.7, 7399.8}      # (a street's other end, or one that runs beside the ride)


def at(s): return next((q for q in ST if q[0] <= s < q[1]), (s, s, 3.5, 0, 3.5, 0))


def outer(m, sd):
    """how far out the pavement ends, eased over 16 m from one stretch to the next as avenue.js does"""
    e = lambda q: q[2] + q[3] if sd < 0 else q[4] + q[5]; q = next((q for q in ST if abs(q[1] - m) < 8), None)
    if q is None: return e(at(m))
    n = at(q[1] + 1); return e(q) + (e(n) - e(q)) * (m - q[1] + 8) / 16


def apply(S, api):
    END = api['END']
    S['road'].update(one=1, summer=1, wear=1.05, damp=0, surface='fresh', zones=[{'fromM': 0, 'toM': END, 'surface': 'fresh', 'tone': 1.05, 'warm': .04, 'edges': False, 'centre': 1}])
    seen, streets = [], []
    for q in json.load(open(os.path.join(api['ROOT'], 'tools/patios/junctions.json'))):
        s, sd = q['s'], q['side']
        if s in SKIP or any(a[1] == sd and abs(a[0] - s) < 16 for a in seen): continue
        seen.append((s, sd)); streets.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 0, **({'one': 1} if q['one'] else {})})
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'asphalt': '#77756f', 'walk': '#b07a62', 'kerb': '#c4bcae', 'stone': '#a88a78', 'junctions': [], 'stops': [0, 7492, 7500, 7508], 'crossings': [300, 744, 5150, 6070, 6330, 6930, 7110], 'streets': streets,
                   'stretches': [{'fromM': a, 'toM': min(b, END), 'left': l, 'walkL': wl, 'beyondL': 'none', 'right': r, 'walkR': wr, 'beyondR': 'none'} for a, b, l, wl, r, wr in ST],
                   'lines': [{'fromM': 6, 'toM': END, 'lat': 0, 'on': 3, 'every': 9, 'w': .13, 'yellow': 1}]}
    S.pop('andenes', None); S['paving'] = []; S['streetFurniture'] = False; S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'easeM': [7.5, 24]}
    # the hillside held back behind the town's pavements
    S['bankWalls'] = [{'fromM': 20, 'toM': 2146, 'minM': .45, 'maxM': 2.8, 'parapetM': .85, 'color': '#a8705a', 'cap': '#cfc4b2', 'bed': '#43582a'}]
