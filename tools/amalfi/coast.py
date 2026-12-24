"""The edge over the sea: the ledge the road is cut into, the bridge and the two tunnels, the houses that lost their ground."""
import json, os
from . import ground
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(S, api):
    S['ledge'] = [{'fromM': a, 'toM': b, 'benchM': 5.4, 'wall': 1.9, 'wallM': 9, 'drop': 2.2, 'dropM': 60} for a, b, _ in ground.CLIFFS]
    S['places'] = {**S['places'], 'none': S['places'].get('none', []) + json.load(open(os.path.join(HERE, 'houses.json')))}
    S['bridges'] = [{'fromM': 10484, 'toM': 10552, 'name': 'Fiordo di Furore'}] + S['bridges'][1:]
    S['mountainRoad']['tunnels'] = [{'name': n, 'fromM': a, 'toM': b, 'hewn': {'lampM': 17}, 'rock': ['#a3957b', '#b0a48c', '#94876e']} for n, (a, b) in zip(('Capo Vettica', 'Galleria di Furore'), ground.TUNNELS)]
