"""The far shore: its villages (shore.py), and sails and a ferry between."""
import json, os

AT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shore-at.json')))


def apply(S, api):
    S['kits'] = S['kits'] + ['models/ghisallo/shore.json']
    S['place'] += [{'asset': a, 'lat': la, 'lon': lo, 'pinned': True, 'rot': 0, 'yAbs': y, 'keep': True} for a, la, lo, y in AT]
