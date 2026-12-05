"""Osnabrück · gates (docs/osnabrueck/AGENTS.md, work package B): the town's gates, walls, towers, the Schloss and
St. Katharinen, built with bpy from their OpenStreetMap footprints (gates_osm.json: python3 gates_osm.py) and the
published dimensions, into models/osnabrueck/gates.json ("bikefree-scenery-1", three LODs each, foot at the origin,
real scale; +Y north, +X east in Blender → −Z north in the app; each asset's origin is the lat/lon printed at the end,
which routes/scenes/osnabrueck.json's "heroes" anchor).

    $BLENDER_PY tools/blender/osnabrueck/gates.py        (BLENDER_PY: a Python with the bpy module)

Sources (all checked 2 Dec 2026):
  os_gates_hegertor   Heger Tor / Waterloo-Tor (Wikidata Q1301376; de.wikipedia "Waterloo-Tor"): 1817, J. C. Sieckmann for
                      G. F. von Gülich; a classicist triumphal arch after the Arch of Titus, only the outward face dressed:
                      Ionic coupled columns on pedestals either side of one round arch, an entablature, an attic with the
                      gilt inscription "DEN OSNABRÜCKISCHEN KRIEGERN DIE BEI WATERLOO DEN 18 JUNI 1815 DEUTSCHEN MUTH
                      BEWIESEN WIDMET DIESES DENKMAL GF v GÜLICH DBD"; the city side a plain ashlar arch; a platform on top.
                      OSM way 180604222 (historic=citywalls, sandstone, height 8: the wall on the Heger-Tor-Wall it stands
                      in), 800729982 (the attic over the passage, min_height 5, height 8), 7765474 (Heger Straße through
                      it). Proportions from Commons photos (OSHegerTor.JPG, Osnabrueck Heger Tor 20.jpg, Waterloo-Tor
                      (Rückseite).jpg): passage 4.4 m, springing 3.8 m, attic top 9.1 m, end blocks 9.6 m.
  os_gates_bucksturm  Bucksturm (Q999915; de.wikipedia "Bucksturm"): early 13th c. watch tower in the Bocksmauer, 10.7 m
                      across, half-round (flat on the town side), four storeys since 1805 (cut down from 28 m), small
                      loopholes; the 1922 war memorial (Hermann Hosaeus, Anröchter stone) on its west side. OSM 312330570
                      (height 18, sandstone, red pyramidal roof). Pale rendered rubble, red-tiled conical roof with a kick.
  os_gates_hohemauer  Hohe Mauer (OSM 368353150, barrier=city_wall, 13th c.): rubble wall with ashlar buttress piers.
  os_gates_schloss    Schloss Osnabrück (de.wikipedia "Schloss Osnabrück"; Commons "Schloss Osnabrück Gartenseite.jpg",
                      "…Frontalansicht von der Straße…", "Kastelo Osnabrück 6.jpg"): 1667–73, the bishop's residence, now
                      the university; burnt out in 1945, rebuilt by 1953. Four-storey corps de logis (17 axes, ochre plaster,
                      grey stone dressings, hipped red roof with dormers) facing the Schlossgarten, two-storey side wings and
                      the north range with the pedimented Schlosstor (clock) round the cour d'honneur. OSM parts 301481889–
                      301481900, 678083627, 678083803 (levels, roof shapes and colours from them); the terrace, its two
                      stairs and the statues on the garden side from OSM 1415359262–1415359273 and the photos.
  os_gates_fountain   the Schlossgarten fountain before the garden front (OSM 360602764, a round basin, 15 m).
  os_gates_katharinen St. Katharinen (de.wikipedia "St. Katharinen (Osnabrück)"; Commons "Katharinenkirche Osnabrück
                      2017.jpg", "Katharinenkirche Rückseite.jpg"): late-Gothic hall church, c. 1300–1500; the city's tallest
                      tower, 103 m (the spire rebuilt 1868–80 after a fire). OSM 26844622 (outline: the buttresses),
                      684813515–684813521 (tower, spire, nave, the three transverse roofs, the choir: heights 27–90, copper
                      roofs). Grey-yellow sandstone tower in four stages with lancets, a traceried gallery and corner
                      pinnacles, the copper spire flared at its foot; the hall rendered cream with sandstone dressings.
© OpenStreetMap contributors (ODbL) for the footprints.
"""
import json, math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kitlib as K   # noqa: E402  (bpy first: kitlib imports it)
from mathutils import Vector   # noqa: E402

OSM = json.load(open(os.path.join(HERE, 'gates_osm.json')))['ways']
LAT_REF = 52.2766   # the cos factor of the app's equirectangular frame (the lap's middle; any Altstadt latitude will do)
OUT = 'models/osnabrueck/gates.json'
ANCHORS = {}

# ---------------------------------------------------------------- colours (sRGB)
SAND, SAND_L, SAND_D, SAND_DD = '#b9a07c', '#c8b292', '#9a8466', '#806f55'      # Osnabrück sandstone, ashlar
RUBBLE, RUBBLE_D, RUBBLE_L, MOSS = '#a09178', '#887b66', '#b2a389', '#7f8752'      # the walls' rubble, its moss
GOLD, PANEL = '#e0bd52', '#8d7146'
RENDER, RENDER_D, RENDER_L = '#dcd2b4', '#c4b895', '#e6decb'                     # the Bucksturm's lime render
TILE, TILE_D, GUTTER, SLIT = '#a65c42', '#8c4c35', '#3f3d39', '#26221e'
ANRO = '#8e9886'                                                                 # Anröchter stone (greenish)
OCHRE, OCHRE_D, DRESS, DRESS_D = '#d8ad5a', '#c09545', '#a59b88', '#8d8475'      # the Schloss: plaster, stone dressings
PLINTH, ROOF, ROOF_D, GLASS, FRAME = '#8b877f', '#a45c45', '#8a4a36', '#2d363c', '#efebe1'
TERRA = '#b8735c'                                                                # the north range's balustrade
STONE_W, HEDGE, ROSE, WATER, JET = '#c9c3b6', '#3f5a2e', '#b63a3e', '#5b8796', '#e4eef2'
TOWER, TOWER_D, TOWER_L = '#b7aa8a', '#9b8f72', '#c6ba9b'                          # St. Katharinen's tower
PLASTER, PLASTER_D, TRIM = '#eadfb7', '#d7caa0', '#c8b78d'
COPPER, COPPER_D, COPPER_L, LEAD = '#6f9d88', '#58806f', '#86b09b', '#4f5a58'
CHWIN = '#384049'


def rnd(seed): return random.Random(seed)


def jit(col, j, r):
    c = K.rgb(col) if isinstance(col, str) else col
    k = 1 + (r.random() * 2 - 1) * j
    return tuple(min(1, max(0, v * k)) for v in c)


def lerpc(a, b, t):
    a, b = K.rgb(a), K.rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ---------------------------------------------------------------- geometry helpers (Blender frame: Z up, metres)
def frame_at(lat, lon): return K.geo_frame(lat, lon, LAT_REF)


def centroid2(pts):
    a = cx = cy = 0
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    if abs(a) < 1e-9: return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    return (cx / (3 * a), cy / (3 * a))


def ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(pts) if a > 0 else list(pts)[::-1]


def ring_of(key, fr, closed=True):
    pts = [fr(la, lo) for la, lo in OSM[key]['pts']]
    if closed and len(pts) > 2 and math.dist(pts[0], pts[-1]) < 1e-6: pts = pts[:-1]
    # drop near-duplicate points (OSM's double nodes)
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > .25: out.append(p)
    if closed and len(out) > 3 and math.dist(out[0], out[-1]) < .25: out.pop()
    return ccw(out) if closed else out


def rot2(p, a): c, s = math.cos(a), math.sin(a); return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def offset_ring(ring, d):
    """Offset a CCW ring outward by d (mitred, capped)."""
    n = len(ring); out = []
    for i in range(n):
        p0, p1, p2 = ring[i - 1], ring[i], ring[(i + 1) % n]
        e0 = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized(); e1 = Vector((p2[0] - p1[0], p2[1] - p1[1])).normalized()
        n0 = Vector((e0.y, -e0.x)); n1 = Vector((e1.y, -e1.x))
        m = n0 + n1
        if m.length < 1e-6: m = n0
        m.normalize(); k = d / max(.35, m.dot(n0))
        out.append((p1[0] + m.x * k, p1[1] + m.y * k))
    return out


def orect(ring):
    """The ring's oriented rectangle from its longest edge: (centre, u (unit, long axis), v, L along u, W along v)."""
    best, u = 0, (1, 0)
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        l = math.dist(a, b)
        if l > best: best = l; u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    v = (-u[1], u[0])
    su = [p[0] * u[0] + p[1] * u[1] for p in ring]; sv = [p[0] * v[0] + p[1] * v[1] for p in ring]
    cu, cv = (min(su) + max(su)) / 2, (min(sv) + max(sv)) / 2
    c = (u[0] * cu + v[0] * cv, u[1] * cu + v[1] * cv)
    L, W = max(su) - min(su), max(sv) - min(sv)
    if W > L: u, L, W = v, W, L; v = (-u[1], u[0])
    return c, u, v, L, W


def face_off(ring, c, n):
    """How far the ring reaches from c along n (the outermost point): a facade's plane, so trim set on it is never
    inside the wall (an OSM outline is rarely a true rectangle)."""
    return max((p[0] - c[0]) * n[0] + (p[1] - c[1]) * n[1] for p in ring)


def in_poly(ring, x, y):
    c = False
    for i in range(len(ring)):
        (x0, y0), (x1, y1) = ring[i], ring[i - 1]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
    return c


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; l2 = dx * dx + dy * dy or 1
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    q = (a[0] + dx * t, a[1] + dy * t)
    return math.dist(p, q), q


