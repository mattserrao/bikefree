"""Osnabrück · town2 (work package G of Osnabrück v2): the OpenStreetMap footprints the Altstadt-and-station-quarter
second kit is built on (tools/blender/osnabrueck/town2.py), cut from the city build's cached OSM tiles
(tools/.cache/osm-osnabrueck/t_*.osm, fetched by tools/build_city.py) into tools/blender/osnabrueck/town2_osm.json, so
the kit rebuilds without the cache.

    python3 tools/blender/osnabrueck/town2_osm.py

Each hero: its ways (outline first; a negative id is a multipolygon relation, its outer ring joined) and every
building:part whose centre lies inside the first. © OpenStreetMap contributors (ODbL).
"""
import glob, json, os
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HEROES = {
    'ledenhof': [36719352], 'landgericht': [35872886], 'stadtwaage': [35875960], 'kunsthalle': [-2436774],
    'steinwerk': [364465823], 'stuevehaus': [26515351], 'akzise': [26948703], 'kleinekirche': [387031485],
    'hirsch': [425357821], 'berghoff': [425357814], 'gruenerjaeger': [618066308], 'pluemersturm': [403239726],
    'ratsgym': [940534575], 'hellingsturm': [554560087, 341431984, 554560088], 'christuskirche': [1197666480],
    'bunker_hbf': [35919407], 'bunker_redlinger': [26929636],
}
KEEP = ('building', 'building:part', 'height', 'min_height', 'roof:height', 'roof:shape', 'roof:material', 'roof:colour',
        'building:levels', 'roof:levels', 'building:colour', 'building:material', 'roof:orientation', 'name', 'layer', 'level',
        'historic', 'addr:street', 'addr:housenumber', 'start_date', 'wikidata')


def inside(ring, la, lo):
    c = False
    for i in range(len(ring)):
        (a0, o0), (a1, o1) = ring[i], ring[i - 1]
        if (a0 > la) != (a1 > la) and lo < (o1 - o0) * (la - a0) / (a1 - a0) + o0: c = not c
    return c


def main():
    nodes, ways, rels = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', '.cache', 'osm-osnabrueck', 't_*.osm'))):
        r = ET.parse(f).getroot()
        for n in r.iter('node'): nodes[int(n.get('id'))] = (float(n.get('lat')), float(n.get('lon')))
        for w in r.iter('way'):
            ways[int(w.get('id'))] = ([int(nd.get('ref')) for nd in w.iter('nd')], {t.get('k'): t.get('v') for t in w.iter('tag')})
        for rl in r.iter('relation'):
            rels[int(rl.get('id'))] = ([(int(m.get('ref')), m.get('role')) for m in rl.iter('member') if m.get('type') == 'way'],
                                       {t.get('k'): t.get('v') for t in rl.iter('tag')})

    def nds(wid):
        if wid > 0: return ways[wid][0]
        segs = [list(ways[m][0]) for m, role in rels[-wid][0] if role == 'outer' and m in ways]
        out = segs.pop(0)
        while segs:   # join the outer ways end to end
            for s in segs:
                if s[0] == out[-1]: out += s[1:]
                elif s[-1] == out[-1]: out += s[::-1][1:]
                else: continue
                segs.remove(s); break
            else: break
        return out
    ring = lambda wid: [[round(nodes[n][0], 7), round(nodes[n][1], 7)] for n in nds(wid) if n in nodes]
    tags = lambda wid: {k: v for k, v in (ways[wid][1] if wid > 0 else rels[-wid][1]).items() if k in KEEP}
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
    json.dump(out, open(os.path.join(HERE, 'town2_osm.json'), 'w'), indent=1)
    for h, e in out['heroes'].items(): print(h, [(w['id'], len(w['ring']), len(w['parts']), w['tags']) for w in e][:1], [(p['id'], p['tags']) for p in e[0]['parts']][:8])


main()
