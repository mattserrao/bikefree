"""Long Valley — moments (11 Dec 2026, Project doc claude/long-valley-variety-next-ideas.md; user chose "Ferry leaving
port", "Paraglider + balloons", "Sheepdog herding"): things that happen while you ride by. Drawn and moved by
js/world/toolbox/landmarks/longvalley/moments.js (lv_moments) with the Blender kit's lv_lferry, lv_lparaglider,
lv_lballoon_a/b and the animals kit's sheep and collie.

  ferry       Port-Lanterne's island ferry: from its berth out to sea (the course is found at run time: the most open
              water from the harbour mouth), back unseen; it casts off when you come within ~2 km of the harbour
  paraglide   two wings riding the thermals off the Pic des Brumes' summit, by day
  balloons    three hot-air balloons drifting over the Route des Vignes' vineyards in the morning
  flock       the Lande's flock on the move along the loop, a border collie working round it
"""
import math


def placements(road, ll, offset_line, LY):
    def pt(name, f, off):
        _, _, _, P, _, s = road(name)
        i = min(len(P) - 2, next((k for k, v in enumerate(s) if v >= f * s[-1]), len(s) - 2))
        dx, dy = P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]; l = math.hypot(dx, dy) or 1
        return P[i][0] + dy / l * off, P[i][1] - dx / l * off

    _, _, _, P, _, s = road('Boucle de la Lande (ouest)')
    i0, i1 = int(len(P) * .25), int(len(P) * .75)
    flock = [ll(x, y) for x, y, _ in offset_line(P, 70, i0, i1, 6)]
    vx, vy = pt('Route des Vignes', .58, 320)
    return [{'label': 'Long Valley moments', 'model': 'lv_moments',
             'ferry': {'berth': [44.3171883, -3.4962345]},
             'paraglide': {'summit': [44.3739314, -3.3595753]},
             'balloons': {'center': ll(vx, vy)},
             'flock': {'path': flock}}]
