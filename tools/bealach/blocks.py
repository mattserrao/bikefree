#!/usr/bin/env python3
"""[bealach treatment, 26 Dec 2026] The ribs and fallen blocks of this hill: Britain's own (tools/britain/rocks.py) in Torridon's red-brown sandstone, lichen grey on top.      python3 tools/bealach/blocks.py      → models/bealach/rocks.json"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from britain import rocks as R
from linncove.kit import write
R.GREY, R.DARK, R.PALE, R.TURF, R.STRAW = '#8a6654', '#5a4238', '#a98a76', '#5d6a34', '#83763f'
KIT = {'be_craga': R.crag(31, 11., 3.4, 7., 3), 'be_cragb': R.crag(32, 16., 5.0, 9.5, 4), 'be_cragc': R.crag(33, 7.5, 2.3, 5.5, 2), 'be_cragd': R.crag(34, 22., 7.2, 13., 5), 'be_rocka': R.boulder(41, 1.5, 1.25, 1.2), 'be_rockb': R.boulder(42, 1.0, .75, 1.2), 'be_rockc': R.boulder(43, 2.2, 1.7, 1.8)}
if __name__ == '__main__': write('bealach/rocks.json', KIT, 'Torridonian sandstone, ribs and blocks — tools/bealach/blocks.py')
