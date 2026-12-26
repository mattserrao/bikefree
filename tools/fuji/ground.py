#!/usr/bin/env python3
"""[fuji treatment, 26 Dec 2026] Lays the land of land.py into the baked ground. It starts from the survey's own file every time (main's, before this route's treatment: commit 3075e44):
  git show 3075e44:routes/scenes/fuji-terrain.grid.bin.gz > /tmp/fuji.gz && python3 tools/fuji/ground.py /tmp/fuji.gz"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from fuji import land, way
PATH = os.path.join(way.ROOT, 'routes/scenes/fuji-terrain.grid.bin.gz'); NOTE = 'tools/fuji/ground.py'

if __name__ == '__main__':
    if len(sys.argv) > 1: shutil.copy(sys.argv[1], PATH)
    G = Grid(PATH); assert NOTE not in str(G.H.get('provenance', {}).get('edits', [])), 'the land is shaped already: give it the survey file'
    G.each(lambda h, la, lo: land.shape(h, *way.xz(la, lo))); G.save(NOTE)
