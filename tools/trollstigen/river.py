"""The Istra beside the road, green and white over its stones, as the map has it (istra.json, OpenStreetMap), and Stigfossen's water on its way down to it."""
import json, os
from . import foss, way
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(S, api):
    P = json.load(open(os.path.join(HERE, 'istra.json'))); tail = [list(way.latlon(*foss.plan(s, u))) for s, u in ((196, 0), (222, 4), (250, 12), (285, 22), (330, 30))]
    S['streams'] = [{'name': 'Istra', 'path': P[::-1] if P[0][0] > P[-1][0] else P, 'widthM': 12, 'minRoadM': 13, 'belowRoadM': 2.6, 'bedM': 1.2, 'color': '#1b3f3c', 'bank': '#4d514c', 'riffle': .3, 'foam': .10}, {'name': 'Stigfossen, below', 'path': tail, 'widthM': 8, 'minRoadM': 12, 'belowRoadM': 3, 'color': '#3f6a66', 'bank': False, 'wild': .7, 'riffle': .3, 'foam': .15}]
    S['bridges'] = S['bridges'] + [{'fromM': a, 'toM': b, 'name': 'Istra bru', 'style': 'haunch', 'piers': [], 'haunchM': 22} for a, b in ((7348, 7384), (7882, 7916))]; S['bridges'].sort(key=lambda q: q['fromM'])
