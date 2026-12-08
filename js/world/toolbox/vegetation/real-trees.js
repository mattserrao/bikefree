// Toolbox vegetation: realistic trees (tree-lab-test, 8 Dec 2026 — user: "towards realism"; CC0 sources OK; first
// species sugar maple, red oak, white pine, spruce, birch and a palm). How the industry builds a game tree, here:
//   - the skeleton grown by species rules (Weber–Penn style, as SpeedTree's generators and Blender's Sapling): a trunk,
//     limbs set by the species' habit (a maple's ascending limbs, an oak's wide spreading ones, a birch's slender
//     drooping shoots, a pine's whorls, a spruce's tiers), each level shorter, thinner and more bent;
//   - foliage as BRANCH CARDS: each card a photo-scanned spray — a twig with its leaves (maple, birch), a painted red oak
//     spray, a real spruce or pine branchlet — laid ALONG its shoot in the shoot's plane, turned toward the light, not a
//     camera-facing blob; a crown is a few hundred of them at every angle, so it has depth, gaps and a real silhouette;
//   - bark textures with normal maps (CC0 scans), UV'd along each limb so the texture doesn't stretch;
//   - a palm built its own way: a ringed, gently curved trunk and a crown of arching, folded frond ribbons;
//   - a foliage shader with what real leaves do: light through the leaf when the sun is behind it (translucency), soft
//     wrap lighting, the inside of the crown darker (each card's depth in the crown), a per-tree hue, and layered wind —
//     the trunk sways, the limbs bob, the leaves flutter.
//
//   const kit = makeRealTrees({ quality })   → { species: { name: { variants: [{ wood, leaves }], h, r } }, materials }
//   realTreeMesh(kit, name, v)               → a THREE.Group (its two meshes) for the lab and spawns
// Textures: textures/trees/ (tools/trees/build_tree_assets.py; credits in textures/trees/CREDITS.md).
import * as THREE from '../../../../vendor/three.js';
import { BLUE, BLUE_T, BLUE_GLSL, blueNoiseTexture } from './blue-noise.js';
import { randomSequence } from '../core/random.js';
import { anchor } from '../core/shader-patch.js';   // (a missing shader anchor throws: review T8)

const TEX = new URL('../../../../textures/trees/', import.meta.url);
/** The foliage atlas's cells (4 × 4 of 512 px; the palm frond the whole bottom row), [col, row] from the top left. */
const CELL = { maple: [[0, 0], [1, 0]], birch: [[2, 0], [3, 0]], oak: [[0, 1], [1, 1]], spruce: [[2, 1], [3, 1], [2, 2]], pine: [[0, 2], [1, 2], [3, 2]] };
const cellUV = ([c, r]) => [c / 4, 1 - (r + 1) / 4, .25, .25];   // u0, v0, du, dv (the texture flipped: row 0 at the top)
const FROND_UV = [0, 0, 1, .25];

// ------------------------------------------------------------------ species
/**
 * Growth rules per species. levels: [count, start (0–1 along the parent), angle from the parent (deg), length × parent,
 * radius × parent, curve (deg over the branch: + up, − down)]; whorl: the limbs set in rings (a conifer). card: the
 * atlas cells, the card size (m), cards per metre of outer shoot, how strongly they turn to face up (0–1), droop.
 */
export const SPECIES = {
  sugarmaple: { H: 18, trunkR: .32, fork: .3, bark: 'maple', barkScale: 1, crown: 'ovoid', R: 6,   // (tints a shade deeper: the scan's leaves are a young, light green)
    levels: [[6, .35, 42, .55, .55, 12], [8, .2, 48, .5, .5, 8], [6, .25, 50, .45, .5, -4]],
    card: { cells: 'maple', size: 2.1, per: 2.6, up: .5, droop: 0, cross: true }, tint: [[.78, .86, .74], [.82, .88, .8], [.74, .84, .7]] },
  redoak: { H: 20, trunkR: .4, fork: .25, bark: 'oak', barkScale: 1.2, crown: 'spreading', R: 8,
    levels: [[5, .3, 58, .62, .6, 4], [7, .2, 55, .5, .5, 6], [5, .3, 55, .42, .5, -6]], gnarl: .35,
    card: { cells: 'oak', size: 2.2, per: 2.4, up: .45, droop: 0, cross: true }, tint: [[.92, .98, .9], [1, 1, .95], [.88, .95, .86]] },
  birch: { H: 15, trunkR: .14, stems: 2, fork: .4, bark: 'birch', barkScale: .8, crown: 'flame', R: 3.4, leader: true,
    levels: [[9, .35, 50, .35, .45, -6], [6, .2, 40, .55, .5, -24], [4, .25, 35, .5, .5, -30]],
    card: { cells: 'birch', size: 1.6, per: 2.4, up: .2, droop: .55, cross: true }, tint: [[1, 1.04, .9], [1.05, 1.02, .85], [.95, 1, .92]] },
  whitepine: { H: 24, trunkR: .38, fork: .42,   // ([round 3] user: "lower branches are too low to the ground" — a roadside white pine's clear trunk is ~40 % of it)
    bark: 'pine', barkScale: 1.3, crown: 'pine', R: 6.5, leader: true,
    whorl: { gap: 2.1, arms: 6, angle: 82, len: 1.05, rise: 12, skip: .12 }, flatShoots: .3,
    levels: [[0], [3, .45, 55, .38, .5, 20], [0]],
    card: { cells: 'pine', size: 2.8, per: 3, up: .75, droop: 0, tufts: true, flat: true, star: true }, tint: [[.9, 1.05, .95], [.95, 1, 1], [.85, 1, .9]] },
  spruce: { H: 20, trunkR: .26, fork: .04, bark: 'spruce', barkScale: 1, crown: 'cone', R: 3.4, leader: true,
    whorl: { gap: .85, arms: 5, angle: 95, len: 1.15, rise: -4, skip: 0 },
    levels: [[0], [4, .25, 60, .45, .5, -12], [0]],
    card: { cells: 'spruce', size: 1.8, per: 1.6, up: .7, droop: .15, flat: true, cross: true }, tint: [[.85, .95, .9], [.9, 1, .95], [.8, .92, .86]] },
  palm: { H: 13, trunkR: .32, palm: true, bark: 'palm', R: 6, fronds: 30, frond: 6.6 },
};

