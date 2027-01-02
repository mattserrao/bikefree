"""Fog from km 0.4 (the start line stays clear), thickest in the fern gully, torn from km 19, gone by 22.5, clear above, the cloud left lying in the valley. The engine's side of it is the "falls" line in js/engine/routes.js (rideLook)."""
TOP, HIGH = 1135, 1345      # its top while the road comes out of it (km 22-24), and by the High Plains (km 26 on)


def apply(S, api):
    S['weather'].update(presets=['clear', 'clouds', 'rain'], mist={'fromM': 330, 'rampM': 1100, 'toM': 19000, 'fadeM': 3500, 'amount': .8, 'closeM': 85, 'grey': .8})
    S['cloudSea'] = {'topM': TOP, 'reliefM': 185, 'cover': 1, 'power': .5, 'nearGround': True, 'windMps': 3, 'windDeg': 80, 'lit': '#f4ebe0', 'shade': '#74859f', 'rim': '#ffe0b8', 'visibilityM': 52000, 'reachM': 60000, 'nearM': 12000, 'aboveM': [1120, 1180], 'riseM': [1245, 1360, HIGH], 'puff': 1, 'cool': .6, 'heaps': 110, 'centreM': 25600, 'fineM': [4600, 70]}
    # wisps of the cloud's top between the trees where the road comes out of it
    S['cloudShreds'] = {'fromM': 22150, 'toM': 24350, 'windDeg': 80, 'mps': 3.5, 'count': 64, 'sizeM': [14, 38], 'highM': [0, 20], 'acrossM': 300, 'amount': .5}
    S['finishView'].update(bearingDeg=285, liftM=15, pushM=3, pitchDeg=-4)      # the first lodges over the last bend, and the cloud in the valley
