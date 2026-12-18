#!/usr/bin/env python3
"""Puts the scorecard, the photos and the look checks together: one score a route, the list of fixes sorted by how many
routes each helps, the photos only a person can judge, and the page that shows it all.

  python3 tools/polish/report.py [--photos tools/polish/out] [--page tools/polish/out/page] [--save <name>]
  python3 tools/polish/report.py --bar                 also measure Côte des Brumes' photos again (data/bar.json)
  python3 tools/polish/report.py --compare before      this run against a saved one: what got better, what got worse
                                                       (exit 1 when a route fell by more than 3 points or gained a fault)

Reads data/score.json (score.py) and <photos>/<route>/shots.json + the photos (shoot.mjs; the GitHub job's artifacts unpacked
into one folder). Writes data/report.json; --save keeps a copy as data/report-<name>.json for a later --compare.
Scores are against Côte des Brumes = 100:  things to see 45 %, look (photo_stats.py) 35 %, buildings 20 %, less up to 15 for faults.
"""
import argparse, collections, json, math, os, re, sys
import numpy as np
from PIL import Image
import photo_stats as PS
import things as W

HERE, R = W.HERE, W.R
SEE, BUILT = ('full', 'fresh', 'landmarks', 'life', 'moving'), ('textured', 'looks')
COUNTRY = {'maghreb': 'Morocco', 'southern': 'Australia', 'kaap': 'South Africa', 'alpen': 'Switzerland and Austria', 'norge': 'Norway', 'aotearoa': 'New Zealand', 'ellada': 'Greece',
           'nippon': 'Japan', 'espana': 'Spain', 'france': 'France', 'italia': 'Italy', 'andes': 'Peru and Bolivia', 'ascenso': 'Colombia', 'osnabrueck': 'Germany'}
OWN = {'alpedhuez': 'France', 'bigsur': 'United States', 'goingtothesun': 'United States', 'hetchhetchy': 'United States'}
TITLE = {'cliffPlant': 'Plants growing on sheer cliffs', 'inRoad': 'Plants rooted in the road', 'floating': 'Buildings with air under a corner', 'sunk': 'Placed models buried in the ground',
         'tooBig': 'Plants too tall for the roadside', 'loudColour': 'Plants in a raw, strong colour', 'clones': 'The same building repeated in a row'}
RULE = {'cliffPlant', 'inRoad', 'floating', 'sunk', 'clones'}   # (these come from how things are placed, whatever the thing is)


NOT_A_FAULT = re.compile(r'heli|segel|dampf|steamer|cruise|wharf|kaiki|naust|aguja|needle|lykavittos|ishigaki|palm|mikan|senbon|muro|foodstall', re.I)


def real(c):
    """Not a boat on a lake, a moat's wall, a rock needle, a row of palms, or a model too far off for its foot to be seen."""
    if c['check'] not in ('floating', 'sunk', 'clones'): return True
    far = re.search(r'(\d+) m from the road', c.get('note', ''))
    return not NOT_A_FAULT.search(c['what']) and not (far and (int(far[1]) > 100 or int(far[1]) == 0))


def penalty(faults):
    """0–15: the kinds of things wrong, and a little for how often."""
    n = collections.Counter()
    for c in faults: n[c['check']] += c['n']
    w = {'floating': 1.5, 'sunk': 1.5, 'clones': 1, 'cliffPlant': .7, 'inRoad': .8, 'tooBig': .5}
    return min(15, sum(w.get(k, 0) * math.log2(1 + v) for k, v in n.items()))


def country(r):
    f = next((k.split('/')[1] for k in r['kits'] if k.split('/')[1] in COUNTRY), None)
    return OWN.get(r['id']) or COUNTRY.get(f, 'Other')


