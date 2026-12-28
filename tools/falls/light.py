"""Fog to km 19, thinning to 21, clear above, the cloud left lying in the valley. The engine's side of it is the "falls" line in js/engine/routes.js (rideLook)."""
TOP, HIGH = 1135, 1345      # its top while the road comes out of it (km 22-24), and by the High Plains (km 26 on)


def apply(S, api):
    S['weather'].update(presets=['clear', 'clouds', 'rain'], mist={'fromM': 1500, 'rampM': 900, 'toM': 18600, 'fadeM': 2900, 'amount': .8, 'closeM': 85, 'grey': .8})
    S['cloudSea'] = {'topM': TOP, 'reliefM': 185, 'cover': 1, 'power': .50, 'nearGround': True, 'windMps': 3, 'windDeg': 80, 'lit': '#f4ebe0', 'shade': '#74859f', 'rim': '#ffe0b8', 'visibilityM': 52000, 'reachM': 60000, 'nearM': 12000, 'aboveM': [1120, 1180], 'riseM': [1245, 1360, HIGH]}
    S['finishView'].update(bearingDeg=285, liftM=15, pushM=3, pitchDeg=-4)      # the first lodges over the last bend, and the cloud in the valley
