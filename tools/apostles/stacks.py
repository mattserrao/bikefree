"""The sea stacks beside the ride: (metre, metres right of the road (− left), height, radius at the foot, group). Larger than life and closer (the owner, 28 Dec 2026): the real ones are 45 m high and hide under the cliff's edge;
these stand off the coves with their heads over the rider's own, and their feet in the surf. rock_kit.py sculpts each; cliffs.py lays the shelf the swell breaks on; coast.py throws the spray."""
STACKS = [(4925, -150, 54, 19, 'gog'), (5075, -238, 64, 26, 'gog'), (5385, -245, 58, 18, 'gog'),
          (5640, -158, 74, 23, 'gibson'), (5765, -285, 68, 29, 'gibson'), (5885, -190, 84, 23, 'gibson'), (6105, -275, 66, 18, 'gibson'),
          (6370, -146, 96, 27, 'first'), (6495, -270, 80, 31, 'first'), (6610, -172, 104, 29, 'first'), (6740, -345, 86, 35, 'first'), (6800, -212, 84, 20, 'first'),
          (6985, -262, 92, 20, 'second'), (7245, -300, 84, 29, 'second'), (7440, -172, 118, 33, 'second'), (7565, -338, 96, 33, 'second'),
          (7745, -268, 98, 20, 'third'), (8015, -148, 114, 31, 'third'), (8105, -300, 94, 35, 'third'), (8225, -196, 120, 32, 'third'),
          (8540, -285, 96, 20, 'last'), (8815, -158, 102, 26, 'last'), (8960, -275, 90, 33, 'last'), (9250, -330, 70, 24, 'last'),
          (9905, -345, 52, 23, 'lochard'), (10230, -350, 56, 21, 'lochard'), (11650, -176, 52, 20, 'sherbrooke'), (11850, -262, 46, 24, 'sherbrooke'),
          (12985, -170, 70, 23, 'rutledge'), (13110, -300, 62, 27, 'rutledge'), (12650, -276, 58, 21, 'wreck'), (12385, -262, 52, 17, 'wreck'), (13500, -164, 92, 27, 'hill'), (13625, -290, 80, 30, 'hill'), (14330, -158, 92, 27, 'farms'), (14465, -285, 78, 30, 'farms'),
          (15150, -158, 106, 28, 'sentinel'), (15290, -280, 88, 30, 'sentinel'), (15640, -285, 92, 20, 'sentinel'), (15930, -152, 104, 26, 'sentinel'), (16060, -270, 88, 31, 'sentinel'),
          (16420, -290, 82, 20, 'west'), (16770, -158, 90, 26, 'west'), (16905, -275, 76, 28, 'west'),
          (-232, 470, 58, 19, 'bay'), (-239, 600, 66, 24, 'bay'), (-229, 720, 60, 21, 'bay'), (-243, 830, 70, 27, 'bay')]      # (off Port Campbell, before the sunset: compass from the finish with a minus, metres)


def where(W, s):
    """a stack's place, x and z"""
    from apostles.coastline import spot; return spot(W, -s[0], s[1]) if s[0] < 0 else W.xz(s[0], s[1])


# the one that falls as you ride past, as one did on 3 July 2005 (fall.py; js/world/toolbox/effects/stack-fall.js)
FALL = (7318, -138, 106, 24)
# two arches: off the gorge, and in the bay before the Sherbrooke River's far bank: (metre, right, half width of the block, height, how far round (0: broadside to the road))
WRECK = (12500, -186, 62)      # (metre, right, half its shelf): the Loch Ard on the rocks
BRIDGE = (10876, 10950)      # (the Sherbrooke River runs under the road at 10,910)
ARCHES = [(9480, -372, 62, 48, 10), (11960, -215, 52, 40, -14)]