// ------------------------------------------------------------------ geometry helpers
class Mesh {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.w = []; this.o = []; this.i = []; }
  get count() { return this.p.length / 3; }
  vert(p, n, u, v, c, w, o = 1) { this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.u.push(u, v); this.c.push(c[0], c[1], c[2]); this.w.push(w[0], w[1], w[2]); this.o.push(o); return this.count - 1; }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('aWind', new THREE.Float32BufferAttribute(this.w, 3)); g.setAttribute('aOcc', new THREE.Float32BufferAttribute(this.o, 1)); g.setIndex(this.i);
    g.computeBoundingBox(); g.computeBoundingSphere();
    return g;
  }
}
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const Y = V(0, 1, 0);

/** A tapered tube along a polyline, bark UVs: u round the limb, v along it (in units of the limb's own girth). */
function tube(M, pts, radii, seg, wind, barkScale) {
  const n = pts.length; let T = pts[1].clone().sub(pts[0]).normalize();
  const N = (Math.abs(T.y) < .9 ? V(0, 1, 0) : V(1, 0, 0)).cross(T).normalize(), B = V(), T2 = V(), ax = V();
  let along = 0; const base = M.count, circ = 2 * Math.PI * Math.max(radii[0], .05);
  for (let i = 0; i < n; i++) {
    if (i > 0) {
      along += pts[i].distanceTo(pts[i - 1]);
      T2.subVectors(pts[Math.min(n - 1, i + 1)], pts[i - 1]).normalize(); ax.crossVectors(T, T2); const l = ax.length();
      if (l > 1e-6) N.applyAxisAngle(ax.divideScalar(l), Math.acos(Math.max(-1, Math.min(1, T.dot(T2))))); T.copy(T2);
    }
    B.crossVectors(T, N).normalize();
    const vv = along / circ * barkScale;
    for (let k = 0; k <= seg; k++) {
      const a = k / seg * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
      const nn = V(N.x * c + B.x * s, N.y * c + B.y * s, N.z * c + B.z * s);
      M.vert(pts[i].clone().addScaledVector(nn, radii[i]), nn, k / seg * Math.max(1, Math.round(circ * barkScale / 1.2)), vv, [1, 1, 1], [wind[0], wind[1] * (i / (n - 1)), 0]);
    }
  }
  for (let i = 0; i + 1 < n; i++) for (let k = 0; k < seg; k++) {
    const a = base + i * (seg + 1) + k, b = a + 1, c = a + seg + 1, d = c + 1;
    M.i.push(a, c, b, b, c, d);
  }
}

/**
 * A branch card: a quad from `p` (its foot, on the shoot) along `dir` (its length), its face turned about that axis
 * toward `face` (the light, the outside), bent a little along its length so it isn't a flat pane. uv: the atlas cell.
 */
