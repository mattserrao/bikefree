#!/usr/bin/env python3
"""The camera's slow turns on Haleakalā, written into tools/sights/glances.json (tools/finish.py puts them in the scene; tools/sights/write.mjs would find others):   python3 tools/haleakala/glances.py && python3 tools/iconic_scenes.py haleakala"""
import json, os
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sights', 'glances.json')
C = lambda name, a, b, la, lo, mx, **o: {'name': name, 'fromM': a, 'toM': b, 'lat': la, 'lon': lo, 'topM': 0, 'maxDeg': mx, 'backM': 3, 'wideDeg': 8, 'easeM': 70, **o}
G = [C('Down on the cloud', 6060, 6260, 20.790, -156.262, 40), C('The first window into the crater', 11480, 11615, 20.7384, -156.2076, 62, topM=60, liftM=4.6, backM=9, easeM=48), C('The shadow in the ring', 12560, 13030, 20.7385, -156.330, 50, topM=1150, liftM=2, riseM=3, easeM=90),
     C('The crater from the rim', 15080, 15420, 20.7160, -156.2240, 74, topM=470, liftM=4.2, backM=9, easeM=90), C('The rim again', 15960, 16240, 20.7180, -156.2200, 74, topM=470, liftM=4.2, backM=9, easeM=80), C('Once more before the ramp', 17010, 17190, 20.7180, -156.2190, 78, topM=470, liftM=4.2, backM=8, easeM=55), C('The great crater', 16660, 16890, 20.7180, -156.2190, 62, topM=470, liftM=4.2, backM=9, easeM=60)]


def main():      # (only this route's lines: the rest of the file stays to the letter)
    import re
    t = open(P).read(); m = re.search(r'( *"haleakala": )\[.*?\n \]', t, re.S) or re.search(r'( *"haleakala": )\[.*?\n\s*\](?=,|\n)', t, re.S); body = json.dumps(G, ensure_ascii=False, indent=1).replace('\n', '\n '); t = t[:m.start()] + m.group(1) + body + t[m.end():]; json.loads(t); open(P, 'w').write(t)


if __name__ == '__main__': main()
