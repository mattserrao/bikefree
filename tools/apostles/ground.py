#!/usr/bin/env python3
"""The fields between the road and the cliffs fall towards the sea, km 4.4 to 17.3 (the owner, 23 Dec 2026: "slope the fields only": the coastline stays), and each stack stands on a shelf the swell breaks on.
    python3 tools/build_terrain_grid.py apostles && python3 tools/cliff_edge.py apostles && python3 tools/apostles/ground.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sea_slope import run, Way
from apostles.stacks import STACKS

s = lambda a, b, fall, floor, **o: dict(fromM=a, toM=b, fall=fall, floorM=floor, **o)
SLOPES = [s(5600, 8880, .30, 26, startM=8.5, easeM=140), s(4350, 6000, .085, 20), s(8600, 10500, .12, 9, startM=11), s(10350, 12350, .09, 4, startM=11), s(12150, 13500, .14, 9, startM=11, reachM=1250), s(12880, 13560, .27, 9, startM=16, reachM=1250, easeM=160), s(13300, 15300, .085, 20), s(15000, 17440, .115, 24, startM=11, easeM=170)]

# the Sherbrooke River from the road's bridge to its mouth (OpenStreetMap), full of the tide
RIVER = [(-38.64002, 143.06462), (-38.64036, 143.06443), (-38.64076, 143.06372), (-38.64116, 143.06328), (-38.64186, 143.06263), (-38.64206, 143.0622), (-38.64173, 143.06098), (-38.64172, 143.06058), (-38.64191, 143.05998), (-38.64281, 143.05915), (-38.64302, 143.05869), (-38.64302, 143.0581), (-38.643, 143.05792), (-38.6434, 143.0572), (-38.6440, 143.0567)]
# Loch Ard Gorge from its beach to the open sea (OpenStreetMap's beach; the grid's cells were too coarse for the inlet)
GORGE = [(-38.64655, 143.07080), (-38.64700, 143.07085), (-38.6477, 143.07125), (-38.6486, 143.0717)]

if __name__ == '__main__': W = Way('apostles'); run('apostles', SLOPES, [(*W.at(q['atM'], q['right']), q['r'] * 1.15, .3) for q in STACKS] + [(-38.6490, 143.0680, 60, -1.5), (-38.6292, 143.0222, 60, -1.5)], [(RIVER, 17, 46, -2.6), (GORGE, 44, 70, -3)])
