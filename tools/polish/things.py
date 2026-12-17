"""What there is to see along a ride, by kind: the country routes (routes/scenes/<id>.json) and, for the target, Côte des
Brumes' rides (routes/cities/longvalley*.json). Read by score.py. The reading of a scene is tools/qc_emptiness.py's; this
adds the kind of each thing (which model, which building style), whether it is a landmark, a building, or alive.

A thing: (x, y, kind, flags, size) in local metres (size: a building's face, width × height in m², so a palace weighs more than a hut); flags: 'L' a landmark (a one-off worth riding to), 'B' a building,
'T' that building is drawn with a surface texture, 'A' alive (people, animals, boats…), 'M' it moves, 'F' a filler (a wall, a fence…).
"""
import base64, collections, glob, gzip, json, math, os, re, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import qc_emptiness as Q

R = os.path.abspath(os.path.join(HERE, '..', '..'))
CITY = 'longvalley'
load = lambda p: json.load(open(os.path.join(R, p)))
LIVING = re.compile(r'goat|cow|sheep|camel|donkey|horse|mule|llama|alpaca|deer|reindeer|seal|penguin|monkey|bobbejaan|struis|kangaroo|emu|pigguin|caravan$|flock|crowd|people|boat|ferry|sail|train|bird|dove|barge|balloon|paraglide|helico|cafe|market|stall', re.I)


def catalog_routes():
    """The fixed routes riders can pick: [{ id, name, park … }] with a scene, in the catalog's order."""
    return [r for r in load('routes/parks/index.json') if r.get('scene') and not r.get('retired') and not r['id'].startswith('pittsburgh')]


