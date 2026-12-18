"""Prepares routes for a polisher, so that its first hour is spent on the route: [route polish, 18 Dec 2026]
   python3 tools/polish/prep.py <folder> shimanami trollstigen …        writes <folder>/<route>/facts.txt, place.txt, score.txt and prints the photo request
The request has the nine fixed spots and 16 more: halfway between the widest gaps, every third turned 50° left or right. Run it with photos.sh <folder>/before … both."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); out = os.path.abspath(sys.argv[1]); spots = json.load(open(f'{ROOT}/tools/polish/spots.json')); req = []
for rid in sys.argv[2:]:
    d = f'{out}/{rid}'; os.makedirs(d, exist_ok=True)
    for name, tool in (('facts', 'facts.py'), ('place', 'place_check.py'), ('score', 'score.py')):
        r = subprocess.run([sys.executable, f'tools/polish/{tool}', rid], cwd=ROOT, capture_output=True, text=True); open(f'{d}/{name}.txt', 'w').write(r.stdout + (r.stderr[-1500:] if r.returncode else ''))
        print(rid, name, 'ok' if not r.returncode else 'FAILED', len(r.stdout.split('\n')), 'lines', file=sys.stderr)
    S = sorted(s['atM'] for s in spots[rid]); more = []
    while len(more) < 16:
        i = max(range(len(S) - 1), key=lambda i: S[i + 1] - S[i]); m = round((S[i] + S[i + 1]) / 20) * 10; S.insert(i + 1, m); more.append(m)
    req.append(f"{rid} {rid}:" + ','.join(f"{m}{('@50', '@-50')[n // 3 % 2] if n % 3 == 2 else ''}" for n, m in enumerate(sorted(more))))
print(' '.join(req) + ' both')
