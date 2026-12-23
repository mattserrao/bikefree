#!/usr/bin/env python3
"""The fields between the road and the cliffs fall towards the sea, km 4.4 to 17.3 (the owner, 23 Dec 2026: "slope the fields only": the coastline stays), and each stack stands on a shelf the swell breaks on.
    python3 tools/build_terrain_grid.py apostles && python3 tools/cliff_edge.py apostles && python3 tools/apostles/ground.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sea_slope import run, Way
from apostles.stacks import STACKS

s = lambda a, b, fall, floor, **o: dict(fromM=a, toM=b, fall=fall, floorM=floor, **o)
SLOPES = [s(5600, 8880, .30, 26, startM=8.5, easeM=140), s(4350, 6000, .085, 20), s(8600, 10500, .12, 9, startM=11), s(10350, 12350, .09, 4, startM=11), s(12150, 13500, .13, 12, startM=11), s(13300, 15300, .085, 20), s(15000, 17440, .115, 24, startM=11, easeM=170)]

if __name__ == '__main__': W = Way('apostles'); run('apostles', SLOPES, [(*W.at(q['atM'], q['right']), q['r'] * 1.15, .3) for q in STACKS] + [(-38.6490, 143.0680, 60, -1.5), (-38.6292, 143.0222, 60, -1.5)])
