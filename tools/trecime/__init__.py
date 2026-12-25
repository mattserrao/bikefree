"""[trecime treatment, 24 Dec 2026] The Tre Cime's own parts, called at the end of trecime() in tools/italy_scenes.py: each file has apply(S, api).
The towers: massif.py (their shape), ground.py (the land under and before them), kit.py (the models). The ride: peaks.py (towers and light), lake.py (km 0–3), wood.py (km 3–5.4), rock.py (km 5.4–7.6)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
END, LONG = 7583., 1.00155      # (the plain line's metres run this much longer than the app's own, measured against js/routes.js)


def way():
    """The road in metres as the rider counts them: at(m, right) → (lat, lon), near(lat, lon) → (off, along, side, height)."""
    from sea_slope import Way
    w = Way('trecime'); at, ele, head, near = w.at, w.ele, w.head, w.near
    w.at = lambda m, right=0.: at(m * LONG, right); w.ele = lambda m: ele(m * LONG); w.head = lambda m: head(m * LONG)
    def n(la, lo): r, m, s, h = near(la, lo); return r, m / LONG, s, h
    w.near = n; w.end = END; return w