class G(K.Mesh):
    """K.Mesh plus the shapes the gates kit is made of. Every face is oriented by an outward hint where it matters."""

    def fc(self, pts, col, n=None):
        pts = [tuple(p) for p in pts]
        if len(pts) < 3: return
        if n is not None:
            nn = K._plane_basis(pts)[2]
            if nn.dot(Vector(n)) < 0: pts = pts[::-1]
        if len(pts) > 4: self.tri_fan(pts, col)
        else: self.face(pts, col)

    def wall(self, a, b, z0, z1, col, off=0.0):
        """A vertical quad on the edge a→b of a CCW ring, facing out (right of a→b), pushed out by off."""
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        nx, ny = dy / l * off, -dx / l * off
        self.face([(a[0] + nx, a[1] + ny, z0), (b[0] + nx, b[1] + ny, z0), (b[0] + nx, b[1] + ny, z1), (a[0] + nx, a[1] + ny, z1)], col)

    def walls(self, ring, z0, z1, col, off=0.0):
        for i in range(len(ring)):
            c = col(i) if callable(col) else col
            self.wall(ring[i], ring[(i + 1) % len(ring)], z0, z1, c, off)

    def cap(self, ring, z, col, up=True):
        pts = [(p[0], p[1], z) for p in ring]
        self.tri_fan(pts if up else pts[::-1], col)

    def prism(self, ring, z0, z1, col, top=None, bottom=False):
        self.walls(ring, z0, z1, col)
        if top is not False: self.cap(ring, z1, top or col)
        if bottom: self.cap(ring, z0, col, up=False)

    def box(self, c, s, col, yaw=0.0, cols=None, skip_bottom=True):
        """c: (x, y, z0) foot centre; s: (sx, sy, sz); yaw about Z."""
        hx, hy = s[0] / 2, s[1] / 2
        ring = [rot2(p, yaw) for p in [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]]
        ring = [(c[0] + p[0], c[1] + p[1]) for p in ring]
        self.walls(ring, c[2], c[2] + s[2], col if cols is None else (lambda i: cols[i]))
        self.cap(ring, c[2] + s[2], col if cols is None else cols[4])
        if not skip_bottom: self.cap(ring, c[2], col, up=False)

    def cyl(self, c, r, z0, z1, col, seg=12, r1=None, top=True, phase=0.0):
        r1 = r if r1 is None else r1
        a = [(c[0] + r * math.cos(phase + 2 * math.pi * k / seg), c[1] + r * math.sin(phase + 2 * math.pi * k / seg)) for k in range(seg)]
        b = [(c[0] + r1 * math.cos(phase + 2 * math.pi * k / seg), c[1] + r1 * math.sin(phase + 2 * math.pi * k / seg)) for k in range(seg)]
        for k in range(seg):
            k2 = (k + 1) % seg
            self.fc([(a[k][0], a[k][1], z0), (a[k2][0], a[k2][1], z0), (b[k2][0], b[k2][1], z1), (b[k][0], b[k][1], z1)], col,
                   n=(math.cos(phase + 2 * math.pi * (k + .5) / seg), math.sin(phase + 2 * math.pi * (k + .5) / seg), 0))
        if top and r1 > 1e-3: self.cap(b, z1, col)

    def lathe(self, c, prof, col, seg=16, phase=0.0, cols=None):
        """A turned solid about Z at c: prof [(r, z), …] bottom to top (outward faces)."""
        rings = [[(c[0] + r * math.cos(phase + 2 * math.pi * k / seg), c[1] + r * math.sin(phase + 2 * math.pi * k / seg), z) for k in range(seg)] for r, z in prof]
        for j in range(len(prof) - 1):
            cc = cols[j] if cols else col
            for k in range(seg):
                k2 = (k + 1) % seg
                pts = [rings[j][k], rings[j][k2], rings[j + 1][k2], rings[j + 1][k]]
                if prof[j + 1][0] < 1e-4: pts = [rings[j][k], rings[j][k2], rings[j + 1][k]]
                a = phase + 2 * math.pi * (k + .5) / seg
                nr, nz = prof[j + 1][1] - prof[j][1], -(prof[j + 1][0] - prof[j][0])   # the profile's outward normal
                self.fc(pts, cc, n=(math.cos(a) * nr, math.sin(a) * nr, nz))
        if prof[-1][0] > 1e-3: self.cap([(p[0], p[1]) for p in rings[-1]], prof[-1][1], cols[-1] if cols else col)

    def pyramid(self, ring, z0, apex, col):
        cx, cy = centroid2(ring)
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            m = ((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy)
            self.fc([(a[0], a[1], z0), (b[0], b[1], z0), apex], col, n=(m[0], m[1], .5))

    def roof_hip(self, c, u, v, L, W, z0, h, col, over=.45, soffit=None):
        L2, W2 = L / 2 + over, W / 2 + over
        rr = max(0.0, L / 2 - W / 2)
        P = lambda a, b, z: (c[0] + u[0] * a + v[0] * b, c[1] + u[1] * a + v[1] * b, z)
        ze = z0 - over * h / (W / 2)
        e = [P(-L2, -W2, ze), P(L2, -W2, ze), P(L2, W2, ze), P(-L2, W2, ze)]
        r0, r1 = P(-rr, 0, z0 + h), P(rr, 0, z0 + h)
        self.fc([e[0], e[1], r1, r0] if rr > 0 else [e[0], e[1], r1], col, n=(-v[0], -v[1], 1))
        self.fc([e[2], e[3], r0, r1] if rr > 0 else [e[2], e[3], r0], col, n=(v[0], v[1], 1))
        self.fc([e[1], e[2], r1], col, n=(u[0], u[1], 1))
        self.fc([e[3], e[0], r0], col, n=(-u[0], -u[1], 1))
        if soffit and over > 0: self.fc(e, soffit, n=(0, 0, -1))

    def roof_gable(self, c, u, v, L, W, z0, h, col, gable=None, over=.35, zg=None):
        """Ridge along u; the gable triangles (walls, colour gable) at both ends between z0 and the ridge."""
        L2, W2 = L / 2 + over, W / 2 + over
        P = lambda a, b, z: (c[0] + u[0] * a + v[0] * b, c[1] + u[1] * a + v[1] * b, z)
        ze = z0 - over * h / (W / 2)
        self.fc([P(-L2, -W2, ze), P(L2, -W2, ze), P(L2, 0, z0 + h), P(-L2, 0, z0 + h)], col, n=(-v[0], -v[1], 1))
        self.fc([P(-L2, W2, ze), P(L2, W2, ze), P(L2, 0, z0 + h), P(-L2, 0, z0 + h)], col, n=(v[0], v[1], 1))
        if gable:
            for s in (-1, 1):
                self.fc([P(s * L / 2, -W / 2, z0), P(s * L / 2, W / 2, z0), P(s * L / 2, 0, z0 + h)], gable, n=(u[0] * s, u[1] * s, 0))

    def on_wall(self, p, t, n, pts, col, off):
        """A flat shape on a wall: pts [(s, z)] in the wall's plane at p (s along t), pushed out off along n."""
        self.fc([(p[0] + t[0] * s + n[0] * off, p[1] + t[1] * s + n[1] * off, z) for s, z in pts], col, n=(n[0], n[1], 0))

    def rect_on(self, p, t, n, s0, s1, z0, z1, col, off=.04):
        self.on_wall(p, t, n, [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], col, off)

    def slab_on(self, p, t, n, s0, s1, z0, z1, d, col, off=0.0):
        """A shallow block on a wall (pilaster, band, sill): its face d proud, sides and top."""
        A = lambda s, z, o: (p[0] + t[0] * s + n[0] * o, p[1] + t[1] * s + n[1] * o, z)
        self.fc([A(s0, z0, off + d), A(s1, z0, off + d), A(s1, z1, off + d), A(s0, z1, off + d)], col, n=(n[0], n[1], 0))
        self.fc([A(s0, z1, off), A(s1, z1, off), A(s1, z1, off + d), A(s0, z1, off + d)], col, n=(0, 0, 1))
        self.fc([A(s0, z0, off), A(s0, z1, off), A(s0, z1, off + d), A(s0, z0, off + d)], col, n=(-t[0], -t[1], 0))
        self.fc([A(s1, z0, off), A(s1, z1, off), A(s1, z1, off + d), A(s1, z0, off + d)], col, n=(t[0], t[1], 0))

    def xform(self, fn):
        self.v = [fn(p) for p in self.v]


def lancet(w, z0, zs, steps=4):
    """A pointed (equilateral) arch opening: [(s, z)] counter-clockwise, w wide, springing at zs."""
    r = w; pts = [(-w / 2, z0), (w / 2, z0), (w / 2, zs)]
    for k in range(1, steps + 1):
        a = math.radians(60) * k / steps
        pts.append((-w / 2 + r * math.cos(a), zs + r * math.sin(a)))
    for k in range(steps - 1, 0, -1):
        a = math.radians(60) * k / steps
        pts.append((w / 2 - r * math.cos(a), zs + r * math.sin(a)))
    pts.append((-w / 2, zs))
    # (the apex is shared: drop the duplicate where the two arcs meet)
    out = []
    for p in pts:
        if not out or math.dist(p, out[-1]) > 1e-3: out.append(p)
    return out


def round_arch(w, z0, zs, steps=6):
    a = w / 2; pts = [(-a, z0), (a, z0)]
    for k in range(steps + 1):
        t = math.pi * k / steps
        pts.append((a * math.cos(t), zs + a * math.sin(t)))
    return pts


def arch_face(M, X0, X1, Z0, Z1, a, zs, y, ny, col, steps=8):
    """A wall face (plane y, facing ny = ±1 along +y) from X0 to X1, Z0 to Z1, with a round-arched opening a half-wide,
    springing at zs (opening from Z0 up). Built as two piers and a fan of quads round the arch to the face's edge."""
    n = (0, ny, 0)
    M.fc([(X0, y, Z0), (-a, y, Z0), (-a, y, zs), (X0, y, zs)], col, n=n)
    M.fc([(a, y, Z0), (X1, y, Z0), (X1, y, zs), (a, y, zs)], col, n=n)
    # the rim: from (X0, zs) up the left edge, across the top, down to (X1, zs), cut at as many points as the arch has;
    # each quad of the fan takes the rim's corner with it when its stretch of rim turns one
    Lp = (Z1 - zs) * 2 + (X1 - X0)
    c1, c2 = Z1 - zs, Z1 - zs + (X1 - X0)
    def rim(s):
        if s <= c1: return (X0, zs + s)
        if s <= c2: return (X0 + s - c1, Z1)
        return (X1, Z1 - (s - c2))
    arc = [(-a * math.cos(math.pi * k / steps), zs + a * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    for k in range(steps):
        s0, s1 = Lp * k / steps, Lp * (k + 1) / steps
        rp = [rim(s0)] + [rim(c) for c in (c1, c2) if s0 < c < s1] + [rim(s1)]
        poly = [arc[k], arc[k + 1]] + rp[::-1]
        M.fc([(x, y, z) for x, z in poly], col, n=n)
    return arc


def passage(M, a, zs, y0, y1, Z0, col, col_vault, steps=8):
    """The passage through an arch: its side walls and barrel vault between the faces y0 < y1 (facing inward)."""
    M.fc([(-a, y0, Z0), (-a, y1, Z0), (-a, y1, zs), (-a, y0, zs)], col, n=(1, 0, 0))
    M.fc([(a, y0, Z0), (a, y1, Z0), (a, y1, zs), (a, y0, zs)], col, n=(-1, 0, 0))
    arc = [(-a * math.cos(math.pi * k / steps), zs + a * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    for k in range(steps):
        (x0, z0), (x1, z1) = arc[k], arc[k + 1]
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        M.fc([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], col_vault, n=(-mx, 0, -(mz - zs)))


def coursed_walls(M, ring, z0, z1, base, dark, light, r, course=.6, seg=2.4, j=.07, moss=None):
    """Rubble or ashlar walls in courses: each course split into stones of seg metres, each its own tint."""
    nz = max(1, round((z1 - z0) / course))
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        l = math.dist(a, b); ns = max(1, round(l / seg))
        for k in range(nz):
            za, zb = z0 + (z1 - z0) * k / nz, z0 + (z1 - z0) * (k + 1) / nz
            for s in range(ns):
                p0 = (a[0] + (b[0] - a[0]) * s / ns, a[1] + (b[1] - a[1]) * s / ns)
                p1 = (a[0] + (b[0] - a[0]) * (s + 1) / ns, a[1] + (b[1] - a[1]) * (s + 1) / ns)
                t = r.random()
                c = lerpc(base, dark, .55) if t < .14 else lerpc(base, light, .6) if t > .88 else base
                if moss and k >= nz - 1 and r.random() < moss: c = MOSS
                elif moss and k == 0 and r.random() < moss * .6: c = lerpc(base, MOSS, .45)
                M.wall(p0, p1, za, zb, jit(c, j, r))


# ---------------------------------------------------------------- route (for keeping the walls off the ridden line)
def route_xy(fr, near, R=400):
    t = open(os.path.join(K.ROOT, 'routes', 'parks', 'osnabrueck.gpx')).read()
    pts = [fr(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)"', t)]
    return [p for p in pts if math.dist(p, near) < R]


def keep_off(ring, line, clear):
    """Move ring points nearer than clear to the polyline line straight away from it (to clear)."""
    out = []
    for p in ring:
        best = None
        for i in range(len(line) - 1):
            d, q = seg_dist(p, line[i], line[i + 1])
            if best is None or d < best[0]: best = (d, q)
        if best and best[0] < clear:
            d, q = best; k = clear / max(d, 1e-3)
            p = (q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k)
        out.append(p)
    return out


# ================================================================ Heger Tor / Waterloo-Tor
def heger_tor(q):
    """The gate in its wall. Gate frame: x across, y outward (toward the Heger-Tor-Wall), z up; then turned to the map."""
    attic = OSM['heger_attic']['pts']
    la0, lo0 = sum(p[0] for p in attic) / len(attic), sum(p[1] for p in attic) / len(attic)
    ANCHORS['os_gates_hegertor'] = (la0, lo0)
    fr = frame_at(la0, lo0)
    st = [fr(*p) for p in OSM['heger_street']['pts']]
    d = Vector((st[-1][0] - st[0][0], st[-1][1] - st[0][1])).normalized()   # Heger Straße, outward (WSW)
    ex = Vector((d.y, -d.x))
    r = rnd(17 + q)
    M = G('hegertor')
    a, zs = 2.2, 3.8              # the passage: 4.4 m, springing 3.8 m (crown 6.0)
    X = 4.7                       # the gate block's half width
    yb, yf = -1.9, 1.55           # back (town) face, front (outward) face
    zt = 7.95                     # the cornice / platform level
    Zf = -1.2                     # the foot (below the ground: no gap on a slope)
    steps = 10 if q == 0 else 6 if q == 1 else 4
    ash = lambda: jit(SAND, .06, r)
    # body: front and back faces with the arch, the passage, ends and top
    arch_face(M, -X, X, Zf, zt, a, zs, yf, 1, SAND, steps)
    arch_face(M, -X, X, Zf, zt + .35, a, zs, yb, -1, SAND_D if q else SAND, steps)
    passage(M, a, zs, yb, yf, Zf, SAND_D, SAND_DD, steps)
    for s in (-1, 1):
        M.fc([(s * X, yb, Zf), (s * X, yf, Zf), (s * X, yf, zt), (s * X, yb, zt)], SAND, n=(s, 0, 0))
    M.fc([(-X, yb, zt + .35), (X, yb, zt + .35), (X, 0, zt + .35), (-X, 0, zt + .35)], RUBBLE_L, n=(0, 0, 1))   # the platform
    M.fc([(-X, 0, zt + .35), (X, 0, zt + .35), (X, yf, zt), (-X, yf, zt)], RUBBLE_L, n=(0, 0, 1))
    if q < 2:
        # the town side: ashlar courses (bands of slightly different tone), the archivolt and its keystone
        if q == 0:
            for k in range(13):
                z0 = .2 + k * .6
                if z0 > zt: break
                for s0, s1 in ((-X, -a - .05), (a + .05, X)):
                    if z0 < zs: M.fc([(s0, yb - .01, z0), (s1, yb - .01, z0), (s1, yb - .01, z0 + .58), (s0, yb - .01, z0 + .58)], ash(), n=(0, -1, 0))
                if z0 > zs + a + .6:
                    M.fc([(-X, yb - .01, z0), (X, yb - .01, z0), (X, yb - .01, min(zt + .3, z0 + .58)), (-X, yb - .01, min(zt + .3, z0 + .58))], ash(), n=(0, -1, 0))
        for y, ny in ((yb, -1), (yf, 1)):
            vo = 9 if q == 0 else 5
            for k in range(vo):
                t0, t1 = math.pi * k / vo, math.pi * (k + 1) / vo
                ra, rb = a, a + .5
                pts = [(-ra * math.cos(t0), zs + ra * math.sin(t0)), (-rb * math.cos(t0), zs + rb * math.sin(t0)),
                       (-rb * math.cos(t1), zs + rb * math.sin(t1)), (-ra * math.cos(t1), zs + ra * math.sin(t1))]
                M.fc([(x, y + ny * .06, z) for x, z in pts], jit(SAND_L if k % 2 else SAND, .05, r), n=(0, ny, 0))
            M.box((0, y + ny * .08, zs + a - .15), (.55, .2, .9), SAND_L)                                      # keystone
            for s in (-1, 1): M.box((s * (a + .2), y, zs - .25), (.45, .24 if ny > 0 else .16, .28), SAND_L)   # imposts
        M.box((0, yb + .02, zt), (2 * X + .2, .3, .35), SAND_L)                                                # coping, town side
    # the outward face: pedestals, Ionic coupled columns, the broken entablature, the attic with its inscription
    cseg = 14 if q == 0 else 8 if q == 1 else 6
    for s in (-1, 1):
        px = s * 3.55
        M.box((px, yf + .5, Zf), (2.15, 1.0, 1.35 - Zf), SAND)                                                 # pedestal
        M.box((px, yf + .52, 1.35), (2.3, 1.12, .14), SAND_L)                                                  # its cap
        M.box((px, yf + .52, Zf), (2.3, 1.12, .3 - Zf), SAND_D)                                                # its base
        for cx in (px - .5, px + .5):
            c = (cx, yf + .55)
            if q < 2:
                M.box((cx, yf + .55, 1.49), (.84, .84, .14), SAND_L)                                           # plinth
                M.cyl(c, .4, 1.63, 1.8, SAND_L, cseg, r1=.33)                                                  # torus (as a frustum)
            M.cyl(c, .32, 1.8 if q < 2 else 1.49, 6.25, jit(SAND_L, .03, r), cseg, r1=.28, top=False)         # shaft, tapered
            M.cyl(c, .3, 6.25, 6.45, SAND_L, cseg, r1=.36)                                                     # echinus
            M.box((cx, yf + .55, 6.45), (.86, .86, .12) if q < 2 else (.9, .9, .3), SAND)                     # abacus
            if q == 0:
                for vs in (-1, 1):                                                                             # volutes
                    M.box((cx + vs * .38, yf + .55, 6.2), (.24, .74, .3), SAND_D)
        # the entablature breaks forward over each pair
        M.box((px, yf + .62, 6.57), (2.3, 1.15, .45), SAND)                                                    # architrave
        M.box((px, yf + .62, 7.02), (2.3, 1.15, .5), SAND_L)                                                   # frieze
        M.box((px, yf + .67, 7.52), (2.55, 1.35, .43), SAND)                                                   # cornice
        if q == 0:
            for k in range(5): M.box((px - 1.0 + k * .5, yf + 1.32, 7.42), (.16, .14, .1), SAND_D)             # dentils
        M.box((px, yf + .45, 7.95), (2.3, .95, 1.65), SAND)                                                    # attic end block
        M.box((px, yf + .48, 9.6), (2.45, 1.05, .14), SAND_L)                                                  # its cap
    # between the pairs: the entablature over the arch, set back, and the attic with the inscription
    M.box((0, yf + .1, 6.57), (4.9, .25, .95), SAND_L)
    M.box((0, yf + .2, 7.52), (4.9, .5, .43), SAND)
    M.box((0, yf + .1, 7.95), (4.9, .25, 1.15), PANEL if q == 2 else SAND)
    M.box((0, yf + .12, 9.1), (4.95, .35, .14), SAND_L)
    if q < 2:
        M.fc([(-2.4, yf + .36, 8.02), (2.4, yf + .36, 8.02), (2.4, yf + .36, 9.03), (-2.4, yf + .36, 9.03)], PANEL, n=(0, 1, 0))
        lines = ['DEN OSNABRUECKISCHEN KRIEGERN DIE BEI WATERLOO', 'DEN 18 JUNI 1815 DEUTSCHEN MUTH BEWIESEN', 'WIDMET DIESES DENKMAL GF v GUELICH DBD']
        for li, text in enumerate(lines):
            z = 8.73 - li * .32
            if q == 1:
                w = 4.4 * len(text) / 46
                M.fc([(-w / 2, yf + .38, z), (w / 2, yf + .38, z), (w / 2, yf + .38, z + .17), (-w / 2, yf + .38, z + .17)], GOLD, n=(0, 1, 0))
                continue
            w = 4.5 * len(text) / 46; x = -w / 2; cw = w / len(text)
            for ch in text:
                if ch != ' ':
                    M.fc([(x + cw * .12, yf + .38, z), (x + cw * .88, yf + .38, z), (x + cw * .88, yf + .38, z + .19), (x + cw * .12, yf + .38, z + .19)], GOLD, n=(0, 1, 0))
                x += cw
        if q == 0:   # the trophies in the spandrels (low relief)
            for s in (-1, 1):
                M.fc([(s * 2.75, yf + .04, 5.3), (s * 3.05, yf + .04, 5.75), (s * 2.75, yf + .04, 6.2), (s * 2.45, yf + .04, 5.75)], SAND_D, n=(0, 1, 0))
    # into the map frame
    M.xform(lambda p: (p[0] * ex.x + p[1] * d.x, p[0] * ex.y + p[1] * d.y, p[2]))

    # the wall it stands in (OSM 180604222): two runs either side of the gate, kept off the ridden line (the app's road
    # is wider than the Bocksmauer: its edge plus the rider's space and a margin), rubble, 7.4 m to its coping
    W = G('hegerwall')
    ring = ring_of('heger_wall', fr)
    gate = lambda p: abs(p[0] * ex.x + p[1] * ex.y) < 3.2 and abs(p[0] * d.x + p[1] * d.y) < 2.6
    flags = [gate(p) for p in ring]
    i0 = flags.index(True)
    runs, cur = [], []
    for k in range(len(ring)):
        i = (i0 + k) % len(ring)
        if flags[i]:
            if len(cur) > 2: runs.append(cur)
            cur = []
        else: cur.append(ring[i])
    if len(cur) > 2: runs.append(cur)
    line = route_xy(fr, (0, 0), 260)
    hw, TH = 7.4, 1.7
    rd = lambda pt: min(seg_dist(pt, line[i], line[i + 1])[0] for i in range(len(line) - 1))
    for run in runs:
        # each run is one closed outline (out along one face, back along the other): the half farther from the ridden
        # line is the wall's outer face, on the Heger-Tor-Wall / Natruper-Tor-Wall. The terrace behind it is the town's
        # ground (the Bocksmauer's level), which the app's flat ground already is: the wall is built as a band 1.7 m
        # thick behind that face, not as a solid block of the whole outline.
        far = max(range(len(run)), key=lambda i: math.dist(run[i], (0, 0)))
        h1, h2 = run[:far + 1], run[far:]
        chain = h1 if sum(map(rd, h1)) / len(h1) > sum(map(rd, h2)) / len(h2) else h2[::-1]
        if chain is not h1: chain = chain[::-1]   # (ring order: the outline's inside on the chain's left)
        inner = []
        for i in range(len(chain)):
            a = chain[max(0, i - 1)]; b = chain[min(len(chain) - 1, i + 1)]
            l = math.dist(a, b) or 1
            inner.append((chain[i][0] - (b[1] - a[1]) / l * TH, chain[i][1] + (b[0] - a[0]) / l * TH))
        band = ccw(keep_off(chain + inner[::-1], line, 5.8))
        if q == 0: coursed_walls(W, band, Zf, hw, RUBBLE, RUBBLE_D, RUBBLE_L, r, .5, 1.2, .04, moss=.12)
        elif q == 1: coursed_walls(W, band, Zf, hw, RUBBLE, RUBBLE_D, RUBBLE_L, r, 2.0, 6.0, .05)
        else: W.walls(band, Zf, hw, RUBBLE)
        W.cap(band, hw + (.18 if q < 2 else 0), jit(RUBBLE_L, .03, r))
        if q < 2: W.walls(band, hw, hw + .18, RUBBLE_L, off=.06)   # the coping, a little proud
    M.merge(W)
    return M


# ================================================================ Bucksturm
def bucksturm(q):
    ring0 = ring_of('bucksturm', frame_at(*OSM['bucksturm']['pts'][0]))
    xs = [p[0] for p in ring0]; ys = [p[1] for p in ring0]
    fr0 = frame_at(*OSM['bucksturm']['pts'][0])
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    k = 6378137 * math.pi / 180
    la0 = OSM['bucksturm']['pts'][0][0] + cy / k
    lo0 = OSM['bucksturm']['pts'][0][1] + cx / (k * math.cos(math.radians(LAT_REF)))
    ANCHORS['os_gates_bucksturm'] = (la0, lo0)
    R, FLAT = 5.35, 4.85        # 10.7 m across; flat on the town side (east)
    H, Zf = 17.5, -1.2
    r = rnd(23 + q)
    seg = 32 if q == 0 else 18 if q == 1 else 12
    M = G('bucksturm')
    ring = []
    for j in range(seg):
        a = 2 * math.pi * j / seg
        x, y = R * math.cos(a), R * math.sin(a)
        ring.append((min(x, FLAT), y))
    ring = ccw(ring)
    if q == 0: coursed_walls(M, ring, Zf, H, RENDER, RENDER_D, RENDER_L, r, 1.1, 1.3, .025)
    elif q == 1: coursed_walls(M, ring, Zf, H, RENDER, RENDER_D, RENDER_L, r, 3.5, 3.0, .03)
    else: M.walls(ring, Zf, H, RENDER)
    M.cap(ring, H, RENDER_D)
    # loopholes: narrow slits round the half-round, staggered by storey
    if q < 2:
        for st, z in enumerate((3.2, 7.6, 11.6, 15.0)):
            for k2 in range(5 if q == 0 else 3):
                a = math.radians(95 + k2 * 42 + st * 17)
                p = (R * math.cos(a), R * math.sin(a)); t = (-math.sin(a), math.cos(a)); n = (math.cos(a), math.sin(a))
                if p[0] > FLAT - .3: continue
                M.rect_on(p, t, n, -.11, .11, z, z + 1.0, SLIT, .03)
    # the town (east) face: the arched opening at its foot, a balcony with an iron railing, a door above
    p = (FLAT, 0); t = (0, 1); n = (1, 0)
    M.on_wall(p, t, n, round_arch(2.6, 0, 1.9, 8 if q == 0 else 4), SLIT, .03)
    if q < 2:
        M.slab_on(p, t, n, -2.2, 2.2, 4.0, 4.18, .9, SAND_D)                       # the balcony slab
        M.rect_on(p, t, n, -.55, .55, 4.18, 6.3, '#5a3b28', .03)                   # a door onto it
        for s in [x * .45 - 2.0 for x in range(10)] if q == 0 else []:
            M.box((FLAT + .85, s, 4.18), (.04, .04, .95), GUTTER)
        M.box((FLAT + .85, 0, 5.1), (.05, 4.3, .05), GUTTER)
    # the war memorial on the west side (1922, Anröchter stone): a gabled niche with the soldier in relief
    if q < 2:
        p = (-R, 0); t = (0, -1); n = (-1, 0)
        M.slab_on(p, t, n, -.85, .85, .6, 4.2, .22, ANRO)
        M.on_wall(p, t, n, [(-.95, 4.2), (.95, 4.2), (0, 5.0)], ANRO, .23)
        M.slab_on(p, t, n, -.3, .3, 1.3, 3.5, .14, '#7a8574', .22)
        M.slab_on(p, t, n, -.75, .75, .2, .6, .35, ANRO)
    # the eaves gutter and the conical roof with its kick, the finial and vane
    M.cyl((0, 0), R + .42, H - .25, H + .05, GUTTER, seg, top=False)
    M.lathe((0, 0), [(R + .45, H), (R - .25, H + .9), (2.4, H + 4.4), (0, H + 7.2)], TILE, seg=seg,
            cols=[TILE_D, TILE, TILE])
    if q < 2:
        M.cyl((0, 0), .05, H + 7.1, H + 8.4, GUTTER, 6)
        M.lathe((0, 0), [(0, H + 7.55), (.13, H + 7.65), (0, H + 7.75)], '#8a7a50', seg=6)
        if q == 0: M.box((.25, 0, H + 8.05), (.55, .03, .25), GUTTER)
    return M


# ================================================================ Hohe Mauer
def hohe_mauer(q):
    pts = OSM['hohe_mauer']['pts']
    m = pts[len(pts) // 2]
    ANCHORS['os_gates_hohemauer'] = tuple(m)
    fr = frame_at(*m)
    line = [fr(*p) for p in pts]
    r = rnd(31 + q)
    M = G('hohemauer')
    th = .8
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        l = math.dist(a, b); t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (t[1], -t[0])
        ns = max(1, round(l / (3.0 if q == 0 else 8.0 if q == 1 else l)))
        for s in range(ns):
            p0 = (a[0] + (b[0] - a[0]) * s / ns, a[1] + (b[1] - a[1]) * s / ns)
            p1 = (a[0] + (b[0] - a[0]) * (s + 1) / ns, a[1] + (b[1] - a[1]) * (s + 1) / ns)
            h = 4.6 + r.random() * .9 if q < 2 else 5.0
            rr = [(p0[0] + n[0] * th, p0[1] + n[1] * th), (p1[0] + n[0] * th, p1[1] + n[1] * th), (p1[0] - n[0] * th, p1[1] - n[1] * th), (p0[0] - n[0] * th, p0[1] - n[1] * th)]
            rr = ccw(rr)
            if q == 0: coursed_walls(M, rr, -1.2, h, RUBBLE, RUBBLE_D, RUBBLE_L, r, .7, 1.6, .04, moss=.2)
            else: M.walls(rr, -1.2, h, jit(RUBBLE, .04, r))
            M.cap(rr, h, MOSS if r.random() < .5 else RUBBLE_L)
        # ashlar buttress piers every ~9 m on the east side
        if q < 2:
            for k in range(int(l // 9)):
                c = (a[0] + t[0] * (4.5 + 9 * k) + n[0] * (th + .45), a[1] + t[1] * (4.5 + 9 * k) + n[1] * (th + .45))
                M.box((c[0], c[1], -1.2), (1.3, .9, 6.6), jit(SAND, .05, r), yaw=math.atan2(t[1], t[0]))
    return M


# ================================================================ Schloss Osnabrück
def schloss(q):
    court = OSM['schloss_court']['pts']
    la0, lo0 = sum(p[0] for p in court) / len(court), sum(p[1] for p in court) / len(court)
    ANCHORS['os_gates_schloss'] = (la0, lo0)
    fr = frame_at(la0, lo0)
    r = rnd(41 + q)
    M = G('schloss')
    parts = {k: ring_of(k, fr) for k in ('schloss_main', 'schloss_east', 'schloss_west', 'schloss_tor', 'schloss_n_w_flat', 'schloss_n_e_flat',
                                         'schloss_n_w_roof', 'schloss_n_e_roof', 'schloss_nw_corner', 'schloss_sw_link', 'schloss_se_link')}
    bodies = ['schloss_main', 'schloss_east', 'schloss_west', 'schloss_tor', 'schloss_n_w_flat', 'schloss_n_e_flat', 'schloss_nw_corner', 'schloss_sw_link', 'schloss_se_link']
    Zf = -1.2
    EAVE = {'schloss_main': 17.5, 'schloss_tor': 11.6, 'schloss_nw_corner': 10.6}
    eave = lambda k: EAVE.get(k, 10.6)

    def inside_other(k, x, y):
        return any(in_poly(parts[o], x, y) for o in bodies if o != k)

    def facade(k, rows, spacing, frame=FRAME, pedi=None):
        ring = parts[k]
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            l = math.dist(a, b)
            if l < 3.2: continue
            t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (t[1], -t[0])
            na = max(1, int(round(l / spacing)))
            for j in range(na):
                s = (j + .5) * l / na
                p = (a[0] + t[0] * s, a[1] + t[1] * s)
                if inside_other(k, p[0] + n[0] * 1.2, p[1] + n[1] * 1.2): continue
                for (z0, h, w) in rows:
                    if q == 2:
                        M.rect_on(p, t, n, -w / 2, w / 2, z0, z0 + h, GLASS, .05); continue
                    M.rect_on(p, t, n, -w / 2 - .22, w / 2 + .22, z0 - .22, z0 + h + .12, DRESS, .03)    # stone surround
                    M.rect_on(p, t, n, -w / 2, w / 2, z0, z0 + h, frame, .05)                            # the white frame
                    M.rect_on(p, t, n, -w / 2 + .1, w / 2 - .1, z0 + .1, z0 + h - .1, GLASS, .07)        # the panes
                    if q == 0:
                        M.rect_on(p, t, n, -.04, .04, z0 + .1, z0 + h - .1, frame, .08)                  # the mullion
                        M.rect_on(p, t, n, -w / 2 + .1, w / 2 - .1, z0 + h * .66, z0 + h * .66 + .07, frame, .08)
                        M.slab_on(p, t, n, -w / 2 - .3, w / 2 + .3, z0 - .3, z0 - .18, .14, DRESS)          # sill
                        if pedi and z0 in pedi:
                            M.slab_on(p, t, n, -w / 2 - .35, w / 2 + .35, z0 + h + .14, z0 + h + .32, .16, DRESS)
                            M.on_wall(p, t, n, [(-w / 2 - .3, z0 + h + .32), (w / 2 + .3, z0 + h + .32), (0, z0 + h + .75)], DRESS, .1)

    # walls, plinth, cornices
    for k in bodies:
        ring = parts[k]; e = eave(k)
        M.walls(ring, Zf, e, (lambda i: jit(OCHRE, .025, r)) if q < 2 else OCHRE)
        M.walls(ring, Zf, .95, PLINTH, off=.07)
        if q < 2:
            M.walls(ring, e - .35, e, DRESS, off=.12)              # the main cornice
            M.walls(ring, e - .5, e - .35, DRESS_D, off=.05)
            if k == 'schloss_main':
                for zc in (5.0, 9.9, 14.9): M.walls(ring, zc, zc + .22, DRESS, off=.06)   # string courses
            else:
                M.walls(ring, 5.3, 5.5, DRESS, off=.05)
        if k in ('schloss_n_w_flat', 'schloss_n_e_flat', 'schloss_sw_link', 'schloss_se_link'): M.cap(ring, e, '#6d6a63')
    # the corps de logis: 17 axes, four storeys (the top one a mezzanine), quoins and lesenes, the hipped roof and dormers
    c, u, v, L, W = orect(parts['schloss_main'])
    if q < 2:
        for k in ('schloss_main', 'schloss_east', 'schloss_west', 'schloss_nw_corner'):
            ring = parts[k]
            for i in range(len(ring)):
                p = ring[i]; a, b = ring[i - 1], ring[(i + 1) % len(ring)]
                if math.dist(p, a) < 3 or math.dist(p, b) < 3: continue
                if inside_other(k, p[0] + (p[0] - (a[0] + b[0]) / 2) * .2, p[1] + (p[1] - (a[1] + b[1]) / 2) * .2): continue
                M.box((p[0], p[1], .95), (1.05, 1.05, eave(k) - 1.3), DRESS, yaw=math.atan2(b[1] - p[1], b[0] - p[0]))
    main_rows = [(1.5, 2.6, 1.35), (6.0, 3.1, 1.4), (10.9, 3.0, 1.4), (15.4, 1.15, 1.15)]
    facade('schloss_main', main_rows if q < 2 else main_rows[:3], 69.0 / 17, pedi={1.5, 6.0})
    wing_rows = [(1.6, 2.6, 1.3), (6.4, 2.8, 1.3)]
    for k in ('schloss_east', 'schloss_west', 'schloss_n_w_flat', 'schloss_n_e_flat', 'schloss_nw_corner'):
        facade(k, wing_rows, 3.7, pedi={6.4})
    # lesenes on the long faces of the main block, framing the middle five axes
    if q < 2:
        for sv in (-1, 1):
            for su in (-1, 1):
                fo = face_off(parts['schloss_main'], c, (v[0] * sv, v[1] * sv)) - .1
                p = (c[0] + u[0] * su * 9.6 + v[0] * sv * fo, c[1] + u[1] * su * 9.6 + v[1] * sv * fo)
                M.box((p[0], p[1], .95), (1.0, .3, 16.2), DRESS, yaw=math.atan2(u[1], u[0]))
    M.roof_hip(c, u, v, L, W, 17.5, 9.6, ROOF, over=.55, soffit=DRESS_D if q < 2 else None)
    pitch = 9.6 / (W / 2)
    if q < 2:
        for sv in (-1, 1):                                       # dormers: seven on each long side
            for j in range(7):
                su = (j - 3) * 8.2
                inset = 2.2
                p = (c[0] + u[0] * su + v[0] * sv * (W / 2 - inset), c[1] + u[1] * su + v[1] * sv * (W / 2 - inset))
                z0 = 17.5 + inset * pitch - .9
                dn = (v[0] * sv, v[1] * sv)
                M.box((p[0] + dn[0] * .3, p[1] + dn[1] * .3, z0), (1.5, 1.6, 1.7), ROOF_D, yaw=math.atan2(u[1], u[0]))
                M.rect_on((p[0] + dn[0] * 1.1, p[1] + dn[1] * 1.1), u, dn, -.45, .45, z0 + .35, z0 + 1.35, GLASS if q else '#5a2d22', .02)
                if q == 0:
                    M.roof_gable((p[0] + dn[0] * .3, p[1] + dn[1] * .3), dn, u, 1.7, 1.6, z0 + 1.7, .7, ROOF, ROOF_D, over=.12)
        for su in (-12, 12):                                     # chimneys on the ridge
            M.box((c[0] + u[0] * su, c[1] + u[1] * su, 25.5), (1.0, 1.4, 2.6), '#9a5a45', yaw=math.atan2(u[1], u[0]))
    # the court-side portal of the corps de logis
    if q < 2:
        sv = 1 if (c[0] + v[0]) ** 2 + (c[1] + v[1]) ** 2 < c[0] ** 2 + c[1] ** 2 else -1   # (the side toward the court: the origin)
        n = (v[0] * sv, v[1] * sv)
        fo = face_off(parts['schloss_main'], c, n); p = (c[0] + n[0] * fo, c[1] + n[1] * fo)
        M.slab_on(p, u, n, -1.9, 1.9, 0, 4.6, .35, DRESS)
        M.rect_on(p, u, n, -1.1, 1.1, 0, 3.6, '#40352b', .37)
        M.on_wall(p, u, n, [(-2.2, 4.6), (2.2, 4.6), (0, 5.5)], DRESS, .36)
    # the side wings and the corner: hipped roofs
    for k in ('schloss_east', 'schloss_west', 'schloss_nw_corner'):
        cc, uu, vv, LL, WW = orect(parts[k])
        M.roof_hip(cc, uu, vv, LL, WW, eave(k), 4.6, ROOF, over=.4)
    # the north range: flat behind a balustrade on the street side, hipped roofs over its inner halves
    for k in ('schloss_n_w_roof', 'schloss_n_e_roof'):
        cc, uu, vv, LL, WW = orect(parts[k])
        M.roof_hip(cc, uu, vv, LL, WW, 10.6, 2.9, ROOF, over=.1)
    for k in ('schloss_n_w_flat', 'schloss_n_e_flat'):
        cc, uu, vv, LL, WW = orect(parts[k])
        for sv in (-1, 1):
            n = (vv[0] * sv, vv[1] * sv); fo = face_off(parts[k], cc, n)
            p = (cc[0] + n[0] * fo, cc[1] + n[1] * fo)
            if q == 2: M.slab_on(p, uu, n, -LL / 2, LL / 2, 10.6, 11.5, .25, TERRA, -.25); continue
            M.slab_on(p, uu, n, -LL / 2, LL / 2, 10.6, 10.8, .3, DRESS, -.3)
            M.slab_on(p, uu, n, -LL / 2, LL / 2, 11.45, 11.62, .32, DRESS, -.32)
            nb = int(LL / (.42 if q == 0 else 1.2))
            for j in range(nb):
                s = -LL / 2 + (j + .5) * LL / nb
                M.slab_on(p, uu, n, s - (.11 if q == 0 else .4), s + (.11 if q == 0 else .4), 10.8, 11.45, .18, TERRA, -.25)
    # the Schlosstor: a pavilion with the passage, pediments with the clock on both faces, side arches
    cc, uu, vv, LL, WW = orect(parts['schloss_tor'])
    for sv in (-1, 1):
        n = (vv[0] * sv, vv[1] * sv); fo = face_off(parts['schloss_tor'], cc, n); p = (cc[0] + n[0] * fo, cc[1] + n[1] * fo)
        M.on_wall(p, uu, n, round_arch(4.6, 0, 4.7, 8 if q < 2 else 4), '#3b342d', .04)       # the passage (dark)
        if q < 2:
            for s in (-1, 1):
                M.slab_on(p, uu, n, s * 2.3 - .25 + s * .25, s * 2.3 + .25 + s * .25, 0, 11.0, .2, DRESS)   # pilasters
                M.on_wall(p, uu, n, [(x + s * 6.8, z) for x, z in round_arch(2.2, 0, 2.6, 6)], '#6a5a45', .04)
            M.on_wall(p, uu, n, [(-4.9, 11.6), (4.9, 11.6), (0, 14.1)], OCHRE, .02)           # the pediment
            M.slab_on(p, uu, n, -5.1, 5.1, 11.45, 11.7, .3, DRESS)
            # (the pediment's raking cornices)
            for s in (-1, 1):
                A = lambda x, z, o: (p[0] + uu[0] * x + n[0] * o, p[1] + uu[1] * x + n[1] * o, z)
                M.fc([A(s * 5.2, 11.6, .32), A(0, 14.25, .32), A(0, 14.5, .32), A(s * 5.2, 11.85, .32)], DRESS, n=(n[0], n[1], 0))
            # the clock
            seg = 12 if q == 0 else 8
            ring = [(1.0 * math.cos(2 * math.pi * j / seg), 12.75 + 1.0 * math.sin(2 * math.pi * j / seg)) for j in range(seg)]
            M.on_wall(p, uu, n, ring, '#2e3236', .06)
            M.on_wall(p, uu, n, [(x * .82, 12.75 + (z - 12.75) * .82) for x, z in ring], '#e9e4d6', .08)
            if q == 0:
                M.rect_on(p, uu, n, -.05, .05, 12.75, 13.45, '#22262a', .1)
                M.rect_on(p, uu, n, -.05, .45, 12.7, 12.8, '#22262a', .1)
        else:
            M.on_wall(p, uu, n, [(-4.9, 11.6), (4.9, 11.6), (0, 14.1)], OCHRE, .02)
    M.roof_hip(cc, uu, vv, LL, WW, 11.6, 4.2, ROOF, over=.4)
    # the garden terrace before the corps de logis: 1.2 m, balustrade, two stairs (OSM steps at ±20 m), four statues
    sv = -1 if (c[0] + v[0]) ** 2 + (c[1] + v[1]) ** 2 < c[0] ** 2 + c[1] ** 2 else 1     # (away from the court)
    n = (v[0] * sv, v[1] * sv)
    D, HT = 5.2, 1.2
    fo = face_off(parts['schloss_main'], c, n) - .3
    P = lambda su, d: (c[0] + u[0] * su + n[0] * (fo + d), c[1] + u[1] * su + n[1] * (fo + d))
    tr = ccw([P(-L / 2 + 1.5, 0), P(L / 2 - 2.5, 0), P(L / 2 - 2.5, D), P(-L / 2 + 1.5, D)])
    M.walls(tr, Zf, HT, DRESS_D); M.cap(tr, HT, '#b9ae98')
    stairs = (-21.5, 20.5)
    for su0 in stairs:
        for j in range(7):
            p0 = P(su0 - 1.6, D + (j + 1) * .34); p1 = P(su0 + 1.6, D + (j + 1) * .34)
            p2 = P(su0 + 1.6, D + j * .34); p3 = P(su0 - 1.6, D + j * .34)
            M.prism(ccw([p0, p1, p2, p3]), Zf, HT - (j + 1) * HT / 7.5, '#aaa08c')
        for s in (-1, 1):
            q0 = P(su0 + s * 2.15, D - .1)
            M.box((q0[0], q0[1], HT), (.8, .8, 1.3), DRESS, yaw=math.atan2(u[1], u[0]))
            if q < 2:                                             # a statue on the stair's newel pedestal
                M.cyl(q0, .32, HT + 1.3, HT + 2.6, STONE_W, 8 if q == 0 else 5, r1=.22)
                M.lathe(q0, [(0, HT + 2.6), (.17, HT + 2.7), (.15, HT + 2.95), (0, HT + 3.0)], STONE_W, seg=6)
    if q < 2:
        segs = [(-L / 2 + 1.5, stairs[0] - 2.6), (stairs[0] + 2.6, -3.0), (3.0, stairs[1] - 2.6), (stairs[1] + 2.6, L / 2 - 2.5)]
        for s0, s1 in segs:
            pa, pb = P(s0, D - .2), P(s1, D - .2)
            l = math.dist(pa, pb)
            if l < .5: continue
            t = ((pb[0] - pa[0]) / l, (pb[1] - pa[1]) / l)
            M.slab_on(pa, t, n, 0, l, HT + .95, HT + 1.1, .4, DRESS, -.2)
            M.slab_on(pa, t, n, 0, l, HT, HT + .12, .4, DRESS, -.2)
            nb = int(l / (.36 if q == 0 else 1.4))
            for j in range(nb):
                s = (j + .5) * l / nb
                M.slab_on(pa, t, n, s - (.08 if q == 0 else .45), s + (.08 if q == 0 else .45), HT + .12, HT + .95, .18, '#bdb3a0', -.11)
    # the cour d'honneur's garden: a clipped box hedge round the lawn, a band of roses along it
    if q < 2:
        cr = ccw([fr(*p) for p in OSM['schloss_court']['pts'][:-1]])
        ci = offset_ring(cr, -4.5)
        for i in range(len(ci)):
            a, b = ci[i], ci[(i + 1) % len(ci)]
            l = math.dist(a, b)
            if l < 4: continue
            t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); nn = (t[1], -t[0])
            M.box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, -.2), (l, .7, .85), HEDGE, yaw=math.atan2(t[1], t[0]))
            if q == 0:
                rp = ((a[0] + b[0]) / 2 - nn[0] * .9, (a[1] + b[1]) / 2 - nn[1] * .9)
                M.box((rp[0], rp[1], -.2), (l - 2, .9, .75), ROSE, yaw=math.atan2(t[1], t[0]))
    return M


def fountain(q):
    pts = OSM['garden_fountain']['pts'][:-1]
    la0, lo0 = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    ANCHORS['os_gates_fountain'] = (la0, lo0)
    fr = frame_at(la0, lo0)
    ring = [fr(*p) for p in pts]
    R = sum(math.hypot(*p) for p in ring) / len(ring)
    seg = 40 if q == 0 else 20 if q == 1 else 12
    M = G('fountain')
    M.lathe((0, 0), [(R + .35, -.6), (R + .35, .32), (R + .1, .42), (R - .5, .42), (R - .5, .2), (0, .2)], STONE_W, seg=seg,
            cols=[STONE_W, '#ddd8cd', STONE_W, '#d2ccbf', WATER])
    if q < 2:
        for j in range(12 if q == 0 else 6):                     # the jets, in a ring, and a higher one in the middle
            a = 2 * math.pi * j / (12 if q == 0 else 6)
            p = ((R - 2.6) * math.cos(a), (R - 2.6) * math.sin(a))
            M.cyl(p, .14, .2, 1.4, JET, 5, r1=.03)
        M.cyl((0, 0), .25, .2, 2.6, JET, 6, r1=.04)
        M.cyl((0, 0), .9, .2, .32, '#cfe2e8', 8, r1=.6)
    return M


def parterre(q):
    """The two lawn parterres either side of the fountain (OSM 991913975, 991913976): clipped box borders in 2 m lengths
    (so a length the app's road reaches into is dropped whole), yew cones at their corners. Every piece is ten triangles."""
    pts = OSM['garden_fountain']['pts'][:-1]
    la0, lo0 = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    ANCHORS['os_gates_parterre'] = (la0, lo0)
    fr = frame_at(la0, lo0)
    r = rnd(61 + q)
    M = G('parterre')
    for key in ('garden_grass_w', 'garden_grass_e'):
        ring = offset_ring(ring_of(key, fr), -.4)
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            l = math.dist(a, b); n = max(1, round(l / (2.0 if q < 2 else 6.0)))
            for k in range(n):
                p0 = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); p1 = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
                M.box(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, -.3), (l / n - .04, .5, .85), jit(HEDGE, .05, r), yaw=math.atan2(b[1] - a[1], b[0] - a[0]))
            if q < 2:   # (ten triangles, as every box: the app drops a piece the road reaches whole — its pieceTris)
                M.lathe(a, [(.6, -.2), (0, 2.1)], '#2f4a28', seg=10)
    return M


# ================================================================ St. Katharinen
def katharinen(q):
    pts = OSM['kath']['pts'][:-1]
    la0, lo0 = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    ANCHORS['os_gates_katharinen'] = (la0, lo0)
    fr = frame_at(la0, lo0)
    nave = ring_of('kath_nave', fr)
    # the church's axis: the nave part's long side (≈5° off east); built in that frame, then turned back
    c0, u0, v0, _, _ = orect(nave)
    th = math.atan2(u0[1], u0[0])
    if abs(th) > math.pi / 2: th -= math.copysign(math.pi, th)
    R = lambda key: ccw([rot2(p, -th) for p in ring_of(key, fr)])
    bb = lambda rr: (min(p[0] for p in rr), max(p[0] for p in rr), min(p[1] for p in rr), max(p[1] for p in rr))
    r = rnd(53 + q)
    M = G('katharinen')
    Zf = -1.2
    spire = R('kath_spire'); sx, sy = centroid2(spire)
    # ---- the hall: one block from the tower to the choir under the three transverse roofs
    xs = [bb(R(k)) for k in ('kath_x1', 'kath_x2', 'kath_x3')]
    hx0 = min(b[0] for b in xs) + .4; hx1 = max(b[1] for b in xs) - .3
    hy0 = sum(b[2] for b in xs) / 3 + .3; hy1 = sum(b[3] for b in xs) / 3 - .3
    E = 19.0                                  # eaves (the parts: 27 m with 8 m roofs; the nave and choir 29 with 10)
    hall = [(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)]
    M.walls(hall, Zf, E, (lambda i: jit(PLASTER, .02, r)) if q < 2 else PLASTER)
    M.walls(hall, Zf, 1.1, TRIM, off=.12)
    if q < 2: M.walls(hall, E - .45, E, TRIM, off=.1)
    choir = R('kath_choir')
    # the choir: the polygon east of the hall (its west side inside the hall)
    M.walls(choir, Zf, E, PLASTER); M.walls(choir, Zf, 1.1, TRIM, off=.12)
    if q < 2: M.walls(choir, E - .45, E, TRIM, off=.1)
    ccx, ccy = centroid2(choir)
    M.pyramid(offset_ring(choir, .35), E - .25, (ccx, ccy, 29.0), COPPER_D)
    if q < 2:
        M.cyl((ccx, ccy), .06, 29.0, 31.2, LEAD, 5)
        M.box((ccx, ccy, 30.6), (.9, .06, .1), LEAD)
    # the NE annex (the sacristy, a lower block with a lean-to roof against the hall)
    ol = R('kath')
    ax0, ay1 = hx1, max(p[1] for p in ol) - .5
    ann = [(ax0 - .5, ay1 - 7.2), (ax0 + 3.4, ay1 - 7.2), (ax0 + 3.4, ay1), (ax0 - .5, ay1)]
    M.walls(ann, Zf, 9.0, PLASTER_D); M.cap(ann, 9.0, PLASTER_D)
    M.fc([(ax0 - .5, ay1 - 7.4, 12.0), (ax0 + 3.7, ay1 - 7.4, 8.8), (ax0 + 3.7, ay1 + .3, 8.8), (ax0 - .5, ay1 + .3, 12.0)], COPPER_D, n=(1, 0, 1))
    # ---- roofs: the three transverse saddles (ridges N–S, gables on both long sides), the nave's E–W saddle
    for b in xs:
        cx_ = (max(b[0], hx0) + min(b[1], hx1)) / 2; wx = min(b[1], hx1) - max(b[0], hx0)
        M.roof_gable((cx_, (hy0 + hy1) / 2), (0, 1), (1, 0), hy1 - hy0, wx, E, 8.0, COPPER_D, gable=PLASTER, over=.3)
        if q < 2:
            for s in (-1, 1):   # the gables' stone copings and a rose window in each
                yy = hy0 if s < 0 else hy1
                for sx2 in (-1, 1):
                    M.fc([(cx_ + sx2 * wx / 2, yy + s * .05, E), (cx_ + sx2 * wx / 2, yy + s * .05, E + .4), (cx_, yy + s * .05, E + 8.4), (cx_, yy + s * .05, E + 8.0)], TRIM, n=(0, s, 0))
                seg = 10 if q == 0 else 6
                M.fc([(cx_ + 1.0 * math.cos(2 * math.pi * j / seg), yy + s * .06, E + 3.2 + 1.0 * math.sin(2 * math.pi * j / seg)) for j in range(seg)], CHWIN, n=(0, s, 0))
    nb = bb(nave)
    ny0, ny1 = max(nb[2], hy0 + 3), min(nb[3], hy1 - 3)
    M.roof_gable(((hx0 + hx1) / 2 + 1.0, (ny0 + ny1) / 2), (1, 0), (0, 1), hx1 - hx0 + 2.0, ny1 - ny0, E + 2.5, 7.5, COPPER, gable=PLASTER_D, over=.2)
    # ---- windows: a tall traceried lancet in each bay of both long walls, three in the choir
    win = []
    for b in xs:
        cx_ = (max(b[0], hx0) + min(b[1], hx1)) / 2
        win += [((cx_, hy0), (1, 0), (0, -1)), ((cx_, hy1), (-1, 0), (0, 1))]
    for i in range(len(choir)):
        a, b = choir[i], choir[(i + 1) % len(choir)]
        l = math.dist(a, b)
        if l < 2.5: continue
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if m[0] < hx1 + .5: continue
        t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        win.append((m, t, (t[1], -t[0])))
    for p, t, n in win:
        w = 3.0 if abs(n[1]) > .9 else 2.2
        st = 6 if q == 0 else 3
        M.on_wall(p, t, n, lancet(w + .5, 4.0, 15.5, st), TRIM, .03)
        M.on_wall(p, t, n, lancet(w, 4.3, 15.5, st), CHWIN, .06)
        if q == 0:
            for s in (-w / 6, w / 6): M.rect_on(p, t, n, s - .05, s + .05, 4.3, 15.6, '#8b8a84', .08)    # mullions
            seg = 8
            M.on_wall(p, t, n, [(w * .2 * math.cos(2 * math.pi * j / seg), 16.9 + w * .2 * math.sin(2 * math.pi * j / seg)) for j in range(seg)], '#8b8a84', .08)
    # ---- buttresses: where the outline steps out (OSM 26844622), stepped, with sloped stone caps
    if q < 2:
        placed = []
        for i in range(len(ol)):
            p = ol[i]
            if hx0 - 1.0 < p[0] < hx1 + 1.0 and (p[1] < hy0 - .9 or p[1] > hy1 + .9):
                # a buttress tip (each tip has two corners in the outline: one buttress per 1.8 m)
                s = -1 if p[1] < hy0 else 1
                if any(s2 == s and abs(x2 - p[0]) < 1.8 for s2, x2 in placed): continue
                placed.append((s, p[0]))
                yy = hy0 if s < 0 else hy1
                dep = min(2.2, abs(p[1] - yy))
                for z0, z1, dd in ((Zf, 11.0, dep), (11.0, 16.0, dep * .65)):
                    rr = ccw([(p[0] - .6, yy), (p[0] + .6, yy), (p[0] + .6, yy + s * dd), (p[0] - .6, yy + s * dd)])
                    M.prism(rr, z0, z1, PLASTER_D, top=TRIM)
                    M.fc([(p[0] - .65, yy + s * (dd + .05), z1), (p[0] + .65, yy + s * (dd + .05), z1), (p[0] + .65, yy, z1 + dd * .9), (p[0] - .65, yy, z1 + dd * .9)], TRIM, n=(0, s, 1))
    # ---- the tower: four stages in sandstone, lancets, clock, the traceried gallery, corner pinnacles
    T = 7.0
    tw = [(sx - T, sy - T), (sx + T, sy - T), (sx + T, sy + T), (sx - T, sy + T)]
    H = 52.0
    stages = [(Zf, 1.6, TOWER_D), (1.6, 20.0, TOWER), (20.0, 31.0, TOWER), (31.0, 42.0, TOWER), (42.0, H, TOWER)]
    for z0, z1, col in stages:
        if q == 0: coursed_walls(M, tw, z0, z1, col, TOWER_D, TOWER_L, r, .9, 2.4, .025)
        else: M.walls(tw, z0, z1, col)
        if q < 2 and z1 < H: M.walls(tw, z1 - .15, z1 + .25, TOWER_L, off=.12)       # string courses
    # clasping buttresses at the corners, stepping in
    if q < 2:
        for cx2, cy2 in tw:
            for z0, z1, dd in ((Zf, 20.0, 1.0), (20.0, 42.0, .6), (42.0, H, .35)):
                ox, oy = (1 if cx2 > sx else -1), (1 if cy2 > sy else -1)
                rr = ccw([(cx2 - ox * 1.6, cy2 - oy * 1.6), (cx2 + ox * dd, cy2 - oy * 1.6), (cx2 + ox * dd, cy2 + oy * dd), (cx2 - ox * 1.6, cy2 + oy * dd)])
                M.prism(rr, z0, z1, TOWER, top=TOWER_L)
    for i in range(4):
        a, b = tw[i], tw[(i + 1) % 4]
        t = ((b[0] - a[0]) / (2 * T), (b[1] - a[1]) / (2 * T)); n = (t[1], -t[0]); p = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        st = 5 if q == 0 else 3
        for z0, zs, w, k in ((22.5, 27.0, 1.25, 3), (33.0, 38.5, 1.5, 3), (43.0, 47.6, 1.3, 3)):
            for j in range(k):
                s = (j - 1) * 3.4
                ww = w * (1.25 if j == 1 and z0 == 33.0 else 1)
                if q == 2: M.rect_on(p, t, n, s - ww / 2, s + ww / 2, z0, zs + ww * .6, CHWIN, .05); continue
                M.on_wall((p[0] + t[0] * s, p[1] + t[1] * s), t, n, lancet(ww + .45, z0 - .2, zs, st), TOWER_L, .03)
                M.on_wall((p[0] + t[0] * s, p[1] + t[1] * s), t, n, lancet(ww, z0, zs, st), CHWIN, .06)
                if q == 0 and z0 >= 33.0:   # [pass 2] the belfry's louvre boards across the lancet
                    yy = z0 + .6
                    while yy < zs - .5:
                        M.rect_on(p, t, n, s - ww / 2 + .06, s + ww / 2 - .06, yy, yy + .1, '#6e6450', .09); yy += .34
        if q < 2:
            # the clock [pass 2]: a gilt rim, the dial, twelve hour marks and two hands (ten past four)
            cz = 49.8
            circ = lambda rr, kk=24: [(rr * math.cos(2 * math.pi * j / kk), cz + rr * math.sin(2 * math.pi * j / kk)) for j in range(kk)]
            M.on_wall(p, t, n, circ(1.3), '#b8963f', .05)
            M.on_wall(p, t, n, circ(1.12), '#e7e1d1', .08)
            if q == 0:
                def bar(a, r0, r1, w, col, off):
                    ca, sa = math.cos(a), math.sin(a)
                    M.on_wall(p, t, n, [(r0 * ca - w / 2 * sa, cz + r0 * sa + w / 2 * ca), (r1 * ca - w / 2 * sa, cz + r1 * sa + w / 2 * ca), (r1 * ca + w / 2 * sa, cz + r1 * sa - w / 2 * ca), (r0 * ca + w / 2 * sa, cz + r0 * sa - w / 2 * ca)][::-1], col, off)
                for kk in range(12):
                    a = math.pi / 2 - 2 * math.pi * kk / 12
                    bar(a, .74 if kk % 3 == 0 else .86, 1.02, .16 if kk % 3 == 0 else .1, '#2a2a2a', .1)
                bar(math.pi / 2 - 2 * math.pi * 4.17 / 12, 0, .55, .2, '#2a2a2a', .11)
                bar(math.pi / 2 - 2 * math.pi * 10 / 60, 0, .88, .12, '#2a2a2a', .12)
        if i == 3 and q < 2:     # (the west face: the portal)
            pass
    # the west portal (on the face away from the hall)
    wf = min(range(4), key=lambda i: (tw[i][0] + tw[(i + 1) % 4][0]) / 2)
    a, b = tw[wf], tw[(wf + 1) % 4]
    t = ((b[0] - a[0]) / (2 * T), (b[1] - a[1]) / (2 * T)); n = (t[1], -t[0]); p = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if q < 2:
        for k, (w, col) in enumerate(((4.4, TOWER_L), (3.6, TOWER_D), (2.6, '#3a2f27'))):
            M.on_wall(p, t, n, lancet(w, 0, 5.0, 5 if q == 0 else 3), col, .04 + .02 * k)
    # cornice, gallery with tracery, corner pinnacles
    M.walls(tw, H, H + .45, TOWER_L, off=.35)
    M.cap(offset_ring(tw, .35), H + .45, TOWER_D)
    if q < 2:
        for i in range(4):
            a, b = tw[i], tw[(i + 1) % 4]
            t = ((b[0] - a[0]) / (2 * T), (b[1] - a[1]) / (2 * T)); n = (t[1], -t[0]); p = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            M.slab_on(p, t, n, -T + .3, T - .3, H + .45, H + 1.75, .3, TOWER, .05)
            M.slab_on(p, t, n, -T + .3, T - .3, H + 1.75, H + 1.95, .45, TOWER_L, .0)
            nq = 9 if q == 0 else 4
            for j in range(nq):
                s = -T + 1.2 + (2 * T - 2.4) * (j + .5) / nq
                M.on_wall(p, t, n, [(s + .45 * math.cos(2 * math.pi * k / 6), H + 1.1 + .45 * math.sin(2 * math.pi * k / 6)) for k in range(6)], '#4a463e', .36)
        for cx2, cy2 in tw:
            M.box((cx2, cy2, H - 3.0), (1.3, 1.3, 6.2), TOWER_L)
            M.pyramid([(cx2 - .7, cy2 - .7), (cx2 + .7, cy2 - .7), (cx2 + .7, cy2 + .7), (cx2 - .7, cy2 + .7)], H + 3.2, (cx2, cy2, H + 6.4), TOWER_L)
    # ---- the spire: copper, octagonal, flared at its foot, to 103 m with ball and cross
    ph = math.pi / 8
    seg = 8
    M.lathe((sx, sy), [(T * 1.02, H + .4), (5.0, H + 4.8), (4.15, H + 9.0), (.32, 100.6)], COPPER, seg=seg, phase=ph,
            cols=[COPPER_D, COPPER, COPPER_L])
    if q < 2:
        for k in range(4):   # four small dormer gablets on the spire's foot (the bell openings)
            a = 2 * math.pi * k / 4
            dx, dy = math.cos(a), math.sin(a)
            p = (sx + dx * 4.4, sy + dy * 4.4)
            M.box((p[0], p[1], H + 5.5), (1.2, 1.0, 1.6), COPPER_D, yaw=a)
            foot = [rot2(o, a) for o in [(-.5, -.7), (.5, -.7), (.5, .7), (-.5, .7)]]
            M.pyramid([(p[0] + o[0], p[1] + o[1]) for o in foot], H + 7.1, (p[0], p[1], H + 7.9), COPPER)
        M.lathe((sx, sy), [(0, 100.4), (.45, 100.8), (0, 101.3)], '#c7a64a', seg=6)
        M.cyl((sx, sy), .07, 101.2, 103.0, '#c7a64a', 5)
        M.box((sx, sy, 102.1), (.08, 1.0, .1), '#c7a64a')
    # turned back onto the map
    M.xform(lambda pp: (*rot2((pp[0], pp[1]), th), pp[2]))
    return M


# ================================================================ export
BUILD = {
    'os_gates_hegertor': heger_tor,
    'os_gates_bucksturm': bucksturm,
    'os_gates_hohemauer': hohe_mauer,
    'os_gates_schloss': schloss,
    'os_gates_fountain': fountain,
    'os_gates_parterre': parterre,
    'os_gates_katharinen': katharinen,
}


def main():
    K.reset(7)
    assets = {}
    for name, fn in BUILD.items():
        levels = []
        for q in range(3):
            m = fn(q)
            m.name = f'{name}-q{q}'
            levels.append([m.obj()])
        assets[name] = tuple(levels)
    stats = K.export_lods(OUT, assets, note='Osnabrück gates, walls, towers, Schloss, St. Katharinen (tools/blender/osnabrueck/gates.py); © OpenStreetMap contributors for the footprints')
    full = sum(v for k, v in stats.items() if '-lod' not in k)
    print(f'  full detail: {full} triangles')
    print('  anchors (lat, lon):')
    for k, (la, lo) in ANCHORS.items(): print(f'    {k}: {la:.7f}, {lo:.7f}')
    json.dump({k: [round(la, 7), round(lo, 7)] for k, (la, lo) in ANCHORS.items()}, open(os.path.join(K.ROOT, 'tools', '.cache', 'osnabrueck-gates-anchors.json'), 'w'))


if __name__ == '__main__':
    main()
