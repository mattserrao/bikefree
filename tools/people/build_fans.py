"""The spectators' bodies: MakeHuman's man, woman and a stout man (CC0; tools/people/mh_body.py) stood in the pose the fans' shader bends (js/engine/fans.js), cut into the pieces it
moves, thinned to two levels and written to js/engine/fan-bodies-data.js. [riders and fans, 1 Jan 2027] (owner: spectators "do not look good at all"; a review of our own: built in code
from tubes and balls, big round heads, sausage arms. Chose soft realism from a CC0 base.)

    python3 tools/people/build_fans.py            (pip install bpy numpy)

The shader has no skin weights: it turns an arm about the shoulder and the elbow, a leg about hip, knee and ankle, the head about the neck, each by a rule of the corner's height. So
the body is six pieces that overlap where they meet, as the tubes did: the trunk (its arm and leg holes closed, and drawn in a little under the limbs), two arms with the shoulder's
cap, two legs up to the waist, the head with the top of the neck. Clothes are the skin itself, eased and stood off a little, cut along the hems: every corner has a place as skin and a
place as cloth, and a zone; fans.js dresses a body by saying what each zone wears. Where cloth meets skin a narrow band joins the two places (no width where both are the same).

Axes here: X the figure's right, Y forward, Z up (metres); written as three.js (x = −X, y = Z, z = Y), as the rider's model.
"""
import math
import bpy, bmesh, numpy as np, json, base64, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mh_body import Body, aim, pinned, blend, at, PARTS, unit

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'js', 'engine', 'fan-bodies-data.js')
# the pose the shader expects (js/engine/fans.js POSE), y up there = Z here
AX, SH_Z, EL_Z, WR_Z, LEG_X, HIP_Z, KNEE_Z, ANK_Z = .190, 1.405, 1.105, .843, .098, .90, .485, .075
HEAD_K = 1.17                      # the head a little larger than life, as the figures' always were (they were a third larger)
ARM_TOP, LEG_TOP, HEAD_LOW = 1.318, 0.884, 1.470      # (the head's: under the chin. At 1.575 it went through the jaw, and every face was a mask on a neck)      # where the arm's, the leg's and the head's piece are cut off
HEM = {'sleeve': 1.215, 'wrist': .856, 'waist': .885, 'knee': .53, 'ankle': .105}
ZONES = ['head', 'neck', 'torso', 'armUp', 'armLow', 'hand', 'hip', 'legLow', 'foot', 'eyeW', 'eyeD', 'hairTop', 'hairSide']
# (nobody gaunt: an easy weight on each, so that a shirt has something to hang from)
SOFT = {'x-cheek-full': .4, 'x-young': .4, 'x-jaw-soft': .4, 'x-lips-full': .3}      # (MakeHuman's detail targets, as the rider has them: tools/people/mh/extract.py)
SHAPES = {'man': {'male-young': 1, 'male-avg-max': .34, 'male-max-avg': .18, **SOFT}, 'woman': {'female-young': 1, 'female-avg-max': .22, **SOFT, 'x-oval': .4}, 'stout': {'male-young': .55, 'male-old': .45, 'male-avg-max': 1.0, 'male-min-avg': .3, **SOFT}}
LEVELS = {'near': {'trunk': 1300, 'head': 1900, 'arm': 600, 'leg': 420}, 'light': {'trunk': 96, 'head': 150, 'arm': 36, 'leg': 34}}
X = np.array([1., 0, 0])
S01 = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


EYE = [None]      # (where the first body's eyes come to stand: the others' heads are set so theirs stand there too, for the shader paints every face by one set of numbers)


