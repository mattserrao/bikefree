"""The groundwork: the painted plain and the dunes' skin, what of the older scene stays (Rissani and the palm country), the road's surface, the light for phones, the wall of sand."""
from merzouga import plan as P, way as W
from merzouga.paint import BOX

KEEP = 6350      # (metres: up to here the older scene's things stay)


def apply(S, api):
    END = api['END']; on = lambda q: q.get('atM', 1e9) < KEEP and not q['asset'].startswith(('ma_dune', 'ma_pierres', 'ma_dalle', 'ma_khettara', 'ma_gara'))
    S['place'] = [q for q in S['place'] if on(q)]; used = {q['asset'] for q in S['place']}; assert not any(a.startswith('ma_dune') for a in used); S['kits'] = ['models/merzouga/old.json' if k.endswith('sahara.json') else k for k in S['kits']]
    S['treeRows'] = [r for r in S['treeRows'] if r['toM'] < KEEP + 100]; S['lookouts'] = []; S['poles'] = {**S['poles'], 'toM': 9000}
    S['terrainBuild'] = {**S['terrainBuild'], 'note': 'shaped by tools/merzouga/ground.py'}; S['water'] = {'lakeReachM': 1500}
    S['landPaint'] = {'file': 'textures/land/merzouga.webp', 'box': BOX, 'nearM': 2.4, 'dry': True, 'sand': True}; S['duneField'] = {'file': 'models/merzouga/erg.bin.gz', 'nearM': 300, 'farM': 1100, 'color': '#dc9a68', 'phone': 1.0}
    S['vegetation'].update(forestDensity=.12, vergeDensity=.05, coverBoost=.1); S['noHerds'] = True; S['viewLanes'] = [{'fromM': 6600, 'toM': END, 'widthM': 90}]
    a, b = P.STORM; S['sandWall'] = {'fromM': a, 'toM': b, 'highM': 190, 'wideM': 2800, 'seenM': 3400, 'color': '#d3a070', 'dark': '#946442', 'thick': .97, 'foot': '#5a3c2b', 'windDeg': 118}
    S['paving'] = [q for q in S['paving'] if q['toM'] < 2000]; S['roadStub'] = {'lengthM': 4, 'markings': 'fr'}
    S['finishView'] = {**{k: v for k, v in S['finishView'].items() if k != 'viewDeg'}, 'bearingDeg': 268, 'side': 'left', 'pushM': -9, 'liftM': 2.2, 'pitchDeg': 7, 'arcM': 5, 'arcUpM': 2}
    S['vista']['clouds'] = {**S['vista']['clouds'], 'count': 0}      # (heaps of white cloud stood dead ahead for the whole ride: an empty sky here)
    # the evening for phones and Light, where the engine's own sky does not run
    L = lambda a, b, **o: {'fromM': a, 'toM': b, 'to': o}; S['rideLight'] = [L(8000, 19000, elev=26, az=238, top='#4a82c0', horizon='#ecdcc4', sun='#ffe6bc', sunI=1.85), L(21000, 21800, elev=22, az=243, top='#8a8078', horizon='#d9b48c', sun='#f0c890', sunI=1.2), L(22600, 23300, elev=19, az=246, top='#4f7fbc', horizon='#f2d3ac', sun='#ffd9a2', sunI=2.0),
        L(25000, 31000, elev=13, az=252, top='#567ab4', horizon='#f6c898', sun='#ffc888', sunI=2.1, hemiSky='#e6dcec', hemiGround='#cc9a76'), L(33000, 36300, elev=8, az=284, top='#5a6cac', horizon='#ffb070', sun='#ffa860', sunI=2.0, hemiSky='#dccbe0', hemiGround='#b8805c', hemiI=1.2)]
