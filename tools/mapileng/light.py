"""A late morning just after rain, the same from end to end (the owner's choice): washed air, a wet road. The engine's side is the "mapileng" entry in js/engine/routes.js."""


def apply(S, api):
    S['timeOfDay'] = 'morning'; S['lighting'] = {'baked': 'morning', 'sun': {'elev': 43, 'az': 150}, 'windowM': 6000, 'tune': {**S['lighting']['tune'], 'top': '#2f74bf', 'horizon': '#dbe6ec', 'sun': '#fff0d8', 'sunI': 1.4}}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Just after the rain', 'clouds': 'Grey over the karst', 'rain': 'Rain in the gorge'}}
    S['road']['zones'][0].update(tone=1.0)