def standing(shape):
    """The body in the shader's resting pose: legs straight under the hips, arms straight down, the head its size. → Body, corners."""
    B = Body(shape); j = B.j; B.scale((HIP_Z - ANK_Z) / (np.linalg.norm(j['hipR'] - j['kneeR']) + np.linalg.norm(j['kneeR'] - j['ankleR']))); j = B.j; M = {}
    hips = (j['hipL'] + j['hipR']) / 2; lift = np.array([0, 0, HIP_Z]) - hips; sh = (j['shL'] + j['shR']) / 2
    kz = (SH_Z - HIP_Z) / (sh[2] - hips[2]); kx = AX / abs(j['shR'][0])      # the trunk: as long as the shader's, its shoulders as wide
    Mp = np.eye(4); Mp[:3, 3] = lift; Mt = np.diag([kx, 1, kz, 1.]); Mt[:3, 3] = np.array([0, 0, HIP_Z]) - Mt[:3, :3] @ hips
    M['pelvis'] = Mp; M['sp5'] = blend(Mp, Mt, .5)
    for p in ('sp4', 'sp3', 'sp2', 'sp1'): M[p] = Mt
    for s in 'LR':
        e = 1 if s == 'R' else -1; hip, knee, ank = np.array([e * LEG_X, 0, HIP_Z]), np.array([e * LEG_X, 0, KNEE_Z]), np.array([e * LEG_X, 0, ANK_Z])
        M['thigh' + s] = aim(j['hip' + s], j['knee' + s], X, hip, knee, X, wide=1.0); M['shin' + s] = aim(j['knee' + s], j['ankle' + s], X, knee, ank, X, wide=1.0)
        foot = M['shin' + s].copy(); foot[:3, :3] = np.eye(3); M['foot' + s] = pinned(foot, j['ankle' + s], ank)      # (the foot flat on the ground, as it stood)
        S, E, W = np.array([e * AX, 0, SH_Z]), np.array([e * AX, 0, EL_Z]), np.array([e * AX, 0, WR_Z]); n0 = np.cross(j['elb' + s] - j['sh' + s], j['wr' + s] - j['elb' + s])
        M['upperArm' + s] = aim(j['sh' + s], j['elb' + s], n0, S, E, X, wide=1.0); M['forearm' + s] = aim(j['elb' + s], j['wr' + s], n0, E, W, X, wide=1.0); M['hand' + s] = pinned(M['forearm' + s], j['wr' + s], W)
        M['clav' + s] = Mt; M['shoulder' + s] = pinned(blend(Mt, M['upperArm' + s], .5), j['sh' + s], S)
    Mh = np.eye(4) * HEAD_K; Mh[3, 3] = 1; skull = at(Mt, j['skull']); Mh[:3, 3] = skull - Mh[:3, :3] @ j['skull']
    M['head'] = Mh
    for p, t in (('neck1', .2), ('neck2', .5), ('neck3', .8)): M[p] = blend(Mt, Mh, t)
    drop = float(B.posed(M)[B.used, 2].min()); eye = at(Mh, (j['eyeL'] + j['eyeR']) / 2) - np.array([0, 0, drop])      # (above the soles)
    if EYE[0] is None: EYE[0] = eye
    Mh[:3, 3] += EYE[0] - eye
    for p, t in (('neck1', .2), ('neck2', .5), ('neck3', .8)): M[p] = blend(Mt, Mh, t)
    P = B.posed(M); w = B.w; I = {p: i for i, p in enumerate(PARTS)}; sho = sum(w[:, I[p]] for p in ('shoulderL', 'shoulderR')); P = B.relax(P, np.clip((1 - w.max(1)) * 1.6 + sho * .8, 0, 1), turns=12, keep=.5)
    B.drop = float(P[B.used, 2].min()); P[:, 2] -= B.drop; B.moves = M; return B, P      # (the soles on the ground: everything comes down by B.drop)


def mesh_of(P, quads):
    bm = bmesh.new(); vm = {}
    for q in quads:
        vs = []
        for i in q:
            i = int(i)
            if i not in vm: vm[i] = bm.verts.new(Vector(P[i]))
            vs.append(vm[i])
        try: bm.faces.new(vs)
        except ValueError: pass
    return bm


def thinned(bm, tris, sym=False):
    """The mesh with about `tris` triangles (Blender's collapse), its open edges kept."""
    bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new('bf'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('bfo', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / max(1, len(me.polygons))); m.use_symmetry = sym; m.symmetry_axis = 'X'
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); out = bmesh.new(); out.from_mesh(me2)
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me); bpy.data.meshes.remove(me2); bmesh.ops.triangulate(out, faces=out.faces); return out


