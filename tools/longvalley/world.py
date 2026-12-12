#!/usr/bin/env python3
"""Long Valley's world data (Project doc claude/long-valley-plan.md, P0): the fictional map's ground, water, land cover,
buildings and roads, written as the same inputs a real map's build reads — so the whole graph-map pipeline
(tools/build_map.mjs: build_pgh.py's graph, bridges, smoothing and ground; pgh_city.py's land and buildings; the
routes; the QC) runs on it unchanged:

    tools/.cache/dem-14-<x>-<y>.png                      the terrain as AWS Terrain Tiles terrarium PNGs (z14)
    tools/.cache/osm-longvalley/t_<s>_<w>_0.osm          the roads, waters, land use and buildings as OSM XML
    tools/.cache/worldcover/ESA_…_N42W006_Map.tif        the land cover as an ESA WorldCover tile (only our window set)
    tools/.cache/longvalley/terrain.npz                  the height field itself (the Blender sculpt reads/writes it)

    python3 tools/longvalley/world.py [--grid-only] [--from-blend]
      --grid-only    just the height field (the Blender step: tools/blender/longvalley/sculpt.py)
      --from-blend   take the height field the Blender sculpt saved (tools/.cache/longvalley/terrain-sculpted.npz)

The terrain is sculpted from landforms (valleys carved by their floors' profiles, the central ridge where they meet,
the east massif and its plateau, the pillar basin, the coast and its cliffs), then fitted to the roads (each road's
height drawn into the ground round it, cut and fill held to a slope; bridges and tunnels left to the ground below and
above), then the waters cut in (sea, the river, the canal's pounds, the lake). Seeded: the same build every time.
"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import layout as LY
import island as ISL
import desert as DS


CACHE = os.path.join(ROOT, 'tools', '.cache')
OUT = os.path.join(CACHE, 'longvalley')
CELL = 10.0
X0, X1, Y0, Y1 = -3500.0, 16500.0, -9500.0, 9500.0
NX, NY = int((X1 - X0) / CELL) + 1, int((Y1 - Y0) / CELL) + 1
LAT0, LON0 = LY.ORIGIN
KY = 110540.0
KX = 111320.0 * math.cos(math.radians(LAT0))
rng = np.random.default_rng(4501)


def to_ll(x, y): return LAT0 + y / KY, LON0 + x / KX
def to_xy(lat, lon): return (lon - LON0) * KX, (lat - LAT0) * KY


# ------------------------------------------------------------------ helpers
XX, YY = np.meshgrid(X0 + np.arange(NX) * CELL, Y0 + np.arange(NY) * CELL)   # [j (y), i (x)]


def smoothstep(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fbm(octaves=6, base=4000.0, gain=0.5, seed=0):
    """Value-noise fBm over the grid (−1…1-ish), base = the largest wavelength in metres."""
    r = np.random.default_rng(seed)
    out = np.zeros((NY, NX)); amp = 1.0; wl = base; tot = 0
    for _ in range(octaves):
        n = max(2, int((X1 - X0) / wl) + 3), max(2, int((Y1 - Y0) / wl) + 3)
        g = r.uniform(-1, 1, (n[1], n[0]))
        z = ndimage.zoom(g, ((NY + 2 * (NY / n[1])) / n[1], (NX + 2 * (NX / n[0])) / n[0]), order=3)
        oy, ox = (z.shape[0] - NY) // 2, (z.shape[1] - NX) // 2
        out += amp * z[oy:oy + NY, ox:ox + NX]; tot += amp
        amp *= gain; wl /= 2
    return out / tot


def poly_mask(pts):
    img = Image.new('L', (NX, NY), 0)
    ImageDraw.Draw(img).polygon([((x - X0) / CELL, (y - Y0) / CELL) for x, y in pts], fill=1)
    return np.asarray(img, bool)


def line_field(pts, step=5.0):
    """Distance (m) from every cell to a polyline, and the index (0…1 along) of its nearest point."""
    P = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / step))
        for k in range(n): P.append((ax + (bx - ax) * k / n, ay + (by - ay) * k / n))
    P.append(pts[-1])
    mark = np.zeros((NY, NX), bool); lab = np.zeros((NY, NX), np.int32)
    for k, (x, y) in enumerate(P):
        i, j = int(round((x - X0) / CELL)), int(round((y - Y0) / CELL))
        if 0 <= i < NX and 0 <= j < NY: mark[j, i] = True; lab[j, i] = k + 1
    d, ind = ndimage.distance_transform_edt(~mark, return_indices=True)
    f = lab[ind[0], ind[1]] - 1
    return d * CELL, f / max(1, len(P) - 1)


def profile(f, stops):
    """A height along a line by its fraction f (stops: [(f, h), …])."""
    fs, hs = zip(*stops)
    return np.interp(f, fs, hs)


# ------------------------------------------------------------------ the landforms
SEA_POLY = [(-3500, 9500), (300, 9500), (200, 6000), (110, 4300), (250, 3700), (370, 3320), (290, 2960), (380, 2620), (430, 2250),
            (385, 1880), (295, 1500), (165, 1150), (25, 860), (-150, 780), (-450, 570), (-800, 360), (-1060, 120), (-1090, -150),
            (-910, -470), (-660, -720), (-300, -1170), (100, -1680), (600, -2180), (1200, -2680), (1900, -3080), (2550, -3500),
            (2900, -3720), (3350, -3720), (3700, -3850), (4400, -4900), (5200, -6400), (5900, -9500), (-3500, -9500)]


def sea_mask():
    """The sea: the coast's polygon, less Île de Braise (7 Dec)."""
    return poly_mask(SEA_POLY) & (ISL.rho(XX, YY) >= 1.0)


# (7 Dec) the expansion's roads (the moor, the gorge's east bank, the island) are fitted into the ground where they run,
# but don't pin the valley-wide membrane: the Laplace sheet is global, so a new pinned road moved the ground — and the
# bridges' decks over it — kilometres away. The rides already on the map keep their every metre.
import moor as _MOOR_
LOCAL_ROADS = set(_MOOR_.NAMES) | {'Chemin de la Rive', 'Pont des Gorges'} | set(ISL.NAMES) | set(DS.NAMES)


def road_samples():
    """Every road's samples: (x, y, z, kind flags) with bridges' and tunnels' samples marked."""
    rows, decks, tunnels = [], [], []
    for road in LY.ROADS:
        name, kind, surf, P, spans, s = LY.sample_road(road)
        hw = {'primary': 6.5, 'secondary': 5.5, 'tertiary': 4.5, 'residential': 3.8, 'unclassified': 2.6}.get(kind, 4)
        sky = 1 if name.startswith('Route des Ponts') else 0
        coast_ = 1 if name in ('Corniche', 'Montée du Phare', 'Route du Phare') else 0
        skip = np.zeros(len(P), int)
        for a, b, k, nm in spans:
            skip[a + 1:b] = 1 if k == 'bridge' else 2   # (the ends stay: the abutments and portals at the road's own height)
            (decks if k == 'bridge' else tunnels).append((nm, P[a:b + 1]))
        loc = 1 if name in LOCAL_ROADS else 0
        for i, (x, y, z) in enumerate(P):
            rows.append((x, y, z, hw, sky, coast_, skip[i], loc))
    return np.array(rows), decks, tunnels


def membrane(fixed, values, init, iters=(2500, 400)):
    """Laplace interpolation (the ground as a stretched sheet pinned at the roads, the sea and the lake): SOR on a
    40 m grid, then a finer pass at 10 m."""
    def solve(F, V, U, n, omega):
        U = np.where(F, V, U).astype(np.float64)
        jj_, ii_ = np.indices(U.shape)
        red = (jj_ + ii_) % 2 == 0
        upd = [red & ~F, ~red & ~F]
        for _ in range(n):
            for m in upd:
                P = np.pad(U, 1, mode='edge')
                avg = 0.25 * (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:])
                U[m] += omega * (avg[m] - U[m])
        return U
    k = 4
    ny, nx = (NY + k - 1) // k, (NX + k - 1) // k
    pad = lambda A: np.pad(A, ((0, ny * k - NY), (0, nx * k - NX)), mode='edge')
    Fc = pad(fixed).reshape(ny, k, nx, k).any(axis=(1, 3))
    Vs = pad(np.where(fixed, values, 0)).reshape(ny, k, nx, k).sum(axis=(1, 3))
    Ns = pad(fixed.astype(float)).reshape(ny, k, nx, k).sum(axis=(1, 3))
    Vc = np.where(Fc, Vs / np.maximum(Ns, 1), 0)
    Uc = pad(init)[::k, ::k][:ny, :nx]
    Uc = solve(Fc, Vc, Uc, iters[0], 1.85)
    U = ndimage.zoom(Uc, k, order=1)[:NY, :NX]
    return solve(fixed, values, U, iters[1], 1.6)


