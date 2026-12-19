#!/usr/bin/env python3
"""[region toolbox, 18 Dec 2026] The one starting point of a new region's scene script. Before it, every row was a copy of an older row's script and
took its faults along; what the 16 polished routes taught is the default here.

  from region_kit import *
  PT = Region('austral', board='cl', words=[...], shirts=[...], cars=('ar_camioneta',), trees={...}, crowns={...}, roles={...}, swap={...}, under=[...])
  def chalten():
      S, END, FIN, R = PT.scene('chalten', 'Fitz Roy', 'Santa Cruz, Argentina', '…', 18102, light='sunrise', sights=[sight('Fitz Roy', -49.2713, -73.0433, 3405, 4000)])
      …
  if __name__ == '__main__': PT.main({'chalten': chalten, …})

What a scene gets without asking: clear air (nine tenths of a mountain 3 km off is left), a light that leaves road, grass and walls their own colour, rock ribs and
snow gullies far off, a fine road bed, regional road lines (region.js), textured models, the distance sharp, paving at start and finish, small crowds at both.
`python3 tools/new_region.py` writes a first script; `node tools/polish/ride_check.mjs <id>` says what a rider would miss. The helpers below come from the rows
that first needed them; import them from here, not from those rows."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italy_scenes as I
import iconic_scenes as _IC
from italy_scenes import FINISH_VIEW, ROOT, SC, kit, put, uphill                     # kit(styles): the map's houses; put(asset, m, side, lateralM, …)
from france_scenes import pinned, road_spots                                         # pinned(asset, lat, lon, bearing); road_spots: the road's heights for the terrain bake
from japan_scenes import line, near                                                  # the route's points; (metres along, metres right) of a place
from newzealand_scenes import falls                                                  # waterfalls down the steepest gullies
from norway_scenes import water                                                      # free spots on sea or lake beside the road
from spain_scenes import parked as _parked
every = range
facing, flat, stand, beside, hill, house = _IC.facing, _IC.flat, _IC.stand, _IC.beside, _IC.hill, _IC.house   # bearing to the road; flattest ground; a house on it; the hill's and the valley's side

# Lights: each keeps asphalt grey, grass green and walls their own colour. The warmth sits low in the sky, not in the whole picture.
LIGHTS = {
    'clear':   ('morning', 46, 118, dict(exposure=1.1, top='#2468bc', horizon='#d3e3f0', sun='#fff4e2', hemiSky='#e8f0f8', hemiGround='#9c9a86', hemiI=1.3, sunI=1.2)),
    'sunrise': ('morning', 17, 88, dict(exposure=1.12, top='#3f78c0', horizon='#f0d2b4', sun='#ffdcb0', hemiSky='#ece8ea', hemiGround='#a89c8a', hemiI=1.34, sunI=1.3)),
    'golden':  ('golden', 24, 284, dict(exposure=1.12, top='#2f72bc', horizon='#f2d8b2', sun='#ffd9a2', hemiSky='#eeecea', hemiGround='#b0a48c', hemiI=1.3, sunI=1.45)),
    'gaps':    ('midday', 44, 20, dict(exposure=1.14, top='#4a7fb4', horizon='#d6e0e6', sun='#fff2dc', hemiSky='#e4ebf0', hemiGround='#8e907e', hemiI=1.5, sunI=1.1)),
    'evening': ('golden', 16, 290, dict(exposure=1.16, top='#3a6cae', horizon='#e8ceb4', sun='#ffdcb4', hemiSky='#e8e8ee', hemiGround='#a09a90', hemiI=1.5, sunI=1.15)),
}
AIR = {   # (fog from, to; air; haze over the land)
    'crystal': (14000, 160000, .000015, .07, 40000), 'clear': (9000, 110000, .00004, .12, 26000), 'soft': (5000, 60000, .00007, .18, 18000)}


def sight(name, lat, lon, topM=None, wideM=200, **o):
    """One of the place's great sights, named before anything is built; ride_check.mjs measures it. topM: above the sea, or heightM=…"""
    return {'name': name, 'lat': lat, 'lon': lon, **({'topM': topM} if topM is not None else {}), 'wideM': wideM, **o}


