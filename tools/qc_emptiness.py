#!/usr/bin/env python3
"""Any graph map (and the fixed-route scenes, below) — the rides' empty stretches (11 Dec 2026; generalised from tools/longvalley/qc_emptiness.py, the
Long Valley variety audit's measure): for each preset ride, the share of its length with nothing — no building, no
landmark piece, no bridge — within 150 m of the road, and its longest empty stretches.

    python3 tools/qc_emptiness.py --map outwest           # the table, the longest gaps; exit 1 past the limits
    python3 tools/qc_emptiness.py --map pgh --gaps 20     # more of the gaps
    python3 tools/qc_emptiness.py --scene alpedhuez       # a fixed-route scene (routes/scenes/<id>.json); --map takes one too
    python3 tools/qc_emptiness.py --all                   # every map and scene in tools/qc_emptiness.json (exit 1 if any fails)
    npm run qc:emptiness -- --map skan

Limits per map in tools/qc_emptiness.json (so a later map change can't quietly empty a stretch again): `limit` (share
empty) and `gapM` (longest empty stretch), with looser `open` limits for the rides left open on purpose (ride ids
containing one of `openRides`). `exclude`: [model, key] pairs of a landmark's data that are atmospherics or ground
(mist, birds, the road's own lines…) and don't count as something. Reads the built map: routes/cities/<id>.json,
-city.json and its tiles, -heroes.json.

Route scenes (11 Dec 2026, open item 6): the scene's one route (its GPX in routes/parks/index.json; an out-and-back
only to its turn — the way home is the same road) sampled every 50 m against what the scene places (scene_things() below: OSM
buildings and lifts of its placesFile, its cityData's buildings and route bridges, heroes, sites, the mountain road's
buildings, tunnels and waterfalls, bridges and dams, named signs, town/col boards, lookouts, visitor spots, the moving
set pieces and the herds). Not counted: atmospherics and ground (birds and flocks, fog, grass, woods, fields, glaciers,
burns, sea stacks, cliff rocks, snowbanks), road furniture (km markers, bend boards, guard walls, culverts, poles) and
the race/event day's dressing (crowds, barriers, camps: a day's set, not a place). Per-scene limits under `scenes`
in the config; `exclude` there lists kinds (boards, signs, lookouts, bridges, tunnels,
waterfalls, buildings, dams, lifts, sites, visitors, heroes, placed, movers, herds, extras) a scene doesn't count.
--config <file> reads the limits from another file (the tests).
"""
import argparse, base64, glob, gzip, json, math, os, re, struct, sys
import numpy as np
from scipy.spatial import cKDTree

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NEAR_M, STEP_M = 150, 50
CFG_PATH = os.path.join(R, 'tools', 'qc_emptiness.json')
SET_PIECES = ('lv_country', 'ow_country')   # (the countryside kits: each item's first spot, the builder's usual choice)


def config(map_id):
    C = json.load(open(CFG_PATH))
    m = {**C['default'], **C['maps'].get(map_id, {})}
    m['exclude'] = {tuple(p) for p in m.get('exclude', [])}
    return m


