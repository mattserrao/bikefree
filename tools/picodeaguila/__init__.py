"""Pico de Águila's own parts (23 Dec 2026, the Pittsburgh treatment). before(S, api): what the KM18 scene it starts from must not leave behind, and the ground; after(S, api): once the old streets are laid. Called from tools/picodeaguila_scene.py."""
from . import road, river, places, climb, summit, life

# the kilometres (metres along the route)
START, PANCE, RIVER, VORAGINE, BANQUEO, END = 30, (3010, 3170), (4450, 7244), 7263, 12260, 13718


def before(S, api):
    road.before(S, api); return S


def after(S, api):
    for p in (road, river, places, climb, summit, life): p.apply(S, api)
    return S
