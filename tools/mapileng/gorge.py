"""The Nho Quế at the bottom of its gorge: jade water, small boats on it. (its bed and walls: ground.py)"""
from . import way
from .ground import WIDE, course


def apply(S, api):
    C, lev = course(); path = [list(way.latlon(*p)) for p in C[10:-20:4]]
    S['gorgeRiver'] = [{'path': path, 'widthM': WIDE, 'color': '#0b7568', 'shallow': '#2f9d88', 'bar': '#b9b49c', 'foam': .12, 'depthM': 14}]
    S['sights'] = [{'name': 'Tu Sản gorge', 'lat': 23.23874, 'lon': 105.419175, 'topM': 640, 'wideM': 700}] + [q for q in S['sights'] if q['name'] != 'Tu Sản gorge']      # (the sheer wall where the river leaves the slot, as it is shaped here)
