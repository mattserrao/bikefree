#!/usr/bin/env python3
"""[sacalobra treatment, 26 Dec 2026] The whole road 24.8 m lower (owner: yes): it starts 5.6 m over the water of the cove and the pass lies at its true 682 m. Length, climbing and every gradient stay as they were.
Run once (it refuses a second time):   python3 tools/sacalobra/line.py"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, 'routes/parks/sacalobra.gpx'); NOTE = 'tools/sacalobra/line.py'
DROP = 24.8

if __name__ == '__main__':
    s = open(FILE).read(); assert NOTE not in s, 'the road is lowered already'
    s = re.sub(r'<ele>([-\d.]+)</ele>', lambda m: f'<ele>{float(m[1]) - DROP:.1f}</ele>', s).replace('  <trk><name>', f'  <!-- every height {DROP} m lower: {NOTE} -->\n  <trk><name>', 1); assert NOTE in s; open(FILE, 'w').write(s)
