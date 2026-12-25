#!/usr/bin/env python3
"""Which of the map's houses go (blank tower blocks, sheds in the way of a view, what stands where a tower or the square stands now) → tools/meteora/none.json, for the scene's "places": { "none" }.
  python3 tools/meteora/houses.py && python3 tools/greece_scenes.py meteora && python3 tools/drop_houses.py meteora      (it reads the places file as it is: after a drop the list only grows)"""
import gzip, json, math, os, struct, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from meteora import Road, SQUARE
from meteora.towers import TOWERS, HOUSES
F = os.path.join(ROOT, 'tools/meteora/none.json')


def main():
    W = Road(); raw = gzip.decompress(open(os.path.join(ROOT, 'routes/scenes/meteora-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; B = json.loads(raw[8:8 + n])['buildings']; out = {tuple(q) for q in (json.load(open(F)) if os.path.exists(F) else [])}; was = len(out); sx, sy = W.pos(*SQUARE)
    for b in B:
        P = np.array(b[2], float).reshape(-1, 2) / 10; w = float(np.ptp(P, axis=0).max()); r, m, side, _ = (float(q) for q in W.near(b[0], b[1])); x, y = W.xy(b[0], b[1]); go = math.hypot(x - sx, y - sy) < 92
        go |= any(math.hypot(x - t['x'], y - t['yy']) < t['r'] + 5 + w / 2 for t in [*TOWERS, *HOUSES.values()]); go |= 2700 < m < 11600 and r < 200; go |= (w > 26 and r < 330) or (w > 20 and r < 62); go |= r < 27 and any(a < m < c for a, c in ((940, 1500), (1700, 2720), (12250, 12860)))
        if go: out.add((round(b[0], 6), round(b[1], 6), 2))
    json.dump(sorted(out), open(F, 'w'), separators=(',', ':')); print(len(B), 'houses,', len(out) - was, 'more to go,', len(out), 'in all')


if __name__ == '__main__': main()
