#!/usr/bin/env python3
"""[hetch hetchy treatment, 24 Dec 2026] Writes Hetch Hetchy's scene, which was kept by hand until now: from tools/hetchhetchy/template.json (that scene as it stood, its metres counted from the dam) and the parts in tools/hetchhetchy/.

  python3 tools/hetchhetchy/ground.py && python3 tools/hetchhetchy/cover.py && python3 tools/hetchhetchy_scenes.py"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from italy_scenes import SC, put
from france_scenes import pinned
import hetchhetchy as HH

HERE = os.path.dirname(os.path.abspath(__file__))


def hetchhetchy(): return HH.dress(json.load(open(os.path.join(HERE, 'hetchhetchy', 'template.json'))), dict(put=put, pinned=pinned, R=random.Random(1923)))


if __name__ == '__main__':
    S = hetchhetchy(); items = list(S.items())      # (written straight out: tools/finish.py and its like have nothing to add here)
    open(os.path.join(SC, 'hetchhetchy.json'), 'w').write('\n'.join(['{'] + [f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' + (',' if i < len(items) - 1 else '') for i, (k, v) in enumerate(items)] + ['}']) + '\n')
    print(f'wrote routes/scenes/hetchhetchy.json ({len(S)} keys, {len(S["place"])} placed models)')
