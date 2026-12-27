"""The land's settings: the survey's own ridges with no ribs drawn on them, fine cells by the road."""


def apply(S, api):
    S['relief'] = {'amount': 0, 'drama': .3, 'sharpen': .8, 'gullyM': 460, 'depth': .2, 'clearM': [45, 260]}
    S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'easeM': [5.5, 16], 'wallFeet': True, 'abreast': True}
    S['switchbacks'] = False; S.pop('hairpinWalls', None)
    S['rocks'] = {**(S.get('rocks') or {}), 'kind': 'karst', 'amount': .6, 'sizeM': 10, 'veg': .7, 'crags': 0, 'cutFace': 0}
    S['road']['narrow'] = {'k': .60, 'keep': [[0, 5480], [12960, round(api['END'])]], 'easeM': 140}; S['road']['zones'][1]['toM'] = 13110; S['road']['zones'][0]['toM'] = 5480; S['road']['zones'][1]['fromM'] = 5480
    S['qcAccept'] = [{'check': 'road-floating', 'fromM': 5480, 'toM': 13050, 'why': 'one lane: the road that is drawn ends 2.3 m from its middle (scene road.narrow), on the ledge; the check looks for ground under a road of seven metres'}]
