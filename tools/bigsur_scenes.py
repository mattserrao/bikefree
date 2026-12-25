#!/usr/bin/env python3
"""[big sur treatment, 24 Dec 2026] Writes Big Sur's scene, which was kept by hand until now: from tools/bigsur/template.json (that scene as it stood, moved over to the terrain kind the other coast roads use) and the parts in tools/bigsur/.

  python3 tools/bigsur/ground.py && python3 tools/bigsur/cover.py && python3 tools/bigsur_scenes.py"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
import bigsur as BS

HERE = os.path.dirname(os.path.abspath(__file__))
CA = Region('southern', board='us', packs=('italia', 'grove', 'alps'), cars=('vx_suv', 'vx_pickup', 'vx_sedan', 'vx_hatch', 'vx_suv'), trees={}, words=['GO GO GO!', 'YOU GOT THIS', 'DIG DEEP', 'KEEP GOING', 'NICE LEGS', 'BIG SUR ♥'], shirts=['#2f6a8a', '#e0853a', '#f2efe6', '#5a7a4a', '#c8503a', '#e8c24a'], flags=[['us']], crowns={}, roles={}, swap={}, under=[], alpine={}, grasses=[], cover=())


def bigsur():
    S = json.load(open(os.path.join(HERE, 'bigsur', 'template.json')))
    return BS.dress(S, dict(put=put, pinned=pinned, CA=CA, R=random.Random(1101)))


SCENES = {'bigsur': bigsur}
if __name__ == '__main__': CA.main(SCENES)
