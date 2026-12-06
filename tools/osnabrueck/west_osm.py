"""Osnabrück · west (v2 package B): the OpenStreetMap features js/world/toolbox/landmarks/osnabrueck/west.js builds on, cut from
the city build's cached OSM tiles (tools/.cache/osm-osnabrueck/t_*.osm, fetched by tools/build_city.py):

  - js/world/toolbox/landmarks/osnabrueck/west-osm.js   hedges, tree rows, allotments, the Gut Muesenburg farmyard and its
                                                    buildings, the campus buildings' tags, the Hochbehälter's outline
  - the scene's `fields.list` (routes/scenes/osnabrueck.json): the farmland and meadows by the ride between 4200 and
    6450 m (outbound), each with its autumn crop (CROPS below, the owner's decision of 3 Dec 2026)

    python3 tools/osnabrueck/west_osm.py [--scene]      (--scene: write fields.list into the scene as well)

© OpenStreetMap contributors (ODbL).
"""
import glob, json, math, os, re, sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LO, HI, REACH = 4200, 6450, 420
# [osn-v2e] the fields from the wood edge on: the meadows and farmland past Heger Holz (3650-4200 m) as well, so the view opens
# across them (no park lawn, no kit trees on them); the hedges, tree rows and allotments stay package B's 4200-6450
FIELDS_LO = 3650
# the crop each field shows in mid-October (the rest: by a hash of the way id, farmland only; meadows are pasture)
CROPS = {
    24733773: 'stubble', 25144636: 'ploughed', 25144635: 'maize', 25144634: 'sown', 131849163: 'stubble',
    380411683: 'maize', 223409292: 'ploughed', 223409294: 'stubble', 223409296: 'sown', 223409290: 'maize',
    223409308: 'stubble', 223409313: 'weltacker', 817151688: 'ploughed', 368317533: 'ploughed',
    272759432: 'meadow',   # [osn-v2e] a wet meadow (OSM note: Juncus acutiflorus, Dactylorhiza majalis): rough, not grazed
}
CAMPUS = {   # way → our key (the hero draws these on their footprints)
    44596873: 'CA', 44604132: 'CB', 44606325: 'CC', 44606065: 'CD', 44606324: 'CE', 44604992: 'CF', 44599802: 'CG',
    44599800: 'CH', 44599799: 'CJ', 43315410: 'U66', 43315409: 'U67', 43315413: 'SB', 43315420: 'SD', 43315411: 'SE',
    144174603: 'SG', 43315412: 'SF', 43315498: 'U39', 753583387: 'U38', 43315551: 'U61', 43315548: 'U62', 43315549: 'U63',
    227338660: 'U64B', 43315550: 'U64X',
}
GRASS_FROM, GRASS_TO = 4950, 6250   # the open Westerberg (Carl-Cromme-Weg to the Botanischer Garten)


def area(ps):
    xy = [(p[1] * 68200, p[0] * 111320) for p in ps]
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(xy, xy[1:] + xy[:1]))) / 2


FARMYARD = 367178539          # Gut Muesenburg (landuse=farmyard)
HOCHBEHAELTER = 194291876     # man_made=reservoir_covered, 1891


