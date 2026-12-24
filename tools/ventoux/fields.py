"""The valley: lavender and vines in long rows that run up to the road (js/engine/row-fields.js), cherry orchards, farms. The Classic world (phones) keeps the old blocks of plants, those of them that stand on level ground."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from row_fields import rows
FIELDS = [('lavender', 1105, 'right', 120, 74), ('lavender', 2300, 'left', 132, 78), ('lavender', 3195, 'right', 112, 70), ('lavender', 4225, 'left', 96, 70), ('lavender', 5195, 'right', 66, 56),
          ('vine', 1440, 'left', 110, 72), ('vine', 2105, 'right', 124, 74), ('vine', 2690, 'right', 124, 78), ('vine', 3465, 'left', 104, 70), ('vine', 4690, 'right', 92, 60), ('vine', 860, 'left', 90, 64), ('lavender', 1765, 'right', 110, 66)]


def apply(S, api):
    S['rowFields'], clear = rows('ventoux', FIELDS); S['viewLanes'] = S.get('viewLanes', []) + clear
