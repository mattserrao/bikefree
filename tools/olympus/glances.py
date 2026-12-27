#!/usr/bin/env python3
"""The camera's turns on this ride, written into tools/sights/glances.json (this route's own block alone; run the scene script after it).      python3 tools/olympus/glances.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from olympus import plan
from olympus.plan import ll, ROOT
UP = lambda n, a, b, most, down, wide, **o: (n, a, b, None, down, most, {'backM': 3, 'wideDeg': wide, 'easeM': 70, **o})
SEA = lambda n, a, b, most, wide, **o: (n, a, b, 'sea', 1000, most, {'backM': 1, 'wideDeg': wide, 'easeM': 45, **o})
AT = lambda n, a, b, at, top, most, **o: (n, a, b, at, top, most, {'easeM': 40, 'backM': 0, 'wideDeg': -4, **o})
TURNS = [UP('Between the watchers', 1250, 1450, 24, 900, -8, liftM=.4, downDeg=-9), AT('The feast of Dionysus', 2235, 2306, (2326, 26), 4, 34, wideDeg=0), SEA('Poseidon in the bay', 2975, 3060, 24, -20, liftM=2.2, downDeg=0), AT('The nymphs’ spring', 4925, 4992, (5010, 24), 2, 34, wideDeg=-6), SEA('Poseidon again', 5975, 6050, 30, -16, liftM=2.2, downDeg=0), SEA('Poseidon from the pines', 6815, 6950, 26, -22, liftM=4.2, downDeg=-2),
         AT('The forge', 8300, 8392, (plan.FORGE + 14, 27), 5, 30, wideDeg=-6), UP('The palace over the stone garden', 9610, 9790, 20, 0, -20), AT('Medusa', 10255, 10385, (plan.GORGO, 33), 8, 40, wideDeg=-10), AT('The sleeping Titan', 11310, 11520, (plan.TITAN, plan.FACE), 24, 30, wideDeg=-10), UP('Over the clouds', 13765, 13880, 30, 0, -10), AT('The temple over the clouds', 15540, 15640, (plan.TEMPLE, -58), 5, 84, wideDeg=2), AT('The eagle of Zeus', 18815, 18890, (18930, 20), 7, 24, wideDeg=-6), UP('The palace of the gods', 20260, 21200, 8, 300, -4, easeM=140, liftM=.5, downDeg=-11)]


def block():
    from olympus import way as W; out = []
    for n, a, b, at, top, most, o in TURNS: la, lo = ll(*plan.PEAK[:2]) if at is None else ll(*plan.POSEIDON) if at == 'sea' else W.at(*at); out.append({'name': n, 'fromM': a, 'toM': b, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'topM': top, 'maxDeg': most, **o})
    return out


if __name__ == '__main__':
    p = os.path.join(ROOT, 'tools/sights/glances.json'); t = open(p, encoding='utf8').read(); new = ' "olympus": ' + '\n'.join((' ' if i else '') + q for i, q in enumerate(json.dumps(block(), ensure_ascii=False, indent=1).split('\n'))); a = t.index(' "olympus"'); b = t.index('\n ]', a) + 3; t = t[:a] + new + t[b:]; json.loads(t); open(p, 'w', encoding='utf8').write(t); print(len(TURNS), 'turns')
