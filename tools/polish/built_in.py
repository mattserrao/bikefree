#!/usr/bin/env python3
"""People and trees built into a placed model near the road: they are pegs and blocks beside the game's own figures and grown trees, and appear with the model's near level.
[tokyo marquee, 19 Dec 2026] (Tokyo's pavements had 490 pegs and 320 ball-shaped ginkgos in them; the checks of that day counted triangles.)

    python3 tools/polish/built_in.py [route …] [--within 25]        exit 1 when there are any; the remedy: life/street-people.js, raceDay, treeRows
"""
import ast, glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); a = sys.argv[1:]; W = float(a.pop(a.index('--within') + 1)) if '--within' in a else 25; a = [x for x in a if x != '--within']
FOLK, TREE = re.compile(r'^(person|people|folk|figure|walker|persona|gente)$'), re.compile(r'^(icho|sakura|tree|broadleaf|plane_tree|palm|albero|arbre)$'); has = {}
for f in glob.glob(os.path.join(R, 'tools/blender/**/*.py'), recursive=True):
    for n in ast.parse(open(f).read()).body:
        if isinstance(n, ast.FunctionDef):
            c = [x.func.id for x in ast.walk(n) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)]; p, t = sum(bool(FOLK.match(q)) for q in c), sum(bool(TREE.match(q)) for q in c)
            if (p or t) and not FOLK.match(n.name) and not TREE.match(n.name): has[(os.path.basename(os.path.dirname(f)), n.name)] = ('people ' * bool(p) + 'trees' * bool(t)).strip()
LIFTED = set()   # [people v2] models whose pegs are out and whose places the game's own figures take (tools/people/lift_people.py)
for f in glob.glob(os.path.join(R, 'models/*/*.json')):
    m = re.search(r'"lifted":\[([^\]]*)\]', open(f).read()); LIFTED |= set(re.findall(r'"([^"]+)"', m[1])) if m else set()
names = {n: v for (_, n), v in has.items()}; bad = 0
# [visual review, 21 Dec 2026] a builder is looked up in its own kit's folder (andes' mirador has no people, colombia's has), and vehicles that
# vehicles/regional.py now builds (regional.swap) carry none: before this, 7 of 8 routes reported were other kits' namesakes or rebuilt cars
SWAPPED = set(re.findall(r"^\s+'([a-z0-9]+)':\s*lambda", open(os.path.join(R, 'tools/blender/vehicles/regional.py')).read(), re.M))
KIT = {}
for f in glob.glob(os.path.join(R, 'models/*/*.json')):
    for k in re.findall(r'"([a-z]+_[a-z0-9]+)":\s*\{"position"', open(f).read()): KIT.setdefault(k, os.path.basename(os.path.dirname(f)))
def built(asset):
    k = asset.split('_', 1)[-1]
    if k in SWAPPED: return None
    d = KIT.get(asset)
    if d and any(dd == d for dd, _ in has) : return has.get((d, k))
    return names.get(k)
for f in sorted(glob.glob(os.path.join(R, 'routes/scenes/*.json'))):
    rid = os.path.basename(f)[:-5]
    if a and rid not in a: continue
    s = json.load(open(f)); n = {}
    if not isinstance(s.get('place'), list): continue
    for p in s['place']:
        k = p.get('asset', '').split('_', 1)[-1]
        if built(p.get('asset', '')) and p['asset'] not in LIFTED and p.get('lateralM') is not None and p['lateralM'] <= W: n[p['asset']] = n.get(p['asset'], 0) + 1
    if n: bad += 1; print(f"{rid}: " + ', '.join(f'{k} ×{v} ({built(k)})' for k, v in sorted(n.items(), key=lambda q: -q[1])))
print(f'{bad} route(s) with people or trees built into models near the road'); sys.exit(1 if bad else 0)
