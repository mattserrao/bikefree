"""[lavaux treatment, 24 Dec 2026] Gold at Chillon, the sun going down over the lake at Ouchy (owner: "Gold to sunset"). The sky itself is js/engine/routes.js "lavaux" (rideLight); this is the older look that phones draw, one golden evening."""


def apply(S, api):
    S['palette'] = {**S['palette'], 'rock': '#6f8240', 'cliff': '#66783a', 'cutRock': '#7f8650', 'scree': '#7d8a4c'}      # (the terraces: phones paint every steep slope as rock)
    S['timeOfDay'] = 'golden'; S['lighting'] = {'baked': 'golden', 'sun': {'elev': 13, 'az': 262}, 'shade': [1, .66], 'windowM': 6000, 'tune': {'elev': 13, 'az': 262, 'top': '#4a78b8', 'horizon': '#ffd2a0', 'sun': '#ffc98a', 'hemiSky': '#e9e6ea', 'hemiGround': '#b4a282', 'hemiI': 1.5, 'sunI': 2.6, 'exposure': 1.08}}
    S['weather']['labels'] = {'clear': 'Gold to sunset', 'clouds': 'Cloud on the Dents du Midi', 'rain': 'Summer rain on the lake'}
