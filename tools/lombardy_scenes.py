#!/usr/bin/env python3
"""Writes Monza's scene (routes/scenes/monza.json): the old ten-kilometre lap through the royal park and round the banked oval, as it stands today, two laps from a golden October afternoon into the night. The line and everything on it: tools/monza/. [monza, 28 Dec 2026]

    python3 tools/monza/plan.py write; python3 tools/build_park_routes.py monza      the road, when plan.py changed
    cd tools; python3 -m monza.ground                                                  the ground, likewise
    python3 tools/monza/kits.py                                                        the models
    python3 tools/lombardy_scenes.py monza                                             the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def monza():
    S = I.base('monza', 'Monza', 'Lombardy, Italy', 'The old ten-kilometre lap: first through the royal park in its autumn gold, under the great trees and past Lesmo, then round the banked oval, a wall of old concrete asleep in the wood. Two laps ride from a golden afternoon into the night, and people bring the wall its lights.', 1922)
    from monza import scene
    return scene.dress(S)


SCENES = {'monza': monza}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
