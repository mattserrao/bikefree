"""[ventoux treatment, 23 Dec 2026] Mont Ventoux's own parts, called at the end of ventoux() in tools/france_scenes.py: each file has apply(S, api). The engine's side is the "ventoux" line in js/engine/routes.js."""
import importlib

PARTS = ('ground', 'village', 'woods', 'fields', 'places', 'summit')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
