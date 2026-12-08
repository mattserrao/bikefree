// Toolbox vegetation: trees grown, not assembled (tree-growth-test, 8 Dec 2026 — user: "propose methods to create
// better trees … all current species need to switch to this method … research tree growth"). Every species in the
// game — the broadleaves, conifers, desert trees, ornamentals, snags and the woody shrubs — is grown here by one
// method, the space colonization algorithm (Runions, Lane & Prusinkiewicz 2007) with the light competition of the
// self-organizing tree models (Palubicki et al. 2009):
//
//   1. the crown's envelope (its species' shape: an ovoid maple, a spreading oak, a vase elm, a spruce cone, a pine's
//      layered tiers, a weeping willow …) filled with attraction points — the space the tree can grow into;
//   2. a trunk (or several stems) grown up to the crown, straight for an excurrent tree (the leader runs to the top),
//      forking for a decurrent one;
//   3. every step, each point pulls the bud nearest it; a bud pulled grows one internode toward the mean of its points
//      (plus the species' tropism: up toward the light, down for a weeping or drooping limb, and some wander); points
//      reached are used up. Branches compete for space, so they spread to fill the crown, avoid each other and leave
//      natural gaps — no fixed child counts or golden-angle fans;
//   4. the radii by the pipe model (a parent's r^n = the sum of its children's), so limbs thin as they divide;
//   5. the foliage where the light reaches: a shadow grid (the self-organizing models' shadow propagation) gives each
//      shoot tip its exposure; leaf clusters go on the exposed tips, spaced apart, the deeply shaded ones shed (the
//      crown's inside opens up, as a real one's does), and each cluster's shade comes from its real exposure — the
//      underside and the inside dark, the top and the sunny rim light — not from a distance to the crown's middle;
//   6. the same skeleton at every level of detail (the grown model near, its silhouette in the impostor photos): the
//      outline never changes as a tree swaps.
//
// Output is the same as the old builders' (upstate-trees.js grow()): lod 0 { wood, leaves, trunk }, lod 1 { wood,
// leaves }, lod 2 one geometry. Leaves are the camera-facing leaf cards (leaf-cards.js): broadleaf clusters, needle
// sprays, scale-leaf fans or larch tufts by species (the leaf texture's cells: NEEDLE_CELL).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, blob } from '../core/model-builder.js';
import { cardArrays, pushCard, cardGeometry, NEEDLE_CELL } from './leaf-cards.js';

// surface kinds (decorateTreeMaterial): 0 foliage, 1 bark, 3 plated bark, 4 white bark, 7 silver deadwood, 8 shrub leaves
export const LEAF = 0, BARK = 1, PLATED = 3, WHITE = 4, DEAD = 7, SHRUB = 8;
const BEEF = 2;   // (the old builders' wood thickness: trunks and limbs twice the first build — user, 23 Nov)

/**
 * Crown envelopes: f(x, y, z) → inside? with y the height fraction within the crown (0 its base, 1 its top) and x, z
 * in units of the crown's radius. Each is a species' silhouette as a landscaper would describe it.
 */
const ENVELOPES = {
  ovoid: (x, y, z) => { const r = Math.sin(Math.PI * Math.pow(y, .85)) * .98 + .02; return x * x + z * z < r * r; },
  round: (x, y, z) => { const t = y * 2 - 1; return x * x + z * z + t * t < 1; },
  spreading: (x, y, z) => { const t = (y - .42) / .58; const r = 1 - Math.pow(Math.abs(t), 2.2); return x * x + z * z < r * r && y > .02; },
  vase: (x, y, z) => { const r = .25 + .75 * Math.sqrt(y) * Math.sin(Math.PI * Math.min(1, y * .62 + .38)); return x * x + z * z < r * r; },
  flame: (x, y, z) => { const r = Math.pow(Math.sin(Math.PI * y), .7) * (1 - .45 * y); return x * x + z * z < r * r; },
  column: (x, y, z) => { const r = Math.min(1, Math.sin(Math.PI * y) * 1.6) * (1 - .25 * y); return x * x + z * z < r * r; },
  cone: (x, y, z) => { const r = (1 - y) * (.85 + .15 * Math.min(1, y * 8)); return x * x + z * z < r * r; },
  narrowcone: (x, y, z) => { const r = Math.pow(1 - y, 1.15); return x * x + z * z < r * r; },
  // a pine's broken, layered crown: slabs with air between, wide low, still wide near the flat top
  layered: (x, y, z) => { const r = .62 + .38 * (1 - y) - .3 * Math.pow(y, 3); const slab = Math.abs(((y * 6.3) % 1) - .5) < .34; return slab && x * x + z * z < r * r; },
  // a flat-topped, wind-shorn crown (Monterey cypress, an old pinyon): a wide low dome
  flattop: (x, y, z) => { const r = .55 + .45 * Math.sin(Math.PI * Math.min(1, y * 1.3)); return y < .92 && x * x + z * z < r * r * (1.1 - y * .4); },
  // a weeping willow's curtain: an umbrella of limbs, the hanging shoots grow down from it
  weeping: (x, y, z) => { const d = Math.hypot(x, z); return d < 1 && y > .15 + .75 * d * d * .6 && y < .98 - d * .25; },
  // a shrub: a low mound from the ground
  mound: (x, y, z) => { const r = Math.sqrt(Math.max(0, 1 - y * y)) * (.75 + .25 * Math.min(1, y * 4)); return x * x + z * z < r * r; },
};

