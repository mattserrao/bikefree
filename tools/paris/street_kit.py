#!/usr/bin/env python3
"""[paris treatment, 23 Dec 2026] What stands in Paris's streets, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py).
Cars, bicycles and benches come from Tokyo's and Central Park's kits; the city's own things are added to EXTRA.
  python3 tools/paris/street_kit.py      → models/paris/street.json"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, STRINGS, GLOW, REACH, FOOT = {}, {}, {}, {}, {}


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); C = json.load(open(P('models/nyc/park-street.json')))['assets']; A = {n: T['assets'][n] for n in ('sedan', 'suv', 'hatch', 'truck', 'bus', 'motobike', 'bikes', 'cafe', 'scooter') if n in T['assets']}
    A['parkbench'] = C['parkbench']
    for n, f in EXTRA.items(): A[n] = two(f)
    json.dump({'format': T['format'], 'note': 'Paris: tools/paris/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(P('models/paris/street.json'), 'w'), separators=(',', ':'))
    print(len(A), 'things,', os.path.getsize(P('models/paris/street.json')) // 1024, 'KB')


if __name__ == '__main__': main()