def landforms():
    n1 = fbm(6, 6000, 0.5, 11); n2 = fbm(5, 1500, 0.55, 12); ridged = 1 - np.abs(fbm(5, 2500, 0.5, 13))
    S, decks, tunnels = road_samples()
    sea = sea_mask()
    dsea = ndimage.distance_transform_edt(~sea) * CELL
    fixed = np.zeros((NY, NX), bool); vals = np.zeros((NY, NX))
    # the roads (not their bridges and tunnels: the ground runs on under and over those)
    on = (S[:, 6] == 0) & (S[:, 7] == 0)
    ii = np.clip(np.round((S[on, 0] - X0) / CELL).astype(int), 0, NX - 1); jj = np.clip(np.round((S[on, 1] - Y0) / CELL).astype(int), 0, NY - 1)
    fixed[jj, ii] = True; vals[jj, ii] = S[on, 2] - 0.3
    # the sea: its floor; the coast's edge at its shore height (low in the bay and the north, cliff tops south of the headland)
    cliffy = (YY < -560) & (XX < 3500)
    # (the cliff tops a little under the Corniche beside them: the ground falls from the road to the edge, so the sea is
    #  in view the whole way along)
    cliff_top = np.interp(YY, [-4000, -3380, -2720, -2400, -1950, -1500, -1050, -560], [120, 135, 112, 96, 82, 58, 40, 24]) + 5 * n2
    shore = sea & ~ndimage.binary_erosion(sea, iterations=1)
    land_edge = ~sea & ndimage.binary_dilation(sea, iterations=1)
    fixed |= sea; vals = np.where(sea, -6.0, vals)
    fixed |= land_edge; vals = np.where(land_edge, np.where(cliffy, cliff_top, 1.8), vals)
    # the lake at its level
    (cx0, cy0), a, b, lvl = LY.LAKE['c'], LY.LAKE['a'], LY.LAKE['b'], LY.LAKE['level']
    lake_r = np.hypot((XX - cx0) / a, (YY - cy0) / b)
    fixed |= lake_r < 1.0; vals = np.where(lake_r < 1.0, lvl - 1.0, vals)
    # the pillar basin's floor (away from the fins the road runs on)
    basin = poly_mask(LY.BASIN)
    rm = np.zeros((NY, NX), bool); rl = np.full((NY, NX), -1, np.int64)
    # (the hills rise away from the map's own roads — not from the expansion's: they're laid on the ground as it is)
    keep_ = S[:, 7] == 0
    ri = np.clip(np.round((S[keep_, 0] - X0) / CELL).astype(int), 0, NX - 1); rj = np.clip(np.round((S[keep_, 1] - Y0) / CELL).astype(int), 0, NY - 1)
    rm[rj, ri] = True; rl[rj, ri] = np.arange(len(S))[keep_]
    droad, rind = ndimage.distance_transform_edt(~rm, return_indices=True)
    droad = droad * CELL
    near_k = rl[rind[0], rind[1]]
    near_coast, near_sky = S[near_k, 5] > 0, S[near_k, 4] > 0
    bfix = basin & (droad > 70)
    fixed |= bfix; vals = np.where(bfix, LY.BASIN_FLOOR + 20 * n2, vals)
    # the box's far edges: the land's own height (rising to the east)
    far = np.interp(XX, [-3500, 0, 4000, 9000, 12000, 16500], [-40, 120, 300, 620, 950, 1250])
    edge = np.zeros((NY, NX), bool); edge[[0, -1], :] = True; edge[:, [0, -1]] = True
    fixed |= edge & ~sea; vals = np.where(edge & ~sea, far + 150 * smoothstep(4000, 8000, np.abs(YY)), vals)
    for pad in LY.KB_PADS:   # (Kerbrume's level pads: the square, the church's terrace, the mill's yard)
        pm = poly_mask(pad['ring']); fixed |= pm; vals = np.where(pm, pad['z'], vals)
    M = membrane(fixed, vals, far)
    # hills: rising away from the roads — each road gets its valley, the ridges stand where valleys meet
    hmax = np.interp(XX, [-1000, 1000, 4000, 8000, 11000, 14000], [70, 150, 260, 380, 430, 380]) * (0.75 + 0.45 * (n1 + 0.4 * ridged))
    w = np.interp(XX, [0, 5000, 12000], [420, 520, 480])
    hill = hmax * (1 - np.exp(-(np.maximum(0, droad - 8) / w) ** 1.5))
    hill *= smoothstep(30, 300, dsea) * (lake_r > 1.3)
    hill *= np.where(basin, 0.0, 1.0)
    # (Kerbrume, 5 Dec: the town's blocks on level ground between its streets — no hills rising in them; the old town's
    #  knoll is its streets' own heights)
    kb_town = ndimage.gaussian_filter(poly_mask(LY.KERBRUME_TOWN).astype(float), 6)
    hill *= 1 - 0.9 * np.clip(kb_town * 1.6, 0, 1)
    # (the cliff and headland roads run along a slope, not up a valley of their own: their hills only on the land side,
    #  and low — the sea side falls away)
    hill *= np.where(near_coast, 0.12 * smoothstep(250, 600, dsea), 1.0)
    # (the Pic des Brumes' massif, 5 Dec: ridged peaks rising away from the route in the north-east, higher toward the box's
    #  north edge (the box itself unchanged: user, 5 Dec); the summit kept the top of its own knoll: no hill or peak within ~400 m of it,
    #  rising again past ~1.3 km)
    pm = ndimage.gaussian_filter(poly_mask(LY.PIC_MASSIF).astype(float), 25)
    sx, sy = (LY.PIC['summit'][0] + LY.PIC['summit_s'][0]) / 2, (LY.PIC['summit'][1] + LY.PIC['summit_s'][1]) / 2
    keep_top = smoothstep(400, 1300, np.hypot(XX - sx, YY - sy))
    amp = np.interp(YY, [6300, 8000, 9500], [250, 650, 950]) * (0.55 + 0.75 * np.clip(ridged, 0, 1)) * (0.8 + 0.4 * n1)
    mtn = pm * amp * (1 - np.exp(-(np.maximum(0, droad - 12) / 380) ** 1.4))
    mtn *= 1 - smoothstep(8700, 9450, YY)   # (down to the land's own height at the box's edge: no wall against the far ring)
    hill = hill * (1 - pm * (1 - keep_top)) + mtn * keep_top
    H = M + hill + 6 * n2 * smoothstep(20, 80, droad)
    # the cliffs: a face from the cliff top down to the sea floor within ~35 m
    face = cliffy & ~sea & (dsea < 40)
    H = np.where(face, np.minimum(H, -4 + (H + 4) * smoothstep(6, 38, dsea)), H)
    H = np.where(sea, np.minimum(H, -6 - 0.02 * ndimage.distance_transform_edt(sea) * CELL).clip(-60, None), H)
    # Île de Braise (7 Dec): its own ground — the shelf, the cone, the crater — with a little texture on the flanks
    # (the roads are fitted onto it next, like everywhere else; outside it the sea floor as it was)
    isl = ISL.rho(XX, YY)
    Hi = ISL.height(XX, YY) + 2.5 * n2 * smoothstep(0, 40, ISL.cone_z(XX, YY))
    H = np.where(isl < 1.0, Hi, np.where(isl < 1.2, np.minimum(H, -6.0) * smoothstep(1.0, 1.2, isl) + -6.0 * (1 - smoothstep(1.0, 1.2, isl)), H))   # (the shore shelves off under the water)
    # (7 Dec, pass 2) the lava flow's channel: 3 m down between low levees, vent to sea
    fd, ff = line_field(ISL.FLOW)
    chan_ = (fd < 4.5) & (isl < 1.0)
    H = np.where(chan_, H - 3.0 * (1 - (fd / 4.5) ** 2), np.where((fd < 11) & (isl < 1.0), H + 1.4 * np.sin(np.clip((fd - 4.5) / 6.5, 0, 1) * math.pi), H))
    # ([9 Dec] the north shore desert: tools/longvalley/desert.py) its own ground — the coast's rampart and scarp, the
    # erg's dunes (held down along its trails: they wind between them), the col's ridge, the mesas' talus, the oasis's
    # hollow — over the hills it replaces, eased in over its edge; the sea stays the sea
    H = desert_ground(H, sea)
    return H, n2, sea, dsea, S, decks, tunnels, droad


def desert_ground(H, sea):
    w = DS.weight(XX, YY)
    on = w > 0
    pts = np.array([p for r in LY.DESERT_ROADS for p in LY.sample_road(r)[3]])
    dd = ndimage.distance_transform_edt(~_mark(pts[:, 0], pts[:, 1])) * CELL
    pc = np.array([p for r in LY.DESERT_ROADS if r[0] == 'Route des Dunes' for p in LY.sample_road(r)[3]])
    dc = ndimage.distance_transform_edt(~_mark(pc[:, 0], pc[:, 1])) * CELL
    Hd = np.zeros_like(H)
    Hd[on] = DS.ground(XX[on], YY[on], dd[on], dc[on])
    desert_ground.w = w
    return np.where(sea, H, H * (1 - w) + Hd * w)


def _mark(xs, ys):
    m = np.zeros((NY, NX), bool)
    ii = np.clip(np.round((xs - X0) / CELL).astype(int), 0, NX - 1); jj = np.clip(np.round((ys - Y0) / CELL).astype(int), 0, NY - 1)
    m[jj, ii] = True
    return m


