#!/usr/bin/env python3
"""[new routes, 20 Dec 2026] Writes five new routes' scenes, each from the nearest finished route's look (its light, air, plants, trees, rocks, scrub,
house set and models) with its own road, towns, climbs, sights, race and things by the road:

  amalfi          Amalfi Coast           Campania, Italy           from cipressapoggio (the Ligurian coast road)
  tourmalet       Col du Tourmalet       Hautes-Pyrénées, France   from alpedhuez (the Dauphiné's pastures and pass)
  flanders        Flemish Ardennes       East Flanders, Belgium    from roubaix (the Nord's farms, cobbles and brick)
  transfagarasan  Transfăgărășan         Sibiu, Romania            from glockner (spruce, beech, a high pass's hairpins)
  icefields       Icefields Parkway      Alberta, Canada           from glockner, in the Rockies' house set

Owner, 20 Dec: "Proceed with these 5. Ensure they lead to kit unlocks as well as have segments etc" (segments: tools/segments/maps.mjs; kit: js/kit/catalog.js).

  python3 tools/trace_osm.py "lat,lon;…" → routes/catalog.json → python3 tools/build_park_routes.py <id>
  BIKEFREE_RECORD=1 python3 tools/newfive_scenes.py [ids]
  python3 tools/fetch_osm_corridor.py <id> && python3 tools/build_places.py <id> && python3 tools/build_terrain_grid.py <id> && python3 tools/far_terrain_route.py <id>
                (far land snow: amalfi 9000,9000; tourmalet 2500,1900; flanders 9000,9000; transfagarasan 2300,1800; icefields 2500,2200)
  npm run routes:build
Names of races are invented. The template's metre-bound things (boards, crowds, paving, models, view lanes, walls) are not carried over."""
import copy, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from region_kit import *
from region_kit import Region
from old_town import old_town

KEEP = ('assets', 'extraAssets', 'kits', 'packs', 'atmosphere', 'biome', 'bridgeColors', 'buildingKit', 'buildings', 'cables', 'coastRocks', 'effects', 'grade', 'groundMesh', 'lighting', 'osm',
        'palette', 'places', 'placeLodM', 'post', 'realHorizon', 'reflectorPosts', 'roadAlign', 'roadStub', 'rocks', 'scrub', 'relief', 'sky', 'snowLineM', 'treelineM', 'style', 'suite', 'switchbacks',
        'terrain', 'terrainBuild', 'timeOfDay', 'trees', 'vegetation', 'vista', 'water', 'weather', 'sea', 'oceanSide', 'format', 'homes', 'life', 'verge', 'mountainRoad', 'trimM')
SC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'routes', 'scenes')