def cut_at(bm, field, eps=1e-6):
    """Cut where field(co) is 0 (tools/build_rider.py cut_along: a point on every edge that crosses, joined across each face)."""
    bmesh.ops.triangulate(bm, faces=bm.faces); g = {v: field(v.co) for v in bm.verts}; on = {v for v, x in g.items() if abs(x) < eps}
    for e in list(bm.edges):
        a, b = e.verts
        if a in on or b in on or g[a] * g[b] > 0: continue
        lo, hi, ga = 0.0, 1.0, g[a]
        for _ in range(22):
            m = (lo + hi) / 2
            if field(a.co.lerp(b.co, m)) * ga > 0: lo = m
            else: hi = m
        _, v = bmesh.utils.edge_split(e, a, min(0.999, max(0.001, (lo + hi) / 2))); on.add(v)
    for f in list(bm.faces):
        vs = [v for v in f.verts if v in on]
        if len(vs) == 2 and not any(vs[1] in e.verts for e in vs[0].link_edges): bmesh.utils.face_split(f, vs[0], vs[1])
    bmesh.ops.triangulate(bm, faces=bm.faces)


def eased(bm, turns, pin=None):
    """Corners after `turns` of easing (open edges and `pin` stay). → {vert: Vector}"""
    co = {v: v.co.copy() for v in bm.verts}; free = [v for v in bm.verts if not v.is_boundary and not (pin and pin(v))]
    for _ in range(turns):
        new = {v: sum((co[e.other_vert(v)] for e in v.link_edges), Vector()) / len(v.link_edges) for v in free}
        for v, c in new.items(): co[v] = co[v].lerp(c, .5)
    return co


def pieces_of(B, P):
    """The six pieces' quads, by how much of each is a limb's or the head's (MakeHuman's weights)."""
    w = B.w; I = {p: i for i, p in enumerate(PARTS)}; q = B.quads; mean = lambda names: sum(w[:, I[n]] for n in names)[q].mean(1)
    arm = {s: mean([f'upperArm{s}', f'forearm{s}', f'hand{s}']) + .6 * mean([f'shoulder{s}']) for s in 'LR'}; leg = {s: mean([f'thigh{s}', f'shin{s}', f'foot{s}']) for s in 'LR'}; head = mean(['head', 'neck3']) + .5 * mean(['neck2'])
    return {'trunk': q[(arm['L'] < .85) & (arm['R'] < .85) & (leg['L'] < .55) & (leg['R'] < .55) & (head < .80)], 'head': q[head > .40], 'armR': q[arm['R'] > .16], 'legR': q[leg['R'] > .06]}, {'arm': arm, 'leg': leg, 'head': head}


