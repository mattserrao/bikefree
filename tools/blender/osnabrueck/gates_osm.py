"""Osnabrück · gates: the OpenStreetMap ways the gates kit is built on (tools/blender/osnabrueck/gates.py), cut from the
city build's cached OSM tiles (tools/.cache/osm-osnabrueck/t_*.osm, fetched by tools/build_city.py) into
tools/blender/osnabrueck/gates_osm.json, so the kit rebuilds without the cache.

    python3 tools/blender/osnabrueck/gates_osm.py

© OpenStreetMap contributors (ODbL).
"""
import glob, json, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
WAYS = {
    # Heger Tor / Waterloo-Tor (Q1301376): the wall on the Heger-Tor-Wall with the gate (historic=citywalls, height 8,
    # sandstone), the gate's attic over the passage (building:part, min_height 5, height 8), Heger Straße through it
    'heger_wall': 180604222, 'heger_attic': 800729982, 'heger_street': 7765474,
    'bucksturm': 312330570,                       # Bucksturm (Q999915): building=tower, height 18, roof pyramidal red
    'hohe_mauer': 368353150,                      # Hohe Mauer: barrier=city_wall, 13th century
    # Schloss Osnabrück: the parts (no outline way): Hauptflügel 4 storeys, Ost-/Westflügel 2, the north range with
    # the Schlosstor 2, flat-roofed strips behind balustrades
    'schloss_main': 301481898, 'schloss_east': 301481893, 'schloss_west': 301481895, 'schloss_tor': 301481900,
    'schloss_n_w_roof': 301481896, 'schloss_n_w_flat': 301481897, 'schloss_n_e_roof': 301481891, 'schloss_n_e_flat': 301481899,
    'schloss_nw_corner': 301481889, 'schloss_sw_link': 678083627, 'schloss_se_link': 678083803,
    'schloss_court': 24563789,                    # Schlossinnenhof (the cour d'honneur's garden)
    'garden': 24503151,                           # Schlossgarten (Q10811…, leisure=park)
    'garden_fountain': 360602764, 'garden_grass_w': 991913975, 'garden_grass_e': 991913976, 'garden_lawn': 360602748,
    'garden_path_loop': 171899676, 'garden_terrace_path': 1415359266,
    # St. Katharinen: the church outline and its parts (tower, spire, nave, the three transverse roofs, the choir)
    'kath': 26844622, 'kath_spire': 684813515, 'kath_tower': 684813516, 'kath_choir': 684813517,
    'kath_x1': 684813518, 'kath_x2': 684813519, 'kath_x3': 684813520, 'kath_nave': 684813521,
}
KEEP = ('building', 'building:part', 'height', 'min_height', 'roof:height', 'roof:shape', 'roof:material', 'roof:colour',
        'building:levels', 'roof:levels', 'building:colour', 'building:material', 'name', 'barrier', 'historic', 'leisure', 'amenity', 'landuse', 'highway')


def main():
    nodes, ways = {}, {}
    want = set(WAYS.values())
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', '.cache', 'osm-osnabrueck', 't_*.osm'))):
        r = ET.parse(f).getroot()
        for n in r.iter('node'): nodes[int(n.get('id'))] = (float(n.get('lat')), float(n.get('lon')))
        for w in r.iter('way'):
            if int(w.get('id')) in want: ways[int(w.get('id'))] = ([int(nd.get('ref')) for nd in w.iter('nd')], {t.get('k'): t.get('v') for t in w.iter('tag')})
    out = {'source': '© OpenStreetMap contributors (ODbL), via tools/.cache/osm-osnabrueck', 'ways': {}}
    for key, wid in WAYS.items():
        nds, tags = ways[wid]
        out['ways'][key] = {'id': wid, 'tags': {k: v for k, v in tags.items() if k in KEEP},
                            'pts': [[round(nodes[n][0], 7), round(nodes[n][1], 7)] for n in nds if n in nodes]}
    path = os.path.join(HERE, 'gates_osm.json')
    json.dump(out, open(path, 'w'), indent=1)
    print(f'{path}: {len(out["ways"])} ways')


if __name__ == '__main__':
    main()