def fixes(rows):
    """Issues from every route, each with where its fix belongs: shared (one fix, many countries), country or route."""
    out, by = [], collections.defaultdict(list)
    for r in rows:
        for c in r['faults']: by[(c['check'], None if c['check'] in RULE else c['what'])].append((r, c))
    def issue(key, title, hits, note=''):
        ctry, ids = {r['country'] for r, _ in hits}, {r['id'] for r, _ in hits}
        r, c = max(hits, key=lambda h: h[1]['n'] if key.startswith('cliffPlant') else h[1].get('worst', 0) or h[1].get('n', 0))
        out.append(dict(key=key, title=title, fix='shared' if len(ctry) >= 3 else 'country' if len(ids) >= 2 else 'route', routes=sorted(ids), countries=sorted(ctry), n=int(sum(h[1].get('n', 1) for h in hits)),
                        worst=dict(route=r['id'], atM=c['atM'], what=c.get('what', ''), note=c.get('note', '')), note=note))
    for (chk, what), hits in by.items(): issue(f"{chk}:{what or '*'}", TITLE[chk] + (f' ({what})' if what else ''), hits)
    W1 = lambda r, at, note, n=1: (r, dict(atM=round(at), n=n, note=note, worst=n))
    # (route polish 4 and 5, 17 Dec: since then the game reads a surface off every placed building's faces — kit-place.js autoTrim — and puts the region's
    #  animals beside the road — life/regional-herds.js; the scene files name neither, so these two only count for the maps without them)
    auto = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'js/world/toolbox/life/regional-herds.js')); TOWN = {'paris', 'madrid', 'tokyo', 'sydney'}
    flat = [] if auto else [W1(r, 0, f"{r['textured'] * 100:.0f} % of its buildings’ faces are textured", round((1 - r['textured']) * 100)) for r in rows if r['textured'] is not None and r['textured'] < .97 and r['kits']]
    if flat: issue('flatModels', 'Hand-placed buildings drawn in flat colour', flat, 'Their data already names each surface (brick, plaster, timber, tiles); the drawing ignores it.')
    still = [W1(r, 0, 'nothing moves along it') for r in rows if r['moving'] == 0 and (not auto or r['id'] in TOWN)]
    if still: issue('nothingMoves', 'No animals, boats or people moving', still)
    for k, at, title, lim in (('longest', 'emptyAt', 'Long stretches with nothing to see', 1500), ('stale', 'staleAt', 'Long stretches without anything new', 3000)):
        h = [W1(r, r[at][0][0], f"{r[k] / 1000:.1f} km from km {r[at][0][0] / 1000:.1f}", r[k]) for r in rows if r[k] >= lim and r[at]]
        for c in {r['country'] for r, _ in h}:
            g = [x for x in h if x[0]['country'] == c]; issue(f'{k}:{c}', f'{title} · {c}', g)
    rank = {'shared': 0, 'country': 1, 'route': 2}
    return sorted(out, key=lambda i: (-len(i['routes']), rank[i['fix']], -i['n']))


def build(photos, new_bar=False):
    D = json.load(open(os.path.join(HERE, 'data/score.json')))
    bp, ref, bs = os.path.join(HERE, 'data/bar.json'), [], os.path.join(photos, 'longvalley/shots.json')
    if new_bar:
        ref = [PS.stats(os.path.join(photos, s['file'])) for s in json.load(open(bs))['shots'] if os.path.exists(os.path.join(photos, s['file']))]
        if len(ref) < 6: sys.exit('too few photos of Côte des Brumes (node tools/polish/shoot.mjs longvalley)')
        json.dump(ref, open(bp, 'w'), indent=0)
    ref = json.load(open(bp))
    bar = {k: (float(np.percentile([s[k] for s in ref], 25)), float(np.percentile([s[k] for s in ref], 75))) for k in PS.KEYS}
    rows, missing = [], []
    for r in D['routes']:
        p = os.path.join(photos, r['id'], 'shots.json')
        if not os.path.exists(p): missing.append(r['id']); continue
        S = json.load(open(p)); shots = []
        for s in S['shots']:
            st = PS.stats(os.path.join(photos, s['file'])); a = PS.against(st, bar); shots.append(dict(**s, look=round(sum(a.values()) / len(a)), parts=a))
        if not shots: missing.append(r['id']); continue
        mean = lambda ks: (lambda v: sum(v) / len(v) if v else None)([r['score'][k] for k in ks if r['score'][k] is not None])
        see, built, look = mean(SEE), mean(BUILT), sum(s['look'] for s in shots) / len(shots)
        faults = [c for c in S['checks'] if real(c)]; fault = penalty(faults); end = r['km'] * 1000 + 20
        for c in faults:
            if c['atM'] > end: c['atM'] = max(0, round(2 * r['km'] * 1000 - c['atM']))   # (the way home: the same road)
        w = [(see, 45), (look, 35)] + ([(built, 20)] if built is not None and r['buildings'] else [])
        q = {k: r[k] for k in ('id', 'name', 'place', 'kits', 'km', 'score', 'full', 'longest', 'fresh', 'stale', 'textured', 'moving', 'buildings', 'emptyAt', 'staleAt')}
        rows.append(dict(**q, country=country(r), see=round(see), look=round(look), built=None if built is None else round(built), faults=faults, faultPoints=round(fault),
                         total=round(sum(a * b for a, b in w) / sum(b for _, b in w) - fault), shots=shots, peak=dict(calls=max(s['calls'] for s in shots), triangles=max(s['triangles'] for s in shots)), memory=S.get('memory'), errors=S.get('errors', [])[:3]))
    rows.sort(key=lambda r: r['total'])
    return dict(bar=bar, barShots=len(ref), barLook=round(float(np.mean([np.mean(list(PS.against(s, bar).values())) for s in ref]))), missing=missing, routes=rows, fixes=fixes(rows), rate=doubtful(rows))


