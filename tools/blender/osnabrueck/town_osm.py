"""Osnabrück · town (work package C): the OpenStreetMap footprints the station-quarter and Altstadt-extras kit is built on
(tools/blender/osnabrueck/town.py), cut from the city build's cached OSM tiles (tools/.cache/osm-osnabrueck/t_*.osm,
fetched by tools/build_city.py) into tools/blender/osnabrueck/town_osm.json, so the kit rebuilds without the cache.

    python3 tools/blender/osnabrueck/town_osm.py

Each hero: its ways (outline first) and every building:part whose centre lies inside the first. © OpenStreetMap
contributors (ODbL).
"""
import glob, json, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HEROES = {
    # Osnabrück Hauptbahnhof (Theodor-Heuss-Platz): the station building (building:parts — the north wing, the
    # entrance hall, the south wing, the round turrets), the entrance canopy (building=roof 149429458) and the platform
    # roofs east of it (87377155, 87377173: building=roof, level 1)
    'hbf': [35818237, 149429458, 87377155, 87377173],
    'tenge': [464543399], 'gruenerjaeger': [618066308], 'kanzlei': [237650159], 'landgericht': [35872886],
    'hirsch': [425357821], 'berghoff': [425357814], 'stadtwaage': [35875960], 'kleinekirche': [387031485],
    'ledenhof': [36719352], 'buergergehorsam': [183028249], 'steinwerk': [364465823], 'pluemersturm': [403239726],
    'bunker_redlinger': [26929636], 'bunker_hbf': [35919407], 'akzise': [26948703],
}
KEEP = ('building', 'building:part', 'height', 'min_height', 'roof:height', 'roof:shape', 'roof:material', 'roof:colour',
        'building:levels', 'roof:levels', 'building:colour', 'building:material', 'roof:orientation', 'name', 'layer', 'level')


def inside(ring, la, lo):
    c = False
    for i in range(len(ring)):
        (a0, o0), (a1, o1) = ring[i], ring[i - 1]
        if (a0 > la) != (a1 > la) and lo < (o1 - o0) * (la - a0) / (a1 - a0) + o0: c = not c
    return c


def main():
    nodes, ways = {}, {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', '.cache', 'osm-osnabrueck', 't_*.osm'))):
        r = ET.parse(f).getroot()
        for n in r.iter('node'): nodes[int(n.get('id'))] = (float(n.get('lat')), float(n.get('lon')))
        for w in r.iter('way'):
            ways[int(w.get('id'))] = ([int(nd.get('ref')) for nd in w.iter('nd')], {t.get('k'): t.get('v') for t in w.iter('tag')})
    ring = lambda wid: [[round(nodes[n][0], 7), round(nodes[n][1], 7)] for n in ways[wid][0] if n in nodes]
    tags = lambda wid: {k: v for k, v in ways[wid][1].items() if k in KEEP}
    parts = [w for w, (_, t) in ways.items() if 'building:part' in t]
    out = {'source': '© OpenStreetMap contributors (ODbL), via tools/.cache/osm-osnabrueck', 'heroes': {}}
    for hero, ids in HEROES.items():
        entry = []
        for k, wid in enumerate(ids):
            r = ring(wid); sub = []
            if k == 0:
                for p in parts:
                    if p == wid: continue
                    pr = ring(p)
                    if not pr: continue
                    la = sum(q[0] for q in pr) / len(pr); lo = sum(q[1] for q in pr) / len(pr)
                    if inside(r, la, lo): sub.append({'id': p, 'tags': tags(p), 'ring': pr})
            entry.append({'id': wid, 'tags': tags(wid), 'ring': r, 'parts': sub})
        out['heroes'][hero] = entry
    json.dump(out, open(os.path.join(HERE, 'town_osm.json'), 'w'), indent=1)
    for h, e in out['heroes'].items(): print(h, [(w['id'], len(w['ring']), len(w['parts'])) for w in e])


main()