def load(map_id, cfg, skip_models=()):
    G = json.load(open(os.path.join(R, f'routes/cities/{map_id}.json')))
    lat0, lon0 = G['origin']['lat'], G['origin']['lon']
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    xy = lambda la, lo: ((np.asarray(lo) - lon0) * kx, (np.asarray(la) - lat0) * ky)
    kl, ke = G['unit']['latlon'], G['unit']['ele']
    edges = {}
    for e in G['edges']:
        edges[e['id']] = dict(name=e['name'], lat=np.cumsum(e['lat']) * kl, lon=np.cumsum(e['lon']) * kl, ele=np.cumsum(e['ele']) * ke, bridges=e.get('bridges', []))
    # (the map's extent, 0.1° round its ways: a landmark's numbers inside it are places)
    la_all = np.concatenate([e['lat'] for e in edges.values()]); lo_all = np.concatenate([e['lon'] for e in edges.values()])
    box = (la_all.min() - .1, la_all.max() + .1, lo_all.min() - .1, lo_all.max() + .1)
    pts = []
    city = os.path.join(R, G.get('cityData') or f'routes/cities/{map_id}-city.json')
    if os.path.exists(city):
        C = json.load(open(city))
        o, U = C['origin'], C['unit']
        for f in glob.glob(os.path.join(R, f'routes/cities/{map_id}-city/*.json')):
            B = json.load(open(f)).get('buildings')
            if not B or not B.get('count'): continue
            st = np.frombuffer(base64.b64decode(B['starts']), np.uint32) if B['starts'] else np.zeros(0, np.uint32)
            q = (np.frombuffer(base64.b64decode(B['xy']), np.int16) if B['xy'] else np.zeros(0, np.int16)).reshape(-1, 2)
            for k in range(B['count']):
                r = q[st[k]:st[k + 1]]; pts.append((o[0] + r[:, 0].mean() * U, o[1] + r[:, 1].mean() * U))

    def coords(v, out):
        if isinstance(v, dict):
            for w in v.values(): coords(w, out)
        elif isinstance(v, list):
            if len(v) >= 2 and all(isinstance(t, (int, float)) for t in v[:2]) and box[0] < v[0] < box[1] and box[2] < v[1] < box[3]: out.append((v[0], v[1]))
            else:
                for w in v: coords(w, out)
    heroes = os.path.join(R, G.get('heroes') or f'routes/cities/{map_id}-heroes.json')
    if os.path.exists(heroes):
        H = json.load(open(heroes))
        for b in H.get('buildings', []):
            if b.get('ring'): coords(b['ring'][:1], pts)
        for L in H.get('landmarks', []):
            for k, v in L.items():
                if L['model'] in skip_models: break
                if k in ('label', 'model', 'note') or (L['model'], k) in cfg['exclude']: continue
                if L['model'] in SET_PIECES and k == 'items':   # (fill: false — fences, mailboxes, kiosks — aren't a place)
                    for it in v:
                        if it.get('fill', True): pts.append(tuple(it['p'][0]))
                    continue
                coords(v, pts)
    for f in cfg.get('extra', []):   # (a map's other landmark files: PGH's landmarks and dressing)
        p = os.path.join(R, f)
        if os.path.exists(p): coords(json.load(open(p)), pts)
    for e in edges.values():
        for a, b in e['bridges']:
            for i in range(a, b + 1, 3): pts.append((e['lat'][i], e['lon'][i]))
    P = np.array(pts) if pts else np.zeros((1, 2)) + 90
    px, py = xy(P[:, 0], P[:, 1])
    return G, edges, xy, cKDTree(np.c_[px, py]), len(pts)


def ride_paths(G, edges):
    for p in G['presets']:
        L, N = [], []
        for s in p['path']:
            e = edges[s[:-1]]; la, lo = e['lat'], e['lon']
            if s[-1] == '-': la, lo = la[::-1], lo[::-1]
            L += list(zip(la, lo)); N += [e['name']] * len(la)
        yield p, np.array(L), N


def measure(map_id, gaps_n=8, quiet=False):
    """The map's table; returns (rows, bad): rows [(id, km, empty share, longest m, ok)], bad [ride ids past the limits]."""
    cfg = config(map_id)
    G, edges, xy, T, npts = load(map_id, cfg)
    bad, gaps, rows = [], [], []
    out = (lambda *a: None) if quiet else print
    out(f"{map_id}: {npts} things (buildings, landmark pieces, bridges); limits {cfg['limit'] * 100:.0f} % / {cfg['gapM'] / 1000:.1f} km"
        + (f", open rides ({', '.join(cfg['openRides'])}) {cfg['openLimit'] * 100:.0f} % / {cfg['openGapM'] / 1000:.1f} km" if cfg.get('openRides') else ''))
    out(f"{'ride':24s} {'km':>6s}  empty   longest")
    for p, LL, N in ride_paths(G, edges):
        x, y = xy(LL[:, 0], LL[:, 1])
        d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
        tgt = np.arange(0, d[-1], STEP_M); idx = np.searchsorted(d, tgt).clip(0, len(d) - 1)
        empty = T.query(np.c_[x[idx], y[idx]])[0] > NEAR_M
        longest, k = 0, 0
        while k < len(tgt):
            if not empty[k]: k += 1; continue
            j = k
            while j + 1 < len(tgt) and empty[j + 1]: j += 1
            ln = tgt[j] - tgt[k] + STEP_M; longest = max(longest, ln)
            if ln >= 800: gaps.append((ln, p['id'], tgt[k] / 1000, sorted({N[i] for i in idx[k:j + 1]})))
            k = j + 1
        is_open = any(w in p['id'] for w in cfg.get('openRides', []))
        lim, glim = (cfg['openLimit'], cfg['openGapM']) if is_open else (cfg['limit'], cfg['gapM'])
        ok = bool(empty.mean() <= lim and longest <= glim)
        if not ok: bad.append(p['id'])
        rows.append((p['id'], d[-1] / 1000, float(empty.mean()), longest, ok))
        out(f"{p['id']:24s} {d[-1] / 1000:6.1f}  {empty.mean() * 100:4.0f} %  {longest / 1000:4.1f} km {'' if ok else '  ✗'}")
    out('\nlongest empty stretches:')
    for ln, rid, at, roads in sorted(gaps, reverse=True)[:gaps_n]:
        out(f"  {rid:24s} at {at:5.1f} km  {ln / 1000:4.1f} km  {', '.join(roads[:3])}")
    return rows, bad