def from_template(rid, tid, title, region, desc, seed, sights, **o):
    # (tools/<route>/template.json: a route treated since keeps there what others copied from it)
    kept = os.path.join(os.path.dirname(os.path.abspath(__file__)), tid, 'template.json'); T = json.load(open(kept if os.path.exists(kept) else os.path.join(SC_DIR, f'{tid}.json'))); L = line(rid); END = (len(L) - 1) * 10; FIN = END - 60
    S = {k: copy.deepcopy(T[k]) for k in KEEP if k in T}
    S.update(title=title, region=region, description=desc, seed=seed, sights=list(sights), terrainGridFile=f'routes/scenes/{rid}-terrain.grid.bin.gz', placesFile=f'routes/scenes/{rid}-places.bin.gz',
             farLand={'file': f'routes/scenes/{rid}-far.json', 'nearM': 8200, 'holeM': 5200, 'visibilityM': 120000}, bridges=[], lookouts=[], signs=[], place=[], boards=[], paving=[])
    S['places'] = {k: v for k, v in S.get('places', {}).items() if k != 'none'}
    S['terrainBuild'] = {k: v for k, v in S.get('terrainBuild', {}).items() if k != 'lakeNames'}      # (the template's own lakes' names)
    S['mountainRoad'] = {'tunnels': [], 'waterfalls': []}
    S['verge'] = {**S.get('verge', {}), 'markers': {**S.get('verge', {}).get('markers', {'units': 'km'}), 'climbs': []}, 'poles': [], 'posts': [], 'debris': []}
    S['life'] = {k: v for k, v in S.get('life', {}).items() if k not in ('moments', 'movers', 'name')}; S['life']['name'] = region.split(',')[0]
    V = S.get('vegetation', {})
    if isinstance(V.get('windows'), dict): V['windows'] = {k: v for k, v in V['windows'].items() if k != 'at'}
    if 'homes' in S: S['homes'] = {'set': S['homes']['set'], 'map': True, 'seed': seed % 997}
    S['road'] = {'markings': T.get('road', {}).get('markings', 'fr'), 'surface': 'worn', 'zones': [{'fromM': 0, 'toM': END, 'surface': 'worn', 'tone': 1.12, 'warm': .04, 'pavedM': o.get('paved', 6.4), 'centre': .9, 'patches': .2}]}
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'pushM': 9, 'liftM': 9, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 4}
    S['preview'] = {'positionM': o.get('preview', END // 2), 'camera': 'chase'}
    S['paving'] = [pave(0, 120, 11, o.get('stone', '#a8a090')), pave(FIN - 80, END, 13, o.get('stone', '#a8a090'))]
    return S, END, FIN, random.Random(seed)


def crowd(a, b, per, rows, cheer, name): return (a, b, per, rows, cheer, name)


def boards(R, *items): return [R.town(m, t) if k == 'town' else R.alt(m, t, a) if k == 'col' else R.info(m, t, *a) for k, m, t, a in items]


def climbs(S, *spans): S['verge']['markers']['climbs'] = [{'name': n, 'fromM': a, 'toM': b} for n, a, b in spans]


def zones(S, *z):
    """Road zones over the default: (fromM, toM, {surface, tone, warm, pavedM, …})."""
    base = S['road']['zones'][0]; out = []; m = 0
    for a, b, q in sorted(z):
        if a > m: out.append({**base, 'fromM': m, 'toM': a})
        out.append({**base, **q, 'fromM': a, 'toM': b}); m = b
    if m < base['toM']: out.append({**base, 'fromM': m, 'toM': base['toM']})
    S['road']['zones'] = out


# ---------------------------------------------------------------------------------- regions (flags, words, shirts, labels, cars)
def region(board, words, shirts, flags, labels, cars, pack='alps'):
    return Region(pack, board=board, words=words, shirts=shirts, cars=cars, trees={}, crowns={}, roles={}, swap={}, under=[], alpine={}, grasses=[], cover=(), flags=flags, labels=labels)


IT = region('it', ['FORZA!', 'DAI DAI DAI', 'VAI!', 'COSTIERA ♥', 'ALLEZ', 'SEMPRE AVANTI'], ['#1f5fa8', '#f3b6c4', '#f7d417', '#f2efe6'], [['v', '#008c45', '#f4f5f0', '#cd212a']],
            {'finish': 'ARRIVO', 'flamme': 'ULTIMO KM', 'km': '{n} KM ALL’ARRIVO', 'start': 'PARTENZA'}, ('it_utilitaria', 'it_ape', 'it_vespa'), 'italia')
FR = region(None, ['ALLEZ!', 'ALLEZ ALLEZ', 'COURAGE', 'LE GÉANT', 'TOURMALET ♥', 'VAS-Y!'], ['#f7d417', '#f2efe6', '#c8322a', '#1f4f9a'], [['v', '#0055a4', '#f4f5f0', '#ef4135'], ['v', '#d52b1e', '#f3d000', '#d52b1e']],
            {'finish': 'ARRIVÉE', 'flamme': 'DERNIER KM', 'km': '{n} KM', 'start': 'DÉPART'}, ('fr_voiture', 'fr_fourgon'))
BE = region(None, ['ALLEZ!', 'HUP HUP', 'VLAANDEREN ♥', 'KOERS!', 'DE RONDE', 'KASSEIEN'], ['#f7d417', '#1a1a1a', '#e8312a', '#f2efe6'], [['v', '#1a1a1a', '#fdda24', '#ef3340'], ['h', '#fff200', '#1a1a1a', '#fff200']],
            {'finish': 'AANKOMST', 'flamme': 'LAATSTE KM', 'km': 'NOG {n} KM', 'start': 'VERTREK'}, ('fr_voiture', 'fr_fourgon', 'fr_tracteur'))
RO = region('at', ['HAI!', 'HAI ROMÂNIA', 'TRANSFĂGĂRĂȘAN', 'BRAVO!', 'MAI REPEDE', 'BÂLEA ♥'], ['#002b7f', '#fcd116', '#ce1126', '#f2efe6'], [['v', '#002b7f', '#fcd116', '#ce1126']],
            {'finish': 'SOSIRE', 'flamme': 'ULTIMUL KM', 'km': '{n} KM', 'start': 'START'}, ('al_bil', 'al_bilb', 'al_bobil', 'al_motorrad'))
CA = region('us', ['GO GO GO!', 'ALLEZ!', 'ICEFIELDS', 'BOW SUMMIT', 'YOU GOT THIS', 'EH!'], ['#d80621', '#f2efe6', '#1f4f9a', '#2f6b3a'], [['h', '#1f4f9a', '#f2efe6', '#e8c33a']],
            {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, ('al_bil', 'al_bilb', 'al_bobil'))      # (a red-white-red banner reads as Peru's: the fans' own colours, Alberta's blue and gold)


# ====================================================================================== Amalfi Coast
def amalfi():
    PRA, FUR, CON, AMA, ATR, RAV = 6370, 10400, 13120, 16660, 17470, 23240
    S, END, FIN, R = from_template('amalfi', 'cipressapoggio', 'Amalfi Coast', 'Campania, Italy',
        'The coast road that hangs over the sea. Out of Positano’s stacked pastel houses and round its bay, then along the cliffs past Praiano, over the bridge of the Fiordo di Furore '
        'and down into Amalfi under its cathedral. Then the climb: through Atrani’s one square and up the valley in lemon terraces to Ravello, high above the gulf.', 30001,
        [sight('Positano', 40.6285, 14.4858, heightM=120, wideM=600), sight('The Fiordo di Furore', 40.6164, 14.5531, heightM=60, wideM=120, minDeg=4), sight('Amalfi', 40.6343, 14.6027, heightM=80, wideM=500),
         sight('Ravello on its ridge', 40.6493, 14.6116, heightM=60, wideM=400)], stone='#b5aa97', preview=FUR + 300)
    S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 5, 'marginM': 25}}      # (Ravello's hairpins are tighter than the drawn road can follow at 4 m)
    S['sea'] = True; S['oceanSide'] = 'right'; S['terrainBuild'].update(coastline='s', padM=7000)
    S['groundMesh']['fineCells'] = 48      # (finer ground round Ravello’s bends: the 32-cell patch rose over a terraced bend’s edge)
    S['sound'] = {'note': 'the sea far below, scooters and bus horns in the bends, church bells, the crowds of Amalfi', 'base': {'woods': .2, 'open': .35}}
    climbs(S, ('Positano', 0, 1500), ('Ravello', ATR + 200, END - 60))
    S['road']['markings'] = 'it'; zones(S, (0, 600, {'surface': 'fresh', 'tone': 1.15}), (AMA - 300, ATR + 200, {'surface': 'patched', 'tone': 1.25, 'warm': .14}), (RAV - 500, END, {'surface': 'fresh', 'tone': 1.15}))
    S['qcAccept'] = [{'check': 'path-jog', 'fromM': 18000, 'toM': 18250, 'why': 'the turn out of Atrani’s square onto the Ravello road, as mapped (looked at: a corner, no kink)'}]
    S['bridges'] = [{'fromM': 10480, 'toM': 10570, 'name': 'Fiordo di Furore'}, {'fromM': 17510, 'toM': 17630, 'name': 'Atrani'}]      # (the fjord's bridge and the viaduct over Atrani's beach, where the sea is under the road)
    S['mountainRoad'].update(guardwalls=[{'fromM': 600, 'toM': AMA - 400, 'dropM': 3, 'openAtBuildingsM': 14}, {'fromM': ATR + 400, 'toM': RAV - 400, 'dropM': 3, 'openAtBuildingsM': 14}])
    S['raceDay'] = IT.race(FIN, END, [crowd(0, 220, .6, 2, .85, 'Positano'), crowd(PRA - 80, PRA + 80, .4, 2, .8, 'Praiano'), crowd(AMA - 150, AMA + 150, .8, 2, .9, 'Amalfi'), crowd(FIN - 300, END, 1.2, 3, .95, 'Ravello')],
                           ['RAVELLO', 'LIMONI ♥', 'AMALFI'], 30001, kom=[(1500, 'Positano'), (END - 70, 'Ravello')])
    S['boards'] = boards(IT, ('info', 60, 'Giro della Costiera', (f'Ravello {END / 1000:.1f} km',)), ('town', 90, 'Positano', ()), ('town', PRA - 200, 'Praiano', ()), ('info', FUR - 260, 'Fiordo di Furore', ('Ponte',))
                         , ('town', CON - 200, 'Conca dei Marini', ()), ('town', AMA - 300, 'Amalfi', ()), ('town', ATR - 120, 'Atrani', ()), ('info', ATR + 300, 'Ravello', ('7 km',)), ('town', RAV - 600, 'Ravello', ()), ('col', END - 40, 'Ravello', 350))
    P = S['place']
    P += [put('it_chiesa', m, sd, l, clearM=16, unlessBuilt=10) for m, sd, l in ((340, 'left', 26), (PRA + 60, 'left', 22), (AMA + 60, 'left', 30), (RAV - 300, 'right', 24))]
    for m in range(400, AMA - 400, 240): P.append(put('it_lampione', m, 'right', 5.2, unlessBuilt=1))
    P += [put('it_vespa', m, sd, 5.4, facing='along', rot=18) for m, sd in ((180, 'left'), (PRA + 30, 'left'), (AMA - 80, 'left'), (AMA + 120, 'right'), (RAV - 200, 'left'))]
    P += [put('it_tavolini', m, sd, 7.2, clearM=4, unlessBuilt=2) for m, sd in ((140, 'left'), (PRA + 70, 'left'), (AMA + 30, 'right'), (ATR + 20, 'left'), (RAV - 120, 'left'))]
    P += [put('it_gozzo', m, 'right', 18 + k * 3, rot=70 + k * 12, unlessBuilt=4) for k, m in enumerate((AMA - 120, AMA - 100, AMA - 84))] + [put('it_ombrelloni', AMA - 60, 'right', 30, facing='along', rot=90, clearM=10, unlessBuilt=8)]
    IT.fill(S, [(600, PRA - 300, [('it_vaso', 6, 2), ('it_edicola', 7, 3), ('it_muretto', 7, 4), ('it_panchina', 6, 2)]), (PRA + 300, AMA - 400, [('it_muretto', 7, 4), ('it_vaso', 6, 2), ('it_croce', 7, 3), ('it_utilitaria', 6, 3)]),
                (ATR + 300, RAV - 400, [('it_vigna', 14, 8), ('it_muretto', 7, 4), ('it_ape', 6, 3), ('it_fontana', 8, 4)])], 180)
    S.setdefault('andenes', {'zones': []})      # ([still rough, 21 Dec] the old streets: Positano, Praiano, Amalfi (its inland side: the harbour is the other), Ravello)
    old_town(S, [(20, 520), (PRA - 160, PRA + 160), (AMA - 260, AMA + 200, None, {'sides': ['left']}), (END - 520, END - 90)], region='costiera', seed=71, sun=(26, 232), baked='golden',
             colours={'top': '#3a7cc8', 'horizon': '#d6dde0', 'sun': '#ffd9a6', 'hemiSky': '#ebe6dc', 'hemiGround': '#a89878'}, hemiI=1.7, sunI=3.2, exposure=1.1, saturation=.96, air=.3, lines=True, bounce=.28)
    S['finishView'].update(bearingDeg=150, liftM=20, pushM=10)
    S['rocks'] = {**S['rocks'], 'kind': 'karst', 'cutFace': .9}   # ([visual review, 21 Dec] the coast's cut limestone in ribs: bedded smeared as streaks on the cut faces)
    S['homes'] = {**S.get('homes', {'map': True, 'seed': 7}), 'set': 'campania'}      # [toolbox regions, 21 Dec 2026] the region's own houses (tools/blender/homes)
    import amalfi as parts      # [amalfi treatment, 24 Dec 2026] each part has a file of its own (tools/amalfi/<part>.py: apply(S, api))
    return parts.dress(S, dict(END=END, FIN=FIN, PRA=PRA, FUR=FUR, CON=CON, AMA=AMA, ATR=ATR, RAV=RAV, put=put, pinned=pinned, crowd=crowd, IT=IT, zones=zones, old_town=old_town, R=R))


# ====================================================================================== Col du Tourmalet
def tourmalet():
    BAR, SUP = 7230, 11160
    S, END, FIN, R = from_template('tourmalet', 'alpedhuez', 'Col du Tourmalet', 'Hautes-Pyrénées, France',
        'The giant of the Pyrenees, from the west. Out of Luz-Saint-Sauveur between its slate roofs, up the gorge of the Bastan to the spa village of Barèges, '
        'then out of the trees into the open: pastures, avalanche walls, the ski lifts of Super-Barèges and the last long bends under the Pic du Midi’s observatory to the pass at 2,115 m.', 30002,
        [sight('Pic du Midi de Bigorre', 42.9366, 0.1420, 2877, 1200)], stone='#a39c8e', preview=SUP + 2500)
    S['kits'] = ['models/france/ventoux.json']; S['roadAlign'] = {'turns': {'minRadiusM': 11, 'maxShiftM': 6, 'marginM': 25}}      # (the hairpin above Luz)
    S['sound'] = {'note': 'the Bastan’s water under the road, cowbells and sheep bells, wind on the pass, the crowd at the top', 'base': {'woods': .3, 'open': .45}}
    climbs(S, ('Col du Tourmalet', 0, END - 40))
    S['road']['markings'] = 'fr'; zones(S, (BAR - 250, BAR + 300, {'surface': 'patched', 'tone': 1.2}), (FIN - 300, END, {'surface': 'fresh', 'tone': 1.1}))
    S['mountainRoad'].update(guardwalls=[{'fromM': 900, 'toM': BAR - 300, 'dropM': 3, 'openAtBuildingsM': 14}, {'fromM': BAR + 400, 'toM': END - 200, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14}], chevrons={'fromM': BAR, 'chevronDeg': 50})
    S['qcAccept'] = [{'check': 'path-jog', 'fromM': 7000, 'toM': 7250, 'why': 'the bend through Barèges’ street, as mapped'}]
    S['verge']['poles'] = [{'fromM': SUP - 500, 'toM': END - 100, 'spacingM': 40}]
    S['raceDay'] = FR.race(FIN, END, [crowd(0, 220, .6, 2, .85, 'Luz-Saint-Sauveur'), crowd(BAR - 120, BAR + 120, .6, 2, .9, 'Barèges'), crowd(SUP - 60, SUP + 80, .5, 2, .9, 'Super-Barèges'),
                                      crowd(END - 2000, END - 800, .7, 2, .92, 'Last bends'), crowd(FIN - 260, END, 1.4, 3, .97, 'Col du Tourmalet')], ['GÉANT', 'TOURMALET', 'PYRÉNÉES ♥'], 30002, kom=[(END - 40, 'Col du Tourmalet')])
    S['boards'] = boards(FR, ('info', 60, 'Col du Tourmalet', (f'{END / 1000:.1f} km', '2115 m')), ('town', 110, 'Luz-Saint-Sauveur', ()), ('town', BAR - 300, 'Barèges', ()), ('info', BAR + 500, 'Col du Tourmalet', ('11 km',)),
                         ('info', SUP - 200, 'Super-Barèges', ()), *[('info', m, 'Col du Tourmalet', (f'{(END - m) / 1000:.0f} km',)) for m in range(2000, END - 900, 2000)], ('col', END - 30, 'Col du Tourmalet', 2115))
    P = S['place']
    IT.fill(S, [(300, BAR - 300, [('fr_mas', 18, 10), ('fr_ruches', 10, 4), ('fr_borie', 14, 6)]), (BAR + 300, SUP - 300, [('fr_borie', 14, 6), ('fr_stele', 7, 3), ('fr_jalon', 6, 2)]),
                (SUP + 300, END - 200, [('fr_jalon', 6, 2), ('fr_borie', 14, 6), ('fr_stele', 7, 3)])], 220)
    S.setdefault('andenes', {'zones': []})      # ([still rough] Luz's street and Barèges's one street)
    old_town(S, [(20, 420), (BAR - 260, BAR + 180)], region='pyrenees', seed=72, sun=(30, 140), baked='morning',
             colours={'top': '#3578cc', 'horizon': '#cfdde2', 'sun': '#ffe0b0', 'hemiSky': '#e8ebec', 'hemiGround': '#8f9a72'}, hemiI=1.65, sunI=3.1, exposure=1.08, saturation=.98, air=.3, lines=True, bounce=.26)
    S['finishView'].update(bearingDeg=80, liftM=12)
    S['homes'] = {**S.get('homes', {'map': True, 'seed': 7}), 'set': 'pyrenees'}      # [toolbox regions, 21 Dec 2026] the region's own houses (tools/blender/homes)
    return S


# ====================================================================================== Flemish Ardennes
def flanders():
    KW, KW1, PA, PA1, KO, KO1, MA, MA1, TA, TA1 = 10800, 12400, 13000, 13800, 18400, 19600, 22300, 23600, 24400, 25800
    S, END, FIN, R = from_template('flanders', 'roubaix', 'Flemish Ardennes', 'East Flanders, Belgium',
        'A loop of the Tour of Flanders’ hills from Oudenaarde: out along the Scheldt, then the Oude Kwaremont’s long cobbles, the Paterberg’s wall, '
        'the Koppenberg so steep the crowd walks beside you, the Mariaborrestraat’s setts and the Taaienberg’s gutter, between brick farms, poplars and fields of beet. Back to the Markt for a beer.', 30003,
        [sight('Oudenaarde’s town hall and church', 50.8452, 3.6042, heightM=88, wideM=120, minDeg=3)], stone='#a39a8c', preview=KO + 200)
    import finish; S = finish.air_soft(S, 4500, 45000, 1.4e-4, .36, 10000)
    town = {'preset': 'pevele', 'attached': True, 'archetypes': {'village': 1, 'cottage': .5, 'block': .15, 'farmhouse': 0, 'shed': .1}, 'shops': .4, 'garage': .05, 'leanTo': 0}
    S['buildingKit']['styles'] = [{**town, 'fromM': 0, 'toM': 1500}, {'fromM': 1500, 'toM': END - 2200, 'preset': 'pevele', 'archetypes': {'farmhouse': 1, 'cottage': 1, 'village': .5, 'block': 0, 'shed': .4}}, {**town, 'fromM': END - 2200}]      # (farms and cottages in the hills: Roubaix's town blocks only in Oudenaarde)      # (the template's grey Nord morning, opened as on Roubaix)
    S['sound'] = {'note': 'tyres drumming on the cobbles, the crowd on the climbs, cows, a tractor, church bells in Oudenaarde', 'base': {'woods': .25, 'open': .45}}
    climbs(S, ('Oude Kwaremont', KW, KW1), ('Paterberg', PA, PA1), ('Koppenberg', KO, KO1), ('Steenbeekdries', MA, MA1), ('Taaienberg', TA, TA1))
    cob = {'surface': 'cobble', 'tone': 1.45, 'warm': .12, 'pavedM': 4.6, 'edges': False, 'centre': 0}
    zones(S, (KW, KW1, cob), (PA, PA1, cob), (KO, KO1, {**cob, 'pavedM': 3.4}), (MA, MA1, cob), (TA, TA1, cob), (0, 400, {'surface': 'fresh', 'tone': 1.1}))
    S['raceDay'] = BE.race(FIN, END, [crowd(0, 250, .8, 2, .9, 'Oudenaarde'), crowd(KW1 - 500, KW1 + 40, 1.0, 2, .95, 'Oude Kwaremont'), crowd(PA1 - 350, PA1 + 30, 1.2, 3, .97, 'Paterberg'),
                                      crowd(KO1 - 380, KO1 + 30, 1.3, 3, .98, 'Koppenberg'), crowd(TA1 - 400, TA1 + 30, .9, 2, .95, 'Taaienberg'), crowd(FIN - 250, END, 1.3, 3, .96, 'Oudenaarde Markt')],
                           ['RONDE', 'KOPPENBERG', 'PATERBERG', 'KWAREMONT'], 30003, kom=[(KW1, 'Oude Kwaremont'), (PA1, 'Paterberg'), (KO1, 'Koppenberg'), (TA1, 'Taaienberg')])
    S['boards'] = boards(BE, ('info', 60, 'Vlaamse Ardennen', (f'{END / 1000:.1f} km',)), ('town', 120, 'Oudenaarde', ()), ('info', KW - 150, 'Oude Kwaremont', ('2,2 km', 'kasseien')), ('info', PA - 120, 'Paterberg', ('360 m',)),
                         ('info', KO - 120, 'Koppenberg', ('600 m', 'max 22 %')), ('info', MA - 120, 'Steenbeekdries', ()), ('info', TA - 120, 'Taaienberg', ()), ('town', END - 2200, 'Oudenaarde', ()))
    P = S['place']
    P += [put('fr_eglise', m, sd, l, clearM=18, unlessBuilt=12) for m, sd, l in ((KW1 + 60, 'left', 26), (180, 'right', 30))] + [put('fr_estaminet', m, sd, 14, clearM=10, unlessBuilt=8) for m, sd in ((KW1 + 30, 'right'), (PA1 + 60, 'left'), (KO1 + 50, 'right'))]
    P += [put('fr_calvaire', m, sd, 7, clearM=3) for m, sd in ((4200, 'right'), (9200, 'left'), (16200, 'right'), (21000, 'left'), (28000, 'right'))]
    IT.fill(S, [(400, KW - 200, [('fr_cense', 24, 14), ('fr_betteraves', 30, 10), ('fr_ballots', 16, 6), ('fr_moulinnord', 40, 12)]),
                (KW1 + 200, END - 2000, [('fr_cense', 24, 14), ('fr_champble', 30, 10), ('fr_ballots', 16, 6), ('fr_tracteur', 12, 5), ('fr_champcolza', 30, 10), ('fr_calvaire', 7, 3)])], 200)
    S.setdefault('andenes', {'zones': []})      # ([still rough] Oudenaarde: out of the Markt, and back into it)
    old_town(S, [(20, 900), (END - 1500, END - 60)], region='nord', seed=73, sun=(22, 228), baked='golden',
             colours={'top': '#4a86c8', 'horizon': '#dcd8cc', 'sun': '#ffd8a4', 'hemiSky': '#e8e8e6', 'hemiGround': '#929070'}, hemiI=1.6, sunI=3.1, exposure=1.08, saturation=.98, air=.4, lines=True, bounce=.26)
    S['finishView'].update(bearingDeg=20, liftM=10)
    # [flanders treatment, 24 Dec 2026] each part has a file of its own (tools/flanders/<part>.py: apply(S, api)), the light last
    import importlib; from sea_slope import Way; from france_scenes import pinned
    api = dict(END=END, FIN=FIN, way=Way('flanders'), put=put, pinned=pinned, row=row, crowd=crowd, BE=BE, zones=zones, cob=cob, old_town=old_town, R=R)
    for part in ('town', 'hills', 'fields', 'life', 'light'): importlib.import_module(f'flanders.{part}').apply(S, api)
    return S


# ====================================================================================== Transfăgărășan
def transfagarasan():
    CAS, LAC = 22970, 30710
    S, END, FIN, R = from_template('transfagarasan', 'glockner', 'Transfăgărășan', 'Sibiu, Romania',
        'The road over the Făgăraș mountains from the north. From the farms of Cârțișoara up a long valley in beech and spruce, beside the Bâlea river, to the waterfall’s chalet; '
        'then out above the trees, where the road folds itself into the famous ladder of hairpins on a bare green wall and climbs to the tunnel’s mouth by the glacier lake of Bâlea at 2,034 m.', 30004,
        [sight('The Bâlea cirque and its hairpins', 45.6080, 24.6130, 2300, 2000), sight('Negoiu', 45.5870, 24.5600, 2535, 2400)], stone='#9f9a90', preview=CAS + 4000)
    S['sound'] = {'note': 'the Bâlea river beside the road, cowbells in the valley, wind and choughs on the hairpins, motorbikes and a horn at the lake', 'base': {'woods': .45, 'open': .3}}
    S['homes'] = {'set': 'carpathia', 'map': True, 'seed': 41}      # [toolbox regions, 21 Dec 2026] (was Salzburg's)
    climbs(S, ('Transfăgărășan', 6000, END - 40))
    S['road']['markings'] = 'fr'; zones(S, (CAS, END, {'surface': 'worn', 'tone': 1.16, 'patches': .4}))
    S['mountainRoad'].update(guardwalls=[{'fromM': 9000, 'toM': END - 200, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14}], chevrons={'fromM': CAS, 'chevronDeg': 50})
    S['verge']['poles'] = [{'fromM': CAS, 'toM': END - 100, 'spacingM': 40}]
    S['raceDay'] = RO.race(FIN, END, [crowd(0, 220, .6, 2, .85, 'Cârțișoara'), crowd(CAS - 100, CAS + 100, .6, 2, .9, 'Bâlea Cascadă'), crowd(END - 2500, END - 1200, .7, 2, .92, 'The hairpins'),
                                      crowd(FIN - 250, END, 1.3, 3, .96, 'Bâlea Lac')], ['BÂLEA', 'FĂGĂRAȘ', 'HAI HAI'], 30004, kom=[(END - 40, 'Bâlea Lac')])
    S['boards'] = boards(RO, ('info', 60, 'Transfăgărășan', (f'Bâlea Lac {END / 1000:.1f} km',)), ('town', 120, 'Cârțișoara', ()), ('info', 6000, 'DN7C', ('Bâlea Lac 25 km',)), ('info', CAS - 200, 'Bâlea Cascadă', ()),
                         ('col', END - 30, 'Bâlea Lac', 2034))
    S['kits'] = S.get('kits', []) + ['models/newfive/romania.json']      # ([still rough] Romania's own things: crosses, haystacks, plank fences, a cart, the stalls)
    S['place'] += [put('ro_taraba', m, sd, 7, facing='along', clearM=3) for m, sd in ((CAS - 60, 'right'), (CAS + 40, 'left'), (END - 260, 'right'), (END - 200, 'left'))] + [put('ro_troita', m, sd, 6, clearM=2) for m, sd in ((700, 'right'), (6000, 'left'), (14000, 'right'), (CAS + 200, 'left'))]
    IT.fill(S, [(600, 6000, [('ro_capita', 18, 10), ('ro_gard', 8, 3), ('ro_poarta', 9, 3), ('ro_fantana', 8, 3), ('ro_caruta', 7, 3), ('ro_troita', 6, 2)]), (6000, CAS - 300, [('al_holz', 10, 4), ('al_benk', 7, 3), ('al_holz', 12, 4)]),
                (CAS + 300, END - 200, [('al_steinmann', 9, 3), ('al_geroell', 10, 4), ('al_geroell', 12, 4), ('ro_stana', 18, 8), ('al_motorrad', 6, 3)])], 200)
    S.setdefault('andenes', {'zones': []})      # ([still rough] Cârțișoara's street of painted gable ends)
    old_town(S, [(20, 520)], region='saxon', seed=74, sun=(28, 150), baked='morning',
             colours={'top': '#3578cc', 'horizon': '#cfdde2', 'sun': '#ffe0b0', 'hemiSky': '#e8ebec', 'hemiGround': '#8f9a72'}, hemiI=1.65, sunI=3.1, exposure=1.08, saturation=.98, air=.3, lines=True, bounce=.26)
    S['finishView'].update(bearingDeg=170, liftM=14)
    import transfagarasan as T      # [transfagarasan treatment, 26 Dec 2026] (tools/transfagarasan/; template.json there: what Song-Kul and the Avenue of the Giants copied)
    return T.dress(S, {})


# ====================================================================================== Icefields Parkway
def icefields():
    HEC, CRO, BOW, LOD = 18950, 33120, 35560, 36320
    S, END, FIN, R = from_template('icefields', 'glockner', 'Icefields Parkway', 'Alberta, Canada',
        'North from Lake Louise on the road between the icefields: a wide valley of lodgepole pine and spruce under grey limestone walls, the Bow river beside you, '
        'Hector Lake through the trees, the Crowfoot Glacier hanging over the road, Bow Lake turquoise under its glacier and the red roof of the lodge, then the climb to Bow Summit over Peyto Lake.', 30005,
        [sight('Mount Hector', 51.5750, -116.2580, 3394, 3000), sight('Crowfoot Mountain and its glacier', 51.6430, -116.4230, 3050, 2600),
         sight('Mount Temple', 51.3510, -116.2060, 3544, 3000)], stone='#a29e94', preview=BOW + 300, paved=7.2)
    S['relief'] = {**S['relief'], 'drama': .1}      # (at .3 the valley's walls hid Mount Hector and Mount Temple)
    S['homes'] = {'set': 'canadianrockies', 'map': True, 'seed': 77};      # [toolbox regions] (was the US Rockies')
    S['terrainBuild'].update(mapLakes=True, minLakeHa=3)      # (the map's lakes laid flat below the road: Bow Lake was found as a basin over the shore road)
    S['sound'] = {'note': 'wind in the pines, the Bow river, ravens; a camper van, a tour bus at the lake; snowmelt at the summit', 'base': {'woods': .45, 'open': .4}}
    climbs(S, ('Bow Summit', LOD + 200, END - 40))
    S['road']['markings'] = 'us'
    S['mountainRoad'].update(guardwalls=[{'fromM': LOD + 600, 'toM': END - 200, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 14}])
    S['raceDay'] = CA.race(FIN, END, [crowd(0, 220, .5, 2, .85, 'Lake Louise'), crowd(BOW - 100, BOW + 120, .5, 2, .9, 'Bow Lake'), crowd(FIN - 250, END, 1.1, 3, .95, 'Bow Summit')],
                           ['BOW SUMMIT', 'PEYTO', 'ICEFIELDS'], 30005, kom=[(END - 40, 'Bow Summit')])
    S['boards'] = boards(CA, ('info', 60, 'Icefields Parkway', (f'Bow Summit {END / 1000:.1f} km', 'Jasper 230 km')), ('info', HEC - 400, 'Hector Lake', ('Viewpoint',)), ('info', CRO - 400, 'Crowfoot Glacier', ('Viewpoint',)),
                         ('info', BOW - 300, 'Bow Lake', ()), ('info', LOD + 200, 'Bow Summit', ('Peyto Lake 6 km',)), ('col', END - 30, 'Bow Summit', 2069))
    S['lookouts'] = [{'atM': m, 'side': 'left', 'widthM': 10, 'lengthM': 46, 'style': 'asphalt'} for m in (HEC,)] + [{'atM': CRO, 'side': 'lake', 'widthM': 10, 'lengthM': 46, 'style': 'asphalt'}]
    S['bridges'] = [{'fromM': 35660, 'toM': 35730, 'name': 'Bow River'}]
    S['qcAccept'] = [{'check': 'lake-side', 'fromM': 33000, 'toM': 33250, 'why': 'the Crowfoot Glacier lookout faces the glacier, not Bow Lake'}]
    S['viewLanes'] = open_view((7000, 8200, 40), (12500, 13600, 40), (HEC - 900, HEC + 700, 44), (24500, 26000, 40), (CRO - 1600, CRO + 600, 50), (BOW - 900, LOD + 300, 50), (39500, END, 40))   # (the valley opens in turn: a chapter each)
    S['lookouts'] += [{'atM': m, 'side': sd, 'widthM': 10, 'lengthM': 40, 'style': 'asphalt'} for m, sd in ((8000, 'right'), (13200, 'left'), (25500, 'right'), (40500, 'left'))]
    S['place'] += [put('al_bobil', m + 8, sd, 8.5, facing='along', clearM=3) for m, sd in ((8000, 'right'), (HEC, 'left'), (25500, 'right'), (CRO, 'left'), (40500, 'left'))] + [put('al_bus', BOW + 60, 'right', 9, facing='along', clearM=4)]
    S['kits'] = S.get('kits', []) + ['models/newfive/canada.json']      # ([still rough] the park's own things: brown signs, red chairs, picnic tables, bear bins, log rails, canoes)
    for m, sd in ((8000, 'right'), (13200, 'left'), (HEC, 'left'), (25500, 'right'), (CRO, 'left'), (40500, 'left')):
        S['place'] += [put('ca_panou', m - 6, sd, 13, clearM=2), put('ca_masa', m + 14, sd, 14, rot=20, clearM=2), put('ca_cos', m + 22, sd, 9, clearM=1), put('ca_gard', m, sd, 15.5, facing='along', clearM=1)]
    S['place'] += [put('ca_semn', 260, 'right', 7, clearM=3), put('ca_scaune', BOW + 20, 'left', 16, clearM=3), put('ca_canoe', LOD - 40, 'left', 18, facing='along', clearM=3), put('ca_cabana', 22000, 'right', 30, clearM=10), put('ca_cabana', LOD + 30, 'left', 34, clearM=10)]
    IT.fill(S, [(400, BOW - 300, [('al_holz', 10, 4), ('al_geroell', 11, 4), ('ca_gard', 9, 3), ('ca_masa', 12, 4), ('al_bobil', 7, 4)]), (BOW + 300, END - 200, [('al_geroell', 10, 4), ('ca_gard', 9, 3), ('al_bobil', 7, 4)])], 260)
    S['finishView'].update(bearingDeg=300, liftM=14)
    return S


SCENES = {'amalfi': amalfi, 'tourmalet': tourmalet, 'flanders': flanders, 'transfagarasan': transfagarasan, 'icefields': icefields}
if __name__ == '__main__': IT.main(SCENES)
