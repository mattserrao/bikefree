#!/usr/bin/env python3
"""Writes Guanajuato's scene (routes/scenes/guanajuato.json): a silver town in its ravine on the evening of the Day of the Dead, two laps from gold into candlelight. The line and everything on it: tools/guanajuato/. [guanajuato, 28 Dec 2026]

    python3 tools/guanajuato/plan.py write; python3 tools/build_park_routes.py guanajuato      the road, when plan.py changed
    cd tools; python3 -m guanajuato.ground                                                        the ground, likewise
    tools/guanajuato/ridden.sh                                                                    the ridden line out of the running game, likewise
    python3 tools/guanajuato/kits.py                                                              the models
    python3 tools/mexico_scenes.py guanajuato                                                     the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I


def guanajuato():
    S = I.base('guanajuato', 'Guanajuato', 'Mexico', 'A silver town in its ravine on the evening of the Day of the Dead. From the Plaza de la Paz down into the old river bed under the streets, up past painted houses to the lookout over the whole town, round the old dam, and home through a tunnel of candles. Two laps, from gold into candlelight.', 1741)
    from guanajuato import scene
    return scene.dress(S)


SCENES = {'guanajuato': guanajuato}
if __name__ == '__main__': I.SCENES = SCENES; I.main()