def roads(H, S, decks, tunnels):
    """Fit the ground to the roads: flat under them, cut and fill held to a slope out to the ground round them (the
    Sky Bridges' fins steep, the cliff road's sides steeper than the valleys'). Bridges' and tunnels' samples are left out:
    the ground runs on under and over them — gorges carved under the decks, the hill kept over the bore."""
    on = S[:, 6] == 0
    R = S[on]
    mark = np.zeros((NY, NX), bool); lab = np.full((NY, NX), -1, np.int64)
    ii = np.clip(np.round((R[:, 0] - X0) / CELL).astype(int), 0, NX - 1); jj = np.clip(np.round((R[:, 1] - Y0) / CELL).astype(int), 0, NY - 1)
    mark[jj, ii] = True; lab[jj, ii] = np.arange(len(R))
    d, ind = ndimage.distance_transform_edt(~mark, return_indices=True)
    d = d * CELL
    k = lab[ind[0], ind[1]]
    zr, hw, sky, cst = R[k, 2], R[k, 3], R[k, 4], R[k, 5]
    fill = np.where(sky > 0, 3.0, np.where(cst > 0, 1.0, 0.7))   # the drop per metre beside the road an embankment may have
    cut = np.where(sky > 0, 1.6, 0.85)
    near = 1 - smoothstep(hw + 1.5, hw + 18, d)
    G = H * (1 - near) + zr * near
    G = np.minimum(G, zr + 0.6 + cut * np.maximum(0, d - hw - 1))
    G = np.maximum(G, zr - 0.4 - fill * np.maximum(0, d - hw - 1))
    w = smoothstep(300, 450, d)
    G = G * (1 - w) + H * w
    roads.d_onroad = d
    for nm, pts in decks:
        if 'Écluse' in nm:   # ([2 Dec] the low bridge over the canal: no gorge under it — the canal's own channel (waters) is the gap, its banks held over the pound)
            # ([9 Dec] but the ground under its middle a metre and a half below the deck, as the map QC asks of a short
            #  bridge — the 24 m ground grid had put a bank's height there)
            dd, ff = line_field([(p[0], p[1]) for p in pts])
            zd = np.interp(ff, np.linspace(0, 1, len(pts)), [p[2] for p in pts])
            mid = 1 - np.abs(2 * ff - 1)
            G = np.where((dd < 20) & (mid > .15), np.minimum(G, zd - 3.0 * smoothstep(.15, .4, mid)), G)
            continue
        dd, ff = line_field([(p[0], p[1]) for p in pts])
        zd = np.interp(ff, np.linspace(0, 1, len(pts)), [p[2] for p in pts])
        if 'Coulée' in nm:   # ([9 Dec] its middle clear of the lava's channel by a few metres on the 24 m grid too)
            dd0, ff0 = line_field([(p[0], p[1]) for p in pts]); zd0 = np.interp(ff0, np.linspace(0, 1, len(pts)), [p[2] for p in pts]); mid0 = 1 - np.abs(2 * ff0 - 1)
            G = np.where((dd0 < 20) & (mid0 > .15), np.minimum(G, zd0 - 4.0 * smoothstep(.15, .4, mid0)), G)
        clear = 1.5 if 'Écluse' in nm else 6.0 if 'Coulée' in nm else 7.0 if ('Marée' in nm or 'Moulin' in nm) else 16.0   # (the canal bridge: just over the water)
        mid = 1 - np.abs(2 * ff - 1)   # (deepest mid-span; the abutments meet the ground at the ends)
        cutg = np.minimum(G, zd - clear * smoothstep(0.0, 0.25, mid) - 0.5 * np.maximum(0, dd - 10) * smoothstep(0, .2, mid))
        G = np.where(dd < 60, G + (cutg - G) * smoothstep(12, 35, d), G)   # (not into the approaches or the abutments)
    for nm, pts in tunnels:
        dd, ff = line_field([(p[0], p[1]) for p in pts])
        zt = np.interp(ff, np.linspace(0, 1, len(pts)), [p[2] for p in pts])
        hump = np.maximum(G, zt + 26 * smoothstep(0, .12, 1 - np.abs(2 * ff - 1)) - 0.22 * dd)
        keep = smoothstep(25, 60, d)   # (the roads either side of the bore keep their own height, and their portals' ground)
        G = np.where(dd < 180, G + (hump - G) * keep, G)
    return G


# la Brume's floor along its line (0…1 from the north hills): the ravine under the aqueduct, then ([7 Dec, Kerbrume review]
# user: "the area near the river looks quite plain") a gentle fall down Valley A and through Kerbrume a few metres under
# the town — its quays 2–4 m over the water, not a 10 m gorge at the sea's level — to the weir below Pont Vieux, where it
# drops to the tide and the harbour (before: the sea's level from the ravine's foot, f 0.33, down)
RIVER_FLOOR = [(0, 420), (.12, 140), (.2, 40), (.28, 14), (.4, 10), (.64, 7.5), (.913, 5.8), (.935, -2), (1, -2.5)]


def gorges(G, n2):
    """The rivers' cuts, after the roads: the ravine under the aqueduct (and its flat run to the harbour), la Vive's gorge
    below the descent, la Bonne's side gorge under the viaduct. Each starts above the ground (no cut) and deepens."""
    don = getattr(roads, 'd_onroad', None)
    keep = 1.0 if don is None else smoothstep(14, 40, don)   # (the roads, their abutments and their banks keep their height)
    def cut(line, stops, wall, bottom):
        d, f = line_field(line)
        floor = profile(f, stops)
        d = np.maximum(0, d + 18 * n2)   # (the walls wander)
        cg = np.minimum(G, floor + wall(np.maximum(0, d - bottom)))
        return G + (cg - G) * keep
    G = cut(LY.RIVER, RIVER_FLOOR, lambda d: 0.62 * d ** 1.08, 12)
    G = cut(LY.VIVE, LY.VIVE_FLOOR, lambda d: 0.55 * d ** 1.08, 10)
    G = cut(LY.BONNE, [(0, 950), (.45, 700), (.7, 585), (1, 548)], lambda d: 0.8 * d ** 1.05, 9)
    # ([7 Dec] route B, Tour des Gorges) the gorge's floor between Route des Gorges and Chemin de la Rive: flat to just
    # past both roads (the stream's line down the middle), its walls rising from there — the roads keep their heights
    mid = [(x, y) for x, y, _ in LY.BRUMETTE]
    d, f = line_field(mid)
    fz = np.interp(f, np.linspace(0, 1, len(LY.BRUMETTE)), [z - 1.0 for _, _, z in LY.BRUMETTE])
    dd = np.maximum(0, d + 10 * n2 - 52)
    cg = np.minimum(G, fz + 0.6 * dd ** 1.08)
    G = np.where(d < 400, G + (cg - G) * keep, G)
    G = np.where(d < 5.0, np.minimum(G, fz - 1.1 + 0.6 * (d / 5.0) ** 2), G)   # (the stream's own channel: wide enough to read from the road)
    # (under the Pont des Gorges: the stream's pool, ~3.5 m under the deck across its middle 30 m)
    pb = [r_ for r_ in LY.ROUTE_B_ROADS if r_[0] == 'Pont des Gorges'][0][3]
    pd, pf = line_field([(p[0], p[1]) for p in pb])
    under = (pd < 22) & (pf > 0.22) & (pf < 0.78)   # (wide enough for the 24 m ground grid the app draws)
    G = np.where(under, np.minimum(G, (pb[0][2] + pb[-1][2]) / 2 - 3.6), G)
    return G


