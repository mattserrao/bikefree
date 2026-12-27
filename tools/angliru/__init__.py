"""[angliru treatment, 26 Dec 2026] The Angliru's own parts, called at the end of angliru() in tools/spain_scenes.py: each file has apply(S, api). A mountain hidden in its own cloud: a green valley of five woods, the meadow of Viapará, beech wood in the mist, out of the cloud at km 8.6 with the Cueña les Cabres above, limestone towers and a gate of rock, a finish over the sea of cloud.
way.py: the road as the app draws it (line.json). plan.py: every place and measure. ground.py: the land (after tools/relief.py). rock_kit.py → models/angliru/rock.bin.gz. kit.py → models/angliru/street.json. looks.py: the camera's turns. build.sh: all of it in order. The engine's side: ENGINE_ROUTES.angliru in js/engine/routes.js, js/engine/asturian-trees.js."""
import importlib, os
PARTS = ('land', 'light', 'woods', 'village', 'valley', 'cabres', 'crags', 'summit', 'life')


def dress(S, api):
    here = os.path.dirname(os.path.abspath(__file__))
    for p in PARTS:
        if os.path.exists(os.path.join(here, p + '.py')): importlib.import_module(f'angliru.{p}').apply(S, api)
    from . import way
    for q in S.get('roadKit', {}).get('items', []):      # (their place on the map as well: the ride check counts what it finds there)
        if 'll' not in q and not q['asset'].startswith(('br_', 'sv_wimpel', 'tm_trottoir')): q['ll'] = [round(float(v), 7) for v in way.at(q['atM'], q['lat'] if q['side'] == 'right' else -q['lat'])]
    return S
