"""The blue hour on both laps (the owner, 25 Dec 2026). The sky is js/engine/routes.js "kigali"; here the words, the older look that phones draw, and what is seen from where."""
from .city import DOME


def apply(S, api):
    M, END = api['M'], api['END']
    S['timeOfDay'] = 'evening'; S['lighting'] = {'baked': 'evening', 'sun': {'elev': 7, 'az': 262}, 'windowM': 6000, 'tune': {'elev': 7, 'az': 262, 'top': '#1f3a6a', 'horizon': '#f0a878', 'sun': '#ffb487', 'hemiSky': '#8fa6d8', 'hemiGround': '#7a6a62', 'hemiI': 1.35, 'sunI': .85, 'exposure': 1.05}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Blue hour', 'clouds': 'Cloud over the hills', 'rain': 'Lights on wet cobbles'}}
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'left', 'pushM': 9, 'liftM': 9, 'pitchDeg': 2, 'arcM': 8, 'arcUpM': 4}