/**
 * Grow a tree. o: the growth spec (growth specs are built from the species tables: upstate-trees.js specOf)
 *   H, R                 height and crown radius at model size (m)
 *   base                 the crown's base, a fraction of H (the clear trunk below it)
 *   shape                an ENVELOPES name; lop (0–.6) a lopsided crown toward lopA (rad)
 *   trunkR, stems        the trunk's radius at the foot (× BEEF), the stems from the ground (a clump, a juniper)
 *   leader               an excurrent tree: the trunk runs on up through the crown to ~leader × H
 *   points, step         attraction points, internode length (m) — set from the crown's size when absent
 *   up, droop, gnarl     tropism toward the light (+) or down (−) for the thin shoots; weeping shoots; random wander
 *   leaf                 { kind: 'broad' | 'needle' | 'pine' | 'scale' | 'tuft' | 'shrub', size, density }
 *   greens, fall, turn   the foliage colours (as the old tables)
 *   dead                 a snag: no leaves, its top broken off; fluff: a shrub's nested shells of leaf cards
 * lod 0 near, 1 mid, 2 far; turn: the variant's fall stage (0 green … 1 turned); colourAt(…) the caller's colour rule.
 */
export function growTree(seed, o, lod, turn, colourAt) {
  const rand = randomSequence(seed);
  const sk = skeleton(rand, o);
  return build(rand, sk, o, lod, turn, colourAt, seed);
}