function card(M, p, dir, face, w, h, uv, col, wind, bend = .12, vol = null, volK = 0, occ = 1) {
  const t = dir.clone().normalize(), side = face.clone().cross(t); if (side.lengthSq() < 1e-6) side.set(1, 0, 0);
  side.normalize(); const nrm = t.clone().cross(side).normalize();
  if (nrm.dot(face) < 0) { side.negate(); nrm.negate(); }
  const rows = 2, base = M.count;
  for (let j = 0; j <= rows; j++) {
    const f = j / rows, off = Math.sin(f * Math.PI * .5) * h * bend;
    const c = p.clone().addScaledVector(t, f * h).addScaledVector(nrm, -off);
    for (const s of [-1, 1]) {
      const q = c.clone().addScaledVector(side, s * w * .5);
      // ([tree-lab round 2] the lighting normal bent toward the crown's own rounded shape: the crown shades as one soft
      //  volume — lit on the sun's side, dark on the other — not as a hundred separately lit panes)
      const nn = vol ? nrm.clone().lerp(q.clone().sub(vol).normalize(), volK).normalize() : nrm;
      M.vert(q, nn, uv[0] + (s < 0 ? 0 : uv[2]), uv[1] + f * uv[3], col, [wind[0], wind[1], wind[2] * f], occ);
    }
  }
  for (let j = 0; j < rows; j++) { const a = base + j * 2; M.i.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
}

// ------------------------------------------------------------------ the grower
// [tree-lab round 2] the crown: fewer, larger cards (PER_K × the cards per metre, SIZE_K × their size), and how far
// their lighting normals bend toward the crown's rounded shape (VOL_K: 0 each card flat, 1 a smooth ball)
const PER_K = .75, SIZE_K = 1.2, VOL_K = .7;   // ([photo look, 8 Dec] VOL_K .55 → .7: the crown's lit and shaded sides read as two clear masses)
function crownR(shape, y) {   // the crown's radius (× R) at height fraction y of the crown
  switch (shape) {
    case 'cone': return Math.max(.04, 1 - y);
    case 'flame': return Math.sin(Math.PI * Math.min(1, y * 1.05)) * (1 - .45 * y);
    case 'spreading': return Math.pow(Math.sin(Math.PI * Math.min(1, .15 + y * .9)), .6);
    case 'pine': return .55 + .45 * Math.sin(Math.PI * Math.min(1, .3 + y * .8));
    default: return Math.sin(Math.PI * Math.min(1, .1 + y * .95));
  }
}

function growTree(sp, seed) {
  const rand = randomSequence(seed), wood = new Mesh(), leaves = new Mesh();
  const H = sp.H * (.9 + rand() * .2), R = sp.R * (.88 + rand() * .24), gn = sp.gnarl ?? .18;
  const tint = sp.tint[Math.floor(rand() * sp.tint.length)];
  const cells = CELL[sp.card.cells].map(cellUV);
  const crownBase = H * sp.fork;
  const branches = [];   // { pts, radii, level, dir }
  // ---- a branch: a run of points from p along d, curving by `curve` degrees, wandering by gn
  const grow = (p, d, len, r0, level, curve, phase) => {
    const segs = Math.max(2, Math.round(len / (level ? 1 : 1.3))), pts = [p.clone()], radii = [r0];
    const dir = d.clone(), c = THREE.MathUtils.degToRad(curve) / segs, axis = dir.clone().cross(Y).normalize();
    let q = p.clone();
    for (let i = 1; i <= segs; i++) {
      if (axis.lengthSq() > 1e-6) dir.applyAxisAngle(axis, -c);
      dir.x += (rand() - .5) * gn * .3; dir.z += (rand() - .5) * gn * .3; dir.y += (rand() - .5) * gn * .15; dir.normalize();
      q = q.clone().addScaledVector(dir, len / segs); pts.push(q); radii.push(r0 * (1 - .82 * i / segs));
    }
    const b = { pts, radii, level, len, phase }; branches.push(b); return b;
  };
  // ---- trunk(s)
  const stems = sp.stems || 1, trunks = [];
  for (let s = 0; s < stems; s++) {
    const a = rand() * 6.28, tilt = stems > 1 ? .1 + rand() * .08 : rand() * .04;
    const d = V(Math.cos(a) * Math.sin(tilt), Math.cos(tilt), Math.sin(a) * Math.sin(tilt));
    trunks.push(grow(V(stems > 1 ? Math.cos(a) * .25 : 0, 0, stems > 1 ? Math.sin(a) * .25 : 0), d, sp.leader ? H * .97 : crownBase + H * .25, sp.trunkR * (stems > 1 ? .8 : 1), 0, 0, rand() * 6));
  }
  // ---- limbs: in whorls (a conifer) or spread up the trunk at the golden angle, then their shoots
  const kids = (parent, depth) => {
    const L = sp.levels[depth - 1]; if (!L || !L[0]) return;
    const [n, start, ang, lenK, radK, curve] = L;
    for (let k = 0; k < n; k++) {
      const t = start + (1 - start) * (k + rand() * .6) / n, fi = t * (parent.pts.length - 1), i0 = Math.min(parent.pts.length - 2, Math.floor(fi));
      const p = parent.pts[i0].clone().lerp(parent.pts[i0 + 1], fi - i0), pd = parent.pts[i0 + 1].clone().sub(parent.pts[i0]).normalize();
      const roll = k * 2.39996 + rand() * .8, side = (Math.abs(pd.y) > .9 ? V(1, 0, 0) : V(0, 1, 0)).cross(pd).normalize().applyAxisAngle(pd, roll);
      const a = THREE.MathUtils.degToRad(ang * (.8 + rand() * .4));
      const d = pd.clone().multiplyScalar(Math.cos(a)).addScaledVector(side, Math.sin(a)).normalize();
      // (a layered conifer's side shoots stay near the plane of their tier: the tiers read as flat layers with air between)
      if (sp.flatShoots && depth > 1) { d.y *= sp.flatShoots; d.normalize(); }
      // the crown's envelope shortens the shoots that would poke out of it
      const hy = Math.max(0, Math.min(1, (p.y - crownBase) / Math.max(1, H - crownBase))), env = crownR(sp.crown, hy) * R;
      const reach = Math.hypot(p.x, p.z);
      let len = parent.len * lenK * (1 - .3 * t) * (.8 + rand() * .4);
      if (depth === 1) len = Math.min(len, Math.max(.6, env - reach * .5) * 1.1);
      const b = grow(p, d, len, Math.max(.012, parent.radii[i0] * radK), depth, curve * (.6 + rand() * .8), parent.phase + rand());
      if (depth < sp.levels.length) kids(b, depth + 1);
    }
  };
  for (const tr of trunks) {
    if (sp.whorl) {
      const W = sp.whorl;
      for (let y = crownBase; y < H * .93; y += W.gap * (.85 + rand() * .3)) {
        if (rand() < W.skip) continue;
        const hy = (y - crownBase) / (H - crownBase), env = crownR(sp.crown, hy) * R;
        const fi = Math.min(tr.pts.length - 1.001, y / (H * .97) * (tr.pts.length - 1)), i0 = Math.floor(fi);
        const p = tr.pts[i0].clone().lerp(tr.pts[i0 + 1], fi - i0), arms = W.arms + Math.round((rand() - .5) * 2);
        for (let a = 0; a < arms; a++) {
          const az = a / arms * 6.283 + y * 1.7 + rand() * .5, el = THREE.MathUtils.degToRad(90 - W.angle + (rand() - .5) * 10);
          const d = V(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el));
          const len = Math.max(.4, env * W.len * (.8 + rand() * .35));
          const b = grow(p, d, len, Math.max(.02, tr.radii[i0] * .35 * Math.min(1, len / 3)), 1, W.rise - 25 * (sp.card.droop || 0), tr.phase + rand());
          kids(b, 2);
        }
      }
    } else kids(tr, 1);
  }
  // ---- wood
  for (const b of branches) {
    if ((b.radii[0] < .018 && b.level > 1) || (sp.whorl && b.level > 1)) continue;   // (the finest twigs, and a conifer's side shoots, are in the card photos)
    const seg = b.level === 0 ? 10 : b.radii[0] > .08 ? 6 : b.radii[0] > .035 ? 4 : 3;
    tube(wood, b.pts, b.radii.map((r, i) => (b.level === 0 && i === 0 ? r * 1.25 : r)), seg, [b.phase, Math.min(1, .2 + b.level * .35)], sp.barkScale);
  }
  // ---- foliage: cards along the outer shoots
  const centre = V(0, crownBase + (H - crownBase) * .55, 0), Rc = Math.max(R, (H - crownBase) * .5);
  const last = sp.levels.length;   // (the deepest level's depth: the shoots)
  let nCards = 0;
  for (const b of branches) {
    const outer = sp.whorl ? b.level >= 1 : b.level >= last - 1;   // (a conifer's laterals carry needles all along)
    if (!outer) continue;
    const n = Math.max(1, Math.round(b.len * sp.card.per * PER_K * (b.level === last ? 1 : .45)));
    for (let k = 0; k < n; k++) {
      const t0 = sp.card.tufts ? .6 : .2, t = t0 + (1 - t0) * Math.pow((k + rand() * .7) / n, sp.card.tufts ? .6 : 1), fi = t * (b.pts.length - 1), i0 = Math.min(b.pts.length - 2, Math.floor(fi));
      const p = b.pts[i0].clone().lerp(b.pts[i0 + 1], fi - i0), bd = b.pts[i0 + 1].clone().sub(b.pts[i0]).normalize();
      // the card's length: along the shoot, splayed out to one side or the other, dropping by the species' droop
      const out = p.clone().sub(centre).setY(0).normalize();
      const dir = bd.clone().applyAxisAngle(bd.clone().cross(Y).normalize().lengthSq() > 1e-6 ? bd.clone().cross(Y).normalize() : V(1, 0, 0), (rand() - .5) * .6).addScaledVector(out, .4).add(V((rand() - .5) * .6, -sp.card.droop * (.6 + rand() * .6), (rand() - .5) * .6)).normalize();
      // its face: toward the light (up) and the outside of the crown
      const face = Y.clone().multiplyScalar(sp.card.up).addScaledVector(out, 1 - sp.card.up).add(V((rand() - .5) * .5, (rand() - .5) * .3, (rand() - .5) * .5)).normalize();
      if (sp.card.flat) face.lerp(Y, .5).normalize();
      // inside the crown darker: how deep this card sits (its distance in from the crown's skin, roughly)
      const depth = 1 - Math.min(1, p.clone().sub(centre).length() / Rc), under = Math.max(0, (centre.y - p.y) / Rc);
      const k0 = (1 - .2 * depth * depth) * (1 - .1 * under) * (.9 + rand() * .2);
      // ([photo look, 8 Dec] (user's reference photos: crowns bright on the outside, near black inside and under) the
      //  crown's occlusion — how deep in from its skin at this height, and how far below its middle: the sky light it
      //  gets (all of it at the skin, a sixth deep inside), and part of the sun (the shadow map is too coarse to shade a
      //  crown's inside). aOcc: real-trees' foliage, and the far trees' bake)
      const hyC = Math.max(0, Math.min(1, (p.y - crownBase) / Math.max(1, H - crownBase))), envC = Math.max(.5, crownR(sp.crown, hyC) * R);
      const inC = Math.max(0, Math.min(1, 1 - Math.hypot(p.x - centre.x, p.z - centre.z) / envC));
      const occ = Math.max(.16, Math.min(1, (1 - .85 * Math.pow(inC, 1.1) * (1 - .45 * hyC)) * (1 - .35 * Math.min(1, under))));
      // (each branch its own shade — a clump a touch yellower or bluer, lighter or darker than its neighbour: the crown
      //  breaks into masses, as a real one does in the sun)
      const bj = b.tintJ ||= [1 + (rand() - .5) * .14, 1 + (rand() - .5) * .1, 1 + (rand() - .5) * .16];
      // (a conifer's cards smaller toward its narrow top, so the spire tapers to a point instead of ending in a mop)
      const taper = sp.whorl ? .45 + .55 * crownR(sp.crown, Math.max(0, Math.min(1, (p.y - crownBase) / Math.max(1, H - crownBase)))) : 1;
      const sz = sp.card.size * SIZE_K * taper * (.8 + rand() * .45), uv = cells[Math.floor(rand() * cells.length)], col = [tint[0] * k0 * bj[0], tint[1] * k0 * bj[1], tint[2] * k0 * bj[2]], wnd = [b.phase + rand() * .3, Math.min(1, .45 + b.level * .25), 1];
      card(leaves, p, dir, face, sz * .95, sz, uv, col, wnd, .12, centre, VOL_K, occ);
      // a second card crossed with it (turned ~75° about the shoot): no spray is ever seen only edge-on
      // (a tuft species: a star of three cards round the shoot, 60° apart — a white pine's brush has volume from every side)
      if (sp.card.star) for (const ang of [1.15]) card(leaves, p.clone().addScaledVector(dir, sz * .08), dir, face.clone().applyAxisAngle(dir, ang), sz * .85, sz * .9, cells[Math.floor(rand() * cells.length)], col.map((c) => c * .92), wnd, .12, centre, VOL_K, occ * .9);
      if (sp.card.cross) card(leaves, p.clone().addScaledVector(dir, sz * .1), dir, face.clone().applyAxisAngle(dir, 1.3 * (rand() < .5 ? 1 : -1)), sz * .8, sz * .85, cells[Math.floor(rand() * cells.length)], col.map((c) => c * .9), wnd, .12, centre, VOL_K, occ * .88);
      nCards++;
    }
  }
  // ---- the inner fill (broadleaves): larger, darker clumps inside the crown, between its middle and its skin, so the
  // crown reads as a mass with depth — the sky no longer shows through the middle of a maple
  if (!sp.whorl && sp.fill !== 0) {
    const nf = Math.round((sp.fill ?? 26) * Math.min(1.4, R / 6));
    for (let k = 0; k < nf; k++) {
      const a = rand() * 6.283, e = (rand() - .4) * 1.2, rr = .3 + rand() * .42;
      const p = centre.clone().add(V(Math.cos(a) * Math.cos(e) * R * rr, Math.sin(e) * (H - crownBase) * .42 * rr, Math.sin(a) * Math.cos(e) * R * rr));
      if (p.y < crownBase + .5) continue;
      const dir = V((rand() - .5), 1, (rand() - .5)).normalize(), face = p.clone().sub(centre).setY(0).normalize().add(V(0, .5, 0)).normalize();
      const k0 = .78 + rand() * .12, sz = sp.card.size * 1.55 * (.85 + rand() * .3), uv = cells[Math.floor(rand() * cells.length)];
      card(leaves, p.clone().addScaledVector(dir, -sz * .4), dir, face, sz, sz, uv, [tint[0] * k0, tint[1] * k0, tint[2] * k0], [rand() * 6, .5, .6], .12, centre, VOL_K, .22 + rr * .3);
      card(leaves, p.clone().addScaledVector(dir, -sz * .4), dir, face.clone().applyAxisAngle(dir, 1.4), sz * .9, sz * .9, cells[Math.floor(rand() * cells.length)], [tint[0] * k0 * .92, tint[1] * k0 * .92, tint[2] * k0 * .92], [rand() * 6, .5, .6], .12, centre, VOL_K, .2 + rr * .28);
      nCards += 2;
    }
  }
  return { wood: wood.geometry(), leaves: leaves.geometry(), h: H, r: R, cards: nCards };
}

