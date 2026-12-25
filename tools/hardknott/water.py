"""The water of the ride: tarns from the map, and every beck that comes near the road as the map has it (water.json: OpenStreetMap, written once by  python3 tools/hardknott/water.py)."""
import json, math, os, sys
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hardknott import way
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(S, api):
    S['terrainBuild'].update(lakes=True, osmWater=True, mapLakes=True, minLakeHa=1.0, lakeClearM=22); S['water'] = {'lakeReachM': 7000}
