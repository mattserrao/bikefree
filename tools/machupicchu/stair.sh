#!/bin/bash
# The stair's heights, read off the ground as the game draws it (run after ground.py, then kit.py and the scene script).      bash tools/machupicchu/stair.sh
cd "$(dirname "$0")/../.."; O=$(mktemp -d)
Q=$(cd tools && python3 -c "
import json, numpy as np
from machupicchu import land, stairs as t
print(json.dumps([[round(float(s), 1), *land.latlon(*t.place(s))] for s in np.arange(t.CROSS[0][0], t.CROSS[-1][0] + 1, 1.5)]))")
node tools/showcase/rshoot.mjs machupicchu "$O/x.jpg:s=5542" --size 320x180 --eval "post:JSON.stringify($Q.map((p) => { const q = w.proj.toLocal(p[1], p[2]); return [p[0], +w.terrain.heightAt(q.x, q.z).toFixed(2)]; }))" | grep '^eval' | python3 -c "
import sys, json
a = json.loads(json.loads(sys.stdin.read()[5:])); json.dump({'s': [q[0] for q in a], 'h': [q[1] for q in a]}, open('tools/machupicchu/stair.json', 'w'), separators=(',', ':')); print(len(a), 'heights')"
