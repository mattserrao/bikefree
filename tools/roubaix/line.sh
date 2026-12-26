#!/bin/bash
# The road's height as the running game has it (it eases the file's), every 5 m → tools/roubaix/line.json, for what must meet the road: bridges, puddles, pennants. After a change to plan.py's heights. [roubaix treatment]
cd "$(dirname "$0")/../.."; T=$(mktemp -d)
node tools/showcase/rshoot.mjs roubaix "$T/q.jpg:s=60" --size 320x180 --eval "post:Array.from({length:4437},(_,i)=>+w.at(i*5,0).y.toFixed(2))" | sed -n 's/^eval //p' > "$T/l.json" && [ -s "$T/l.json" ] && cp "$T/l.json" tools/roubaix/line.json && wc -c tools/roubaix/line.json