def doubtful(rows, n=44):
    """The photos a person should judge: the routes in the middle, where a few points decide (their best and their worst
    photo by the numbers), and the routes whose numbers disagree (much to see, but a poor look, or the other way round)."""
    out, seen = [], set()
    def take(r, s, why):
        k = (r['id'], s['atM'])
        if k not in seen and len(out) < n: seen.add(k); out.append(dict(route=r['id'], atM=s['atM'], why=why))
    mid = sorted(rows, key=lambda r: abs(r['total'] - float(np.median([q['total'] for q in rows]))))
    for r in mid[:14]:
        s = sorted(r['shots'], key=lambda s: s['look']); take(r, s[0], 'its weakest photo by the numbers'); take(r, s[-1], 'its strongest photo by the numbers')
    for r in sorted(rows, key=lambda r: -abs(r['see'] - r['look'])):
        s = sorted(r['shots'], key=lambda s: s['look']); take(r, s[len(s) // 2], 'the scores disagree: ' + ('much to see, but a weak look' if r['see'] > r['look'] else 'a good look, but little to see'))
    return out


def compare(now, name):
    was = {r['id']: r for r in json.load(open(os.path.join(HERE, f'data/report-{name}.json')))['routes']}; bad = []
    for r in now['routes']:
        b = was.get(r['id'])
        if not b: continue
        n = lambda q: {(c['check'], c['what']) for c in q['faults'] if c['check'] != 'loudColour'}
        d, new = r['total'] - b['total'], sorted(n(r) - n(b))
        if d < -3 or new: bad.append(r['id'])
        if d or new: print(f"{r['id']:16}{b['total']:4} → {r['total']:3}  ({d:+})" + (f"  new faults: {', '.join(f'{a} {w}' for a, w in new[:4])}" if new else ''))
    print(f"{'✗ ' + ', '.join(bad) + ' got worse' if bad else '✓ no route got worse'}"); return not bad


def page(rep, photos, out):
    """The page's files: index.html (page.html with the data in), a contact sheet a route, and the photos to rate."""
    os.makedirs(out, exist_ok=True); name = {r['id']: r for r in rep['routes']}
    for r in [*rep['routes'], dict(id='longvalley', shots=json.load(open(os.path.join(photos, 'longvalley/shots.json')))['shots'][:9])]:
        S = Image.new('RGB', (1200, 675))
        for k, s in enumerate(r['shots'][:9]): S.paste(Image.open(os.path.join(photos, s['file'])).convert('RGB').resize((400, 225), Image.LANCZOS), (k % 3 * 400, k // 3 * 225))
        S.save(os.path.join(out, f"sheet-{r['id']}.jpg"), quality=78)
    for q in rep['rate']: Image.open(os.path.join(photos, next(s['file'] for s in name[q['route']]['shots'] if s['atM'] == q['atM']))).convert('RGB').save(os.path.join(out, f"rate-{q['route']}-{q['atM']}.jpg"), quality=82)
    slim = dict(barLook=rep['barLook'], rate=rep['rate'], fixes=[{k: v for k, v in f.items()} for f in rep['fixes']],
                routes=[{**{k: r[k] for k in ('id', 'name', 'country', 'km', 'see', 'look', 'built', 'faultPoints', 'total', 'longest', 'stale', 'score')}, 'shots': [dict(atM=s['atM'], why=s['why'], look=s['look']) for s in r['shots'][:9]], 'faults': [{k: c[k] for k in ('check', 'what', 'n', 'atM', 'note')} for c in r['faults'] if c['check'] != 'loudColour'][:6]} for r in rep['routes']])
    html = open(os.path.join(HERE, 'page.html')).read().replace('/*DATA*/null', json.dumps(slim, ensure_ascii=False).replace('<', '\\u003c'))
    open(os.path.join(out, 'index.html'), 'w').write(html)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--photos', default=os.path.join(HERE, 'out')); ap.add_argument('--page'); ap.add_argument('--save'); ap.add_argument('--compare')
    ap.add_argument('--bar', action='store_true', help='measure Côte des Brumes’ photos again')
    a = ap.parse_args(); rep = build(a.photos, a.bar)
    json.dump(rep, open(os.path.join(HERE, 'data/report.json'), 'w'), indent=1, ensure_ascii=False)
    if a.save: json.dump(rep, open(os.path.join(HERE, f'data/report-{a.save}.json'), 'w'), indent=1, ensure_ascii=False)
    print(f"{'route':16}{'total':>6}{'see':>5}{'look':>6}{'built':>7}{'faults':>8}")
    for r in rep['routes']: print(f"{r['id']:16}{r['total']:6}{r['see']:5}{r['look']:6}{'–' if r['built'] is None else r['built']:>7}{-r['faultPoints']:8}")
    print('\nfixes, by how many routes each helps:')
    for f in rep['fixes'][:24]: print(f"  {len(f['routes']):3} routes  {f['fix']:8}{f['title']}  (worst: {f['worst']['route']} km {f['worst']['atM'] / 1000:.1f}, {f['worst']['note']})")
    if rep['missing']: print('\nno photos:', ', '.join(rep['missing']))
    if a.page: page(rep, a.photos, a.page)
    if a.compare and not compare(rep, a.compare): sys.exit(1)


if __name__ == '__main__': main()
