#!/bin/bash
# The ridden line out of the running game -> tools/philadelphia/ridden.json (rd.py). Again after every change of plan.py. [philadelphia, 30 Dec 2026]
cd "$(dirname "$0")/../.." || exit 1
T=$(mktemp -d)
node tools/showcase/rshoot.mjs philadelphia "$T/a.jpg:s=60" --size 320x180 --q low --eval 'post:(() => { const E = w.route.turnS || w.route.total, q = []; for (let s = 0; s < E; s++) { const p = w.at(s, 0), r = w.at(s, 1), n = Math.hypot(r.x - p.x, r.z - p.z) || 1; q.push([+p.x.toFixed(2), +p.z.toFixed(2), +p.y.toFixed(2), +((r.x - p.x) / n).toFixed(4), +((r.z - p.z) / n).toFixed(4)]); } return { end: +E.toFixed(2), q }; })()' > "$T/log.txt" 2>&1
python3 - "$T/log.txt" <<'P'
import json, sys
t = [l for l in open(sys.argv[1]) if l.startswith('eval ')]
if not t: print(open(sys.argv[1]).read()[-3000:]); sys.exit(1)
d = json.loads(t[-1][5:]); assert len(d['q']) > 17000; json.dump(d, open('tools/philadelphia/ridden.json', 'w'), separators=(',', ':')); print('ridden', d['end'], len(d['q']))
P
