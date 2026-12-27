"""The crowd where there is room for it, clothes for three thousand metres, boards that face the rider, what the route's text and phones' older world say."""
from . import plan, way


def apply(S, api):
    R = S['raceDay']; E = way.END; R['mild'] = True; S['people'] = {'tempC': 8}
    R['crowd'] = [{**c, **({'fromM': plan.VIEW - 32, 'toM': plan.VIEW + 64} if c['name'] == 'The balcony' else {})} for c in R['crowd']]
    S['life'].update(moments=[], cows=[]) if 'moments' in S['life'] else None
    for b in S['boards']: b['front'] = True
    S['noGantryM'] = [E - 1000, 17690, 17700]; S['roadStub'] = {'lengthM': 4, 'markings': 'none'}
    S['lighting']['tune'].update(sun='#fff0d6'); S['lighting']['sun'] = {'elev': 34, 'az': 236}; S['lighting']['tune'].update(elev=34, az=236)
    S['sights'] = [{'name': 'Song-Kul', 'lat': way.at(29900, -900)[0], 'lon': way.at(29900, -900)[1], 'topM': 3040, 'wideM': 2600}, {'name': 'The wall of bends', 'lat': way.at(9900)[0], 'lon': way.at(9900)[1], 'topM': 2900, 'wideM': 900}]
    S['description'] = 'Gravel, a horse’s pace and an enormous sky. From a plank bridge in a dry valley up past herders’ cottages and stands of dark, narrow spruce, until the wood opens and the whole Moldo-Ashuu stands ahead: bend over bend on pale walls, up to 3,225 metres. Over the top there are no more trees: only grass, flowers, yurts with their smoke, a flock on the road and herders who gallop beside you. The last three kilometres follow the lake, wide and blue, while a storm crosses its far shore.'
    S['finishView'].update(bearingDeg=6, liftM=8, pitchDeg=0, pushM=2, side='left', wideDeg=8)
    for z in S['road']['zones']: z['surface'] = 'tierra'
    S['road'].update(surface='tierra', earth='#a8906c')