// ------------------------------------------------------------------ skeleton (space colonization)
const skeletonCache = new Map();
function skeleton(rand, o) {
  const H = o.H, R = o.R, base = Math.min(.85, Math.max(0, o.base ?? .3));
  const env = ENVELOPES[o.shape] || ENVELOPES.ovoid;
  const crownH = H * (1 - base) * (o.shape === 'weeping' ? 1 : 1), y0 = H * base;
  // the internode: about a twenty-fifth of the tree, within limits (a shrub's short, a giant's long)
  const D = o.step ?? Math.min(.9, Math.max(.12, Math.max(H, R * 2) / 34));
  const di = D * (o.reach ?? 7), dk = D * (o.kill ?? 1.6), di2 = di * di, dk2 = dk * dk;
  // ---- the attraction points: the crown's volume (∝ R² × crownH) at a density per internode³
  const vol = Math.PI * R * R * crownH * .55;
  const nP = Math.round(Math.min(2600, Math.max(120, (o.points ?? 1) * vol / (D * D * D) * .2)));
  const ax = new Float32Array(nP), ay = new Float32Array(nP), az = new Float32Array(nP), alive = new Uint8Array(nP), best = new Int32Array(nP), bestD = new Float32Array(nP);
  const lop = o.lop || 0, lopA = o.lopA || 0;
  // holes: a few pockets in a broadleaf's crown (the open crowns of the Zwift comparison, 30 Nov — now pockets of space
  // no branch is drawn into, so the limbs show through them, not clusters deleted after the fact)
  const holes = [], broad = !o.dead && (o.leaf?.kind ?? 'broad') === 'broad' && H >= 6 && !o.fluff && o.shape !== 'weeping';
  // lobes: a real crown is the sum of its limbs' — it bulges where a big limb reaches out and dips between them. A few
  // random directions push the envelope out (up to ~30 %), so the outline is lumpy and every tree's differs
  const lobes = [], nl = o.lobes ?? (broad ? 5 + Math.floor(rand() * 3) : 3);
  for (let k = 0; k < nl; k++) { const a = rand() * 6.283, e = (rand() - .3) * 1.1; lobes.push([Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e), (o.lobeK ?? (broad ? .34 : .14)) * (.6 + rand() * .6)]); }
  const lobeAt = (x, y, z) => { const l = Math.hypot(x, y, z) || 1; let m = 0; for (const L of lobes) { const d = (x * L[0] + y * L[1] + z * L[2]) / l; if (d > 0) m = Math.max(m, Math.pow(d, 4) * L[3]); } return .84 + m; };
  // pockets: open air in a broadleaf's crown, many reaching its surface (the Zwift comparison, 30 Nov: clumps with sky
  // between them and the limbs showing) — no branch is drawn into them, so the limbs show through
  if (broad) {
    const nh = (o.pockets ?? 7) + Math.floor(rand() * 3);
    for (let k = 0; k < nh; k++) { const a = rand() * 6.283, f = .5 + rand() * .45, yy = .2 + rand() * .7; holes.push([Math.cos(a) * f, yy, Math.sin(a) * f, (o.pocketR ?? .4) + rand() * .14]); }
  }
  let n = 0, guard = 0;
  while (n < nP && guard++ < nP * 80) {
    const x = rand() * 2.4 - 1.2, y = rand(), z = rand() * 2.4 - 1.2;
    const lk = lobeAt(x, (y - .5) * crownH / R, z);
    if (!env(x / lk, y, z / lk)) continue;
    let hole = false; for (const h of holes) if ((x - h[0]) ** 2 + ((y - h[1]) * crownH / R) ** 2 + (z - h[2]) ** 2 < h[3] * h[3]) { hole = true; break; }
    if (hole) continue;
    // lopsided: the crown longer toward one side (its light)
    const lx = 1 + lop * Math.cos(Math.atan2(z, x) - lopA);
    ax[n] = x * R * lx; ay[n] = y0 + y * crownH; az[n] = z * R * lx; alive[n] = 1; best[n] = -1; bestD[n] = di2; n++;
  }
  const NP = n;
  // a grid of the points (cell = the influence radius) to find those near a new bud
  const cs = di, key = (i, j, k) => ((i + 512) * 1024 + (j + 512)) * 1024 + (k + 512);
  const grid = new Map();
  for (let i = 0; i < NP; i++) { const kk = key(Math.floor(ax[i] / cs), Math.floor(ay[i] / cs), Math.floor(az[i] / cs)); let l = grid.get(kk); if (!l) grid.set(kk, (l = [])); l.push(i); }
  // ---- the nodes
  const px = [], py = [], pz = [], par = [], dx = [], dy = [], dz = [], ord = [], kids = [];
  let alivePts = NP;
  const add = (x, y, z, p, ux, uy, uz, order) => {
    const i = px.length;
    px.push(x); py.push(y); pz.push(z); par.push(p); dx.push(ux); dy.push(uy); dz.push(uz); ord.push(order); kids.push([]);
    if (p >= 0) kids[p].push(i);
    // the points near it: used up inside the kill distance, else pulled by it if it's their nearest bud
    const ci = Math.floor(x / cs), cj = Math.floor(y / cs), ck = Math.floor(z / cs);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) {
      const l = grid.get(key(ci + a, cj + b, ck + c)); if (!l) continue;
      for (const q of l) {
        if (!alive[q]) continue;
        const ex = ax[q] - x, ey = ay[q] - y, ez = az[q] - z, d2 = ex * ex + ey * ey + ez * ez;
        if (d2 < dk2) { alive[q] = 0; alivePts--; }
        else if (d2 < bestD[q]) { bestD[q] = d2; best[q] = i; }
      }
    }
    return i;
  };
  // ---- the trunk(s): a little wander, up to the crown (or, a leader, on up through it)
  const stems = o.stems || 1, gn = o.gnarl ?? .2;
  const trunkTop = o.leader ? H * (typeof o.leader === 'number' ? o.leader : .9) : Math.max(y0, H * .12) + D;
  const trunkIds = [];
  for (let s = 0; s < stems; s++) {
    const a = s * 2.4 + rand() * .8, tilt = stems > 1 ? .1 + rand() * .14 : rand() * .05;
    let x = stems > 1 ? Math.cos(a) * .3 : 0, z = stems > 1 ? Math.sin(a) * .3 : 0, y = 0;
    let ux = Math.cos(a) * Math.sin(tilt), uy = Math.cos(tilt), uz = Math.sin(a) * Math.sin(tilt);
    let p = add(x, y, z, -1, ux, uy, uz, 0); trunkIds.push(p);
    const top = trunkTop * (stems > 1 ? .9 + rand() * .15 : 1);
    while (y < top) {
      ux += (rand() - .5) * gn * .12; uz += (rand() - .5) * gn * .12; uy += .08;   // (a trunk straightens toward the light)
      const l = Math.hypot(ux, uy, uz); ux /= l; uy /= l; uz /= l;
      x += ux * D; y += uy * D; z += uz * D;
      p = add(x, y, z, p, ux, uy, uz, 0);
    }
  }
  // ---- a conifer's apical control (o.whorls): the leader puts out a whorl of laterals each year's growth up the stem;
  // each lateral reaches out to the crown's envelope at its height, rising a little then sagging under its own weight,
  // with side shoots off it in two ranks. The envelope sets each lateral's reach, so a spruce comes out a spire, a fir a
  // narrow cone, a pine's tiers broken (whorls missing, laterals uneven, the tips turned up)
  if (o.whorls) {
    const W = o.whorls, main = trunkIds.length ? trunkIds[0] : 0;
    const stem = []; for (let i = 0; i < px.length; i++) if (ord[i] === 0) stem.push(i);
    const gap = H * (W.gap ?? .055), arms0 = W.arms ?? 5;
    let wk = 0;
    for (let y = Math.max(y0, gap); y < H * .96; y += gap * (.8 + rand() * .4), wk++) {
      if (rand() < (W.skip ?? 0)) continue;
      let si = stem[0]; for (const i of stem) if (Math.abs(py[i] - y) < Math.abs(py[si] - y)) si = i;
      const yf = Math.min(1, Math.max(0, (y - y0) / Math.max(crownH, 1e-3)));
      // the reach: the envelope's radius at this height (bisected along x)
      const prof = o.shape === 'layered' ? (x, yv) => x < .62 + .38 * (1 - yv) - .3 * Math.pow(yv, 3) : (x, yv) => env(x, yv, 0);
      let lo = 0, hi = 1.4; for (let it = 0; it < 12; it++) { const m = (lo + hi) / 2; if (prof(m, yf)) lo = m; else hi = m; }
      const arms = Math.max(2, arms0 + Math.round((rand() - .5) * 2));
      for (let a = 0; a < arms; a++) {
        const az = wk * 2.39996 + a / arms * 6.283 + (rand() - .5) * .6;
        const reach = R * lo * (.75 + rand() * .4) * (1 + lop * Math.cos(az - lopA));
        if (reach < D * .5) continue;
        const rise = (W.rise ?? .25) * (1 - yf * .5), cx = Math.cos(az), cz = Math.sin(az);
        let x = px[si], yy = py[si], z = pz[si], p = si, ux = cx * Math.cos(rise), uy = Math.sin(rise), uz = cz * Math.cos(rise);
        const steps = Math.max(1, Math.round(reach / D));
        for (let k = 0; k < steps; k++) {
          const t = k / steps;
          uy += -(o.sag ?? .12) * .35 * t + (W.tipUp ?? 0) * t * t; ux += (rand() - .5) * gn * .2; uz += (rand() - .5) * gn * .2;
          const l = Math.hypot(ux, uy, uz); ux /= l; uy /= l; uz /= l;
          x += ux * D; yy += uy * D; z += uz * D;
          p = add(x, yy, z, p, ux, uy, uz, 1);
          // side shoots in two ranks, shorter toward the tip
          if (k > 0 && k < steps - 1 && k % (W.side ?? 2) === 0) for (const sgn of [-1, 1]) {
            const sl = reach * (W.sideK ?? .32) * (1 - t * .6), sn = Math.max(1, Math.round(sl / D));
            let sx2 = x, sy2 = yy, sz2 = z, sp = p;
            const vx = ux * .5 - uz * sgn * .87, vz = uz * .5 + ux * sgn * .87;
            for (let q = 0; q < sn; q++) { sx2 += vx * D; sy2 += (-.12 - (o.sag ?? .12) * .4) * D; sz2 += vz * D; sp = add(sx2, sy2, sz2, sp, vx, -.1, vz, 2); }
          }
        }
      }
    }
    void main;
  }
  // ---- colonize
  const up = o.up ?? .06, droop = o.droop ? .55 : 0, sag = o.sag ?? 0;
  const sx = new Float32Array(4096), sy = new Float32Array(4096), sz = new Float32Array(4096), cnt = new Int32Array(4096);
  let bufN = 4096;
  for (let it = 0; it < (o.whorls ? 0 : o.iters ?? 120) && alivePts > 0; it++) {
    const N = px.length;
    if (N > bufN) break;
    sx.fill(0, 0, N); sy.fill(0, 0, N); sz.fill(0, 0, N); cnt.fill(0, 0, N);
    for (let q = 0; q < NP; q++) {
      if (!alive[q] || best[q] < 0) continue;
      const b = best[q], ex = ax[q] - px[b], ey = ay[q] - py[b], ez = az[q] - pz[b], l = Math.hypot(ex, ey, ez) || 1;
      sx[b] += ex / l; sy[b] += ey / l; sz[b] += ez / l; cnt[b]++;
    }
    let grew = 0;
    for (let b = 0; b < N; b++) {
      if (!cnt[b]) continue;
      let ux = sx[b], uy = sy[b], uz = sz[b], l = Math.hypot(ux, uy, uz);
      if (l < 1e-3) continue;
      ux /= l; uy /= l; uz /= l;
      // inertia (a shoot keeps some of its parent's heading), tropism and wander
      const thin = Math.min(1, ord[b] / 3), w = .35;
      ux += dx[b] * w; uy += dy[b] * w; uz += dz[b] * w;
      uy += up * (1 - thin * .5) - (droop ? droop * thin * thin : 0) - sag * thin;
      ux += (rand() - .5) * gn * .5; uy += (rand() - .5) * gn * .25; uz += (rand() - .5) * gn * .5;
      l = Math.hypot(ux, uy, uz); ux /= l; uy /= l; uz /= l;
      const nx = px[b] + ux * D, ny = py[b] + uy * D, nz = pz[b] + uz * D;
      if (ny < .15) continue;
      // (no second shoot where one already grew: a bud whose points sit just out of reach would sprout on the spot)
      let dup = false; for (const c of kids[b]) if ((px[c] - nx) ** 2 + (py[c] - ny) ** 2 + (pz[c] - nz) ** 2 < D * D * .25) { dup = true; break; }
      if (dup) continue;
      // a new shoot off the side of a branch is one order higher (the main line continues at the same order)
      // (the first shoot from a bud continues its branch; any later one is a side shoot, one order higher)
      const order = kids[b].length ? ord[b] + 1 : ord[b];
      add(nx, ny, nz, b, ux, uy, uz, Math.min(6, order));
      grew++;
    }
    if (!grew) break;
  }
  // ([whorls] the profile for a pine's layered crown is its outline, without the slabs: the whorls make the layers)
  if (o.shape === 'weeping') {
    const N = px.length;
    for (let i = 0; i < N; i++) {
      if (kids[i].length > 1 || ord[i] < 1 || py[i] < o.H * .35 || rand() < .15) continue;
      let p = i, x = px[i], y = py[i], z = pz[i];
      const len = Math.max(1, (py[i] - o.H * .1) * (.45 + rand() * .5)), steps = Math.max(2, Math.round(len / D));
      for (let k = 0; k < steps && y > o.H * .12; k++) { x += (rand() - .5) * D * .15; y -= D * .95; z += (rand() - .5) * D * .15; p = add(x, y, z, p, 0, -1, 0, Math.min(6, ord[i] + 1)); }
    }
  }
  // ---- radii: the pipe model, tips to trunk (children always come after their parents)
  const N = px.length, r = new Float32Array(N), pe = o.pipe ?? 2.4, tip = o.tipR ?? .012, below = new Uint16Array(N), hop = new Uint8Array(N).fill(255);
  for (let i = N - 1; i >= 0; i--) {
    if (!kids[i].length) { r[i] = tip; below[i] = 1; hop[i] = 0; continue; }
    for (const c of kids[i]) { below[i] = Math.min(65535, below[i] + below[c]); hop[i] = Math.min(hop[i], hop[c] + 1); }
    let s = 0; for (const c of kids[i]) s += Math.pow(r[c], pe);
    r[i] = Math.pow(s, 1 / pe);
  }
  // scaled so each stem's foot has its species' girth; the taper kept (a little extra flare in the lowest metre)
  const want = (o.trunkR ?? .3) * BEEF * (stems > 1 ? .72 : 1);
  let foot = 0; for (const t of trunkIds) foot = Math.max(foot, r[t]);
  // (the pipe model's girths as a share of the foot's, sharpened by the taper: twigs a centimetre or two, not the
  //  pipe model's pencil-thick ends — which drew the crown as a thicket of sticks)
  const taper = o.taper ?? 2;
  for (let i = 0; i < N; i++) r[i] = Math.max(.006, want * Math.pow(r[i] / Math.max(foot, 1e-4), taper) * (py[i] < 1 && ord[i] === 0 ? 1 + (1 - py[i]) * .12 : 1));
  // (a snag: its top broken off — every node above the break dropped)
  let cut = Infinity;
  if (o.dead) cut = Math.max(H * (.55 + rand() * .2), y0 + crownH * (.45 + rand() * .2));
  return { px, py, pz, par, ord, kids, r, D, N, trunkIds, cut, y0, crownH, holes, below, hop, dy };
}

