"""Sunrise over valley fog, clearing to gold. The engine's side is the "linncove" line in js/engine/routes.js (rideLight, fogSky)."""


def apply(S, api):
    S['weather'].update(presets=['clear', 'clouds', 'rain'], labels={'clear': 'Sunrise over the valley fog', 'clouds': 'Clouds on the ridge', 'rain': 'October rain'},
                        mist={'fromM': 2300, 'rampM': 900, 'toM': 15200, 'fadeM': 1500, 'amount': .34, 'closeM': 200, 'grey': .5})
    S['cloudSea'] = {'topM': 905, 'reliefM': 70, 'cover': 1, 'power': .72, 'windMps': 2.4, 'windDeg': 70, 'lit': '#ffe9cf', 'shade': '#8ea0bd', 'rim': '#ffd6a0', 'visibilityM': 60000, 'reachM': 60000, 'nearM': 12000}
