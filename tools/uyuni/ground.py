#!/usr/bin/env python3
"""[uyuni treatment, 24 Dec 2026] The flat brought up to the salt that is ridden on, in the baked ground: it lay half a metre under the crust, so whatever stood on the ground
was sunk and whatever was lifted to the crust floated in the engine, and the shore was a step.
Run once after tools/build_terrain_grid.py uyuni (it refuses a second time):   python3 tools/uyuni/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/uyuni/ground.py'; LEVEL = 3657.0
if __name__ == '__main__':
    G = Grid(os.path.join(ROOT, 'routes/scenes/uyuni-terrain.grid.bin.gz')); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already raised: git checkout the grid first'
    lo = [float(G.coarse.min()), float(np.median(G.coarse)), float(G.coarse.max())]; G.each(lambda h, la, lon: np.maximum(h, LEVEL)); G.save(NOTE); print('was', lo, 'now', float(G.coarse.min()))
