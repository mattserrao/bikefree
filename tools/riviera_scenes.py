#!/usr/bin/env python3
"""Writes Monaco's scene (routes/scenes/monaco.json): the famous street circuit, corner for corner, six laps from gold into night. The line and everything on it: tools/monaco/. [monaco, 27 Dec 2026]

    python3 tools/monaco/plan.py write; python3 tools/build_park_routes.py monaco      the road, when plan.py changed
    cd tools; python3 -m monaco.ground                                                    the ground, likewise
    python3 tools/monaco/kits.py                                                          the models
    python3 tools/riviera_scenes.py monaco                                                the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def monaco():
    S = I.base('monaco', 'Monaco', 'Monaco', 'One lap of the famous street circuit: up from the harbour to Casino Square, down round the Hairpin, through the tunnel and home beside the yachts. Six laps take the evening from gold into night.', 1929)
    from monaco import scene
    return scene.dress(S)


SCENES = {'monaco': monaco}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