def waters(G, sea):
    """The river's channel, the canal's channel and its pounds, the lake's bowl. Returns the pools (level + box)."""
    pools = []
    # the river: a channel to −2 m (the sea fills it: its water is the sea's plane)
    d, f = line_field(LY.RIVER)
    width = np.interp(f, [0, .3, .92, .95, 1], [6, 6.5, 6.5, 14, 18])   # ([7 Dec] narrow from the ravine to Kerbrume's weir: the water fills it)
    bed = np.interp(f, [p for p, _ in RIVER_FLOOR], [z for _, z in RIVER_FLOOR])
    G = np.where(d < width, np.minimum(G, bed), np.where(d < width + 8, np.minimum(G, bed + (d - width) * 0.6 + 0.0 + np.maximum(0, 0)), G))
    # the canal: LY.CANAL_OFF (18) m south of the towpath, 14 m wide, 2.5 m deep; the towpath at its pound's level + 1 m
    tow = [r for r in LY.LOOP if r[0] == 'Chemin de Halage'][0]
    _, _, _, P, spans, _ = LY.sample_road(tow)
    chan = []
    for i in range(1, len(P) - 1):
        x, y, _ = P[i]; dx, dy = P[i + 1][0] - P[i - 1][0], P[i + 1][1] - P[i - 1][1]; L = math.hypot(dx, dy) or 1
        nx, ny = dy / L, -dx / L   # right of travel (east-bound): south
        o = LY.canal_off(x); chan.append((x + nx * o, y + ny * o))
    d, f = line_field(chan)
    cx = np.interp(f, np.linspace(0, 1, len(chan)), [c[0] for c in chan])
    # ([9 Dec] under the Pont de l'Écluse the banks only just over the water: its deck is low over the canal, and a bank
    #  held up 0.7 m met it — roads() dips the ground under its middle)
    _ecl = [r_ for r_ in LY.ROADS if r_[0] == 'Chemin du Moulin'][0]
    _, _, _, _eP, _esp, _ = LY.sample_road(_ecl)
    _ea, _eb = [(a, b) for a, b, k, n in _esp if 'Écluse' in n][0]
    _ed, _ = line_field([(p[0], p[1]) for p in _eP[_ea:_eb + 1]])
    under_ecl = _ed < 26
    for x0, x1, lvl in LY.POUNDS:
        # ([cdb polish 2, 12 Dec] review item 46, "the canal's blocky strips") the channel and its banks as a profile of the
        #  distance from the canal's line, not 10 m cells in or out of a 7 m band: the bed to 5 m, its side up to the bank
        #  by 7.5 m (the water's edge at ~7 m, under the 14 m ribbon's), the bank level to 22 m, then easing down 1 : 3 to the
        #  land — the 10 m grid's bilinear ground follows the line instead of stepping along it in squares
        # (under the bridge: just over the water — [cdb polish 2] easing up to the bank's 0.7 m from 6 to 14 m off the deck's
        #  line, not held low 26 m out: the towpath's edge beside the bridge had a 0.81 m drop, the map QC's edgeDitch)
        bk = lvl + 0.02 + 0.68 * np.clip((_ed - 6) / 8, 0, 1) ** 2 * (3 - 2 * np.clip((_ed - 6) / 8, 0, 1))
        inp = (cx >= x0) & (cx < x1)
        chan_y = lvl - 2.5 + np.clip((d - 5) / 2.5, 0, 1) * (bk - lvl + 2.5)
        G = np.where(inp & (d < 7.5), np.minimum(G, chan_y), G)
        G = np.where(inp & (d >= 7.5) & (d < 40), np.maximum(G, bk - np.maximum(0, d - 22) / 3), G)
        sel = [c for c in chan if x0 <= c[0] < x1]
        if not sel: continue
        xs, ys = [c[0] for c in sel], [c[1] for c in sel]
        s_, w_ = to_ll(min(xs) - 9, min(ys) - 9); n_, e_ = to_ll(max(xs) + 9, max(ys) + 9)
        pass   # (the canal's water: a ribbon under the towpath, longvalley-heroes.json — not a pool)
    # the lake: an elliptical bowl, 22 m deep; its banks held above its level
    (cx0, cy0), a, b, lvl = LY.LAKE['c'], LY.LAKE['a'], LY.LAKE['b'], LY.LAKE['level']
    r = np.hypot((XX - cx0) / a, (YY - cy0) / b)
    G = np.where(r < 1, np.minimum(G, lvl - 22 * (1 - r ** 2) - 0.6), G)
    G = np.where((r >= 1) & (r < 1.45), np.maximum(G, lvl + 0.6 + (r - 1) * 6), G)
    s_, w_ = to_ll(cx0 - a - 8, cy0 - b - 8); n_, e_ = to_ll(cx0 + a + 8, cy0 + b + 8)
    pools.append({'name': LY.LAKE['name'], 'level': lvl, 'box': [round(s_, 5), round(w_, 5), round(n_, 5), round(e_, 5)], 'dam': False})
    # ([7 Dec, pass 2] the moor) the bog's pools: shallow peat water a little under the moor's ground
    import moor as _MR
    for k, ((bx, by), ba, bb, bang) in enumerate(_MR.BOG):
        u = (XX - bx) * math.cos(bang) + (YY - by) * math.sin(bang); v = -(XX - bx) * math.sin(bang) + (YY - by) * math.cos(bang)
        rb = np.hypot(u / ba, v / bb)
        if not (rb < 2).any(): continue
        gl = float(np.median(G[(rb > 1.2) & (rb < 2)])); lv = round(gl - 0.5, 1)
        G = np.where(rb < 1, np.minimum(G, lv - 0.9 * (1 - rb ** 2) - 0.2), np.where(rb < 1.4, np.maximum(np.minimum(G, gl), lv + 0.25), G))
        s_, w_ = to_ll(bx - ba - 5, by - ba - 5); n_, e_ = to_ll(bx + ba + 5, by + ba + 5)
        pass   # (the water: moor.js draws it on the ground — a pool this small is under the app's 24 m ground grid)
    # ([7 Dec, pass 2] Île de Braise) the hot spring: a small basin let into the shelf, its water a little under the ground
    (sx, sy), sa, sb = ISL.SPRING['c'], ISL.SPRING['a'], ISL.SPRING['b']
    rs = np.hypot((XX - sx) / sa, (YY - sy) / sb)
    near_s = rs < 3
    if near_s.any():
        gl = float(np.median(G[(rs > 1.3) & (rs < 2.2)]))
        lvl_s = round(gl - 0.6, 1)
        G = np.where(rs < 1, np.minimum(G, lvl_s - 1.4), np.where(rs < 1.6, np.maximum(np.minimum(G, gl), lvl_s + 0.3), G))
        s_, w_ = to_ll(sx - sa - 6, sy - sb - 6); n_, e_ = to_ll(sx + sa + 6, sy + sb + 6)
        pass   # (the water: island.js draws it on the ground — a pool this small is under the app's 24 m ground grid)
    # ([7 Dec] route B) the Étang des Gorges: a shallow tarn at the gorge's low point, between the two roads
    T = LY.ETANG; (tx, ty), ta, tb, tl, ang = T['c'], T['a'], T['b'], T['level'], T['ang']
    u = (XX - tx) * math.cos(ang) + (YY - ty) * math.sin(ang); v = -(XX - tx) * math.sin(ang) + (YY - ty) * math.cos(ang)
    r = np.hypot(u / ta, v / tb)
    G = np.where(r < 1, np.minimum(G, tl - 3.5 * (1 - r ** 2) - 0.5), G)
    G = np.where((r >= 1) & (r < 1.25), np.maximum(G, tl + 0.4 + (r - 1) * 4), G)
    ex = abs(ta * math.cos(ang)) + abs(tb * math.sin(ang)) + 8; ey = abs(ta * math.sin(ang)) + abs(tb * math.cos(ang)) + 8
    s_, w_ = to_ll(tx - ex, ty - ey); n_, e_ = to_ll(tx + ex, ty + ey)
    pools.append({'name': T['name'], 'level': tl, 'box': [round(s_, 5), round(w_, 5), round(n_, 5), round(e_, 5)], 'dam': False})
    # ([9 Dec] the desert) the oasis's pool: a spring-fed bowl in the hollow's floor
    T = DS.OASIS; (tx, ty), ta, tb, ang = T['c'], T['a'], T['b'], T['ang']
    r = DS._ell(XX, YY, (tx, ty), ta, tb, ang)
    gl = float(np.median(G[(r > 1.15) & (r < 1.5)]))
    tl = round(gl - 0.9, 1); DS.OASIS['level'] = tl
    G = np.where(r < 1, np.minimum(G, tl - 3.0 * (1 - r ** 2) - 0.5), G)
    G = np.where((r >= 1) & (r < 1.3), np.maximum(np.minimum(G, gl + 0.3), tl + 0.35 + (r - 1) * 3), G)
    ex = ta + 10; s_, w_ = to_ll(tx - ex, ty - ex); n_, e_ = to_ll(tx + ex, ty + ex)
    pools.append({'name': T['name'], 'level': tl, 'box': [round(s_, 5), round(w_, 5), round(n_, 5), round(e_, 5)], 'dam': False})
    return G, pools, chan


def landcover(G, sea, dsea, S):
    """WorldCover classes: 80 water, 10 trees, 20 shrubland, 30 grassland, 40 cropland, 50 built-up, 60 bare."""
    gy, gx = np.gradient(G, CELL)
    slope = np.hypot(gx, gy)
    n = fbm(5, 1200, 0.55, 21)
    L = np.full((NY, NX), 30, np.uint8)   # meadow
    forest = (G > 40) & (G < 840 + 60 * n) & ((n > 0.12) | ((slope > 0.35) & (n > -0.25)))
    L[forest] = 10
    # the Hollow Forest (the forest road's valley): closed old growth
    hollow = poly_mask([(8500, 3800), (8900, 5400), (10000, 5700), (11000, 4600), (11100, 3700), (10600, 3500), (9300, 3900)])
    L[hollow] = 10
    # the orchards and the harbour's fields: the valley floor
    def near(name, r, f0=0.0, f1=1.0):
        rd = [r_ for r_ in LY.ROADS if r_[0] == name][0]
        _, _, _, P, _, s_ = LY.sample_road(rd)
        L_ = s_[-1]; pts = [(p[0], p[1]) for p, si in zip(P, s_) if f0 * L_ <= si <= f1 * L_]
        d, _ = line_field(pts[::4])
        return d < r * (1 + 0.35 * n)
    orch = near('Route des Vergers', 420) & (G < 175) & (slope < .35)
    L[orch] = 30   # ([2 Dec] grass under the orchards' trees (lv_orchards), not a cereal crop)
    fields = (near('Chemin de Halage', 380) | near('Quai des Lanternes', 300, .7, 1)) & (G < 80) & (slope < .2)
    L[fields & (n > -0.25)] = 40
    # the vineyards: Valley B's lower slopes, both sides of the road between the viaduct and the hamlet
    vine = near('Route des Vignes', 380, .4, .92) & (G < 720) & (slope < .6) & (G > 150)
    L[vine] = 40
    # coastal heath on the headland and the cliff tops
    # (WorldCover's shrubland draws as woods on these maps: the coast's open heath and turf is grassland — the sea stays
    #  in view from the cliff road and the headland)
    heath = (dsea < 650) & (G > 15) & ((YY < 700) | (YY > 5000))
    L[heath] = 30
    L[(dsea < 450) & (YY < 700) & (YY > -900) & (XX < 0)] = 30   # (the headland's turf round the lighthouse)
    # alpine meadow on the plateau, rock on the cliffs and in the basin
    L[(G > 860) & (n > -0.4)] = 30
    L[slope > 0.95] = 60
    basin = poly_mask(LY.BASIN)
    L[basin & (n > 0.15)] = 10
    L[basin & (n <= 0.15)] = 60
    # the Pic des Brumes' massif (5 Dec): spruce woods from the valley to the treeline (~1,050 m, wandering), alpine turf
    # and bare rock above it (the snow and the bare rock are drawn over them by height and slope: materials/graph-ground.js SNOW, profile.snow)
    pmk = poly_mask(LY.PIC_MASSIF) | ((XX > 3500) & (YY > 5200))
    L[pmk & (G > 120) & (G < 1050 + 90 * n) & ((n > -0.15) | (slope > 0.3))] = 10
    L[pmk & (G >= 1050 + 90 * n)] = 30
    # (no rock cells on the massif: its steep faces' bare rock is the ground shader's, by slope and height — rock cells
    #  here drew as a 20 m checker under the snow)
    L[pmk & (L == 60) & (G < 1050 + 90 * n)] = 10
    L[pmk & (L == 60)] = 30
    # the Landes des Brumes (7 Dec): open moor — no woods (the ground shader draws the heather over its grass)
    import moor as _MOOR
    L[poly_mask(_MOOR.POLY) & (L == 10)] = 30
    # Île de Braise (7 Dec): bare ash and lava (the ground shader's volcanic option draws them), heath in the shelf's hollows
    isl = ISL.rho(XX, YY) < 1.0
    L[isl] = 60
    L[isl & (ISL.cone_z(XX, YY) < 1) & (n > 0.05)] = 30
    # ([9 Dec] the north shore desert) bare sand and rock (the ground shader's desert option draws them); grass round the
    # oasis's pool
    wd = getattr(desert_ground, 'w', None)
    if wd is None: wd = DS.weight(XX, YY)
    L[wd > 0.45] = 60
    ro = DS._ell(XX, YY, DS.OASIS['c'], DS.OASIS['a'] * 2.1, DS.OASIS['b'] * 2.4, DS.OASIS['ang'])
    L[(ro < 1) & (wd > 0.45)] = 30
    # towns
    for poly in TOWNS.values(): L[poly_mask(poly)] = 50
    L[sea] = 80
    (cx0, cy0), a, b = LY.LAKE['c'], LY.LAKE['a'], LY.LAKE['b']
    L[np.hypot((XX - cx0) / a, (YY - cy0) / b) < 1] = 80
    return L