# ------------------------------------------------------------------ route scenes
EARTH_R = 6371008.8   # (js/gpx.js haversine: the route metres the scenes' atM are in)
BIRDS = {'ravens', 'eagles', 'ducks'}
SPAN_STEP_M = 25
FILLER_N = 60   # (a placed model used more often than this on a route is a filler, not something to see)


def scene_config(sid):
    C = json.load(open(CFG_PATH))
    m = {**C['default'], **C.get('sceneDefault', {}), **C['scenes'].get(sid, {})}
    m['exclude'] = set(m.get('exclude', []))
    return m


def scene_route(sid):
    """(scene, lat, lon, metres along) of the scene's GPX, the way out of an out-and-back."""
    item = next((it for it in json.load(open(os.path.join(R, 'routes/parks/index.json'))) if it['id'] == sid and it.get('scene')), None)
    if not item: raise SystemExit(f'no route scene {sid} in routes/parks/index.json')
    scene = json.load(open(os.path.join(R, item['scene'])))
    t = open(os.path.join(R, item['file'])).read()
    P = np.array([(float(a), float(b)) for a, b in re.findall(r'<trkpt[^>]*?lat="([-\d.]+)"[^>]*?lon="([-\d.]+)"', t)])
    la, lo = np.radians(P[:, 0]), np.radians(P[:, 1])
    h = np.sin(np.diff(la) / 2) ** 2 + np.cos(la[:-1]) * np.cos(la[1:]) * np.sin(np.diff(lo) / 2) ** 2
    d = np.r_[0, np.cumsum(2 * EARTH_R * np.arcsin(np.sqrt(h)))]
    if item.get('outAndBack') and item.get('stats', {}).get('turnS'):   # (the GPX goes there and back: the way out only)
        n = int(np.searchsorted(d, item['stats']['turnS'])) + 1
        P, d = P[:n], d[:n]
    return scene, P[:, 0], P[:, 1], d


def _side(v):
    if isinstance(v, (int, float)): return -1 if v < 0 else 1
    return -1 if v in ('inland', 'left') else 1


