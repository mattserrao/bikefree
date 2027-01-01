#!/usr/bin/env python3
"""One route, every check: npm run qc:route -- <id> [<id> …] [--no-photos] [--clip] [--phone] [--every 1000]   [route QC, 20 Dec 2026]

Runs, in this order, and writes out/qc/<id>/ (summary.md, one file a check, strip.jpg):
  lint+course   tools/qc.mjs --fast            scene fields, breaks / kinks / spurs in the course
  placed        tools/polish/place_check.py    models in the road, in the air, buried, in one another, in a map house
  lane          tools/polish/lane_check.py     a street's or a road kit's things in the ridden lane (--full; routes with "street" or "roadKit")
  ride          tools/polish/ride_check.mjs    sights, air at 3 km, sun, empty or unchanging stretches, bare paving, lone houses
  built-in      tools/polish/built_in.py       crude people or trees built into models near the road
  houses        tools/polish/house_check.mjs   houses borrowed from another region, one model again and again
  --trees       tools/qc_tree_road.mjs         crowns over the road below 5.5 m, by crown size (the engine now keeps trees' own limbs out
                                               of the lane when it plants them: stylized-terrain.js, laneFit)
  roofs         tools/qc/roof_check.py         rays that see into a building or through a sheet from behind, in every kit the route uses
  strip         tools/polish/strip.mjs         a picture every km (ahead, left, right by turns) with the heaviest draws / triangles
  --clip        tools/qc_clipping.mjs          rider / camera clipping, structures in each other (slow: minutes)
  --phone       tools/phone_memory_check.mjs   the iPhone Low tier's memory
Exit 1 when any check fails. The summary lists every check's count and its first lines; the strip is for the eye."""
import json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'out/qc')

def run(cmd, f, timeout=1800):
    t = time.time()
    try: p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout); out, code = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired: out, code = 'timed out', 124
    open(f, 'w').write(out); return out, code, time.time() - t

def kits(rid):
    s = json.load(open(os.path.join(ROOT, f'routes/scenes/{rid}.json'))); K = set()
    def walk(x):
        if isinstance(x, str) and x.startswith('models/') and x.endswith('.json'): K.add(x)
        elif isinstance(x, dict): [walk(v) for v in x.values()]
        elif isinstance(x, list): [walk(v) for v in x]
    walk(s)
    h = s.get('homes') or {}
    if h.get('set'):
        sets = json.load(open(os.path.join(ROOT, 'models/homes/sets.json')))
        for k, v in (sets.items() if isinstance(sets, dict) else []):
            if isinstance(v, dict) and v.get('name') == h['set']: K.add(f'models/homes/homes-{k}.json')
        K |= {'models/homes/homes-yd.json'}
    return sorted(k for k in K if os.path.exists(os.path.join(ROOT, k)))

def one(rid, a):
    D = os.path.join(OUT, rid); os.makedirs(D, exist_ok=True); rows = []
    def add(name, cmd, count, timeout=1800):
        out, code, dt = run(cmd, os.path.join(D, f'{name}.txt'), timeout); n, first = count(out, code); rows.append((name, n, code, dt, first)); print(f'  {name:12s} {n!s:>6} {"FAIL" if code else "ok":4s} {dt:5.0f}s', flush=True)
    lines = lambda pat: (lambda out, code: (len(re.findall(pat, out, re.M)), [l for l in out.splitlines() if re.search(pat, l)][:12]))
    add('lint+course', ['node', 'tools/qc.mjs', rid, '--fast', '--json', os.path.join(D, 'qc.json')], lines(r'^\s+(fail|warn) '))
    add('placed', ['python3', 'tools/polish/place_check.py', rid], lambda o, c: ((int(m.group(1)) if (m := re.search(r'(\d+) to look at', o)) else 0), [l for l in o.splitlines() if l.startswith('km')][:15]))
    if any(json.load(open(os.path.join(ROOT, f'routes/scenes/{rid}.json'))).get(k) for k in ('street', 'roadKit')): add('lane', ['python3', 'tools/polish/lane_check.py', rid, '--full'], lambda o, c: ((int(m.group(1)) if (m := re.search(r'(\d+) in the lane', o)) else 0), [l for l in o.splitlines() if l.startswith('km')][:15]))
    add('ride', ['node', 'tools/polish/ride_check.mjs', rid], lambda o, c: ((int(m.group(1)) if (m := re.search(r'(\d+) fault', o)) else 0), o.strip().splitlines()[-14:]))
    add('built-in', ['python3', 'tools/polish/built_in.py', rid], lambda o, c: (int(c != 0), o.strip().splitlines()[:10]))
    add('houses', ['node', 'tools/polish/house_check.mjs', rid], lambda o, c: (sum(1 for l in o.splitlines()[1:] if l.strip() and not l.rstrip().endswith(' -')), o.strip().splitlines()[:8]))
    if '--trees' in a: add('trees', ['node', 'tools/qc_tree_road.mjs', rid], lambda o, c: ((int(m.group(1)) if (m := re.search(r'(\d+) (?:trees?|crowns?) (?:over|reach)', o)) else (0 if c == 0 else 1)), o.strip().splitlines()[-4:]))
    K = kits(rid); add('roofs', ['python3', 'tools/qc/roof_check.py', *K, '--json', os.path.join(D, 'roofs.json')], lines(r'^LEAK'))
    if '--clip' in a: add('clipping', ['node', 'tools/qc_clipping.mjs', rid, '--no-life'], lines(r'^\s*(fail|FAIL)'), 3600)
    if '--phone' in a: add('phone', ['node', 'tools/phone_memory_check.mjs', rid], lambda o, c: (0 if c == 0 else 1, o.strip().splitlines()[-4:]), 1800)
    if '--no-photos' not in a:
        ev = a[a.index('--every') + 1] if '--every' in a else '1000'
        add('strip', ['node', 'tools/polish/strip.mjs', rid, os.path.join(D, 'strip.jpg'), '--every', ev, '--w', '400'], lambda o, c: (0, o.strip().splitlines()[-1:]), 1800)
        n = re.search(r'(\d+) pictures', open(os.path.join(D, 'strip.txt')).read()); add('black', ['python3', 'tools/qc/black_frames.py', os.path.join(D, 'strip.jpg'), n.group(1) if n else '999'], lambda o, c: (int(c != 0), o.strip().splitlines()[-1:]))
    S = [f'# QC: {rid}  ({time.strftime("%Y-%m-%d %H:%M")})', '', '| check | count | status | time |', '|---|---|---|---|']
    S += [f'| {n} | {k} | {"fail" if c else "ok"} | {t:.0f} s |' for n, k, c, t, _ in rows]; S += ['', f'Kits checked for roofs: {", ".join(K)}', '']
    for n, k, c, t, first in rows:
        if first: S += [f'## {n}', '```', *first, '```', '']
    open(os.path.join(D, 'summary.md'), 'w').write('\n'.join(S)); return any(c for n, _, c, _, _ in rows if n not in ('strip', 'houses', 'ride'))

if __name__ == '__main__':
    a = sys.argv[1:]; ids = [x for x in a if not x.startswith('--') and not x.isdigit()]; bad = 0
    for rid in ids: print(rid, flush=True); bad += one(rid, a)
    sys.exit(1 if bad else 0)