TOWNS = {
    'Port-Lanterne': [(330, 1150), (720, 1250), (760, 2700), (380, 2700), (250, 1500)],
    'Pommeraye': [(7950, 3550), (8650, 3600), (8650, 4000), (7950, 3950)],
    'Vignes-Hautes': [(5250, -3350), (5800, -3350), (5800, -2900), (5250, -2900)],
    'Kerbrume': LY.KERBRUME_TOWN,
    'Saint-Aubin': [(3700, 4150), (4150, 4250), (4300, 5450), (3900, 5400)],
    'Valbrume': [(4100, 6050), (4550, 6100), (4900, 6950), (4450, 7050), (4100, 6650)],
    'Les Granges': [(6300, 7900), (7350, 7950), (7350, 8250), (6300, 8200)],
}


KB_NAMES = {r_[0] for r_ in LY.KERBRUME}   # (the strict corner clearance: Kerbrume's streets only — the other towns as built)


def _near_wall(pts, r):
    """Any of pts within r of Kerbrume's ring wall."""
    W = LY.KB_WALL + LY.KB_WALL[:1]
    for px, py in pts:
        for (x0, y0), (x1, y1) in zip(W, W[1:]):
            dx, dy = x1 - x0, y1 - y0; t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy)))
            if math.hypot(px - x0 - dx * t, py - y0 - dy * t) < r: return True
    return False


def _inside(x, y, ring):
    """Point in polygon (ray casting)."""
    c = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): c = not c
    return c