def scene_things(sid, scene, lat, lon, dist):
    """{name: [(lat, lon) or ('m', metres, lateral)]} — what the scene places, by the kind of thing."""
    T = {}
    add = lambda k, p: T.setdefault(k, []).append(p)
    at = lambda s, side=1, lat_m=0: ('m', float(s), _side(side) * float(np.mean(lat_m) if isinstance(lat_m, list) else lat_m or 0))   # (a lateral range: its middle)
    span = lambda a, b: [('m', float(s), 0.0) for s in np.arange(a, b + 1, SPAN_STEP_M)]
    def pt(v, k):   # [lat, lon], {lat, lon} or {atM, side, lateralM}
        if isinstance(v, (list, tuple)) and len(v) >= 2 and all(isinstance(t, (int, float)) for t in v[:2]): add(k, (v[0], v[1]))
        elif isinstance(v, dict) and v.get('lat') is not None: add(k, (v['lat'], v['lon']))
        elif isinstance(v, dict) and v.get('atM') is not None: add(k, at(v['atM'], v.get('side', 1), v.get('lateralM', 0)))
    def ring(c, r, k, n=8):   # a spread (a herd's ground, a glider's circle): its centre and a ring at r
        pt(c, k)
        if not r: return
        if isinstance(c, dict) and c.get('atM') is not None:
            for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
                s = c['atM'] + r * math.cos(a); l = _side(c.get('side', 1)) * (c.get('lateralM') or 0) + r * math.sin(a)
                add(k, ('m', s, l))
        else:
            la0, lo0 = (c[0], c[1]) if isinstance(c, (list, tuple)) else (c['lat'], c['lon'])
            for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
                add(k, (la0 + r * math.sin(a) / 110540, lo0 + r * math.cos(a) / (111320 * math.cos(math.radians(la0)))))
    # roadside: town and col boards (not the numbered bend boards), named signs, lookouts
    for b in scene.get('boards', []):
        if b.get('kind') != 'bend': add('boards', at(b['atM'], b.get('side', 1), b.get('lateralM', 5)))
    for s in scene.get('signs', []):
        if s.get('label'): add('signs', at(s['atM'], s.get('side', 1), s.get('lateralM', 6)))
    for s in scene.get('lookouts', []): add('lookouts', at(s['atM'], s.get('side', 1), 8))
    # structures on the road
    for b in scene.get('bridges', []): T.setdefault('bridges', []).extend(span(b['fromM'], b['toM']))
    mr = scene.get('mountainRoad', {})
    for t in mr.get('tunnels', []): add('tunnels', at(t['fromM'])); add('tunnels', at(t['toM']))
    for w in mr.get('waterfalls', []):
        if w.get('lat') is not None: pt(w, 'waterfalls')
        elif w.get('atM') is not None: add('waterfalls', at(w['atM'], w.get('side', 1), w.get('lateralM', 0)))
        elif w.get('fromM') is not None: T.setdefault('waterfalls', []).extend(span(w['fromM'], w['toM']))
    for b in mr.get('buildings', []): pt(b, 'buildings')
    for d in scene.get('dams', {}).get('lines', []):
        for p in d['pts']: add('dams', tuple(p))
    # places
    for s in scene.get('sites', []): pt(s, 'sites')
    sites = {s['name']: s for s in scene.get('sites', [])}
    for s in scene.get('visitors', {}).get('spots', []):
        if s.get('site') in sites: pt(sites[s['site']], 'visitors')
        elif s.get('atM') is not None: pt(s, 'visitors')
    for h in scene.get('heroes', []): pt(h, 'heroes')
    for h in scene.get('levelPads', []): pt(h, 'heroes')
    # the models placed by hand (scene "place"); not the fillers — a fence, a wall or a lamp set out in a row (over FILLER_N of one)
    P = scene.get('place', []); used = {}
    for q in P: used[q.get('asset')] = used.get(q.get('asset'), 0) + 1
    for q in P:
        if used[q.get('asset')] <= FILLER_N: pt(q, 'placed')
    # life: the moving set pieces (not the bird flocks) and the herds (not the birds)
    L = scene.get('life', {})
    for m in L.get('movers', []):
        if m.get('kind') == 'flock': continue
        for key in ('center', 'berth'):
            if key in m: ring(m[key], (max(m['r']) if isinstance(m.get('r'), list) else m.get('r')) or 0, 'movers')
        for p in m.get('path', []): pt(p, 'movers')
    for l in L.get('lighthouses', []): pt(l, 'heroes')
    for k, v in L.items():
        if k in ('movers', 'lighthouses', 'moments') or k in BIRDS or not isinstance(v, list): continue
        for h in v: ring(h, h.get('radiusM', 0) / 2, 'herds')
    for m in L.get('moments', []):
        if m.get('kind') not in ('flock', 'birds', 'duck', 'raven', 'eagle'): pt(m, 'herds')
    # the OSM places file (buildings near the road, lifts, dams; not the power lines)
    if scene.get('placesFile'):
        raw = gzip.decompress(open(os.path.join(R, scene['placesFile']), 'rb').read())
        n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n])
        for b in H.get('buildings', []): add('buildings', (b[0], b[1]))
        for l in H.get('lifts', []):
            for p in l['pts']: add('lifts', tuple(p))
        for d in H.get('dams', []):
            for p in d['pts']: add('dams', tuple(p))
    # a city scene's own city data (Osnabrück): its buildings and the route's bridges
    if scene.get('cityData'):
        C = json.load(open(os.path.join(R, scene['cityData'])))
        B, o, U = C.get('buildings') or {}, C['origin'], C['unit']
        if B.get('count'):
            st = np.frombuffer(base64.b64decode(B['starts']), np.uint32)
            q = np.frombuffer(base64.b64decode(B['xy']), np.int16).reshape(-1, 2)
            for k in range(B['count']):
                r = q[st[k]:st[k + 1]]; add('buildings', (o[0] + r[:, 0].mean() * U, o[1] + r[:, 1].mean() * U))
        for b in C.get('routeBridges', []): T.setdefault('bridges', []).extend(span(b['fromM'], b['toM']))
    # its extras (Osnabrück: the Hauptbahnhof's garage, canopies and shelters, the Schlossgarten's fountain and
    # playground, the TSG ground) — not their grass, trees, hedges, paths or woods
    if scene.get('extrasFile'):
        E = json.load(open(os.path.join(R, scene['extrasFile'])))
        keep = {'hbf': ('garage', 'canopies', 'shelters', 'busStops', 'bikeParking'), 'garden': ('fountain', 'playground', 'courtyard', 'boules', 'benches'), 'works': ('pitch',)}
        def deep(v):
            if isinstance(v, (list, tuple)) and len(v) >= 2 and all(isinstance(t, (int, float)) for t in v[:2]) and abs(v[0]) <= 90: add('extras', (v[0], v[1]))
            elif isinstance(v, dict):
                for w in v.values(): deep(w)
            elif isinstance(v, list):
                for w in v: deep(w)
        for grp, keys in keep.items():
            for k in keys: deep(E.get(grp, {}).get(k))
    return T


