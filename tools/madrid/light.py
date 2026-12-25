"""The evening, last (owner, 24 Dec: "Gold to lit evening"). The sky is js/engine/ride-light.js (js/engine/routes.js "madrid"); here is what the city does with it, and the older look that phones draw."""
from . import lap


def apply(S, api):
    CB = S['cityBlocks']; END = api['END']
    CB.update(nightGlow=.42, treeLight=.6, litK=1.4, lightCellM=5, lightHighM=[90, 60], roadFill={'min': .32, 'r': 13, 'color': '#ffdcae'})
    S['effects']['grade'] = {'saturation': 1.02, 'contrast': .07, 'warm': .14, 'lift': .02, 'sun': 1.12, 'sky': 1.0}
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Gold, then the lights', 'clouds': 'Clouds over the roofs', 'rain': 'Lights on wet asphalt'}}
    S['lighting']['fine'] = {'spanM': 170, 'aheadM': 45, 'zones': [[0, END]]}
    S['description'] = 'The last evening of the race: four laps through the middle of Madrid. Up the gardens of Recoletos and round the great flag at Colón, then up the Gran Vía straight into the sunset. At Callao the lights come on, theatre by theatre. Down past the domes of Alcalá, along the Prado to the glass hall of Atocha, and home to the fountain of Cibeles, lit in gold.'