// ------------------------------------------------------------------ branches from the skeleton
/** The skeleton as branches: each a run of nodes, the thickest child continuing its parent's line (pipe model). */
function branchesOf(sk) {
  const { kids, r, par, cut, py } = sk, out = [];
  const start = (i, parentBranch, limb) => {
    const pts = []; let n = i;
    if (par[i] >= 0) pts.push(par[i]);   // (a side branch starts at its parent node: no gap at the fork)
    for (;;) {
      if (py[n] > cut) break;
      pts.push(n);
      const ks = kids[n]; if (!ks.length) break;
      let main = ks[0]; for (const c of ks) if (r[c] > r[main]) main = c;
      for (const c of ks) if (c !== main) side.push([c, out.length, limb < 0 && parentBranch < 0 ? -2 : limb]);
      n = main;
    }
    return pts;
  };
  const side = [];
  for (const t of sk.trunkIds) { const pts = start(t, -1, -1); out.push({ pts, order: 0, limb: -1, parent: -1 }); }
  // (each first-order branch off a trunk is a "limb": every shoot off it inherits its id — the leaf colour by limb)
  let limbs = 0;
  while (side.length) {
    const [c, pb, limb] = side.shift();
    const L = limb === -2 ? limbs++ : limb;
    const pts = start(c, pb, L);
    if (pts.length >= 2) out.push({ pts, order: Math.min(6, out[pb].order + 1), limb: L, parent: pb });
  }
  return out;
}

