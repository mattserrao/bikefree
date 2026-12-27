"""Die Top: the camera swings right round and looks back north over the bends, down the way he came."""


def apply(S, api):
    S['finishView'] = {**S['finishView'], 'coastM': 24, 'bearingDeg': 356, 'pushDeg': 10, 'side': 'right', 'pushM': 46, 'liftM': 34, 'pitchDeg': -14, 'arcM': 8, 'arcUpM': 5, 'clearM': 260}; S['preview'] = {'positionM': 9950, 'camera': 'chase'}
    S['roadStub'] = {**(S.get('roadStub') or {}), 'lengthM': 4}; S['kits'] = ['models/swartberg/place.json']; S['viewLanes'] = [{'fromM': 10560, 'toM': api['END'], 'widthM': 46}]
    S['road']['zones'][-1]['toM'] = api['END'] + 900      # (the dirt goes on over the pass)
    for b in S['boards']: b['front'] = True
