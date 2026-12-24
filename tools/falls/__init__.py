"""Falls Creek's own parts (23 Dec 2026): each has apply(S, api) and is called at the end of falls() in tools/australia_scenes.py."""
from . import forest, light, places, life

# the metres at which the road's left side is the uphill one, of those named here (the rest: right); written down, so the script needs no elevation tiles
LEFT = {20160, 22850, 19820, 20080, 17460, 23450, 21980}
PARTS = (forest, light, places, life)


def dress(S, api):
    api = {**api, 'up': lambda m: 'left' if m in LEFT else 'right', 'dn': lambda m: 'right' if m in LEFT else 'left'}
    for p in PARTS: p.apply(S, api)
    return S
