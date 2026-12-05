#!/usr/bin/env python3
"""Osnabrück detail pass 4: fetch the OSM tiles round the Hauptbahnhof, the Schlossgarten and the Schoeller works into the city
builder's own tile cache (tools/.cache/osm-osnabrueck/t_<x>_<y>.osm, lattice origin 7.97, 52.258, 0.01 x 0.008 deg), through the
main OSM API (Overpass mirrors are not reachable from the build machine). A tile the API refuses as too big (400) is split in four
(t_<x>_<y>_<depth>/…, read by osnabrueck_extras.py only)."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from citylib import net, osm_source

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FOLDER = os.path.join(ROOT, 'tools', '.cache', 'osm-osnabrueck')
OW, OS, DX, DY = 7.97, 52.258, 0.01, 0.008
AREAS = {'hbf': (8, 9, 1, 2), 'schloss': (7, 7, 0, 1), 'works': (13, 16, 0, 4)}   # x0, x1, y0, y1 (inclusive)


def fetch(x, y, depth=0, sx=0, sy=0):
    d = 2 ** depth
    la, lo = OS + y * DY + sy * DY / d, OW + x * DX + sx * DX / d
    name = f't_{x}_{y}.osm' if depth == 0 else f't_{x}_{y}_{depth}_{sx}_{sy}.osm'
    path = os.path.join(FOLDER, name)
    if os.path.exists(path) and os.path.getsize(path) > 200: return
    url = osm_source.map_url(round(la, 6), round(lo, 6), round(la + DY / d, 6), round(lo + DX / d, 6), None, fmt=None)
    print('fetching', name, url, flush=True)
    try:
        net.write_atomic(path, net.http_get(url, pause=1.5, timeout=240))
    except Exception as e:
        if getattr(e, 'code', 0) in (400, 509) and depth < 3:
            print('  too big: splitting'); 
            for a in (0, 1):
                for b in (0, 1): fetch(x, y, depth + 1, sx * 2 + a, sy * 2 + b)
        else: raise


if __name__ == '__main__':
    os.makedirs(FOLDER, exist_ok=True)
    for key in (sys.argv[1:] or AREAS):
        x0, x1, y0, y1 = AREAS[key]
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1): fetch(x, y)
