"""[mapileng treatment, 25 Dec 2026] Mã Pí Lèng's own parts, called at the end of mapileng() in tools/nextregions_scenes.py: each file has apply(S, api). The land is shaped by ground.py; way.py measures the road as the app draws it (line.json)."""
import importlib

PARTS = ('light', 'gorge', 'ledge', 'places', 'water', 'fields_', 'finish')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'mapileng.{p}').apply(S, api)
    return S