/** A palm: a ringed trunk curving a little, a crown of arching pinnate fronds (each a folded ribbon), old frond bases. */
function growPalm(sp, seed) {
  const rand = randomSequence(seed), wood = new Mesh(), leaves = new Mesh();
  const H = sp.H * (.85 + rand() * .3), lean = rand() * 6.28, bow = .04 + rand() * .06;
  const pts = [], radii = [], n = 14;
  for (let i = 0; i <= n; i++) {
    const t = i / n, y = H * t, off = Math.sin(t * Math.PI * .5) * H * bow;
    pts.push(V(Math.cos(lean) * off, y, Math.sin(lean) * off));
    radii.push(sp.trunkR * (1.35 - .5 * t + .25 * Math.exp(-t * 12)));   // (the swollen foot, tapering, a little fuller under the crown)
  }
  tube(wood, pts, radii, 10, [rand() * 6, .35], 1.8);
  const top = pts[n], N = sp.fronds, L0 = sp.frond;
  for (let f = 0; f < N; f++) {
    const ring = f / N, az = f * 2.39996 + rand() * .3, el = THREE.MathUtils.degToRad(70 - ring * 95 + (rand() - .5) * 12);   // young fronds up, old ones down
    const L = L0 * (.8 + rand() * .3) * (ring > .8 ? .85 : 1), d0 = V(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el));
    const out = V(Math.cos(az), 0, Math.sin(az)), side = out.clone().cross(Y).normalize();
    // the rachis: out and up, then arching over under its own weight (more for the long, low fronds)
    const segs = 10, base = leaves.count, droop = .9 + ring * 1.4, fold = .35;
    let p = top.clone().addScaledVector(d0, .3), d = d0.clone();
    for (let i = 0; i <= segs; i++) {
      const t = i / segs, wHalf = L * .36 * Math.pow(Math.sin(Math.PI * Math.min(1, .1 + t * .95)), .5);
      const nrm = side.clone().cross(d).normalize(); if (nrm.y < 0) nrm.negate();
      // the two halves of the frond folded up a little along the rachis (a V): each its own row of vertices
      const l = p.clone().addScaledVector(side, -wHalf).addScaledVector(nrm, wHalf * fold), r = p.clone().addScaledVector(side, wHalf).addScaledVector(nrm, wHalf * fold);
      const k = .85 + rand() * .2, col = [k, k * (1 - ring * .12), k * (1 - ring * .3)];   // (the old, low fronds yellowing)
      const u = FROND_UV[0] + t * FROND_UV[2];
      leaves.vert(l, nrm, u, FROND_UV[1], col, [az, .7, t]); leaves.vert(p, nrm, u, FROND_UV[1] + FROND_UV[3] * .5, col, [az, .7, t]); leaves.vert(r, nrm, u, FROND_UV[1] + FROND_UV[3], col, [az, .7, t]);
      if (i < segs) {
        d.y -= droop * .22 * (.4 + t); d.normalize();
        p = p.clone().addScaledVector(d, L / segs);
      }
    }
    for (let i = 0; i < segs; i++) { const a = base + i * 3; leaves.i.push(a, a + 3, a + 1, a + 1, a + 3, a + 4, a + 1, a + 4, a + 2, a + 2, a + 4, a + 5); }
    // the frond's base: a short stub of its stalk on the trunk
    tube(wood, [top.clone(), top.clone().addScaledVector(d0, .5)], [.09, .06], 4, [az, .7], 1);
  }
  // old leaf bases (the "boots") round the top of the trunk
  for (let k = 0; k < 10; k++) {
    const y = H * (.78 + rand() * .2), a = rand() * 6.28, p = V(Math.cos(lean) * H * bow * .9 + Math.cos(a) * .25, y, Math.sin(lean) * H * bow * .9 + Math.sin(a) * .25);
    tube(wood, [p, p.clone().add(V(Math.cos(a) * .35, .25, Math.sin(a) * .35))], [.07, .03], 3, [a, .4], 1);
  }
  return { wood: wood.geometry(), leaves: leaves.geometry(), h: H, r: L0 * .9, cards: N };
}

