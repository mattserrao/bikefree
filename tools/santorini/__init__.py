"""[santorini treatment, 25 Dec 2026] Santorini, part by part: each file has apply(S, api), called at the end of santorini() in tools/greece_scenes.py. All metres are the ride's own (way.py, from the line the app draws).
base.py (what the older scene laid out and is gone, light for phones, road) · wall.py (the quay, the lava wall and its hairpins, km 0-4.2) · towns.py (Fira, Firostefani, Imerovigli, Finikia, Oia: every house) · country.py (vines, the bare rim, the red gorge) · life.py (people, boats, finds).
Models: kit.py → models/santorini/. The land is changed once, in its built file: ground.py. line.py is run only if the road changes."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from . import way
KITS = ['models/santorini/isle.json', 'models/santorini/dig.json']
PARTS = ('base', 'wall', 'towns', 'country', 'life')


def dress(S, api):
    api['way'] = way; items = []; S['roadKit'] = {'kit': 'models/santorini/town.json', 'kits': KITS, 'live': True, 'fade': .5, 'shadow': {'none': ['wk', 'wkn', 'wkh', 'wknh', 'guth', 'gut', 'gut2', 'gut3', 'gut4', 'dfl', 'dedge', 'kai']}, 'items': items}
    def item(asset, m, right=0., yaw=0., face='road', y=None, dy=0., at=None, head=None, yy=None, **o):
        """asset beside the road: right of its middle (minus: left), its front to the road, along it, or away; y over the road's own height there (else on the ground, dy more); at, head, yy: its own place on the map, the way it faces and its height over the sea"""
        la, lo = way.at(m, right); h = way.head(m); f = {'road': h - 90 * (1 if right >= 0 else -1), 'away': h + 90 * (1 if right >= 0 else -1), 'along': h, 'back': h + 180}[face] + yaw
        if at: la, lo, f = round(at[0], 7), round(at[1], 7), head + yaw; y = yy - way.ele(m)
        items.append({'asset': asset, 'atM': round(float(m), 1), 'll': [la, lo], 'yaw': round(-f % 360, 1), **({'y': round(way.ele(m) + y, 3)} if y is not None else {'up': round(dy, 2)} if dy else {}), **o})
    api['item'] = item; api['items'] = items
    for p in PARTS:
        try: q = importlib.import_module(f'santorini.{p}')
        except ModuleNotFoundError as e:
            if p in str(e): continue
            raise
        q.apply(S, api)
    if not items: S.pop('roadKit')
    return S