def buildings(S):
    """Footprints (x, y rings) with tags: the harbour town, the orchard village, the vineyard hamlet, farms."""
    r = np.random.default_rng(77)
    out = []
    road_pts = S[:, :2]
    from scipy.spatial import cKDTree
    T = cKDTree(road_pts)

    def rect(cx, cy, w, h, ang):
        c, s = math.cos(ang), math.sin(ang)
        return [(cx + c * dx - s * dy, cy + s * dx + c * dy) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]

    def along(road_name, f0, f1, side, off, gap, depth, kind, levels, start=0):
        # (a road by name, or — 'kb:<name>', a list of points — a line with no road: Kerbrume's rows along the walls' insides)
        rd = [r_ for r_ in LY.ROADS if r_[0] == road_name][0] if isinstance(road_name, str) else ('kb:inner', 'residential', '', [(x, y, 0) for x, y in road_name], [])
        _, _, _, P, SPN, s = LY.sample_road(rd)
        # ([cdb polish 2, 12 Dec] none beside a bridge or a tunnel: Saint-Aubin's houses stood in the gorge under its bridge,
        #  their drives run up to the deck as tall "piers" — dropped after their draws, so the sequence goes on as before)
        on_span = lambda i: any(a - 4 <= i <= b + 4 for a, b, k_, _n in SPN if k_ in ('bridge', 'tunnel'))
        L = s[-1]; t = f0 * L
        while t < f1 * L:
            i = min(len(P) - 2, next(k for k, v in enumerate(s) if v >= t))
            x, y, _ = P[i]; dx, dy = P[i + 1][0] - x, P[i + 1][1] - y; l = math.hypot(dx, dy) or 1
            ang = math.atan2(dy, dx)
            nx, ny = -dy / l * side, dx / l * side
            w = r.uniform(*gap)
            cx, cy = x + nx * (off + depth / 2), y + ny * (off + depth / 2)
            dmin, _ = T.query((cx, cy))
            ring = rect(cx, cy, w - 1.2, depth * r.uniform(.85, 1.1), ang)
            # ([5 Dec, Kerbrume QC] each corner and edge middle clear of every way's edge by 2 m (the graph resamples corners) — the centre's distance
            #  alone let a house at a corner of the old town's lane stand on its kerb)
            probe = ring + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(ring, ring[1:] + ring[:1])]
            dd, ii = T.query(probe)
            clear = min(d - S[i, 3] for d, i in zip(dd, ii))
            if _near_wall(probe, 2.0): t += w; continue   # (off Kerbrume's ramparts)
            if dmin > off - 1 and (clear > 2.0 or (isinstance(road_name, str) and road_name not in KB_NAMES)) and not any(_inside(cx, cy, k) for k in LY.KB_KEEP):
                lv_ = str(r.choice(levels))   # (drawn either way: the shared sequence after a dropped house goes on unchanged)
                if not on_span(i): out.append({'ring': ring, 'tags': {'building': kind, 'building:levels': lv_}})
            t += w
    # Port-Lanterne: the quay's row of houses (sea on the other side), Rue Haute both sides, the market hall
    # ([10 Dec, variety] the quay and Rue Haute as terraces, shoulder to shoulder with stepped fronts and roofs — a seaside
    #  town's rows, not detached houses 1.2 m apart: kerbrume_rows.Rows on its own random sequence. The old detached rows
    #  are still drawn and dropped, so the shared sequence goes on exactly as before for the villages after them)
    _n0 = len(out)
    along('Quai des Lanternes', 0.12, 0.58, -1, 9, (8, 11), 11, 'house', [2, 3, 3])
    along('Rue Haute', 0.08, 0.9, 1, 7.5, (9, 14), 10, 'house', [2, 3])
    del out[_n0:]
    from kerbrume_rows import Rows as _Rows
    PL = _Rows(LY, np.random.default_rng(7708), _near_wall, _inside)
    PL.row('Quai des Lanternes', 0.12, 0.58, -1, (5.5, 8.5), (10, 12), [2, 3, 3, 4], off=9.0)
    PL.row('Rue Haute', 0.08, 0.9, 1, (6, 9), (9, 11), [2, 3, 3], off=7.5)
    out += PL.out
    out.append({'ring': rect(560, 2080, 34, 18, math.radians(85)), 'tags': {'building': 'retail', 'name': 'Halle aux Poissons', 'building:levels': '1'}})
    out.append({'ring': rect(700, 1700, 26, 12, math.radians(80)), 'tags': {'building': 'church', 'name': 'Notre-Dame-des-Flots', 'building:levels': '3'}})
    # Pommeraye: both sides of the orchard road through the village
    along('Route des Vergers', 0.7, 0.86, 1, 8, (10, 16), 11, 'house', [2, 2, 3])
    along('Route des Vergers', 0.72, 0.84, -1, 8, (11, 18), 11, 'house', [2, 3])
    out.append({'ring': rect(8250, 3860, 24, 11, math.radians(20)), 'tags': {'building': 'church', 'name': 'Saint-Fiacre', 'building:levels': '3'}})
    # Vignes-Hautes: the hamlet round the winery
    along('Route des Vignes', 0.725, 0.79, 1, 8, (9, 15), 12, 'house', [2, 2])
    along('Route des Vignes', 0.725, 0.79, -1, 9, (10, 16), 12, 'house', [1, 2])
    out.append({'ring': rect(5560, -3010, 30, 16, math.radians(-15)), 'tags': {'building': 'industrial', 'name': 'Cave des Brumes', 'building:levels': '2'}})
    # ([7 Dec, pass 2] route B) the gorge's water mill by la Brumette, and a stone hut by the tarn
    # (the mill itself is drawn by gorge.js: an OSM barn here was hidden)
    # Port-Braise (7 Dec): a few dark-stone houses round the viaduct's foot on Île de Braise; its church, white
    out.append({'ring': rect(ISL.CHURCH[0], ISL.CHURCH[1], 24, 11, math.radians(32)), 'tags': {'building': 'church', 'name': 'Notre-Dame-de-Braise', 'building:levels': '3'}})
    along('Route de Braise (nord)', 0.84, 0.97, 1, 8, (9, 14), 10, 'house', [1, 2, 2])
    along('Route de Braise (est)', 0.02, 0.12, 1, 8, (9, 14), 10, 'house', [1, 2])
    # Kerbrume (5 Dec; terraces 7 Dec — tools/longvalley/kerbrume_rows.py, user: "houses are sunk below road level",
    # "corners are sharp with disconnected pieces"): the corner houses at every junction and bend first, then the rows
    # shoulder to shoulder, fronts on the sidewalks' back edges — the boulevard's terraces (three and four storeys), the
    # faubourg, the old town's lanes, the Côte and Rue Basse, the south quay's row facing the river, Rue des Halles
    # (the heroes stand at the square, the gate and the mill: tools/longvalley/placements/town.py)
    from kerbrume_rows import Rows
    KR = Rows(LY, np.random.default_rng(7707), _near_wall, _inside)
    KR.corners()
    KR.row('Boulevard de la Brume', 0.31, 0.97, 1, (6.5, 9.5), (11, 13), [3, 4, 4])
    KR.row('Boulevard de la Brume', 0.36, 0.97, -1, (6.5, 9.5), (10, 12), [3, 3, 4])   # (the esplanade and the chapel: KB_KEEP)
    KR.row('Rue du Faubourg', 0.55, 0.95, 1, (6, 9), (10, 12), [2, 3, 3])
    KR.row('Rue du Faubourg', 0.55, 0.95, -1, (6, 9), (10, 12), [2, 3, 3])
    KR.row('Côte de la Ville-Close', 0.2, 0.97, 1, (5, 7.5), (9, 11), [2, 3, 3])
    KR.row('Côte de la Ville-Close', 0.2, 0.97, -1, (5, 7.5), (9, 11), [2, 3, 3])
    # (the lane round the square: its left is the square on three sides; houses on its outer side, the gable row and
    #  the church heroes where they stand)
    KR.row('Rue des Remparts', 0.0, 0.16, 1, (5, 7.5), (8.5, 10), [2, 3, 3])
    KR.row('Rue des Remparts', 0.76, 1.0, 1, (5, 7.5), (8.5, 10), [2, 3, 3])
    KR.row('Rue des Remparts', 0.0, 1.0, -1, (5, 7.5), (8.5, 10), [2, 3, 3])
    # the old town's back rows, their backs to the ramparts (the wall's line: placements/town.py)
    KR.row([(1262, 2410), (1500, 2414), (1745, 2411)], 0.0, 1.0, -1, (5.5, 8), (9, 10.5), [2, 3, 3], off=1.0)
    KR.row([(1238, 2220), (1450, 2198), (1600, 2186), (1700, 2176)], 0.0, 1.0, 1, (5.5, 8), (9, 10.5), [2, 3], off=1.0)
    KR.row([(1228, 2236), (1222, 2398)], 0.0, 1.0, -1, (5.5, 8), (9, 10.5), [2, 3], off=1.0)
    KR.row([(1778, 2255), (1775, 2398)], 0.0, 1.0, 1, (5.5, 8), (9, 10.5), [2, 3], off=1.0)
    for f0, f1 in ((0.0, 0.26), (0.38, 0.62)):   # (the north gate in the wall between)
        KR.row('Rue Basse', f0, f1, 1, (5, 7.5), (9, 11), [2, 3, 3])
        KR.row('Rue Basse', f0, f1, -1, (5, 7.5), (9, 11), [2, 3, 3])
    KR.row('Rue Basse', 0.62, 1.0, 1, (6, 8.5), (9, 11), [2, 3])   # (its foot down to the south quay)
    KR.row('Rue Basse', 0.62, 1.0, -1, (6, 8.5), (9, 11), [2, 3])
    KR.row('Quai de la Brume', 0.0, 1.0, 1, (6.5, 9), (10, 12), [3, 4])
    KR.row('Rue des Halles', 0.1, 0.97, 1, (6, 9), (10, 12), [2, 3, 3])
    KR.row('Rue des Halles', 0.05, 0.97, -1, (6, 9), (10, 12), [2, 3, 3])
    out += KR.out
    # (the rows draw on their own random sequence; the shared one goes on from where the old detached rows left it — its
    #  state then, as of 6 Dec — so the villages and farms after them come out exactly as before)
    r.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': 222901748438104752080497601852839028940, 'inc': 336983293413220778415499640756163231851},
                             'has_uint32': 1, 'uinteger': 717710299}
    # the Pic des Brumes' villages (5 Dec): Saint-Aubin's stone houses either side of the valley road, Valbrume's and Les
    # Granges' chalets (profile buildingStyles: the Oisans style near them), a few barns
    along('Route de la Brume', 0.45, 0.63, 1, 7.5, (9, 14), 11, 'house', [2, 2, 3])
    along('Route de la Brume', 0.47, 0.62, -1, 7.5, (10, 15), 11, 'house', [2, 3])
    along('Route de la Brume', 0.84, 0.99, 1, 8, (11, 17), 12, 'house', [2, 3])
    along('Route de la Brume', 0.86, 0.99, -1, 8, (12, 18), 12, 'house', [2, 2])
    along('Route des Granges', 0.2, 0.55, 1, 9, (14, 24), 13, 'house', [2, 2, 3])
    along('Route des Granges', 0.24, 0.5, -1, 9, (15, 26), 13, 'house', [2])
    for (fx, fy) in [(3500, 4900), (4700, 5700), (5000, 6400), (6900, 8350), (7300, 7800)]:
        a = r.uniform(0, math.pi)
        dmin, _ = T.query((fx, fy))
        if dmin < 25: continue
        out.append({'ring': rect(fx, fy, 22, 13, a), 'tags': {'building': 'barn', 'building:levels': '1'}})
    # farms in Valley A and B: a farmhouse and a barn, 50–120 m off the road
    for (fx, fy) in [(2900, 3420), (4900, 3400), (5400, 2950), (6850, 3150), (7400, 4200), (1400, 3200), (9050, -2500), (7800, -3250), (4600, -2850), (3000, -2900), (1300, -2150)]:
        a = r.uniform(0, math.pi)
        dmin, _ = T.query((fx, fy))
        if dmin < 25: continue
        out.append({'ring': rect(fx, fy, 14, 10, a), 'tags': {'building': 'farmhouse', 'building:levels': '2'}})
        out.append({'ring': rect(fx + 26 * math.cos(a + .6), fy + 26 * math.sin(a + .6), 22, 13, a + 1.57), 'tags': {'building': 'barn', 'building:levels': '1'}})
    # ([10 Dec, variety] user: "Adding small houses or little buildings that dot the countryside"; "Breton farmsteads") the
    #  long empty stretches the variety audit measured (Project doc claude/long-valley-variety-plan.md): a farmstead — a
    #  longère-like farmhouse and its barn at an angle across a yard (the barn brings the herds: graph-city _animals) — and
    #  cottages, one or two storeys, now and then by the road. Their own random sequence: everything before is unchanged.
    rf = np.random.default_rng(1012)

    def spot(name, f, side, off):
        rd = [r_ for r_ in LY.ROADS if r_[0] == name]
        if not rd: return None
        _, _, _, P, _, s_ = LY.sample_road(rd[0])
        t = f * s_[-1]; i = min(len(P) - 2, next(k for k, v in enumerate(s_) if v >= t))
        x, y, _ = P[i]; dx, dy = P[i + 1][0] - x, P[i + 1][1] - y; l = math.hypot(dx, dy) or 1
        return x - dy / l * side * off, y + dx / l * side * off, math.atan2(dy, dx)

    def free(ring, m):
        dd, ii = T.query(ring + [(sum(p[0] for p in ring) / 4, sum(p[1] for p in ring) / 4)])
        return min(d - S[i, 3] for d, i in zip(dd, ii)) > m

    FARMSTEADS = [('Chemin du Moulin', .18, 1), ('Chemin du Moulin', .64, -1), ('Corniche', .52, -1), ('Corniche', .82, 1),
                  ('Route de la Brume', .28, 1), ('Route des Vignes', .97, 1), ('Route de la Forêt', .14, -1),
                  ('Boucle de la Lande (nord)', .22, -1), ('Route des Gorges', .36, 1), ('Route des Vergers', .62, -1),
                  ('Combe de Fer', .12, 1), ('Pavé des Moulins', .72, 1)]
    for name, f, side in FARMSTEADS:
        sp = spot(name, f, side, rf.uniform(70, 105))
        if not sp: continue
        fx, fy, a = sp
        house = rect(fx, fy, rf.uniform(15, 21), rf.uniform(7.5, 9), a + rf.uniform(-.15, .15))
        bx, by = fx + math.cos(a + 1.2 * side) * 24, fy + math.sin(a + 1.2 * side) * 24
        barn = rect(bx, by, rf.uniform(18, 24), rf.uniform(10, 13), a + 1.57 + rf.uniform(-.1, .1))
        if free(house, 8): out.append({'ring': house, 'tags': {'building': 'farmhouse', 'building:levels': str(rf.choice([1, 2, 2]))}})
        if free(barn, 8): out.append({'ring': barn, 'tags': {'building': 'barn', 'building:levels': '1'}})
    COTTAGE_ROADS = [('Chemin du Moulin', 0, 1), ('Corniche', 0, 1), ('Route de la Brume', 0, .42), ('Route de la Forêt', 0, 1),
                     ('Route des Vignes', .84, 1), ('Route des Gorges', 0, .8), ('Boucle de la Lande (ouest)', 0, 1),
                     ('Boucle de la Lande (est)', 0, 1), ('Route des Vergers', 0, 1), ('Pavé des Moulins', 0, 1), ('Combe de Fer', 0, .35)]
    for name, f0, f1 in COTTAGE_ROADS:
        rd = [r_ for r_ in LY.ROADS if r_[0] == name]
        if not rd: continue
        L_ = LY.sample_road(rd[0])[5][-1]
        t = f0 * L_ + rf.uniform(150, 450)
        while t < f1 * L_ - 100:
            side = 1 if rf.random() < .5 else -1
            sp = spot(name, t / L_, side, rf.uniform(18, 40))
            if sp:
                cx, cy, a = sp
                n = 1 if rf.random() < .7 else 2   # (now and then a pair: a cottage and its neighbour)
                for k in range(n):
                    ox, oy = math.cos(a) * k * 16, math.sin(a) * k * 16
                    ring = rect(cx + ox, cy + oy, rf.uniform(8.5, 12), rf.uniform(6.5, 8), a + rf.uniform(-.12, .12))
                    if free(ring, 6): out.append({'ring': ring, 'tags': {'building': 'house', 'building:levels': str(rf.choice([1, 1, 2, 2]))}})
            t += rf.uniform(550, 950)
    # the lighthouse keeper's house is a hero (Wave 1), not a footprint
    return out