// ------------------------------------------------------------------ materials
let TEXCACHE = null;
/** [tree-lab] The trees' textures (loaded once), and a promise for when every one of them is in (the impostor bake needs them). */
export function realTreeTextures() { return textures(); }
export function realTreeTexturesReady() {
  const T = textures(), all = [T.foliage, T.foliageN, ...Object.values(T.bark).flatMap((b) => [b.map, b.n])];
  return new Promise((res) => { const check = () => (all.every((t) => t.image && (t.image.complete ?? true)) ? res(T) : setTimeout(check, 50)); check(); });
}
function textures() {
  if (TEXCACHE) return TEXCACHE;
  const L = new THREE.TextureLoader(), load = (f, srgb, rep) => { const t = L.load(new URL(f, TEX).href); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
  TEXCACHE = { foliage: load('foliage_color.png', true), foliageN: load('foliage_normal.png', false), bark: {} };
  for (const k of ['maple', 'oak', 'birch', 'pine', 'spruce', 'palm']) TEXCACHE.bark[k] = { map: load(`bark_${k}.jpg`, true, true), n: load(`bark_${k}_n.jpg`, false, true) };
  return TEXCACHE;
}

/** The wind (shared): its strength 0–1 and direction, and the clock. */
/** [tree-lab] The foliage's light, shared: translucency (the sun through the leaves; a warm low sun on a map wants less),
 *  and the leaves' brightness (a map's lighting may want the trees a little darker or lighter than the lab's). */
export const REAL_FOLIAGE = { uTrans: { value: .55 }, uLeafK: { value: 1 } };
/**
 * [tree-lab] The near/far swap's dissolve (LodForest): past ~uSwap m (each tree at its own distance, ±15 %) a tree's full
 * model dissolves into its impostor over uBand m — both drawn in the band with complementary screen-door dithers, so
 * no pop. Measured from uView (the riding camera, also in the shadow pass, where cameraPosition is the light). uSwap 0: off.
 */
// (uShadow, 0 off: [LV ride] the full models cast within uShadow m of the camera and the impostors beyond — a full model's
//  shadow pass is most of its cost, and past ~60 m the shadow map's texels don't show the difference)
export const REAL_LOD = { uSwap: { value: 0 }, uBand: { value: 14 }, uView: { value: new THREE.Vector3() }, uShadow: { value: 0 } };
export const LOD_GLSL = /* glsl */`
  uniform float uSwap; uniform float uBand; uniform vec3 uView; uniform float uShadow;
  float rtJ(vec2 p) { vec2 q = floor(p * 4. + .5); vec3 p3 = fract(vec3(q.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }   // (the tree engine's position hash)
  float rtFade(vec3 o) { if (uSwap <= 0.) return 0.; float d = length(o.xz - uView.xz), d0 = uSwap * (.85 + .3 * rtJ(o.xz)); return clamp((d - d0) / uBand, 0., 1.); }`;
// ([LV ride, 8 Dec] the game's blue-noise tile, stepped every frame under the TAA (BLUE_T, pipeline.js): the dissolve and
//  the far trees' cut-out edges stipple differently each frame and the TAA averages them — a fixed screen pattern read as
//  a screen door, and the far trees' 1–2 px edges as flashing on the mountains)
export const DITHER_GLSL = `${BLUE_GLSL}\n  float rtDither() { return teBN(0.); }`;
/** The dither's uniforms on a material's shader (the blue-noise tile made on first use). */
export function ditherUniforms(u) { BLUE.value ||= blueNoiseTexture(); u.uBlue = BLUE; u.uBlueT = BLUE_T; return u; }
export const REAL_WIND = { uTime: { value: 0 }, uWind: { value: new THREE.Vector3(1, 0, .3).normalize() }, uGust: { value: .5 } };
const WIND_VS = /* glsl */`
  attribute vec3 aWind; uniform float uTime; uniform vec3 uWind; uniform float uGust;
  vec3 rtWind(vec3 p, vec3 o) {
    // layered (SpeedTree style): the whole tree sways (by height²), each limb bobs on its own phase (aWind.x) by its
    // place out on the limb (aWind.y), the leaf cards flutter at their tips (aWind.z)
    float h = clamp(p.y / 20., 0., 1.5), ph = o.x * .07 + o.z * .05;
    float g = uGust * (.6 + .4 * sin(uTime * .37 + ph));
    vec3 d = uWind * (h * h * (.35 + .15 * sin(uTime * 1.1 + ph)) * g);
    d += vec3(sin(uTime * 2.1 + aWind.x * 3.), sin(uTime * 2.6 + aWind.x * 2.) * .5, cos(uTime * 1.9 + aWind.x * 2.7)) * aWind.y * .05 * g * h;
    d += vec3(sin(uTime * 7.3 + aWind.x * 9. + p.y), sin(uTime * 8.1 + aWind.x * 7.), cos(uTime * 6.7 + aWind.x * 11.)) * aWind.z * .035 * g;
    return d;
  }`;
function windPatch(shader, instanced, fade = 0) {
  Object.assign(shader.uniforms, REAL_WIND, REAL_LOD); if (fade === 1) ditherUniforms(shader.uniforms);
  shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${WIND_VS}\n${LOD_GLSL}\nvarying float vRtFade;`)
    .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
      {
        ${instanced ? 'vec3 rtO = (instanceMatrix * vec4(0., 0., 0., 1.)).xyz;' : 'vec3 rtO = (modelMatrix * vec4(0., 0., 0., 1.)).xyz;'}
        transformed += rtWind(transformed, rtO);
        vRtFade = ${instanced ? 'rtFade(rtO)' : '0.'};
      }`);
  // (fade 1: the colour pass dissolves by the screen-door dither, the impostor's the complement; fade 2: the shadow
  //  pass casts the near tree's shadow until half way through the band, the impostor's after)
  if (fade) shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying float vRtFade;\n${DITHER_GLSL}`)
    .replace(anchor('#include <clipping_planes_fragment>'), `#include <clipping_planes_fragment>\n${fade === 2 ? 'if (vRtFade >= .5) discard;' : 'if (vRtFade > rtDither()) discard;'}`);
}