HOUSE = 60   # (m²: an ordinary map house's face)
_kits = {}
def kit_parts(path):
    """A Blender kit's models: { name: { h, w, tris, tagged } } (height and footprint in metres; tagged: surface cells in its data)."""
    if path in _kits: return _kits[path]
    d, out = load(path), {}
    sc = d.get('positionScale') or 1
    for n, a in d.get('assets', {}).items():
        if not isinstance(a, dict) or 'position' not in a or re.search(r'-(lod\d?|glow)$', n): continue
        raw = base64.b64decode(a['position'])
        p = np.frombuffer(raw, np.int16 if d.get('positionScale') else np.float32).reshape(-1, 3) / sc
        lo, hi = p.min(0), p.max(0)
        out[n] = dict(h=float(hi[1] - min(0, lo[1]) + min(0, lo[1])), w=float(max(hi[0] - lo[0], hi[2] - lo[2])), tris=a.get('triangles') or len(p) // 3, tagged='osTrim' in a or 'trim' in a)
    _kits[path] = out
    return out


def is_building(name, k):
    return k['h'] >= 2.6 and k['w'] >= 3.5 and k['tris'] >= 60 and not re.search(r'dune|cliff|rock|stack|vrachos|snow|tree|falls|arch$|wall|rampart|ishigaki|tsuiji|rebef|bejucos|finger|iceberg|hill|petra|yogan', name, re.I)


def textured_place(scene):
    """Are the route's hand-placed models drawn with their surface textures? (scene "placeTrim"; stylized-terrain.js)"""
    return bool(scene.get('placeTrim'))


def route_things(rid):
    """(scene, x, y, dist, things) of a country route."""
    scene, lat, lon, dist = Q.scene_route(rid)
    lat0, lon0 = lat.mean(), lon.mean()
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    x, y = (lon - lon0) * kx, (lat - lat0) * ky

    def where(p):
        if p[0] != 'm': return (p[1] - lon0) * kx, (p[0] - lat0) * ky
        s = min(max(p[1], 0), dist[-1]); i = min(len(dist) - 2, int(np.searchsorted(dist, s, 'right')) - 1)
        f = (s - dist[i]) / ((dist[i + 1] - dist[i]) or 1); fx, fy = x[i + 1] - x[i], y[i + 1] - y[i]; n = math.hypot(fx, fy) or 1
        return x[i] + fx * f + fy / n * p[2], y[i] + fy * f - fx / n * p[2]

    out = []
    T = Q.scene_things(rid, scene, lat, lon, dist)
    styles = (scene.get('buildingKit') or {}).get('styles') or []
    FLAG = {'boards': '', 'signs': '', 'lookouts': 'L', 'bridges': 'L', 'tunnels': 'L', 'waterfalls': 'L', 'sites': 'L', 'heroes': 'LB', 'dams': 'L', 'lifts': '', 'visitors': 'AM', 'movers': 'AM', 'herds': 'AM', 'extras': ''}
    for k, pts in T.items():
        if k == 'placed': continue   # (below, by model)
        for p in pts:
            px, py = where(p)
            if k != 'buildings': out.append((px, py, k, FLAG.get(k, ''))); continue
            s = dist[int(np.argmin((x - px) ** 2 + (y - py) ** 2))]
            st = next((t for t in styles if t.get('fromM', 0) <= s < t.get('toM', 1e9)), {})
            out.append((px, py, f"house:{st.get('preset', 'plain')}", 'BT' if styles or scene.get('trimSheet') else 'B'))
    parts = {}
    for f in scene.get('kits', []): parts.update(kit_parts(f))
    P = scene.get('place', []); used = collections.Counter(q.get('asset') for q in P); tex = textured_place(scene)
    for q in P:
        a = q.get('asset'); k = parts.get(a)
        if q.get('lat') is not None: px, py = where((q['lat'], q['lon']))
        elif q.get('atM') is not None: px, py = where(('m', float(q['atM']), Q._side(q.get('side', 1)) * float(q.get('lateralM') or 0)))
        else: continue
        if used[a] > Q.FILLER_N: out.append((px, py, a, 'F')); continue
        fl, size = '', HOUSE
        if k:
            size = k['h'] * k['w'] * (q.get('scale') or 1) ** 2
            h = k['h'] * (q.get('scale') or 1)
            if used[a] <= 2 and h >= 5: fl += 'L'
            if is_building(a, k): fl += 'BT' if tex and k['tagged'] else 'B'
        if LIVING.search(a or ''): fl += 'A'
        out.append((px, py, a, fl, size))
    for c in (scene.get('raceDay') or {}).get('crowd', []):
        for s in np.arange(c['fromM'], c['toM'] + 1, 50): out.append((*where(('m', float(s), 0.)), 'crowd', 'A'))
    return scene, x, y, dist, out


def brumes():
    """Côte des Brumes: (things, rides [(preset, x, y, dist)])."""
    cfg = Q.config(CITY)
    G = load(f'routes/cities/{CITY}.json')
    lat0, lon0 = G['origin']['lat'], G['origin']['lon']
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    xy = lambda la, lo: ((lo - lon0) * kx, (la - lat0) * ky)
    out = []
    C = load(f'routes/cities/{CITY}-city.json'); o, U = C['origin'], C['unit']
    for f in glob.glob(os.path.join(R, f'routes/cities/{CITY}-city/*.json')):
        B = json.load(open(f)).get('buildings')
        if not B or not B.get('count'): continue
        st = np.frombuffer(base64.b64decode(B['starts']), np.uint32); q = np.frombuffer(base64.b64decode(B['xy']), np.int16).reshape(-1, 2)
        for k in range(B['count']):
            r = q[st[k]:st[k + 1]]; out.append((*xy(o[0] + r[:, 0].mean() * U, o[1] + r[:, 1].mean() * U), 'house', 'BT'))
    H = load(f'routes/cities/{CITY}-heroes.json')
    inside = lambda v: isinstance(v, (list, tuple)) and len(v) >= 2 and all(isinstance(t, (int, float)) for t in v[:2]) and abs(v[0] - lat0) < .5 and abs(v[1] - lon0) < .5

    def walk(v, kind, fl):
        if inside(v): out.append((*xy(v[0], v[1]), kind, fl)); return
        if isinstance(v, dict):
            for w in v.values(): walk(w, kind, fl)
        elif isinstance(v, list):
            for w in v: walk(w, kind, fl)
    parts = {}
    for f in H.get('kits', []): parts.update(kit_parts(f))
    skip = {'coast', 'ring', 'path', 'levels', 'shore', 'plants', 'flow', 'island', 'currais', 'wall', 'runs', 'seaCliff', 'boardwalk', 'fog', 'mist', 'stream', 'paint', 'lanes', 'walks'}
    for L in H['landmarks']:
        for k, v in L.items():
            if k in ('label', 'model', 'note') or k in skip or (L['model'], k) in cfg['exclude']: continue
            if L['model'] == 'lv_country' and k == 'items':
                used = collections.Counter(it['a'] for it in v)
                for it in v:
                    if not it.get('fill', True): continue
                    q = parts.get(it['a']); fl, size = '', HOUSE
                    if q:
                        size = q['h'] * q['w']
                        if used[it['a']] <= 4 and q['h'] >= 5: fl += 'L'
                        if is_building(it['a'], q): fl += 'BT' if q['tagged'] else 'B'
                    if LIVING.search(it['a']): fl += 'A'
                    out.append((*xy(*(it.get('f') or it['p'][0])[:2]), it['a'], fl, size))
                continue
            kind = f"{L['model']}:{k}"
            live = 'A' + ('M' if re.search(r'ferry|para|balloon|flock|barge|cows|birds|crowd|boats|doves', kind) else '') if LIVING.search(kind) else ''
            walk(v, kind, ('L' if k in ('center', 'plaza', 'bridge', 'arches', 'finish', 'summit', 'temple', 'tombs', 'theatre', 'statue', 'falls', 'pillars', 'bridges') else '') + live)
    edges = {}
    for e in G['edges']:
        la, lo = np.cumsum(e['lat']) * G['unit']['latlon'], np.cumsum(e['lon']) * G['unit']['latlon']; edges[e['id']] = dict(name=e['name'], lat=la, lon=lo)
        for a, b in e.get('bridges', []):
            for i in range(a, b + 1, 3): out.append((*xy(la[i], lo[i]), 'bridges', 'L'))
    rides = []
    for p, LL, _ in Q.ride_paths(G, edges):
        x, y = xy(LL[:, 0], LL[:, 1]); rides.append((p, x, y, np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]))
    return out, rides