# ------------------------------------------------------------------ writers
def write_osm(S_all, blds, pools, chan, L_unused=None):
    """One OSM tile covering the whole box (t_<s>_<w>_0.osm): every road (shared junction nodes), the river and canal
    as waterways, the lake as natural=water, the towns as landuse=residential, the buildings."""
    folder = os.path.join(CACHE, 'osm-longvalley')
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder): os.remove(os.path.join(folder, f))
    cfg = json.load(open(os.path.join(ROOT, 'tools', 'city', 'longvalley.json')))
    dx, dy = cfg['osmTile']; w0, s0 = cfg['osmOrigin']
    nodes, ways = {}, []
    key = {}

    def node(x, y):
        k = (round(x * 2), round(y * 2))
        if k not in key:
            key[k] = len(key) + 1
            nodes[key[k]] = to_ll(x, y)
        return key[k]

    wid = [0]

    def way(pts, tags, closed=False):
        ids = [node(x, y) for x, y in pts]
        if closed: ids.append(ids[0])
        wid[0] += 1
        ways.append((wid[0], ids, tags))

    for road in LY.ROADS:
        name, kind, surf, P, spans, s = LY.sample_road(road)
        _, _, _, pts, _ = road
        # keep every other sample, plus the control points (the junctions) and the span ends
        _, idx = LY.catmull(pts, 5.0)
        keep = set(range(0, len(P), 2)) | set(idx) | {len(P) - 1}
        cuts = sorted({0, len(P) - 1} | {a for a, b, _, _ in spans} | {b for a, b, _, _ in spans})
        # (LY.WAY_SPLITS, 7 Dec: a road's tail under its own name, so the graph keeps a junction there — a U-turn point)
        sp_at = sp_name = None
        if name in LY.WAY_SPLITS:
            (qx, qy), sp_name = LY.WAY_SPLITS[name]
            sp_at = min(range(1, len(P) - 1), key=lambda i: math.hypot(P[i][0] - qx, P[i][1] - qy))
            cuts = sorted(set(cuts) | {sp_at})
        keep |= set(cuts)
        for a, b in zip(cuts, cuts[1:]):
            seg = [P[i] for i in range(a, b + 1) if i in keep]
            span = next((sp for sp in spans if sp[0] == a and sp[1] == b), None)
            tags = {'highway': kind, 'name': sp_name if sp_at is not None and a >= sp_at else name, 'surface': surf}
            if span and span[2] == 'bridge': tags.update({'bridge': 'yes', 'layer': '1', 'bridge:name': span[3]})
            if span and span[2] == 'tunnel': tags.update({'tunnel': 'yes', 'layer': '-1', 'tunnel:name': span[3]})
            if tags['name'] in ('Chemin de Halage', 'Quai du Bassin'): tags['bicycle'] = 'designated'
            tags.update(LY.EXTRA_TAGS.get(name, {}))   # (Kerbrume's lanes: service ways a bike rides)
            way([(p[0], p[1]) for p in seg], tags)
    # the waters (lines and areas; the land cover draws them, the pools carry their levels)
    way([(x, y) for x, y in LY.RIVER], {'waterway': 'river', 'name': 'la Brume'})
    way(chan[::3], {'waterway': 'canal', 'name': 'Canal des Lanternes'})
    (cx0, cy0), a, b = LY.LAKE['c'], LY.LAKE['a'], LY.LAKE['b']
    way([(cx0 + a * math.cos(t), cy0 + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)], {'natural': 'water', 'name': LY.LAKE['name']}, closed=True)
    for nm, poly in TOWNS.items():
        way(poly, {'landuse': 'residential', 'name': nm}, closed=True)
    for bl in blds:
        way(bl['ring'], bl['tags'], closed=True)
    # the box's one tile (named as build_pgh.py fetches: t_<s>_<w>_<depth>.osm on the config's tile grid)
    lats = [v[0] for v in nodes.values()]; lons = [v[1] for v in nodes.values()]
    files = []
    s_lo = s0 + math.floor((min(lats) - 0.2 - s0) / dy) * dy; w_lo = w0 + math.floor((min(lons) - 0.2 - w0) / dx) * dx
    # every tile of the grid over the box carries the same content (the readers dedupe by id)
    tiles = []
    y = s_lo
    while y < max(lats) + 0.2:
        x = w_lo
        while x < max(lons) + 0.2:
            tiles.append((round(y, 4), round(x, 4))); x += dx
        y += dy
    body = ['<?xml version="1.0" encoding="UTF-8"?>', '<osm version="0.6" generator="tools/longvalley/world.py">']
    for i, (la, lo) in nodes.items(): body.append(f' <node id="{i}" lat="{la:.7f}" lon="{lo:.7f}" version="1"/>')
    for i, ids, tags in ways:
        body.append(f' <way id="{i}" version="1">')
        body += [f'  <nd ref="{n}"/>' for n in ids]
        body += [f'  <tag k="{k}" v="{str(v).replace(chr(34), "&quot;").replace("&", "&amp;")}"/>' for k, v in tags.items()]
        body.append(' </way>')
    body.append('</osm>')
    text = '\n'.join(body)
    # only the tiles holding nodes get the content; the rest an empty map (so the fetcher never goes online)
    occupied = set()
    for la, lo in nodes.values(): occupied.add((round(s0 + math.floor((la - s0) / dy) * dy, 4), round(w0 + math.floor((lo - w0) / dx) * dx, 4)))
    empty = '<?xml version="1.0" encoding="UTF-8"?>\n<osm version="0.6" generator="tools/longvalley/world.py">\n<!-- (no data: the sea or the fictional valley\'s empty hills) -->\n</osm>\n'
    first = True
    for (s_, w_) in tiles:
        path = os.path.join(folder, f't_{s_:.4f}_{w_:.4f}_0.osm')
        if first and (s_, w_) in occupied or (s_, w_) == min(occupied):
            open(path, 'w').write(text); first = False
        else:
            open(path, 'w').write(empty + ' ' * 220)   # (build_pgh.py takes a cached tile over 200 bytes)
    print(f'  OSM: {len(nodes)} nodes, {len(ways)} ways over {len(tiles)} tiles → {folder}')