class Region:
    def __init__(self, pack, board, words, shirts, cars, trees, crowns, roles, swap, under, alpine, grasses, cover, labels=None, packs=('alps',), south=False, flags=None, tint=('#8a9a58', '#98a862', '#7a8a4c', '#a6ac6a')):
        self.__dict__.update(locals()); del self.__dict__['self']
        self.labels = labels or {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}

    # ---------------------------------------------------------------- a scene with every default set
    def scene(self, rid, title, region, desc, seed, kits, light='clear', air='clear', sights=(), snow=(1500, 1000), palette=None, wild=True, sun=None, weather=None, clouds=10, paved=6.8):
        L = line(rid); END = (len(L) - 1) * 10; S = I.base(rid, title, region, desc, seed)
        S.update(kits=list(kits), packs=[self.pack, *self.packs], sights=list(sights), switchbacks=False, placeTrim=True, placeLodM=[90, 280], roadStub={'lengthM': 4, 'markings': 'it'}, snowLineM=snow[0], treelineM=snow[1]); S.pop('hairpinWalls', None)
        S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}; S['verge']['markers'] = {'units': 'km', 'climbs': []}; S['verge']['rails'] = False
        S['places'].update(trimM=5.6, powerM=0, buildingsM=250); S['osm'].update(corridorM=1200); S['terrainBuild'].update(padM=9000, mapLakes=True)
        time, elev, az, tune = LIGHTS[light]
        if self.south: az = (180 - az) % 360                                           # (the sun stands in the north)
        S['timeOfDay'] = time; S['lighting'] = {'baked': time, 'sun': {'elev': (sun or (elev, az))[0], 'az': (sun or (elev, az))[1]}, 'windowM': 5000, 'tune': dict(tune)}
        S['effects'] = {'canopyShade': {}, 'grade': {'saturation': 1.12, 'contrast': .08, 'warm': .04, 'lift': .02, 'sun': 1.1, 'sky': 1.02}}
        a, b, d, hz, rng = AIR[air]; S['atmosphere'] = {'fogNearM': a, 'fogFarM': b, 'airDensity': d, 'airFalloff': .0015, 'haze': .08}
        S['vista'] = {'rock': {'ribs': 1.0, 'ledges': .5, 'scree': .5, 'cuts': .6}, 'snow': {'gullies': .95, 'ledges': .6, 'blanket': .55}, 'meadow': {'mottle': 1.0}, 'forest': {'crowns': .9, 'boost': 1.4},
                      'haze': {'strength': hz, 'rangeM': rng, 'falloffM': 1200, 'blue': .6}, 'ridgeInk': {'strength': .28, 'thresh': .22, 'startM': 500}, 'clouds': {'count': clouds, 'minM': 12000, 'maxM': 24000, 'spanM': 1400}}
        S['palette'] = {**S['palette'], 'turfNeutral': .6, 'farTintAmount': .3, 'villageAmount': .4, **(palette or {})}
        S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': weather or {'clear': 'Clear', 'clouds': 'Clouds', 'rain': 'Rain'}}
        S['farLand'] = {'file': f'routes/scenes/{rid}-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 120000}; S['water'] = {'lakeReachM': 6000}
        S['road'] = {'markings': 'fr', 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'worn', 'tone': 1.1, 'warm': .02, 'pavedM': paved, 'centre': .95, 'patches': .12}]}
        S['groundMesh'].update(easeM=[8, 28], fineRoad=True); S['life'].update(eagles=2, ravens=2)
        S['finishView'] = {**FINISH_VIEW, 'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'pushM': 9, 'liftM': 9, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 4}; S['preview'] = {'positionM': END // 2, 'camera': 'chase'}
        S['suite'] = {'kit': 'common', 'note': f'the common suite with {region}’s grown trees', 'trees': self.trees, 'treesNote': '', 'clouds': .3, 'vergeCards': {'density': .3, 'outM': 11, 'tint': list(self.tint), 'flowers': .03}}
        S['cables'] = {'lifts': False, 'power': False, 'reachM': 4000}
        return S, END, END - 60, random.Random(seed)

    def plant(self, S, bands, town, woods, conifer=None, cover=None, grasses=None, roles=None, swap=None, under=None, **o):
        """Trees by height [{maxM, mix, wet}], a town's trees, the woods'; the rest from the region."""
        g = grasses or self.grasses
        S['vegetation'] = {'layout': 'forest-edge', 'canopyM': 13, 'edge': {'mownM': 5, 'shrubM': 8}, 'treeScale': [.8, 1.15], 'cover': list(cover or self.cover), 'coverScale': [.65, 1.15], 'vergeDensity': .8, 'forestDensity': .7, 'rich': True, 'coverBoost': 1.5, 'sliceScatter': True,
                           'tierKeep': [1, .66, .5], 'offRoad': True, 'windows': {'everyM': 620, 'lengthM': 230, 'reachM': 340, 'downhill': True, 'downhillM': 220, 'keep': .1, 'atLengthM': 240}, **o,
                           'zones': {'pack': self.pack, 'dryBelowM': 0, 'bands': bands, 'town': town, 'crowns': self.crowns, 'broadleaf': woods, 'conifer': conifer or woods, 'alpine': self.alpine, 'roles': {**self.roles, **(roles or {})}, 'swap': {**self.swap, **(swap or {})},
                                     'grasses': {k: g for k in ('east', 'alpine', 'subalpine', 'valley')}, 'under': under or self.under}}
        return S['vegetation']

    # ---------------------------------------------------------------- race day, boards, things by the road
    def race(self, finish, end, crowds, words, seed, flags=None, **o):
        R = I.race(finish, end, crowds, flags=flags or self.flags, seed=seed, **o); R['labels'] = self.labels; R['paintWords'] = list(self.words) + list(words); R['fanShirts'] = list(self.shirts); return R
    def info(self, m, title, *lines, side='right'): return {'atM': m, 'kind': 'info', 'style': self.board, 'title': title, 'lines': list(lines), 'side': side}
    def town(self, m, title, *lines): return {'atM': m, 'kind': 'town', 'style': self.board, 'title': title, 'lines': list(lines)}
    def alt(self, m, title, a=0, *lines, side='left'): return {'atM': m, 'kind': 'col', 'style': self.board, 'title': title, 'alt': a, 'lines': list(lines), 'side': side}
    def parked(self, R, spots, lat=5.9, kinds=None): return _parked(R, kinds or self.cars, spots, lat)
    def fill(self, S, chapters, everyM=170, seed=5):
        """No long empty stretches, and no two alike: chapters = [(fromM, toM, [(asset, lateralM, clearM), …])]. Walks the road; where no placed model stands within
        everyM / 2, the chapter's next thing goes in, left and right in turn. Run tools/settle.py afterwards for the exact spots. (ride_check: close, chapters)"""
        R = random.Random(seed); big = sorted(q['atM'] for q in S['place'] if q.get('atM') is not None and q['asset'] not in self._runs(S)); side = 0
        for a, b, kinds in chapters:
            m, k = a, 0
            while m < b:
                if min((abs(x - m) for x in big), default=1e9) > everyM * .5:
                    asset, lat, clear = kinds[k % len(kinds)]; k += 1; side ^= 1
                    S['place'].append(put(asset, round(m + R.uniform(-12, 12)), ('left', 'right')[side], round(lat + R.uniform(0, 3), 1), clearM=clear, unlessBuilt=min(clear, 6), rot=R.choice((0, -14, 12, 24, -28)))); big.append(m)
                m += everyM * .5
    def _runs(self, S):
        n = {}
        for q in S['place']: n[q['asset']] = n.get(q['asset'], 0) + 1
        return {a for a, k in n.items() if k > 60}
    def main(self, scenes): I.SCENES = scenes; I.main()


def string(asset, spans, lat, step, R=None, gap=0, **o):
    """A run of one piece (fence, hedge, wall, rail) along [(from, to, side)]: pieces `step` m apart that meet."""
    return [put(asset, round(m, 1), sd, lat, facing='along', rot=90, unlessBuilt=3, **o) for a, b, sd in spans for m in [a + step * k for k in range(max(0, int((b - a) / step)))] if not (R and gap and R.random() < gap)]
def things(asset, spots, clear=5, **o):
    """One model at [(m, side, lateralM)]."""
    return [put(asset, m, sd, l, clearM=clear, unlessBuilt=min(clear, 5), **o) for m, sd, l in spots]
def row(a, b, l, sd='both', sp=(), e=10, **o):
    """A planted row of trees."""
    return {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .06, **({} if sd == 'both' else {'sides': sd}), **o}
def open_view(*z):
    """Where the trees make room for the view: [(from, to, widthM)]."""
    return [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in z]
def pave(a, b, reach, color, pattern='slab', **o): return {'fromM': a, 'toM': b, 'reachM': reach, 'color': color, 'pattern': pattern, **o}
def pad(name, lat, lon, w, l, angle=0, **o):
    """A flat built yard (a lodge, a car park), cleared of trees: a scene's `sites` entry."""
    return {'name': name, 'lat': lat, 'lon': lon, 'widthM': w, 'lengthM': l, 'angle': angle, **o}
