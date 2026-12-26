"""[fuji treatment, 26 Dec 2026] Mount Fuji, part by part. The road: plan.py → road.py (routes/parks/fuji.gpx, line.json); the land: land.py → ground.py; the models: kit.py → models/fuji/street.json; the slag's colours: paint.py.
scene.py puts the scene together (called by fuji() in tools/japan_scenes.py) and then each part's apply(S, api): town.py (Fujiyoshida's street), wood.py (the climb's woods, cinder, snow), station.py (the Fifth Station), light.py (first light, cloud, sunrise, the mountain's shadow), life.py (people, small finds). looks.py writes the camera's turns into tools/sights/glances.json.
All metres here are the ride's own (way.py)."""
PARTS = ('town', 'wood', 'station', 'light', 'life')

# where things are along the ride
STREET = 1196                                   # the town's street, straight at the cone, ends here
GATE, K1, G1, G2, JUK, G3, G4, OKU, ONI = 2704, 5573, 8402, 11061, 12619, 14857, 19374, 23522, 23872      # toll gate, stations and car parks, as mapped
GAL = ((24656, 24752), (25540, 25628))          # the two avalanche galleries
SPUR, HOME = 25390, 26440                       # the road goes out round the spur; the last straight, at the cone
# the woods of the climb: what stands within 60 m of the road, one after the other
WOODS = {'pine': (2900, 5360), 'glades': (5360, 7640), 'cypress': (7640, 9850), 'larch': (9850, 12390), 'mixed': (12390, 13080), 'birch': (13080, 16290), 'firs': (16290, 18300), 'lava': (18300, 20250), 'slag': (20250, 23560), 'bare': (23560, 26770)}
