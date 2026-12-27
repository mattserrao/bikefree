#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/merzouga/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from merzouga import plan as P, way as W
F = json.load(open(os.path.join(W.ROOT, 'tools/merzouga/finds.json')))
def T(name, a, b, spot, top, most, **o): return dict(name=name, a=a, b=b, spot=spot, top=top, most=most, o={'easeM': 50, 'wideDeg': 2, 'backM': 1, **o})
TURNS = [T('The great well', P.WELL - 190, P.WELL - 46, ('m', P.WELL, -17), 4, 20, easeM=60, riseM=1.2), T('The stone ammonite', P.FOSSIL - 120, P.FOSSIL - 34, ('m', P.FOSSIL, 12.5), 3, 16), T('A door to the dunes', P.DOOR - 150, P.DOOR - 40, ('m', P.DOOR, -21), 5, 26, easeM=55),
         T('The lake after rain', P.LAKE - 330, P.LAKE + 190, ('m', P.LAKE + 60, -230), 20, 58, easeM=110, liftM=2.6, backM=2, wideDeg=4), T('A fox on the crest', F['fox'][0] - 110, F['fox'][0] - 26, ('xz', *F['fox'][1:]), 5, 30, easeM=45, wideDeg=-8), T('Down on a board', F['boy'][0] - 130, F['boy'][0] - 34, ('xz', *F['boy'][1:]), 6, 34, easeM=45, wideDeg=-8),
         T('Under the great sand', 33780, 34060, ('m', 34160, -620), 110, 52, easeM=90, backM=2, wideDeg=6), T('The Great Dune', 35120, 35560, ('xz', *P.SUMMIT), 200, 44, easeM=120, wideDeg=4, backM=2)]


def block():
    out = []
    for t in sorted(TURNS, key=lambda t: t['a']): s = t['spot']; la, lo = W.at(s[1], s[2]) if s[0] == 'm' else W.latlon(s[1], s[2]); out.append({'name': t['name'], 'fromM': t['a'], 'toM': t['b'], 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': t['top'], 'maxDeg': t['most'], **t['o']})
    return out


if __name__ == '__main__':
    p = os.path.join(W.ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "merzouga": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    if '"merzouga"' in t: a = t.index(' "merzouga"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index('{\n') + 2; t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
