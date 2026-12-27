"""[nuwaraeliya treatment, 26 Dec 2026] Tea Country's own parts, called at the end of nuwaraeliya() in tools/wave2b_scenes.py; each has apply(S, api). plan.py: what is shaped by hand; land.py: the ground, run when the plan changes; way.py: the ride's metres; kit.py: the models; glances.py: the camera's turns.
base.py: what of the first build stays, weather, trees; sights.py: falls, railway, factory; gardens.py: the tea and its people; town.py: the garden at the finish."""


def dress(S, api):
    from . import base, sights, gardens, town
    for p in (base, sights, gardens, town): p.apply(S, api)
    return S
