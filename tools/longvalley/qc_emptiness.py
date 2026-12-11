#!/usr/bin/env python3
"""Long Valley — the rides' empty stretches (11 Dec 2026; the variety audit's measure, Project docs
claude/long-valley-variety-plan.md and -status.md). Now the generic tool for Long Valley (tools/qc_emptiness.py
--map longvalley; its limits and the atmospherics that don't count in tools/qc_emptiness.json):

    python3 tools/longvalley/qc_emptiness.py            # the table, the longest gaps; exit 1 past the limits
    python3 tools/longvalley/qc_emptiness.py --gaps 20  # more of the gaps

Limits: a ride at most 35 % empty (the desert's 55 %: it is left open on purpose), no empty stretch over 2.2 km (the
desert's 3 km).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import qc_emptiness

if __name__ == '__main__':
    sys.argv = [sys.argv[0], '--map', 'longvalley'] + sys.argv[1:]
    qc_emptiness.main()
