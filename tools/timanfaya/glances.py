#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/timanfaya/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from timanfaya import plan, way as W
from timanfaya.plan import ROOT, ll
C = {c[0]: c for c in plan.cones()}
def T(name, a, b, spot, top, most, **o): return dict(name=name, a=a, b=b, spot=spot, top=top, most=most, o={'easeM': 45, 'wideDeg': 2, 'backM': 1, **o})
TURNS = [T('The church of Yaiza', 655, 735, ('m', 731, 36), 9, 34, easeM=35), T('The white wine house', 3225, 3318, ('m', 3330, -20), 4, 26, easeM=40), T('Up the slope of La Geria', 2700, 2860, ('m', 2900, 70), 14, 30, easeM=50, riseM=3.2), T('A chapel in the black', 5850, 5945, ('m', 5962, 24), 4, 26, easeM=35),
         T('Into the red crater', 8390, 8560, ('xy', *C['Caldera Roja'][1:3]), 70, 44, easeM=60, liftM=7, backM=2), T('The camels pass', 8270, 8375, ('m', 8480, 14.5), 2, 18, easeM=40), T('A lake without a bottom', 10742, 10880, ('m', 10850, -26), -2, 46, easeM=38, riseM=.6),
         T('The salt of Janubio', 12090, 12340, ('xy', *plan.SALT['c']), 61, 64, easeM=60, liftM=13, backM=2), T('The green lagoon', 13030, 13200, ('xy', *plan.LAGOON['c']), 0, 62, easeM=55, liftM=9, backM=2), T('The sun goes down', 13430, 13620, ('m', 13580, -400), 6, 46, easeM=60), T('Lava runs into the sea', 14700, 14880, ('xy', -5230, 5700), 12, 34, easeM=55, liftM=3), T('The river of fire', 17760, 17900, ('m', 17920, -17), -1, 24, easeM=45, riseM=1.6), T('Over the burning arm', 18290, 18400, ('m', 18425, 27), -2, 34, easeM=30, riseM=1.5)]


def block():
    out = []
    for t in sorted(TURNS, key=lambda t: t['a']): s = t['spot']; la, lo = W.at(s[1], s[2]) if s[0] == 'm' else ll(s[1], s[2]); out.append({'name': t['name'], 'fromM': t['a'], 'toM': t['b'], 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': t['top'], 'maxDeg': t['most'], **t['o']})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "timanfaya": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n')))
    if '"timanfaya"' in t: a = t.index(' "timanfaya"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]
    else: a = t.index('{\n') + 2; t = t[:a] + new + ',\n' + t[a:]
    json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