/** Bark: the CC0 scan and its normal map, tiled along the limbs. */
export function barkMaterial(kind, { instanced = false } = {}) {
  const T = textures().bark[kind];
  const m = new THREE.MeshStandardMaterial({ map: T.map, normalMap: T.n, normalScale: new THREE.Vector2(1.2, 1.2), roughness: .92, vertexColors: true });
  m.onBeforeCompile = (s) => windPatch(s, instanced, instanced ? 1 : 0);
  m.customProgramCacheKey = () => `rt-bark-2-${instanced ? 'i' : ''}`;
  return m;
}

/**
 * Foliage: the branch-card atlas (colour, normal, and in the normal's alpha the spray's own depth/AO), two-sided,
 * alpha-tested (alpha to coverage under MSAA), with leaf translucency — the sun through the leaf when it's behind it —
 * and a wrap term so the shaded side of a crown isn't black.
 */
export function foliageMaterial({ instanced = false, a2c = true, translucency = .9 } = {}) {
  const T = textures();
  const m = new THREE.MeshStandardMaterial({ map: T.foliage, normalMap: T.foliageN, side: THREE.DoubleSide, alphaTest: .42, alphaToCoverage: a2c, vertexColors: true, roughness: .78 });
  void translucency;
  m.onBeforeCompile = (s) => {
    windPatch(s, instanced, instanced ? 1 : 0);
    s.uniforms.uTrans = REAL_FOLIAGE.uTrans; s.uniforms.uLeafK = REAL_FOLIAGE.uLeafK;
    s.vertexShader = s.vertexShader.replace(anchor('#include <color_pars_vertex>'), '#include <color_pars_vertex>\nattribute float aOcc; varying float vOcc;')
      .replace(anchor('#include <color_vertex>'), '#include <color_vertex>\nvOcc = aOcc;');
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uTrans; uniform float uLeafK; varying float vOcc;')
      // ([photo look] the crown's occlusion: the sky light all but gone deep inside, the sun partly)
      .replace(anchor('#include <aomap_fragment>'), `#include <aomap_fragment>
        reflectedLight.indirectDiffuse *= vOcc; reflectedLight.indirectSpecular *= vOcc; reflectedLight.directDiffuse *= mix(1., vOcc, .45);`)
      .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
        float rtAO = texture2D(normalMap, vNormalMapUv).a;`)
      .replace(anchor('#include <opaque_fragment>'), `
        {
          // translucency: the sun through the leaf (thin, so its own colour, warmer and stronger), strongest looking
          // toward the sun; a little wrap fill on the side away from it (light scattered through the crown)
          #if NUM_DIR_LIGHTS > 0
            vec3 L = directionalLights[0].direction, Vw = normalize(-vViewPosition);
            float back = max(dot(-normal, L), 0.) * .6 + pow(max(dot(-Vw, L), 0.), 4.) * .9;
            // (the light through a leaf is the leaf's own green, a touch deeper — not yellowed: a warm sun already warms it)
            vec3 leafLit = diffuseColor.rgb * vec3(.85, 1., .75);
            outgoingLight += leafLit * directionalLights[0].color * RECIPROCAL_PI * back * uTrans * mix(.5, 1., rtAO) * mix(.35, 1., vOcc);
            outgoingLight += diffuseColor.rgb * directionalLights[0].color * RECIPROCAL_PI * .12 * max(0., .5 - dot(normal, L) * .5);
            // ([8 Dec, round 3] "sunlight on canopies") the crown's sunlit side: the outer leaves facing the sun lifted and
            // warmed — the bright yellow-green caps a canopy has in sun — by how much of the sun reaches them (vOcc)
            outgoingLight += diffuseColor.rgb * directionalLights[0].color * RECIPROCAL_PI * .45 * pow(max(dot(normal, L), 0.), 1.5) * vOcc * vOcc * vec3(1.08, 1., .62);
          #endif
          outgoingLight *= mix(.55, 1., rtAO) * uLeafK;
        }
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => `rt-foliage-4-${instanced ? 'i' : ''}-${a2c ? 1 : 0}`;
  return m;
}
/** [tree-lab round 2] The bark's shadow: swaying, and handed to the impostor half way through the dissolve (as the leaves'). */
export function barkDepthMaterial({ instanced = false } = {}) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  m.onBeforeCompile = (s) => windPatch(s, instanced, instanced ? 2 : 0);
  m.customProgramCacheKey = () => `rt-bark-depth-${instanced ? 'i' : ''}`;
  return m;
}
/** The foliage's shadow: cut by the cards' alpha (and swaying with them). */
export function foliageDepthMaterial({ instanced = false } = {}) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: textures().foliage, alphaTest: .42, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => windPatch(s, instanced, instanced ? 2 : 0);
  m.customProgramCacheKey = () => `rt-foliage-depth-2-${instanced ? 'i' : ''}`;
  return m;
}

