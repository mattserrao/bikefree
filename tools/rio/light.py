"""The afternoon that ends in city lights, the turns of the head, the words. The sky itself is js/engine/routes.js "rio" (ride-light.js)."""


def apply(S, api):
    M, END = api['M'], api['END']; CB = S['cityBlocks']
    CB.update(live=True, dusk=.25, streetLight=1, nightGlow=.6, treeLight=.6, litK=1.7, lightPaving=1, roadFill={'min': .3, 'r': 14, 'color': '#ffd2a2'})
    S['noGantryM'] = []; S['weather'] = {**S['weather'], 'labels': {'clear': 'Gold, then city lights', 'clouds': 'Trade-wind cloud', 'rain': 'A summer downpour'}}
    S['description'] = ('One afternoon from the sand to the balcony. Along Copacabana on its black-and-white waves, past the parasols and the footvolley, round the rocks of Arpoador and into the sun at Ipanema, where the carnival has the street and the Two Brothers stand at the end of the beach. '
                        'Through Leblon to the royal palms of the Botanical Garden, and then the wall: up through Tijuca’s wet forest, under bamboo and tree ferns, to the Chinese pavilion as the lights come on, with the lagoon, the beaches and all of Rio below.')