def write_far(G, sea, cell=100.0):
    """([cdb polish 2, 12 Dec] review item 43, "the Pic's mountains a blurred smear from a distance") the map's own land past the
    streamed tiles (2.4 km): routes/cities/longvalley-far.json for js/world/toolbox/landscape/far-terrain.js (profile.farTerrain)
    — a square grid of `cell` m over the box, its heights from the sculpted field (the mean of each cell's 10 m samples, the
    peaks kept: the max blended in), the open sea under `seaCut` (its triangles not drawn: the sea plane and the horizon
    ring's line show there), the snow line the Pic's (profile.snow), so its massif stands on the skyline as it is."""
    k = int(round(cell / CELL)); ny, nx = (NY // k), (NX // k)
    Gs = G[:ny * k, :nx * k].reshape(ny, k, nx, k)
    H = .35 * Gs.mean(axis=(1, 3)) + .65 * Gs.max(axis=(1, 3))   # (the ridges and peaks kept sharp)
    S_ = sea[:ny * k, :nx * k].reshape(ny, k, nx, k).mean(axis=(1, 3)) > .5
    H = np.where(S_, -5.0, np.maximum(H, 1.0))
    n = max(nx, ny) + 1   # (square; its centre at (n − 1) / 2, as far-terrain.js lays the vertices)
    px, py = (n - nx) // 2, (n - ny) // 2
    Hq = np.pad(H, ((py, n - ny - py), (px, n - nx - px)), mode='edge')
    # (the box's edge: the land eased down under the sea's cut over its outer 1 km — from afar the grid had ended in a hard
    #  flat line, a pale plate on the skyline; the horizon ring's ranges stand beyond)
    jj, ii = np.mgrid[0:n, 0:n]
    d_edge = np.minimum.reduce([jj - py, (py + ny - 1) - jj, ii - px, (px + nx - 1) - ii]) * cell
    fade = np.clip(d_edge / 1000.0, 0, 1); fade = fade * fade * (3 - 2 * fade)   # (1 km: the Pic stands 1.3 km in)
    Hq = np.where(Hq > 0, Hq * fade + (-5.0) * (1 - fade), Hq)
    # rows north → south; the centre of the square in map metres
    c = (n - 1) / 2
    cx = X0 + ((c - px) * k + (k - 1) / 2) * CELL
    cy = Y0 + ((c - py) * k + (k - 1) / 2) * CELL
    clat, clon = to_ll(cx, cy)
    base = float(np.floor(Hq.min()))
    q = np.clip(np.round(Hq[::-1] - base), 0, 32767).astype('<i2')
    snow = json.load(open(os.path.join(ROOT, 'tools', 'city', 'longvalley.json'))).get('snow') or {}
    out = {'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/longvalley/world.py write_far: Côte des Brumes\' land past the streamed tiles (fictional)',
           'attribution': 'Côte des Brumes is fictional (tools/longvalley)', 'center': [round(clat, 6), round(clon, 6)], 'n': int(n), 'cellM': cell, 'base': base,
           'seaCut': 0.5, 'snow': [snow.get('lineM', 1000), snow.get('fullM', 1140)], 'h': base64.b64encode(q.tobytes()).decode()}
    path = os.path.join(ROOT, 'routes', 'cities', 'longvalley-far.json')
    json.dump(out, open(path, 'w'), separators=(',', ':'))
    print(f'  far terrain: {n}×{n} at {cell:.0f} m → routes/cities/longvalley-far.json ({os.path.getsize(path) / 1024:.0f} KB)')


def write_dem(G):
    """The height field as terrarium z14 tiles (and z13/z12 for any tool that falls back to a coarser zoom)."""
    from citylib.geo import global_px
    s_, w_ = to_ll(X0, Y0 - 1500); n_, e_ = to_ll(X1, Y1 + 1500)   # ([9 Dec] a margin: the desert's corridors reach past the box's north edge)
    count = 0
    for z in (14, 13, 12):
        x0, y1p = global_px(s_, w_, z); x1, y0p = global_px(n_, e_, z)
        for tx in range(int(x0 // 256), int(x1 // 256) + 1):
            for ty in range(int(y0p // 256), int(y1p // 256) + 1):
                px = (tx * 256 + np.arange(256) + 0.5)
                py = (ty * 256 + np.arange(256) + 0.5)
                n = 2 ** z * 256
                lon = px / n * 360 - 180
                lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * py / n))))
                LO, LA = np.meshgrid(lon, lat)
                X, Y = to_xy(LA, LO)
                fi, fj = (X - X0) / CELL, (Y - Y0) / CELL
                h = ndimage.map_coordinates(G, [fj, fi], order=1, mode='nearest')
                outside = (fi < 0) | (fi > NX - 1) | (fj < 0) | (fj > NY - 1)
                h = np.where(outside & (X < 3000), -40.0, h)
                v = h + 32768.0
                r_ = np.floor(v / 256); g_ = np.floor(v - r_ * 256); b_ = np.floor((v - np.floor(v)) * 256)
                img = np.stack([r_, g_, b_], -1).clip(0, 255).astype(np.uint8)
                Image.fromarray(img, 'RGB').save(os.path.join(CACHE, f'dem-{z}-{tx}-{ty}.png'))
                count += 1
    print(f'  DEM: {count} terrarium tiles (z14, z13, z12) → {CACHE}')


def write_worldcover(Lc):
    """The land cover as the one WorldCover tile the window lies in (N42W006): a tiled, deflated 36000² GeoTIFF that is
    zero (no data) except over the box."""
    import tifffile
    folder = os.path.join(CACHE, 'worldcover'); os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, 'ESA_WorldCover_10m_2021_v200_N42W006_Map.tif')
    top, left, RES = 45.0, -6.0, 1 / 12000
    T = 1024
    nt = (36000 + T - 1) // T
    s_, w_ = to_ll(X0, Y0); n_, e_ = to_ll(X1, Y1)
    r0, r1 = int((top - n_) / RES), int((top - s_) / RES) + 1
    c0, c1 = int((w_ - left) / RES), int((e_ - left) / RES) + 1

    def tiles():
        for bj in range(nt):
            for bi in range(nt):
                y0, x0 = bj * T, bi * T
                if y0 + T < r0 or y0 > r1 or x0 + T < c0 or x0 > c1:
                    yield np.zeros((T, T), np.uint8); continue
                rows = y0 + np.arange(T); cols = x0 + np.arange(T)
                lat = top - (rows + 0.5) * RES; lon = left + (cols + 0.5) * RES
                LO, LA = np.meshgrid(lon, lat)
                X, Y = to_xy(LA, LO)
                i = np.round((X - X0) / CELL).astype(int); j = np.round((Y - Y0) / CELL).astype(int)
                ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
                out = np.zeros((T, T), np.uint8)
                out[ok] = Lc[j[ok], i[ok]]
                yield out
    tifffile.imwrite(path, tiles(), shape=(36000, 36000), dtype=np.uint8, tile=(T, T), compression='zlib')
    print(f'  WorldCover: {path} ({os.path.getsize(path) / 1e6:.1f} MB)')


def build_grid():
    H, n2, sea, dsea, S, decks, tunnels, droad = landforms()
    G = roads(H, S, decks, tunnels)
    G = np.where(sea, np.minimum(G, H), G)
    G = gorges(G, n2)
    G, pools, chan = waters(G, sea)
    build_grid.free = smoothstep(30, 140, roads.d_onroad) * (~sea) * (np.hypot((XX - LY.LAKE['c'][0]) / LY.LAKE['a'], (YY - LY.LAKE['c'][1]) / LY.LAKE['b']) > 1.5)
    build_grid.free *= 1 - getattr(desert_ground, 'w', 0)   # ([9 Dec] the desert keeps its dunes' crests and slip faces)
    build_grid.free *= ISL.rho(XX, YY) > 1.15   # (Île de Braise keeps its drawn cone and crater: Blender's smoothing would round them off)
    _pb = [r_ for r_ in LY.ROUTE_B_ROADS if r_[0] == 'Pont des Gorges'][0][3]
    _pm = ((_pb[0][0] + _pb[-1][0]) / 2, (_pb[0][1] + _pb[-1][1]) / 2)
    build_grid.free *= np.hypot(XX - _pm[0], YY - _pm[1]) > 70   # (the stream's pool under the Pont des Gorges: not smoothed shut)
    import moor as _MR2
    for (bx, by), ba, bb, _a in _MR2.BOG: build_grid.free *= np.hypot(XX - bx, YY - by) > ba + 30   # (the bog's pools, the hot spring: kept)
    build_grid.free *= np.hypot(XX - ISL.SPRING['c'][0], YY - ISL.SPRING['c'][1]) > 50
    build_grid.relief = build_grid.free * smoothstep(500, 1400, dsea) * smoothstep(120, 300, roads.d_onroad)   # (the swells inland only: the coast stays open to the sea)
    return G, sea, dsea, S, pools, chan


def main():
    os.makedirs(OUT, exist_ok=True)
    if '--from-blend' in sys.argv:
        z = np.load(os.path.join(OUT, 'terrain-sculpted.npz'))
        G = z['G'].astype(np.float64)
        S, _, _ = road_samples()
        sea = sea_mask(); dsea = ndimage.distance_transform_edt(~sea) * CELL
        _, pools, chan = waters(G.copy(), sea)
    else:
        G, sea, dsea, S, pools, chan = build_grid()
    free = getattr(build_grid, 'free', None)
    np.savez_compressed(os.path.join(OUT, 'terrain.npz'), G=G.astype(np.float32), x0=X0, y0=Y0, cell=CELL,
                        free=(free if free is not None else np.zeros_like(G)).astype(np.float32),
                        relief=getattr(build_grid, 'relief', np.zeros_like(G)).astype(np.float32))
    print(f'  terrain: {NX} × {NY} cells of {CELL:.0f} m, {G.min():.0f}…{G.max():.0f} m')
    if '--grid-only' in sys.argv: return
    Lc = landcover(G, sea, dsea, S)
    blds = buildings(S)
    json.dump({'pools': pools}, open(os.path.join(OUT, 'pools.json'), 'w'), indent=1)
    # the map's config carries the pools (the lake: its level and box) — the build reads them from there
    cp = os.path.join(ROOT, 'tools', 'city', 'longvalley.json')
    cfg = json.load(open(cp)); cfg['pools'] = pools
    json.dump(cfg, open(cp, 'w'), indent=1, ensure_ascii=False); open(cp, 'a').write('\n')
    write_osm(S, blds, pools, chan)
    write_dem(G)
    write_far(G, sea)
    write_worldcover(Lc)
    # a preview of the ground (hillshade + land cover) for the review
    gy, gx = np.gradient(G, CELL)
    shade = np.clip(0.6 + 0.5 * (-gx * 0.7 + gy * 0.7) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    pal = {80: (60, 110, 150), 10: (60, 100, 60), 20: (150, 140, 90), 30: (140, 170, 100), 40: (200, 180, 110), 50: (190, 120, 110), 60: (170, 160, 150)}
    rgb = np.zeros((NY, NX, 3))
    for c, col in pal.items(): rgb[Lc == c] = col
    img = (rgb * shade[..., None]).clip(0, 255).astype(np.uint8)[::-1]
    Image.fromarray(img).resize((NX // 2, NY // 2)).save(os.path.join(OUT, 'preview.png'))
    print(f'  pools: {len(pools)}; buildings: {len(blds)}; preview → {OUT}/preview.png')


if __name__ == '__main__':
    main()
