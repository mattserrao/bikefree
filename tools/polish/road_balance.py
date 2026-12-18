"""Keeps every route's asphalt a warm-to-neutral grey of a fair brightness in its own light. [route polish, 18 Dec 2026; owner: the road reads purple and dark]
   python3 tools/polish/road_balance.py <photo folder> [route …]     measures the road in Balanced photos (taken with the table as it is now) and
                                                                     writes js/world/toolbox/road-balance.js; run it once more after new photos to settle
A golden sun with a violet sky turns grey asphalt purple, a cool morning blue: each route gets a factor for red, green and blue on its road only."""
import glob, json, os, re, sys
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = f'{ROOT}/js/world/toolbox/road-balance.js'
old = {m[0]: [float(x) for x in m[1].split(',')] for m in re.findall(r"^  (?:'|\")?([^'\":]+)(?:'|\")?: \[([^\]]+)\]", open(OUT).read(), re.M)} if os.path.exists(OUT) else {}
SKIP = {'uyuni', 'deathroad', 'osnabrueck', 'roubaix'}; table = dict(old)      # (earth, salt, sett)
for r in sys.argv[2:] or sorted(os.listdir(sys.argv[1])):
    f = f'{ROOT}/routes/scenes/{r}.json'; V = []
    if r in SKIP or not os.path.exists(f): continue
    S = json.load(open(f)); title = S.get('title') or S.get('region')
    for p in glob.glob(f'{sys.argv[1]}/{r}/*.jpg'):
        if '@' in p: continue
        i = cv2.imread(p); h, w = i.shape[:2]; V.append(i[int(h * .8):int(h * .95), int(w * .6):int(w * .7)].reshape(-1, 3).mean(0)[::-1])
    if not V or not title: continue
    v = np.median(V, 0); L = float(v @ [.3, .59, .11]); night = json.load(open(f)).get('timeOfDay') == 'night'
    want = min(125, max(L, 36 if night else 68)); dr = min(15, max(-4, v[0] - v[1])); db = min(6 if not night else 14, max(-14, v[2] - v[1])); g = want - .3 * dr - .11 * db; t = np.array([g + dr, g, g + db])
    m = np.clip((t / np.maximum(v, 8)) ** 1.0, .6, 1.8) * np.array(table.get(title, [1, 1, 1])); m = np.clip(m, .5, 2.2)
    if np.abs(m - 1).max() < .05: table.pop(title, None); continue
    table[title] = [round(float(x), 2) for x in m]; print(f'{r:16} {v.round()} → {t.round()}  × {table[title]}')
open(OUT, 'w').write("// Written by tools/polish/road_balance.py from photos: a route's own factor (red, green, blue) on its asphalt, so that it stays a fair, neutral to\n// warm grey in the route's light (a golden sun under a violet sky turned it purple). Keyed by the scene's title; region.js multiplies it in.\nexport const ROAD_BALANCE = {\n" + ''.join(f"  {json.dumps(k, ensure_ascii=False)}: [{', '.join(map(str, v))}],\n" for k, v in sorted(table.items())) + '};\n')
