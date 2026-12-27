"""[swartberg treatment, 26 Dec 2026] The Swartberg Pass's own parts, called at the end of swartberg() in tools/southafrica_scenes.py: each file has apply(S, api). plan.py says where everything lies (gorge, stream, walls, level places): the ground, the rock and the scene read the same numbers.
template.json: the scene as it was (v1.137.0), which Butte Valley, Mount Lemmon, Hell's Gate, Iten, Kanab Canyon and Windy Point are still made from (from_template in tools/newfive_scenes.py).
  python3 tools/swartberg/cover.py        the map of land cover: scrub, stones and bare rock, no meadows (after build_places)
  python3 tools/relief.py swartberg       the land without drawn ribs (the scene's "relief")
  python3 tools/swartberg/ground.py       the gorge's floor and rims, the stream's bed, level places, the views of the bends
  python3 tools/swartberg/paint.py        the far land's colours → textures/land/swartberg.webp
  python3 tools/swartberg/rock_kit.py     the gorge's folded walls → models/swartberg/rock.bin.gz
  python3 tools/swartberg/outcrop_kit.py  towers and outcrops → models/swartberg/place.json
  python3 tools/swartberg/street_kit.py   the village, farms, plants and small things → models/swartberg/street.json
  python3 tools/swartberg/glances.py      the camera turns → tools/sights/glances.json
  python3 tools/southafrica_scenes.py swartberg"""
import importlib, os


def dress(S, api):
    kits = [f for f in ('models/swartberg/street.json',) if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), f))]
    S['roadKit'] = {'kit': 'models/swartberg/street.json', 'kits': [], 'items': []}
    for part in ('light', 'land', 'gorge', 'walls', 'village', 'karoo', 'climb', 'life', 'finish'):
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), part + '.py')): importlib.import_module(f'swartberg.{part}').apply(S, api)
    if not kits or not S['roadKit']['items']: S.pop('roadKit')
    return S
