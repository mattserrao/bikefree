#!/usr/bin/env python3
"""[london treatment, 23 Dec 2026] A city lap in metres, for any route: its line, how far off its other pass runs, the map's houses beside it and the streets that leave it. The finding is Paris's (tools/paris/junctions.py), read here with the
route's own files and the engine's earth radius (6,378,137 m, js/world/toolbox/core/geo.js), so that what is placed by these metres stands where the world has it.
  from city_lap import city;  C = city('london');  M = C.Lap();  M.at(m) M.dir(m) M.right(m) M.off(m, lat, along) M.y(m) M.find(x, z) M.other(m) M.ll(x, z);  C.houses(M)
  python3 tools/city_lap.py <route id> [-v]      → tools/<route id>/junctions.json: the streets that leave the lap (scene avenue.streets, made by the route's own road.py). Needs tools/.cache/osm-<id> and the built places"""
import importlib.util, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CITIES = {}


def city(rid):
    if rid in CITIES: return CITIES[rid]
    spec = importlib.util.spec_from_file_location(f'city_lap_{rid}', os.path.join(ROOT, 'tools/paris/junctions.py')); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
    C.R_ = 6378137 * math.pi / 180; C.P = lambda *a: os.path.join(ROOT, *(q.replace('paris', rid) for q in a)); C.OUT = os.path.join(ROOT, 'tools', rid, 'junctions.json'); Base = C.Lap
    class Lap(Base):
        def ll(s, x, z): return [round(float(s.la0 - z / C.R_), 7), round(float(s.lo0 + x / s.kx), 7)]
        def right(s, m): u = s.dir(m); return np.array([-u[1], u[0]])
        def off(s, m, lat, along=0): return s.at(m) + s.right(m) * lat + s.dir(m) * along
    C.Lap = Lap; CITIES[rid] = C; return C


if __name__ == '__main__': city(sys.argv[1]).main()