/** A tapered tube along points (parallel-transport frames, smooth normals). */
function tube(P, radii, seg) {
  const n = P.length, pos = [], idx = [];
  let T = new THREE.Vector3().subVectors(P[1], P[0]).normalize();
  const N = Math.abs(T.y) < .9 ? new THREE.Vector3(0, 1, 0).cross(T).normalize() : new THREE.Vector3(1, 0, 0).cross(T).normalize();
  const T2 = new THREE.Vector3(), ax = new THREE.Vector3(), B = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    if (i > 0) {
      T2.subVectors(i < n - 1 ? P[i + 1] : P[i], i < n - 1 ? P[i - 1] : P[i - 1]).normalize();
      ax.crossVectors(T, T2); const l = ax.length();
      if (l > 1e-6) N.applyAxisAngle(ax.divideScalar(l), Math.acos(Math.max(-1, Math.min(1, T.dot(T2)))));
      T.copy(T2);
    }
    B.crossVectors(T, N).normalize();
    for (let k = 0; k < seg; k++) {
      const a = k / seg * Math.PI * 2, c = Math.cos(a) * radii[i], s = Math.sin(a) * radii[i];
      pos.push(P[i].x + N.x * c + B.x * s, P[i].y + N.y * c + B.y * s, P[i].z + N.z * c + B.z * s);
    }
  }
  for (let i = 0; i + 1 < n; i++) for (let k = 0; k < seg; k++) {
    const a = i * seg + k, b = i * seg + (k + 1) % seg, c = a + seg, d = b + seg;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

/** The polyline's rings spaced by its girth: a thick limb's rings close (its curve kept), a thin one's far apart. */
function resample(P, R, k, D) {
  if (P.length < 3) return [P, R];
  const q = [P[0]], qr = [R[0]]; let acc = 0;
  for (let i = 1; i < P.length - 1; i++) {
    acc += P[i].distanceTo(P[i - 1]);
    const step = Math.min(D * 3, Math.max(D * .7, R[i] * 9)) * k;
    if (acc >= step) { q.push(P[i]); qr.push(R[i]); acc = 0; }
  }
  q.push(P[P.length - 1]); qr.push(R[R.length - 1]);
  return [q, qr];
}
/** Chaikin-smoothed copy of a polyline with its radii (the colonized shoots zigzag a little; real limbs curve). */
function smooth(P, R, passes) {
  let p = P, r = R;
  for (let s = 0; s < passes && p.length > 2; s++) {
    const q = [p[0]], qr = [r[0]];
    for (let i = 0; i + 1 < p.length; i++) {
      q.push(p[i].clone().lerp(p[i + 1], .25), p[i].clone().lerp(p[i + 1], .75));
      qr.push(r[i] * .75 + r[i + 1] * .25, r[i] * .25 + r[i + 1] * .75);
    }
    q.push(p[p.length - 1]); qr.push(r[r.length - 1]);
    p = q; r = qr;
  }
  return [p, r];
}

// ------------------------------------------------------------------ light: shadow propagation (Palubicki et al.)
/** Each candidate's exposure (0–1): every foliage spot casts a pyramid of shadow down through a voxel grid. */
function exposure(spots, R, H, rand) {
  const v = Math.max(.35, Math.min(1.2, Math.max(R, H / 2) / 7)), nx = Math.ceil(2 * R / v) + 3, ny = Math.ceil(H / v) + 3;
  const grid = new Float32Array(nx * ny * nx), id = (i, j, k) => (j * nx + k) * nx + i;
  const cell = (s) => [Math.max(0, Math.min(nx - 1, Math.floor((s.x + R) / v) + 1)), Math.max(0, Math.min(ny - 1, Math.floor(s.y / v))), Math.max(0, Math.min(nx - 1, Math.floor((s.z + R) / v) + 1))];
  const Q = 4, a = .45, b = 2.;
  for (const s of spots) {
    const [i, j, k] = cell(s);
    for (let q = 1; q <= Q && j - q >= 0; q++) {
      const val = a * Math.pow(b, -q);
      for (let di = -q; di <= q; di++) for (let dk = -q; dk <= q; dk++) {
        const ii = i + di, kk = k + dk; if (ii < 0 || kk < 0 || ii >= nx || kk >= nx) continue;
        grid[id(ii, j - q, kk)] += val;
      }
    }
  }
  // (relative to the crown's own: the most shaded spot 0, a spot in the open 1 — a dense crown and a sparse one alike
  //  get a lit rim and a dark inside)
  const sh = spots.map((s) => { const [i, j, k] = cell(s); return grid[id(i, j, k)]; }), sorted = [...sh].sort((p, q) => p - q);
  const hi = Math.max(1e-3, sorted[Math.floor(sorted.length * .95)] || 0);
  spots.forEach((s, n) => { s.light = Math.max(0, Math.min(1, 1 - sh[n] / hi)); });
  void rand;
}

// ------------------------------------------------------------------ the model
const mixHex = (a, b, t) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();
const LEAF_CELLS = { broad: null, shrub: null, needle: NEEDLE_CELL.spruce, pine: NEEDLE_CELL.pine, scale: NEEDLE_CELL.scale, tuft: NEEDLE_CELL.tuft };

function build(rand, sk, o, lod, turn, colourAt, seed) {
  const H = o.H, R = o.R, leaf = o.leaf || { kind: 'broad' };
  const kind = leaf.kind || 'broad', needle = kind !== 'broad' && kind !== 'shrub';
  const branches = branchesOf(sk);
  const pos = (i) => new THREE.Vector3(sk.px[i], sk.py[i], sk.pz[i]);
  // ---- wood: the thicker branches at each level of detail (the twigs inside the leaves left out)
  const wood = new Builder(); wood.as(o.bark ?? BARK);
  const minR = (lod === 0 ? (o.twigR ?? (o.dead ? .012 : .035)) : lod === 1 ? .08 : .18) * Math.min(1, Math.max(.35, (o.trunkR ?? .3) / .4));
  let trunk = null;
  for (const br of branches) {
    const ids = br.pts.filter((i) => sk.py[i] <= sk.cut + 1e-3);
    if (ids.length < 2) continue;
    if (sk.r[ids[0]] < minR && br.order > 0) continue;
    // (a far model: the trunk and first limbs only)
    if (lod === 2 && br.order > 1) continue;
    let P = ids.map(pos), Rr = ids.map((i) => sk.r[i]);
    // drop the twig end thinner than the cut-off (its leaves hide it)
    let end = P.length; while (end > 2 && Rr[end - 1] < minR * .6) end--;
    P = P.slice(0, end); Rr = Rr.slice(0, end);
    if (lod > 0 && P.length > 3) { const keep = P.map((_, i) => i).filter((i) => i % 2 === 0 || i === P.length - 1); P = keep.map((i) => P[i]); Rr = keep.map((i) => Rr[i]); }
    [P, Rr] = smooth(P, Rr, lod === 0 && Rr[0] > .05 ? 1 : 0);
    [P, Rr] = resample(P, Rr, lod === 0 ? 1 : 2.2, sk.D);
    const r0 = Rr[0], seg = lod === 2 ? (r0 > .25 ? 5 : 3) : r0 > .35 ? (lod ? 6 : 9) : r0 > .14 ? (lod ? 5 : 7) : r0 > .06 ? (lod ? 4 : 5) : 3;
    const g = tube(P, Rr, seg);
    if (globalThis.__dbg) { const d = globalThis.__dbg; d.drawn = (d.drawn || 0) + 1; d.rings = (d.rings || 0) + P.length; }
    wood.add(g, new THREE.Matrix4(), o.trunk);
    if (br.order === 0 && !trunk) trunk = { pts: P.map((q) => q.clone()), radii: Rr.slice(), fork: sk.y0 / H };
  }
  if (o.dead) {
    const g = wood.build();
    if (turn === 2) g.rotateZ(.21);   // (the leaning one, as before)
    return lod === 2 ? g : { wood: g, leaves: null, trunk };
  }
  // ---- foliage spots: the shoot tips and the thin outer shoots (needles: all along the laterals)
  const spots = [];
  // (each branch's "unit": the branch system its foliage belongs to — the shoots off an order-U branch gather into its
  //  clumps, so the crown reads as masses on limbs with air between them, not one even skin)
  const U = o.unit ?? (needle ? 1 : H < 8 ? 1 : 2);
  branches.forEach((br, i) => { br.unit = br.order <= U ? i : branches[br.parent].unit; });
  const leafR = (needle ? .05 : .03) * Math.min(1, Math.max(.35, (o.trunkR ?? .3) / .4));
  for (const br of branches) {
    if (br.order === 0 && !needle) continue;
    const ids = br.pts;
    for (let j = 0; j < ids.length; j++) {
      const i = ids[j]; if (sk.py[i] > sk.cut) break;
      const last = j === ids.length - 1, thin = o.droop ? sk.dy[i] < -.9 : o.whorls && br.order === 0 ? sk.py[i] > H * (o.shape === 'narrowcone' ? .74 : .84) : o.whorls ? br.order >= 1 && j >= ids.length * (o.whorls.bare ?? .25) : sk.below[i] <= (needle ? 6 : 3) && sk.hop[i] <= (needle ? 6 : 3);
      if (!thin && !last) continue;
      if (needle && br.order === 0 && sk.py[i] < sk.y0) continue;
      if (o.droop && j % 2 && !last) continue;   // (a curtain: every other node)
      if (sk.py[i] < Math.max(.4, H * (o.leafFloor ?? .08))) continue;
      spots.push({ x: sk.px[i], y: sk.py[i], z: sk.pz[i], limb: br.limb, tip: last, order: br.order, unit: br.unit });
    }
  }
  exposure(spots, R * (1 + (o.lop || 0)), H, rand);
  if (globalThis.__dbg) Object.assign(globalThis.__dbg, { nodes: sk.N, tips: sk.kids.filter((k) => !k.length).length, spots: spots.length, lit: spots.filter((s) => s.light > .2).length, branches: branches.length, foot: sk.r[0], D: sk.D });
  // the crown's centre and reach (for the card normals: spherized, so the crown shades as one soft volume)
  const cc = new THREE.Vector3(); for (const s of spots) { cc.x += s.x; cc.y += s.y; cc.z += s.z; } if (spots.length) cc.divideScalar(spots.length); else cc.set(0, H * .6, 0);
  let rad = R * .5, radY = 1.5; for (const s of spots) { rad = Math.max(rad, Math.hypot(s.x - cc.x, s.z - cc.z)); radY = Math.max(radY, Math.abs(s.y - cc.y)); }
  // ---- clusters: spaced apart (a Poisson-disc pick, tips first and the sunniest first), the deep-shaded shed
  const leafScale = Math.min(1, Math.max(.24, H / 12)) * (leaf.size ?? 1);
  const cardHalf = (needle ? Math.min(.82, R * .34) : 1.55) * leafScale, space = cardHalf * (leaf.space ?? (needle ? .55 : .62));
  // clumps: each unit's shoot ends bucketed into cells about a clump across; a clump's cards at its spots' mean,
  // its exposure their mean — the deep-shaded clumps shed
  const shed = leaf.shed ?? (needle ? .1 : .22), cs = space * (leaf.clump ?? (needle ? 1.2 : 1.7));
  const buckets = new Map();
  for (const s of spots) {
    const k = `${s.unit}|${Math.floor(s.x / cs)},${Math.floor(s.y / cs)},${Math.floor(s.z / cs)}`;
    let b = buckets.get(k); if (!b) buckets.set(k, (b = { x: 0, y: 0, z: 0, l: 0, n: 0, limb: s.limb, pts: [] }));
    b.x += s.x; b.y += s.y; b.z += s.z; b.l += s.light; b.n++; b.pts.push(s);
  }
  const clusters = [];
  for (const b of buckets.values()) {
    const light = b.l / b.n;
    if (light < shed && rand() < .8) continue;
    if (b.n < 2 && rand() < (needle ? .2 : .45)) continue;   // (a lone shoot: often bare)
    const c = new THREE.Vector3(b.x / b.n, b.y / b.n, b.z / b.n);
    clusters.push({ p: c, size: (.85 + rand() * .3) * (1 + .18 * Math.min(1, (b.n - 1) / 5)), limb: b.limb, light, n: b.n, pts: b.pts });
  }
  if (globalThis.__dbg) globalThis.__dbg.clusters = clusters.length;
  for (const c of clusters) c.col = colourAt(c.p, c.limb, cc, rad, radY);
  if (lod === 1) mergeClusters(clusters, rand, needle ? 1.15 : 1.75);
  const leafKind = o.leafPart ?? (o.droop || kind === 'shrub' ? SHRUB : LEAF);
  if (lod === 2) {
    // far: a few crown masses over the clusters' extent
    wood.as(leafKind);
    const masses = o.shape === 'cone' || o.shape === 'narrowcone' ? 2 : 3;
    for (let m = 0; m < masses; m++) {
      const a = m * 2.1 + rand(), d = m ? rad * .35 : 0, col = colourAt(cc, -1, cc, rad, radY).c;
      wood.add(blob(0), M(cc.x + Math.cos(a) * d, cc.y + (m ? -radY * .2 : radY * .05), cc.z + Math.sin(a) * d, rad * (m ? .7 : .92), radY * (m ? .75 : 1), rad * (m ? .7 : .92)), col, 0, rand);
    }
    return wood.build();
  }
  wood.as(leafKind);
  const C = cardArrays(), qn = new THREE.Vector3(), p2 = new THREE.Vector3();
  const nAt = (p, lift = .25) => qn.set((p.x - cc.x) / rad, (p.y - cc.y) / radY + lift, (p.z - cc.z) / rad).normalize();
  const cell = LEAF_CELLS[kind];
  const uvOf = () => cell ? cell : [Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5];
  for (const c of clusters) {
    // its shade from its real exposure (the light it gets in the crown), the underside a touch darker again
    const top = (c.p.y - cc.y) / radY, under = o.fluff ? 1 : .84 + .16 * Math.min(1, Math.max(0, (top + .7) / 1.05));
    const shade = (lod ? .74 : .64) + (c.light ?? .6) * (lod ? .34 : .44);
    const k = new THREE.Color(c.col.c).multiplyScalar(shade * under);
    const size = (lod ? (c.half ?? cardHalf * 1.25 * c.size) * .92 : cardHalf * c.size) * (o.droop ? .9 : 1);
    const [u0, v0] = uvOf();
    if (o.droop) { p2.copy(c.p); p2.y -= size * .6; pushCard(C, p2, size * .5, size * 1.4, (rand() - .5) * .25, true, nAt(p2), u0, v0, k); }
    else pushCard(C, c.p, size * (needle ? 1.15 : 1), size, needle ? (rand() - .5) * .6 + (kind === 'needle' ? .0 : 0) : rand() * 6.283, false, nAt(c.p), u0, v0, k);
    if (!lod) {
      // a second, smaller clump beside it (outward and a little down), a shade darker: depth inside the mass
      const a = rand() * 6.283, d = size * (.45 + rand() * .3);
      p2.set(c.p.x + Math.cos(a) * d, c.p.y - size * (.1 + rand() * .3), c.p.z + Math.sin(a) * d);
      const [u1, v1] = uvOf();
      pushCard(C, p2, size * (.6 + rand() * .2), size * (o.droop ? .9 : .6 + rand() * .2), needle ? (rand() - .5) * .6 : rand() * 6.283, !!o.droop, nAt(p2), u1, v1, k.clone().multiplyScalar(.82 + rand() * .1));
      // a big clump: a third card out at one of its shoot ends (the clump's edge breaks into leaves at its own reach)
      if (c.pts && c.n > 3) {
        const q = c.pts[Math.floor(rand() * c.pts.length)];
        p2.set(q.x, q.y, q.z).lerp(c.p, .25);
        const [u2, v2] = uvOf();
        pushCard(C, p2, size * (.62 + rand() * .2), size * (.62 + rand() * .2), needle ? (rand() - .5) * .6 : rand() * 6.283, false, nAt(p2), u2, v2, k.clone().multiplyScalar(.92 + rand() * .14));
      }
      if (o.fruit && (c.light ?? 0) > .55 && rand() < .5) {
        p2.set(c.p.x + (rand() - .5) * size * .6, c.p.y - size * .2, c.p.z + (rand() - .5) * size * .6);
        pushCard(C, p2, size * .32, size * .32, rand() * 6.283, false, nAt(p2), Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, new THREE.Color(o.fruit).multiplyScalar(.85 + rand() * .3));
      }
    }
  }
  // a bush's fluff: clumps in three nested shells — small and dark inside, large and lit at the rim (user, 24 Nov)
  if (o.fluff && lod === 0) {
    const shells = [[.3, 7, .32, .55], [.62, 11, .42, .74], [.92, 15, .5, .96]];
    for (const [fr, n, sz, sh] of shells) for (let q = 0; q < n * o.fluff; q++) {
      const a = q * 2.39996 + rand() * .7, hf = rand() * 2 - 1, ring = Math.sqrt(Math.max(0, 1 - hf * hf * .8));
      const size = rad * sz * (.75 + rand() * .5);
      const p = new THREE.Vector3(cc.x + Math.cos(a) * rad * fr * ring, Math.max(size * .85, cc.y + hf * radY * fr * .9), cc.z + Math.sin(a) * rad * fr * ring);
      const k = new THREE.Color(colourAt(p, -1, cc, rad, radY).c).multiplyScalar(sh * (.9 + rand() * .2));
      pushCard(C, p, size, size * .85, (rand() - .5) * .5, true, nAt(p, .1), Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, k);
    }
  }
  const leaves = cardGeometry(C);
  if (trunk) { const ys = clusters.map((c) => c.p.y).sort((a, b) => a - b); trunk.crown = ys.length ? ys[Math.floor(ys.length * .03)] : H * .5; }
  void seed; void mixHex;
  return { wood: wood.build(), leaves, trunk };
}

/** The mid tier's foliage: the clusters gathered into about a third as many (k-means), each sized to its members' reach. */
function mergeClusters(list, rand, nearK) {
  const k = Math.max(3, Math.round(list.length / 3)), near = (m) => nearK * m.size;
  let seeds = list.filter((_, i) => i % 3 === 0).slice(0, k).map((c) => c.p.clone()), groups;
  for (let it = 0; it < 4; it++) {
    groups = seeds.map(() => []);
    for (const c of list) { let bi = 0, bd = Infinity; seeds.forEach((s, i) => { const d = s.distanceToSquared(c.p); if (d < bd) { bd = d; bi = i; } }); groups[bi].push(c); }
    seeds = groups.map((g, i) => g.length ? g.reduce((a, c) => a.add(c.p), new THREE.Vector3()).divideScalar(g.length) : seeds[i]);
  }
  const out = [];
  groups.forEach((g, i) => {
    if (!g.length) return;
    let half = 0, big = g[0], light = 0;
    for (const m of g) { half = Math.max(half, seeds[i].distanceTo(m.p) + near(m) * .95); if (m.size > big.size) big = m; light += m.light ?? .6; }
    out.push({ p: seeds[i], size: big.size, half: Math.max(half, near(big)), col: big.col, light: light / g.length });
  });
  list.length = 0; list.push(...out);
  void rand;
}

void skeletonCache;
