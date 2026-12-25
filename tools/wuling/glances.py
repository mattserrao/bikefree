#!/usr/bin/env python3
"""The camera's slow turns on Wuling Pass, written into tools/sights/glances.json (tools/finish.py puts them in the scene):   python3 tools/wuling/glances.py && python3 tools/iconic_scenes.py wuling"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from wuling.way import WAY as W
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sights', 'glances.json')


def look(name, a, b, brg, km, mx, **o):
    """From metre a to b towards a compass bearing, so far away (km), no more than mx degrees off the road."""
    x, y = W.xy((a + b) / 2); la, lo = W.ll(x + math.sin(math.radians(brg)) * km * 1000, y + math.cos(math.radians(brg)) * km * 1000); return {'name': name, 'fromM': a, 'toM': b, 'lat': round(la, 5), 'lon': round(lo, 5), 'topM': 0, 'maxDeg': mx, 'backM': 4, 'wideDeg': 6, 'easeM': 70, 'clearM': 90, **o}
G = [look('The farmer’s lift', 1945, 1978, 236, .05, 30, topM=6, clearM=30, easeM=40, wideDeg=2, backM=2), look('Mikado pheasants', 3262, 3284, 0, .01, 14, clearM=0, easeM=30, wideDeg=0, backM=0),look('Through the gap', 3170, 3250, 170, 6, 34, easeM=50), look('White between the firs', 5470, 5580, 95, 5, 44, easeM=55), look('Out of the wood, down on the cloud', 7120, 7260, 92, 9, 62, riseM=4, clearM=420), look('The white sea below the ridge', 9330, 9520, 96, 9, 66, riseM=4), look('Qilai over the cloud', 10560, 10700, 105, 8, 60, riseM=3.5), look('The hillside in flower', 11600, 11760, 60, .12, 34, topM=26, easeM=60), look('East from Mount Shimen', 12320, 12420, 104, 8, 56, easeM=55, riseM=3.5), look('The peaks in the west', 13880, 14000, 236, 9, 40, riseM=2.2, easeM=70)]


for g, (m, r) in ((G[0], (1995, -10)), (G[1], (3292, 6))): g['lat'], g['lon'] = W.at(m, r)      # (the finds themselves)
G[1].pop('clearM')


def main():      # (only this route's lines: the rest of the file stays to the letter)
    t = open(P).read(); body = json.dumps(G, ensure_ascii=False, indent=1).replace('\n', '\n '); m = re.search(r'( *"wuling": )\[.*?\n \]', t, re.S)
    if m: t = t[:m.start()] + m.group(1) + body + t[m.end():]
    else: i = t.rindex('}'); t = t[:i].rstrip() + ',\n "wuling": ' + body + '\n' + t[i:]
    json.loads(t); open(P, 'w').write(t)


if __name__ == '__main__': main()