// ------------------------------------------------------------------ the kit
/** Every species' variants (grown once). variants: how many shapes each (3 by default; phones 1). */
export function makeRealTrees({ variants = 3, only = null } = {}) {
  const species = {};
  for (const [name, sp] of Object.entries(SPECIES)) {
    if (only && !only.has(name)) continue;
    const vs = []; for (let v = 0; v < variants; v++) vs.push(sp.palm ? growPalm(sp, 101 + v * 37) : growTree(sp, 7001 + Object.keys(SPECIES).indexOf(name) * 97 + v * 31));
    species[name] = { variants: vs, bark: sp.bark, h: sp.H, r: sp.R };
  }
  return { species };
}

/** One tree as a group (its wood and leaves), for the lab and spawns; or, with `instances`, one InstancedMesh pair. */
export function realTreeMesh(kit, name, v = 0, { instances = 0, shadows = true } = {}) {
  const sp = kit.species[name], t = sp.variants[v % sp.variants.length], inst = instances > 0, g = new THREE.Group();
  const M = kit.mats ||= {}, key = (k) => `${k}${inst ? '-i' : ''}`;   // (one material of each kind for the whole kit)
  const bark = M[key(`bark-${sp.bark}`)] ||= barkMaterial(sp.bark, { instanced: inst }), fol = M[key('fol')] ||= foliageMaterial({ instanced: inst }), dep = M[key('dep')] ||= foliageDepthMaterial({ instanced: inst });
  const wood = inst ? new THREE.InstancedMesh(t.wood, bark, instances) : new THREE.Mesh(t.wood, bark);
  const leaves = inst ? new THREE.InstancedMesh(t.leaves, fol, instances) : new THREE.Mesh(t.leaves, fol);
  leaves.customDepthMaterial = dep; wood.customDepthMaterial = M[key('bdep')] ||= barkDepthMaterial({ instanced: inst });
  for (const m of [wood, leaves]) { m.castShadow = shadows; m.receiveShadow = true; if (inst) { m.count = 0; m.frustumCulled = false; } g.add(m); }
  g.userData = { wood, leaves, name, v };
  return g;
}