def scene_measure(sid, gaps_n=8, quiet=False):
    """One scene's row: (rows [(id, km, empty share, longest m, ok)], bad [ids past the limits])."""
    cfg = scene_config(sid)
    scene, lat, lon, dist = scene_route(sid)
    lat0, lon0 = lat.mean(), lon.mean()
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    x, y = (lon - lon0) * kx, (lat - lat0) * ky
    things = {k: v for k, v in scene_things(sid, scene, lat, lon, dist).items() if k not in cfg['exclude']}
    pts = []
    for v in things.values():
        for p in v:
            if p[0] == 'm':   # a route metre (+ lateral, right of the riding direction)
                s = min(max(p[1], 0), dist[-1]); i = min(len(dist) - 2, int(np.searchsorted(dist, s, 'right')) - 1)
                f = (s - dist[i]) / ((dist[i + 1] - dist[i]) or 1)
                fx, fy = x[i + 1] - x[i], y[i + 1] - y[i]; n = math.hypot(fx, fy) or 1
                pts.append((x[i] + fx * f + fy / n * p[2], y[i] + fy * f - fx / n * p[2]))
            else: pts.append(((p[1] - lon0) * kx, (p[0] - lat0) * ky))
    T = cKDTree(np.array(pts) if pts else np.zeros((1, 2)) + 1e9)
    tgt = np.arange(0, dist[-1], STEP_M); idx = np.searchsorted(dist, tgt).clip(0, len(dist) - 1)
    empty = T.query(np.c_[x[idx], y[idx]])[0] > NEAR_M
    longest, k, gaps = 0, 0, []
    while k < len(tgt):
        if not empty[k]: k += 1; continue
        j = k
        while j + 1 < len(tgt) and empty[j + 1]: j += 1
        ln = tgt[j] - tgt[k] + STEP_M; longest = max(longest, ln)
        if ln >= 800: gaps.append((ln, tgt[k] / 1000))
        k = j + 1
    ok = bool(empty.mean() <= cfg['limit'] and longest <= cfg['gapM'])
    out = (lambda *a: None) if quiet else print
    out(f"{sid} (route scene): {len(pts)} things ({', '.join(f'{k} {len(v)}' for k, v in sorted(things.items()))}); "
        f"limits {cfg['limit'] * 100:.0f} % / {cfg['gapM'] / 1000:.1f} km" + (f" — {cfg['note']}" if cfg.get('note') else ''))
    out(f"{'route':24s} {'km':>6s}  empty   longest")
    out(f"{sid:24s} {dist[-1] / 1000:6.1f}  {empty.mean() * 100:4.0f} %  {longest / 1000:4.1f} km {'' if ok else '  ✗'}")
    out('\nlongest empty stretches:')
    for ln, a in sorted(gaps, reverse=True)[:gaps_n]: out(f"  at {a:6.1f} km  {ln / 1000:4.1f} km")
    return [(sid, dist[-1] / 1000, float(empty.mean()), longest, ok)], ([] if ok else [sid])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--map', default=None); ap.add_argument('--scene', default=None)
    ap.add_argument('--all', action='store_true'); ap.add_argument('--gaps', type=int, default=8); ap.add_argument('--config', default=None)
    a = ap.parse_args()
    global CFG_PATH
    if a.config: CFG_PATH = os.path.abspath(a.config)
    C = json.load(open(CFG_PATH))
    scenes = list(C.get('scenes', {}))
    if a.scene or (a.map and a.map in scenes and a.map not in C['maps']): maps = [a.scene or a.map]
    elif a.all or not a.map: maps = list(C['maps']) + scenes
    else: maps = [a.map]
    failed = []
    for m in maps:
        _, bad = (scene_measure if m in scenes or a.scene else measure)(m, a.gaps)
        if bad: print(f"\n✗ {m}: past the limits: {', '.join(bad)}\n"); failed.append(m)
        else: print(f'\n✓ {m}: every ride within its limits\n')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
