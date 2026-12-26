"""The painted fields (fields.py makes the picture) and what is planted between them: eucalyptus in rows along the lanes, molle trees by the water, nothing round and lime-green."""
from . import way


def apply(S, api):
    from .fields import BOX, OUT
    S['landPaint'] = {'file': OUT, 'box': BOX, 'plots': True}; V = S['vegetation']; V['forestDensity'] = .32; V['cover'] = ['guineaseca', 'pastocorto', 'guineaseca', 'pastocorto']; V['coverBoost'] = .8
    Z = V['zones']; mix = {'eucalipto': .52, 'guayabo': .30, 'guamo': .10, 'guayacan': .08}; Z['bands'] = [{'mix': mix, 'wet': {'eucalipto': .45, 'guayabo': .45, 'guamo': .10}, 'sunny': {'eucalipto': .4, 'guayabo': .6}}]; Z['broadleaf'] = {'guayabo': .8, 'guamo': .2}
