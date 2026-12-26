"""[dalsnibba treatment, 26 Dec 2026] Dalsnibba's own parts, called at the end of dalsnibba() in tools/norway_scenes.py: each file has apply(S, api). One white ship on a blue fjord, seen from the quay, from Flydalsjuvet and from the summit; in between green farms turn to rock, ice and snow.
way.py: the road as the ride counts it. ground.py shapes the land once; kit.py makes the models."""
import importlib

PARTS = ('houses', 'fjord', 'rock', 'farms', 'pass_', 'snow', 'juvet', 'summit', 'seat')


def dress(S, api):
    for p in PARTS: importlib.import_module(f'{__name__}.{p}').apply(S, api)
    return S