def body(shape_name, level):
    B, P = standing(SHAPES[shape_name]); Q, _ = pieces_of(B, P); w = B.w; I = {p: i for i, p in enumerate(PARTS)}; T = LEVELS[level]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(B.used))
    for n, i in enumerate(B.used): kd.insert(Vector(P[i]), int(i))
    kd.balance()
    limb = sum(w[:, I[p]] for p in ('upperArmL', 'upperArmR', 'forearmL', 'forearmR', 'thighL', 'thighR', 'shinL', 'shinR')) + .6 * (w[:, I['shoulderL']] + w[:, I['shoulderR']]); headw = w[:, I['head']] + w[:, I['neck3']] + .5 * w[:, I['neck2']]
    neckw = w[:, I['neck1']] * .25 + w[:, I['neck2']] + w[:, I['neck3']] + w[:, I['head']]
    near = lambda co, arr: (lambda r: sum(arr[i] / max(d, 1e-5) for _, i, d in r) / sum(1 / max(d, 1e-5) for _, i, d in r))(kd.find_n(co, 8))
    out = {}; BALL = set(); TIP = set()
    # the trunk: its holes closed, drawn in under the limbs and the head
    bm = mesh_of(P, Q['trunk']); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm = thinned(bm, T['trunk'], sym=True); bm.normal_update()
    for v in bm.verts: v.co -= v.normal * ((.011 + .030 * float(S01(.84, .78, v.co.z))) if v.co.z < HEM['waist'] - .02 else .0045) * float(S01(.12, .45, near(v.co, limb))) * (float(S01(LEG_TOP, LEG_TOP - .06, v.co.z)) if v.co.z < 1.2 else 1.0)      # (the shoulder's stub well inside the sleeve: at the same depth the two flickered through each other; the neck is not drawn in: the head's own neck tucks into it)      # (no step where the leg's piece ends on the belly)
    out['trunk'] = bm
    # the head: a simple, soft face for the shader to paint on (eyes, brows and a mouth are drawn, as on the figures before: at 2,000 triangles a modelled eye is a dark slit and a
    # modelled cheek a set of planes). The sockets closed to a lid's gentle swell, everything eased, the nose and ears less so
    bm = mesh_of(P, Q['head']); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and e.verts[0].co.z > 1.60], sides=0); bmesh.ops.triangulate(bm, faces=bm.faces)
    eyes = [Vector(at(B.moves['head'], B.j['eye' + s_])) - Vector((0, 0, B.drop)) for s_ in 'LR']; R_E = .024 * HEAD_K
    for v in bm.verts:
        for c in eyes:
            d = math.hypot(v.co.x - c.x, v.co.z - c.z)
            if d < R_E and v.co.y > c.y - .02: v.co.y += (c.y + .0070 * HEAD_K - v.co.y) * float(S01(R_E, R_E * .55, d))
    nose = lambda v: float(S01(.030, .012, math.hypot(v.co.x, v.co.z - (eyes[0].z - .030 * HEAD_K)))) * (v.co.y > eyes[0].y)      # (the nose keeps its shape)
    bm = thinned(bm, T['head'], sym=True); bm.verts.ensure_lookup_table(); bm.normal_update()
    for v in bm.verts: v.co -= v.normal * .007 * float(S01(1.535, 1.485, v.co.z))      # (under the chin the head's piece narrows into the trunk's neck, so its lower edge is never seen)      # (eased after the thinning: on the full mesh a turn of easing moves nothing)
    soft0 = eased(bm, 4 if level == 'near' else 1)
    for v in bm.verts: v.co = v.co.lerp(soft0[v], .9 * (1 - .75 * nose(v)) * (1 - .6 * float(S01(.070 * HEAD_K, .085 * HEAD_K, abs(v.co.x)))))
    out['head'] = bm
    out['armR'] = thinned(mesh_of(P, Q['armR']), T['arm']); out['legR'] = thinned(mesh_of(P, Q['legR']), T['leg'])
    # clean ends, each inside what it meets. The arm: cut off level under the armpit and closed to a point inside the shoulder (the shader keeps what lies above 1.35 m with the body, so the
    # sleeve bends out of the shoulder and nothing of it flaps); the leg: cut off level above the hip and along the body's middle; the head: level through the neck
    def lop(bm, field):
        cut_at(bm, field); bmesh.ops.delete(bm, geom=[f for f in bm.faces if field(f.calc_center_median()) > 0], context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # the arm: cut off level under the armpit and closed to a point inside the shoulder (the shader keeps what lies above 1.35 m with the body, so the sleeve bends out of the shoulder).
    # (Tried and dropped, second round: the old sleeve's four rings, which stretched across the chest with the arm raised, and a ball joint, which stood apart from the raised arm.)
    lop(out['armR'], lambda c: c.z - ARM_TOP); a = out['armR']; ring = [e for e in a.edges if e.is_boundary and abs((e.verts[0].co.z + e.verts[1].co.z) / 2 - ARM_TOP) < .004]
    # ([third round] closed to the shoulder's pivot itself: the one point the arm's turning leaves where it is, so the cone turns with the arm whole. Closed to a point above
    # it, as before, the cone was pulled out into a fin over the shoulder whenever the arm went up.)
    tip = a.verts.new(Vector((AX, 0, SH_Z))); TIP.add(tip)
    for e in ring: a.faces.new((e.verts[0], e.verts[1], tip))
    bmesh.ops.recalc_face_normals(a, faces=a.faces); bmesh.ops.triangulate(a, faces=a.faces)
    lop(out['legR'], lambda c: c.z - LEG_TOP); lop(out['legR'], lambda c: .003 - c.x); lop(out['head'], lambda c: HEAD_LOW - c.z)
    # the hair: the scalp itself, stood off (a ball round the head was tried first: the skull came through at its corners). Two zones, so that a hat, or a bald crown, has its own
    ez = float(at(B.moves['head'], B.j['eyeR'])[2]) - B.drop; hp = np.array([v.co[:] for v in out['head'].verts]); yb = float(hp[hp[:, 2] > ez + .035 * HEAD_K, 1].max()); ztop = ez + .050 * HEAD_K
    # (the line: across the forehead, back over the temple, above the ear, and down behind it to the nape)
    hair = lambda c: c.z - (ez + HEAD_K * (.060 - .034 * float(S01(yb - .050, yb - .100, c.y)) - .105 * float(S01(yb - .128, yb - .176, c.y))))
    if level == 'near': cut_at(out['head'], hair); cut_at(out['head'], lambda c: c.z - ztop)      # (the light figure's hairline goes along its triangles' edges: it is never seen within 14 m)
    # the hems: each piece cut where a garment may end
    for z in (HEM['sleeve'], HEM['wrist']): cut_at(out['armR'], lambda c, z=z: c.z - z)
    for z in (HEM['waist'], HEM['knee'], HEM['ankle']): cut_at(out['legR'], lambda c, z=z: c.z - z)      # (the leg's piece reaches over the hip to above the waist: there it is shirt)
    cut_at(out['trunk'], lambda c: (c.z - HEM['waist']) if c.z < 1.1 else 1.0); yn = float(at(B.moves['head'], B.j['skull'])[1]) - .012; collar = lambda c: min(.082 - math.hypot(c.x * .92, c.y - yn), c.z - (1.452 - .50 * (c.y - yn)))      # (a round neck, lower in front; by the weights it came out in teeth)
    cut_at(out['trunk'], lambda c: collar(c) if c.z > 1.25 else -1.0)
    ball_face = lambda c: abs(math.hypot(abs(c.x) - (AX - .004), c.y, c.z - SH_Z + .004) - .068) < .0035      # (a face of the shoulder's ball: its middle lies just inside the ball's own radius)
    def zone(piece, c):
        if piece == 'head': return 'head' if hair(c) < 0 else 'hairTop' if c.z > ztop else 'hairSide'
        if piece == 'armR': return 'armUp' if c.z > HEM['sleeve'] else 'armLow' if c.z > HEM['wrist'] else 'hand'
        if piece == 'legR': return 'hip' if c.z > HEM['knee'] else 'legLow' if c.z > HEM['ankle'] else 'foot'
        return 'hip' if c.z < HEM['waist'] else 'neck' if c.z > 1.25 and collar(c) > 0 else 'torso'
    # cloth: the skin eased, and stood off by a little more towards the ankle (a trouser leg) and the wrist
    # cloth hangs: a shirt stands well off the waist and the small of the back and lies on the shoulders; trousers fall straight from the thigh; a sleeve has room in it
    def stand_off(c):
        if c.z > HEM['waist'] and abs(c.x) < .155: return .009 + .012 * float(S01(1.30, 1.02, c.z))
        if c.z > HEM['wrist'] and abs(c.x) >= .155: return .009 + .004 * float(S01(1.10, .95, c.z))
        return .010 + .016 * float(S01(.70, .38, c.z)) * float(S01(.03, .14, c.z)) + .004 * float(S01(.60, .80, c.z))
    data = {}
    for name, bm in out.items():
        bm.normal_update(); bm.verts.ensure_lookup_table(); soft = eased(bm, (4 if name != 'head' else 3) if level == 'near' else 1, pin=lambda v: any(abs(v.co.z - h) < 2e-4 for h in HEM.values()) or (name == 'trunk' and v.co.z > 1.25 and abs(collar(v.co)) < 2e-4)); nrm = {v: v.normal.copy() for v in bm.verts}
        cnrm = {}
        if name == 'legR':      # a shoe: each slice of the foot a rounded box, from the heel to a round toe (easing the foot left the toes standing)
            ft = [v for v in bm.verts if v.co.z < HEM['ankle'] + 1e-4]; ys = np.array([v.co.y for v in ft]); xs = np.array([v.co.x for v in ft]); y0, y1 = ys.min() - .006, ys.max() + .008
            cx = np.polyfit(ys, xs, 1); W = float(np.abs(xs - np.polyval(cx, ys)).max()) + .004; N = 2.6
            def shoe_at(c):
                t = (c.y - y0) / (y1 - y0); u = (t - .16) / .16 if t < .16 else (t - .72) / .28 if t > .72 else 0.0; r = math.sqrt(max(1e-4, 1 - min(1, abs(u)) ** 2.4))
                hgt = (.070 + .034 * float(S01(0, .22, t)) - .058 * float(S01(.30, .72, t))) * (.55 + .45 * r); w = W * (.80 + .20 * float(S01(.1, .6, t))) * r; x0 = float(np.polyval(cx, c.y))
                a = math.atan2((c.z - hgt / 2) / (hgt / 2), (c.x - x0) / w); ca, sa = math.cos(a), math.sin(a); e = 2 / N; px, pz = math.copysign(abs(ca) ** e, ca), math.copysign(abs(sa) ** e, sa)
                n = Vector((math.copysign(abs(px) ** (N - 1), px) / w, u * 1.6 / .05 * (abs(u) ** 1.4) * .05, math.copysign(abs(pz) ** (N - 1), pz) / (hgt / 2) * .5)).normalized()
                return Vector((x0 + w * px, c.y, .003 + hgt / 2 + hgt / 2 * pz)), n
            for v in ft:
                k = float(S01(HEM['ankle'], HEM['ankle'] - .022, v.co.z)); sp, sn = shoe_at(v.co); soft[v] = soft[v].lerp(sp, k); cnrm[v] = nrm[v].lerp(sn, k).normalized(); nrm_off = nrm[v] * (1 - k)
        if name == 'head':      # hair has body: it rises from the hairline to a good two centimetres over the crown, one soft mass
            mass = eased(bm, 10 if level == 'near' else 2, pin=lambda v: hair(v.co) < 1e-4)
            for v in bm.verts: soft[v] = mass[v] if hair(v.co) > 1e-4 else v.co.copy()      # (the hairline itself stays where it was cut: eased, it came out in teeth)
        off = (lambda v: (.024 * float(S01(0, .045, hair(v.co))) + .006 * float(S01(ztop, ztop + .05, v.co.z))) if hair(v.co) > -1e-4 else 0) if name == 'head' else (lambda v: stand_off(v.co) * (float(S01(HEM['ankle'] - .022, HEM['ankle'], v.co.z)) if v in cnrm else 1))      # (the arm's cap, inside the shoulder, takes no cloth: it stood out of the shirt in teeth)
        cloth = {v: (v.co.copy() if v in TIP else soft[v] + nrm[v] * off(v)) for v in bm.verts}
        if name == 'trunk':      # (at the collar the shirt lies on the neck)
            for v in bm.verts:
                if v.co.z > 1.25: k = float(S01(0, .035, -collar(v.co))); cloth[v] = v.co.lerp(cloth[v], k)
        corners = {}; pos = []; posc = []; nr = []; zn = []; idx = []; border = {}
        def corner(v, z):
            k = (v.index, z)
            if k not in corners: corners[k] = len(pos); pos.append(tuple(v.co)); posc.append(tuple(cloth[v])); nr.append(tuple(cnrm[v] if z == 'foot' and v in cnrm else nrm[v])); zn.append(ZONES.index(z))
            return corners[k]
        fz = {}
        for f in bm.faces:
            z = zone(name, f.calc_center_median()); fz[f] = z; idx += [corner(v, z) for v in f.verts]
        bands = []      # where two zones meet: a band between the two copies of the edge (both ways round: it is seen from either side)
        for e in bm.edges:
            if len(e.link_faces) != 2: continue
            za, zb = fz[e.link_faces[0]], fz[e.link_faces[1]]
            if za == zb: continue
            corner(e.verts[0], za), corner(e.verts[1], za), corner(e.verts[0], zb), corner(e.verts[1], zb)      # ([third round] no band between cloth and skin any more: cloth comes down to the skin at every hem (here at the collar and the hairline, in fan-bodies.js at the sleeves and the knees), so there is no step to close, and no ragged edge)
        data[name] = {'pos': np.array(pos), 'cloth': np.array(posc), 'nrm': np.array(nr), 'zone': np.array(zn, np.uint8), 'idx': np.array(idx, np.uint16), 'bands': np.array(bands, np.uint16)}; bm.free()
    hz = lambda k: float(at(B.moves['head'], B.j[k])[2]) - B.drop
    lips = P[B.mark['lips'] > .6]; face = {'pivot': [0, hz('skull'), float(at(B.moves['head'], B.j['skull'])[1])], 'back': float(P[B.part('head') > .9, 1].min()), 'brow': float(P[(B.part('head') > .9) & (P[:, 2] > hz('eyeR') + .035 * HEAD_K), 1].max()), 'halfW': float(np.abs(P[(B.part('head') > .9) & (P[:, 2] > hz('eyeR') + .05 * HEAD_K), 0]).max()), 'eyeZ': float(at(B.moves['head'], B.j['eyeR'])[1]), 'eyeY': hz('eyeR'), 'eyeX': float(abs(at(B.moves['head'], B.j['eyeR'])[0])), 'mouthY': float((lips[:, 2].min() + lips[:, 2].max()) / 2), 'mouthW': float(lips[:, 0].max()), 'mouthZ': float(lips[:, 1].max()),
            'headC': [0, (hz('skull') + hz('top')) / 2, float((at(B.moves['head'], B.j['skull'])[1] + at(B.moves['head'], B.j['top'])[1]) / 2 + .018 * HEAD_K)], 'top': float(P[B.used, 2].max())}
    return data, face


def pack(d):
    """A piece for the file: int16 quarter-millimetres (three.js axes), int8 normals."""
    t3 = lambda a: np.stack([-a[:, 0], a[:, 2], a[:, 1]], 1); b = lambda a: base64.b64encode(a.tobytes()).decode()
    return {'n': len(d['pos']), 'pos': b(np.round(t3(d['pos']) * 4000).astype('<i2')), 'cloth': b(np.round(t3(d['cloth']) * 4000).astype('<i2')), 'nrm': b(np.clip(np.round(t3(d['nrm']) * 127), -127, 127).astype(np.int8)),
            'zone': b(d['zone']), 'idx': b(d['idx'].astype('<u2')), 'bands': b(d['bands'].astype('<u2'))}


if __name__ == '__main__':
    out = {'zones': ZONES, 'hem': HEM, 'ax': AX, 'bodies': {}}
    for s in SHAPES:
        out['bodies'][s] = {}
        for lv in LEVELS:
            d, face = body(s, lv); out['bodies'][s][lv] = {k: pack(v) for k, v in d.items()}; out['bodies'][s]['face'] = {k: (round(v, 4) if isinstance(v, float) else [round(x, 4) for x in v]) for k, v in face.items()}
            print(s, lv, {k: (len(v['idx']) // 3, len(v['bands']) // 3) for k, v in d.items()}, 'triangles with both arms and legs', sum((len(v['idx']) // 3) * (2 if k in ('armR', 'legR') else 1) for k, v in d.items()))
    with open(OUT, 'w') as f:
        f.write('// GENERATED by tools/people/build_fans.py: do not edit. The spectators\' bodies (MakeHuman, CC0), two levels of detail: see js/engine/fan-bodies.js.\n')
        f.write('export const FAN_BODIES = ' + json.dumps(out, separators=(',', ':')) + ';\n')
    print('wrote', OUT, os.path.getsize(OUT))
