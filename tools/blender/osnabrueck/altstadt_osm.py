"""Osnabrück · altstadt: the OpenStreetMap footprints the Altstadt kit is built on (tools/blender/osnabrueck/altstadt.py),
cut from the city build's cached OSM tiles (tools/.cache/osm-osnabrueck/t_*.osm, fetched by tools/build_city.py) into
tools/blender/osnabrueck/altstadt_osm.json, so the kit rebuilds without the cache.

    python3 tools/blender/osnabrueck/altstadt_osm.py

Each hero: its main way (the building outline) and every building:part whose centre lies inside it. © OpenStreetMap
contributors (ODbL).
"""
import glob, json, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HEROES = {
    'dom': [26844628],                    # Dom St. Peter (Q471633)
    'marien': [26844629],                 # St. Marien (Q2320860)
    'rathaus': [36333047],                # Rathaus des Westfälischen Friedens (Q2132598)
    'theater': [35910052],                # Theater am Domhof (Q2415927)
    # the Marktplatz's south side, west to east: the Löwen-Apotheke (Erich-Maria-Remarque-Friedenszentrum), then the gabled
    # houses Markt 7–17 (each a listed monument, ref:nld 43801009 … 43801227)
    'giebel': [841892848, 841892853, 841892847, 841892857, 841892858, 841892846, 841892855, 841892852, 841892854, 841892851],
}
NODES = {'marktbrunnen': 3181328945}
KEEP = ('building', 'building:part', 'height', 'min_height', 'roof:height', 'roof:shape', 'roof:material', 'roof:colour',
        'building:levels', 'roof:levels', 'building:colour', 'building:material', 'roof:orientation', 'roof:direction', 'name')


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
        for n in r.iter('node'):
            nodes[int(n.get('id'))] = (float(n.get('lat')), float(n.get('lon')), {t.get('k'): t.get('v') for t in n.iter('tag')})
        for w in r.iter('way'):
            ways[int(w.get('id'))] = ([int(nd.get('ref')) for nd in w.iter('nd')], {t.get('k'): t.get('v') for t in w.iter('tag')})
    ring = lambda wid: [[round(nodes[n][0], 7), round(nodes[n][1], 7)] for n in ways[wid][0] if n in nodes]
    tags = lambda wid: {k: v for k, v in ways[wid][1].items() if k in KEEP}
    parts = [w for w, (_, t) in ways.items() if 'building:part' in t]
    out = {'source': '© OpenStreetMap contributors (ODbL), via tools/.cache/osm-osnabrueck', 'heroes': {}, 'nodes': {}}
    for hero, ids in HEROES.items():
        entry = []
        for wid in ids:
            r = ring(wid)
            sub = []
            for p in parts:
                if p == wid: continue
                pr = ring(p)
                if not pr: continue
                la = sum(q[0] for q in pr) / len(pr); lo = sum(q[1] for q in pr) / len(pr)
                if inside(r, la, lo): sub.append({'id': p, 'tags': tags(p), 'ring': pr})
            entry.append({'id': wid, 'tags': tags(wid), 'ring': r, 'parts': sub})
        out['heroes'][hero] = entry
    for name, nid in NODES.items():
        la, lo, t = nodes[nid]
        out['nodes'][name] = {'id': nid, 'lat': la, 'lon': lo, 'tags': {k: v for k, v in t.items() if k in ('name', 'man_made', 'historic')}}
    json.dump(out, open(os.path.join(HERE, 'altstadt_osm.json'), 'w'), indent=1)
    for h, e in out['heroes'].items(): print(h, [(w['id'], len(w['ring']), len(w['parts'])) for w in e])


main()
