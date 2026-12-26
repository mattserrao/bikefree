#!/usr/bin/env python3
"""[masca treatment, 25 Dec 2026] The land shaped by hand in the baked ground: the knife-edge under the village between two deepened ravines, Roque Catana's core, the bed of the new shore road and the bank that opens to the sea (land.py says how).
Run once on the survey (it refuses a second time):   python3 tools/build_terrain_grid.py masca && python3 tools/masca/ground.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from masca import land, way
PATH = os.path.join(way.ROOT, 'routes/scenes/masca-terrain.grid.bin.gz'); NOTE = 'tools/masca/ground.py'

if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in str(G.H.get('provenance', {}).get('edits', [])), 'the land is shaped already'
    G.each(lambda h, la, lo: land.shape(h, *way.xz(la, lo))); G.save(NOTE)
