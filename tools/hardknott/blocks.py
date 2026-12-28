#!/usr/bin/env python3
"""[hardknott, second round, 28 Dec 2026] The ribs and boulders of the fells (tools/britain/rocks.py) without its holes: every face turned the way its whole sheet goes (tools/bealach/blocks.py skin).      python3 tools/hardknott/blocks.py      → models/hardknott/blocks.json"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from britain import rocks as R
C = R.GREY, R.DARK, R.PALE, R.TURF, R.STRAW; KIT = dict(R.KIT)
from bealach import blocks as B      # (it gives them its own sandstone red: this fell keeps its grey)
R.GREY, R.DARK, R.PALE, R.TURF, R.STRAW = C; R.skin = B.skin
if __name__ == '__main__':
    from linncove.kit import write
    write('hardknott/blocks.json', {k.replace('br_', 'hk_'): f for k, f in KIT.items()}, 'Ribs and boulders of the Lakeland fells — tools/hardknott/blocks.py')