def main():
    P = [(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', open(os.path.join(ROOT, 'routes/parks/osnabrueck.gpx')).read())]
    lap = json.load(open(os.path.join(ROOT, 'tools/osnabrueck/lap.json'))) if os.path.exists(os.path.join(ROOT, 'tools/osnabrueck/lap.json')) else {}
    d = [0]
    for i in range(1, len(P)):
        a, b = P[i - 1], P[i]; d.append(d[-1] + math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0]))))
    turn = d[-1] / 2
    out_pts = [(d[i], P[i]) for i in range(len(P)) if d[i] <= turn]
    def near(lat, lon):
        best = (1e9, 0)
        for m, p in out_pts:
            dd = math.hypot((lat - p[0]) * 111320, (lon - p[1]) * 68200)
            if dd < best[0]: best = (dd, m)
        return best
    nodes, ways, rels = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools/.cache/osm-osnabrueck/t_*.osm'))):
        root = ET.parse(f).getroot()
        for n in root.iter('node'): nodes[n.get('id')] = (float(n.get('lat')), float(n.get('lon')))
        for w in root.iter('way'): ways[int(w.get('id'))] = ([r.get('ref') for r in w.findall('nd')], {x.get('k'): x.get('v') for x in w.findall('tag')})
        for r in root.iter('relation'): rels[int(r.get('id'))] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in r.findall('member')], {x.get('k'): x.get('v') for x in r.findall('tag')})
    pts = lambda wid: [[round(nodes[i][0], 7), round(nodes[i][1], 7)] for i in ways[wid][0] if i in nodes]
    def ours(ps, lo=LO):
        best = min((near(*p) for p in ps), key=lambda x: x[0])
        return best[0] <= REACH and lo <= best[1] <= HI, best
    fields, hedges, rows, allot = [], [], [], []
    for wid, (nd, t) in ways.items():
        lu, nat = t.get('landuse'), t.get('natural')
        if lu not in ('farmland', 'meadow', 'allotments', 'orchard', 'grass') and t.get('barrier') != 'hedge' and nat != 'tree_row': continue
        ps = pts(wid)
        if len(ps) < 2: continue
        ok, (off, m) = ours(ps, FIELDS_LO if lu in ('farmland', 'meadow') and ps[0] == ps[-1] else LO)
        if not ok: continue
        if lu == 'grass':   # the open Westerberg's rough grass between the fields (mapped landuse=grass): an autumn meadow
            if ps[0] != ps[-1] or not (GRASS_FROM <= m <= GRASS_TO) or area(ps) < 3000: continue
            fields.append({'osm': wid, 'crop': 'meadow', 'm': round(m), 'ring': ps[:-1]})
        elif lu in ('farmland', 'meadow', 'orchard') and ps[0] == ps[-1]:
            crop = CROPS.get(wid) or ('pasture' if lu == 'meadow' else 'orchard' if lu == 'orchard' else ['stubble', 'ploughed', 'maize', 'sown'][wid % 4])
            fields.append({'osm': wid, 'crop': crop, 'm': round(m), 'ring': ps[:-1]})
        elif lu == 'allotments' and ps[0] == ps[-1]: allot.append({'osm': wid, 'ring': ps[:-1]})
        elif t.get('barrier') == 'hedge': hedges.append(ps)
        elif nat == 'tree_row': rows.append(ps)
    for rid, (mem, t) in rels.items():
        if t.get('landuse') != 'allotments': continue
        for typ, ref, role in mem:
            if typ == 'way' and role == 'outer' and int(ref) in ways:
                ps = pts(int(ref))
                if len(ps) > 3 and ours(ps)[0]: allot.append({'osm': int(ref), 'rel': rid, 'ring': ps[:-1] if ps[0] == ps[-1] else ps})
    def inside(ring, lat, lon):
        c = False
        for i in range(len(ring)):
            a, b = ring[i], ring[i - 1]
            if (a[0] > lat) != (b[0] > lat) and lon < (b[1] - a[1]) * (lat - a[0]) / (b[0] - a[0]) + a[1]: c = not c
        return c
    yard = pts(FARMYARD)[:-1]
    farm = []
    for wid, (nd, t) in ways.items():
        if 'building' not in t: continue
        ps = pts(wid)
        if len(ps) < 4: continue
        c = (sum(p[0] for p in ps[:-1]) / (len(ps) - 1), sum(p[1] for p in ps[:-1]) / (len(ps) - 1))
        if inside(yard, *c): farm.append({'osm': wid, 'at': [round(c[0], 7), round(c[1], 7)], 'tags': {k: v for k, v in t.items() if k in ('building', 'building:levels', 'roof:shape', 'height')}})
    campus = {}
    for wid, key in CAMPUS.items():
        nd, t = ways[wid]; ps = pts(wid)[:-1]
        c = (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))
        campus[key] = {'osm': wid, 'at': [round(c[0], 7), round(c[1], 7)], **{k: t[k] for k in ('building:levels', 'roof:shape', 'roof:levels', 'building:material', 'building:colour', 'roof:colour', 'roof:material', 'height') if k in t}}
    js = ['// Generated by tools/osnabrueck/west_osm.py — do not edit. © OpenStreetMap contributors (ODbL), 3 Dec 2026.',
          '// [lat, lon] points; the work package B (v2) features js/world/toolbox/landmarks/osnabrueck/west.js builds on.',
          f'export const HEDGES = {json.dumps(hedges, separators=(",", ":"))};',
          f'export const TREE_ROWS = {json.dumps(rows, separators=(",", ":"))};',
          f'export const ALLOTMENTS = {json.dumps(allot, separators=(",", ":"))};',
          f'export const FARMYARD = {json.dumps(yard, separators=(",", ":"))};',
          f'export const FARM_BUILDINGS = {json.dumps(farm, separators=(",", ":"))};',
          f'export const CAMPUS = {json.dumps(campus, separators=(",", ":"), ensure_ascii=False)};',
          f'export const HOCHBEHAELTER = {json.dumps(pts(HOCHBEHAELTER)[:-1], separators=(",", ":"))};', '']
    open(os.path.join(ROOT, 'js/world/toolbox/landmarks/osnabrueck/west-osm.js'), 'w').write('\n'.join(js))
    print(f'{len(fields)} fields, {len(hedges)} hedges, {len(rows)} tree rows, {len(allot)} allotments, {len(farm)} farm buildings')
    for f in sorted(fields, key=lambda f: f['m']): print(f"  {f['m']:5d} m  way {f['osm']}  {f['crop']}")
    if '--scene' in sys.argv:
        p = os.path.join(ROOT, 'routes/scenes/osnabrueck.json')
        sc = json.load(open(p))
        sc.setdefault('fields', {})['list'] = [{'osm': f['osm'], 'crop': f['crop'], 'ring': f['ring']} for f in sorted(fields, key=lambda f: f['m'])]
        json.dump(sc, open(p, 'w'), indent=2, ensure_ascii=False); open(p, 'a').write('\n')


if __name__ == '__main__':
    main()
