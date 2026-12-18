"""What really stands along a route, metre by metre, from OpenStreetMap. [route polish, 18 Dec 2026]
   python3 tools/polish/facts.py trollstigen [--within 450] > facts.txt      fetches the map extract first if it isn't here (a few minutes)
Each line: metre along the ride · metres to the side (+ right, − left; approximate where the road doubles back) · what · size · tags."""
import json, math, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); rid = sys.argv[1]; R = int(sys.argv[sys.argv.index('--within') + 1]) if '--within' in sys.argv else 450
item = next(r for r in json.load(open(f'{ROOT}/routes/parks/index.json')) if r['id'] == rid); f = f'{ROOT}/tools/.cache/osm-{rid}/features.json'
if not os.path.exists(f): subprocess.run([sys.executable, 'tools/fetch_osm_corridor.py', rid], cwd=ROOT, check=True, stdout=sys.stderr)
L = [(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([^"]+)" lon="([^"]+)"', open(f'{ROOT}/{item["file"]}').read())]; k = math.cos(math.radians(L[0][0])) * 111320
X = [(b * k, a * 111320) for a, b in L]; S = [0]
for p, q in zip(X, X[1:]): S.append(S[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
cells = {}
for i, p in enumerate(X): cells.setdefault((int(p[0] // 500), int(p[1] // 500)), []).append(i)
def near(la, lo):
    x, y = lo * k, la * 111320; c = (int(x // 500), int(y // 500)); I = [i for a in (-1, 0, 1) for b in (-1, 0, 1) for i in cells.get((c[0] + a, c[1] + b), [])]
    if not I: return None
    i = min(I, key=lambda i: (X[i][0] - x) ** 2 + (X[i][1] - y) ** 2); a, b = X[max(0, i - 1)], X[min(len(X) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; w = math.hypot(x - X[i][0], y - X[i][1])
    return round(S[i]), round(math.copysign(w, (x - X[i][0]) * dy - (y - X[i][1]) * dx))
DROP = re.compile(r'^(source|created_by|note|layer|wikidata|wikipedia|addr:|ref:|name:(?!en$)|KSJ2|check_date|website|phone|opening|operator|start_date|building:levels:|survey|fixme|import)'); rows = []; plain = {}
for kind, v in json.load(open(f)).items():
    if not isinstance(v, list): continue
    for q in v:
        t = {a: b for a, b in (q.get('tags') or {}).items() if not DROP.match(a)}; p = q.get('ring') or q.get('pts') or ([[q['lat'], q['lon']]] if 'lat' in q else [])
        if not p: continue
        n = near(sum(z[0] for z in p) / len(p), sum(z[1] for z in p) / len(p))
        if kind == 'lines' or len(p) > 60: n = min((m for m in (near(*z) for z in p[:: max(1, len(p) // 40)]) if m), key=lambda m: abs(m[1]), default=None)
        if not n or abs(n[1]) > R: continue
        size = f"{(max(z[1] for z in p) - min(z[1] for z in p)) * k:.0f}x{(max(z[0] for z in p) - min(z[0] for z in p)) * 111320:.0f} m" if len(p) > 2 else ''
        if kind == 'buildings' and 'name' not in t and t.get('building') in ('yes', 'house', 'detached', 'residential', 'garage', 'shed', 'cabin', 'apartments', 'hut', 'garages', 'roof', None) and len(t) < 3: b = n[0] // 500; plain.setdefault(b, []).append((t.get('building', 'yes'), abs(n[1]))); continue
        if kind == 'lines' and not any(w in t for w in ('name', 'tunnel', 'bridge', 'waterway', 'railway', 'aerialway', 'barrier')): continue
        if kind == 'points' and t.get('highway') and 'name' not in t and t['highway'] not in ('rest_area',): continue
        if kind == 'areas' and not ('name' in t or abs(n[1]) < 40): continue
        rows.append((n[0], n[1], kind, size, ' '.join(f'{a}={b}' for a, b in t.items())[:170]))
seen = {}
for r in sorted(rows):
    key = (r[2], r[4], r[0] // 300)
    if key in seen: continue
    seen[key] = 1; print(f'{r[0]:6} {r[1]:+5}  {r[2]:9} {r[3]:12} {r[4]}')
print('\nPlain houses, per 500 m (how many within 60 m of the road / in all):')
for b, v in sorted(plain.items()): print(f'{b * 500:6}  {sum(d < 60 for _, d in v)} / {len(v)}')
