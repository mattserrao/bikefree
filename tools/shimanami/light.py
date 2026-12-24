"""[shimanami treatment, 24 Dec 2026] The hour, last (owner: "Clear April morning"): low sun over the first harbour, higher as one rides, full on the castle's white walls at the finish. The sky is js/engine/ride-light.js (js/engine/routes.js "shimanami"); here the older look that phones draw."""


def apply(S, api):
    S['timeOfDay'] = 'morning'; S['lighting'] = {'windowM': 6000, 'baked': 'morning', 'sun': {'elev': 30, 'az': 92}, 'shade': [1, .62], 'fine': {'spanM': 170, 'aheadM': 45, 'zones': [[25232, api['END']]]}, 'tune': {'elev': 30, 'az': 92, 'top': '#3a7fcd', 'horizon': '#dbe7ec', 'sun': '#fff0d6', 'hemiSky': '#e9eef2', 'hemiGround': '#949a7a', 'hemiI': 1.65, 'sunI': 2.7, 'exposure': 1.08}}
    S['grade'] = {'contact': 0, 'bloom': .12, 'temperature': .02, 'saturation': 1.0, 'highlights': [.53, .51, .48]}; S['sky'] = {'shafts': 1, 'flare': 2}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'A clear April morning', 'clouds': 'Cloud over the islands', 'rain': 'Spring rain'}}
    S['description'] = 'The sea road on a clear April morning. From Hakata’s harbour over a first great bridge to Ōshima, between citrus terraces, rape in flower and fishing villages, then up onto the three Kurushima Kaikyō bridges, four kilometres of road hung sixty-five metres over the whirlpools of the Inland Sea. Down into Imabari, along its old streets, with the white castle growing at the end of them.'
