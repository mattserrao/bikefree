#!/usr/bin/env python3
"""The open ground and the mountains of each route: what grows past the verge ("scrub") and how the land is cut ("relief"). [scenery, 20 Dec 2026]

    python3 tools/scrub.py             writes both into every scene of the table (one line each; nothing else changes)
    python3 tools/scrub.py tichka      only these;  then  python3 tools/relief.py tichka  for the ground itself

The scene scripts put them in themselves (italy_scenes.main). A script's own S['scrub'] or S['relief'] wins. Fields: js/world/toolbox/landscape/scrub.js and tools/relief.py.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = lambda kinds, per=130, stones=.5, tufts=.8, tint=(.6, .68, .42), high=None, **o: {'kinds': kinds, 'perHa': per, 'stones': stones, 'tufts': tufts, 'tuftTint': list(tint), **({'high': {'fromM': high[0], 'kinds': high[1]}} if high else {}), **o}
M = lambda amount=1, drama=.25, sharpen=.7, gully=420, depth=.22, **o: {'amount': amount, 'drama': drama, 'sharpen': sharpen, 'gullyM': gully, 'depth': depth, **o}
GREEN, STRAW, GREY = (.56, .78, .3), (.9, .74, .42), (.68, .74, .42)
LAND = {
    'sacalobra': (G({'garrigue': 3, 'tussock': 3, 'juniper': 1}, 170, 1, .5, GREY), M(1.1, .25, .9, 360)),
    'angliru': (G({'gorse': 3, 'heather': 3, 'bracken': 2}, 240, .5, .9, GREEN, edge={'bush': 3, 'sapling': 2, 'bracken': 3, 'holly': 1}), M(1, .3, .9, 460, .24)),      # (tree pilot: the wood's edge)
    'jaizkibel': (G({'gorse': 4, 'bracken': 3, 'heather': 1}, 150, .35, .9, GREEN), M(.8, .3, .8, 380, .16)),
    'ventoux': (G({'garrigue': 3, 'lavender': 2, 'juniper': 1, 'tussock': 1}, 150, .8, .6, GREY, (1500, {'thorn': 2, 'tussock': 1}), maxM=1720, tuftMaxM=1480), M(.8, .2, .7, 460, .18)),
    'alpedhuez': (G({'garrigue': 2, 'bracken': 2, 'tussock': 2}, 120, .5, .9, GREEN, (1350, {'alpenrose': 3, 'juniper': 2, 'tussock': 2})), M(1, .3, 1, 480, .24)),
    'roubaix': (G({'bracken': 1, 'tussock': 2, 'garrigue': 1}, 45, 0, .9, GREEN), None),
    'dades': (G({'thorn': 3, 'sage': 3, 'karoo': 1}, 130, 1, .2, STRAW), M(1.1, .3, .9, 400, .24)),
    'tichka': (G({'thorn': 4, 'sage': 2, 'juniper': 1}, 150, 1, .3, STRAW), M(1.1, .3, .9, 440, .24)),
    'franschhoek': (G({'fynbos': 5, 'sage': 2, 'karoo': 1}, 190, .5, .6, GREY), M(1.1, .3, 1, 400, .24)),
    'capepoint': (G({'fynbos': 4, 'sage': 2, 'tussock': 2}, 200, .6, .6, GREY), M(.9, .25, .9, 340, .2)),
    'swartberg': (G({'karoo': 4, 'sage': 3, 'thorn': 1}, 150, .9, .4, STRAW, (1200, {'fynbos': 4, 'tussock': 2, 'sage': 1})), M(1.1, .3, 1, 420, .24)),
}

LIVE = ['sacalobra', 'angliru', 'jaizkibel', 'ventoux', 'alpedhuez', 'roubaix', 'dades', 'tichka', 'franschhoek', 'capepoint', 'swartberg']      # the routes that have it (their grids cut by tools/relief.py too): a scene script writes it into these only


def apply(rid, S):
    for k, v in zip(('scrub', 'relief'), LAND.get(rid, ()) if rid in LIVE else ()):
        if v and k not in S: S[k] = v
    return S


def main():
    for rid in sys.argv[1:] or LIVE:
        p = os.path.join(ROOT, f'routes/scenes/{rid}.json'); T = [l for l in open(p).read().split('\n') if not l.startswith(('  "scrub": ', '  "relief": '))]; i = max(k for k, l in enumerate(T) if l.rstrip() == '}') - 1
        new = [f'  "{k}": {json.dumps(v)}' for k, v in zip(('scrub', 'relief'), LAND[rid]) if v]; T[i] = T[i].rstrip().rstrip(',') + ','; T[i + 1:i + 1] = [l + ',' for l in new[:-1]] + new[-1:]; s = '\n'.join(T); json.loads(s); open(p, 'w').write(s)
    print(len(sys.argv[1:] or LIVE), 'scenes')
if __name__ == '__main__': main()
