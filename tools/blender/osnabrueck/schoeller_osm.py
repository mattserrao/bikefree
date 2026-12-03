"""Cut the Felix Schoeller works' OSM building outlines from the city build's tile cache (tools/.cache/osm-osnabrueck)
into schoeller_osm.json: metres east / north of (52.27, 8.112) (tools/blender/osnabrueck/schoeller.py's frame).

    python3 tools/blender/osnabrueck/schoeller_osm.py
"""
import glob, json, math, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
WAYS = ['131922721', '131922726', '131922725', '131922720', '131923370', '184212364', '802399052', '131922722', '131922723', '131922724']
KX = 111320.0 * math.cos(math.radians(52.2745)); KY = 111320.0

nodes, ways = {}, {}
for f in sorted(glob.glob(os.path.join(ROOT, 'tools', '.cache', 'osm-osnabrueck', '*.osm'))):
    try: root = ET.parse(f).getroot()
    except ET.ParseError: continue
    for n in root.iter('node'): nodes[n.get('id')] = (float(n.get('lat')), float(n.get('lon')))
    for w in root.iter('way'):
        if w.get('id') in WAYS: ways[w.get('id')] = [r.get('ref') for r in w.findall('nd')]
out = {}
for wid in WAYS:
    pts = [((nodes[r][1] - 8.112) * KX, (nodes[r][0] - 52.27) * KY) for r in ways[wid]]
    if pts[0] == pts[-1]: pts = pts[:-1]
    out[wid] = [[round(x, 2), round(y, 2)] for x, y in pts]
json.dump(out, open(os.path.join(HERE, 'schoeller_osm.json'), 'w'), indent=0)
print({k: len(v) for k, v in out.items()})
