// Bocage (Long Valley visual pass, 9 Dec 2026 — user chose "bocage hedgerows and walls along the fields and lanes"; the
// photo look only): the Breton country lane between its banks. Along the rural ways (lanes, back roads, the secondary
// roads out of town), set back past the verge on both sides:
//   - a hedge bank: an earth bank (talus) ~0.8 m high, grassed, and on it a hedge of shrubs — lumpy rounded masses in
//     a few greens, hawthorn and elder in flower here and there, a gorse bush's yellow, bramble darker at the foot;
//   - or, in stretches (about a third, more on the higher ground), a dry-stone wall: a battered stone core with a row of
//     upright coping stones, a stone's face here and there standing proud;
//   - broken where a field gate opens (a pair of granite posts), at the junctions, the driveways, the houses, the woods,
//     the water, under the snow and on the island and the moor (their own walls).
// All into the tile's street-furniture builder (vertex colours, one draw for the tile, cast shadows): no new draw call.
//
//   t.bocage = yield* planBocage(city, t, opts)   graph-city.js _ruralTrees (profile.bocage, ?look=photo): the pieces
//   hedgePlants(t.bocage, push, tree, names)     the hedge's shrubs and trees into the tile's planting
//   drawBocage(t.kitM, world, t.bocage)           the banks, walls and gate posts into the street furniture
import * as THREE from '../../../../vendor/three.js';
import { due } from '../core/jobs.js';

const ROADS = new Set(['secondary', 'tertiary', 'unclassified', 'residential']);
const SEG = 3;   // m: the bank's pieces
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const H2 = (a, b) => hash(a * 157.31 + b * 31.7);

// ([cdb polish, 11 Dec] review item 45, "shrubs dark blobs; a flowering shrub white blobs": the masses a lighter, warmer
//  green; the blossom mostly cream and pink, the pure white rarer)
const GREENS = ['#4a6a32', '#557638', '#43602e', '#5e7d3c', '#4d6d34', '#3b5a2b'].map((c) => new THREE.Color(c));
const FLOWER = [['#f1efe6', .2], ['#e8dcc0', .3], ['#e3b8b8', .2], ['#e3c437', .18], ['#b26aa8', .12]].map(([c, w]) => [new THREE.Color(c), w]);
const STONES = ['#77746d', '#837f76', '#6c6963', '#8b867b', '#666660', '#7d7a70'].map((c) => new THREE.Color(c));
const _c = new THREE.Color();

/** A lumpy rounded shrub mass: an icosahedron stretched to (rx, ry, rz), its vertices jittered, normals from its centre. */
const ICO = (() => {
  const t = (1 + Math.sqrt(5)) / 2;
  const v = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map((p) => { const l = Math.hypot(...p); return p.map((x) => x / l); });
  const f = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  return { v, f };
})();
function blob(M, x, y, z, rx, ry, rz, yaw, col, seed, flowers) {
  const c = Math.cos(yaw), s = Math.sin(yaw), base = M.p.length / 3;
  for (let k = 0; k < 12; k++) {
    const [a, b, d] = ICO.v[k], j = .82 + .3 * H2(seed, k);
    const lx = a * rx * j, ly = b * ry * j, lz = d * rz * j;
    // (the flat underside: the mass sits on its bank)
    const yy = Math.max(ly, -ry * .35);
    // colour: lighter on top (the sun), darker low down, a flower or two on the upper half
    let cc = col;
    if (flowers && b > .2 && H2(seed, k + 40) < flowers[1]) cc = flowers[0];
    _c.copy(cc).multiplyScalar(.78 + .32 * (b * .5 + .5) + .1 * (H2(seed, k + 20) - .5));
    M.color(_c);
    M.vertex(x + lx * c + lz * s, y + yy, z - lx * s + lz * c, a * c + d * s, b, -a * s + d * c);
  }
  for (const [a, b, d] of ICO.f) M.tri(base + a, base + b, base + d);
}

/**
 * The bocage of tile t: city (GraphCity: world, onRoad, inWater, landAt, kit), t (its key, i, j, kitM). opts: profile.bocage
 * { walls: share of stone walls (.33), gate: m between field gates (~110), from/to: the heights it keeps between }.
 */
export function* planBocage(city, t, opts = {}) {
  const W = city.world, TILE = opts.TILE || 400, out = [];
  if (!W.G) return out;
  const x0 = t.i * TILE, z0 = t.j * TILE, x1 = x0 + TILE, z1 = z0 + TILE;
  const L = opts.LAND || {};
  const wallShare = opts.walls ?? .33, gateM = opts.gate ?? 110, maxY = opts.maxY ?? 700;
  let k = 0;
  for (const e of W.G.edges) {
    if (!ROADS.has(e.kind) || e.n < 2) continue;
    // (a quick reject: the edge's box against the tile)
    let ex0 = Infinity, ex1 = -Infinity, ez0 = Infinity, ez1 = -Infinity;
    for (let i = 0; i <= e.n; i++) { ex0 = Math.min(ex0, e.x[i]); ex1 = Math.max(ex1, e.x[i]); ez0 = Math.min(ez0, e.z[i]); ez1 = Math.max(ez1, e.z[i]); }
    if (ex1 < x0 - 10 || ex0 > x1 + 10 || ez1 < z0 - 10 || ez0 > z1 + 10) continue;
    const half = (W.wOf ? W.wOf(e) : 7) / 2 + (W.walkOf ? W.walkOf(e) || 0 : 0);
    const off = half + 2.4;   // (the verge, then the bank's middle)
    // the edge's length along, for the ends (junctions) and the stretches (wall or hedge)
    const cum = [0]; for (let i = 1; i <= e.n; i++) cum.push(cum[i - 1] + Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]));
    const total = cum[e.n]; if (total < 40) continue;
    const eid = (e.id ?? (e.x[0] * 7.31 + e.z[0] * 3.17)) | 0;
    for (const side of [-1, 1]) {
      // walk the edge in SEG pieces
      let i = 0;
      for (let s = 14; s + SEG < total - 14; s += SEG) {
        if ((++k & 31) === 0 && due()) yield;
        while (i < e.n - 1 && cum[i + 1] < s) i++;
        const f = (s - cum[i]) / Math.max(cum[i + 1] - cum[i], 1e-3);
        const ax = e.x[i] + (e.x[i + 1] - e.x[i]) * f, az = e.z[i] + (e.z[i + 1] - e.z[i]) * f;
        let j = i; while (j < e.n - 1 && cum[j + 1] < s + SEG) j++;
        const g = (s + SEG - cum[j]) / Math.max(cum[j + 1] - cum[j], 1e-3);
        const bx = e.x[j] + (e.x[j + 1] - e.x[j]) * g, bz = e.z[j] + (e.z[j + 1] - e.z[j]) * g;
        const dx = bx - ax, dz = bz - az, len = Math.hypot(dx, dz) || 1, tx = dx / len, tz = dz / len, nx = -tz * side, nz = tx * side;
        const px = ax + nx * off, pz = az + nz * off, qx = bx + nx * off, qz = bz + nz * off, mx = (px + qx) / 2, mz = (pz + qz) / 2;
        if (mx < x0 || mx >= x1 || mz < z0 || mz >= z1) continue;   // (the piece belongs to the tile its middle is in)
        // gaps: a field gate now and then (granite posts either side), the bridges, the junction mouths
        const gi = Math.floor(s / gateM), gs = (gi + .3 + .4 * H2(eid * side, gi)) * gateM, atGate = Math.abs(s - gs) < 2.2;
        if (e.bridges?.some(([a, b]) => i >= a - 1 && i <= b + 1)) continue;
        // keep clear: the road and others, water, houses and their yards, woods, the town's paving, snow, island, moor
        const land = city.landAt(mx, mz);
        if (land === L.woods || land === L.paved || land === L.plaza || land === L.yards || land === L.building || land === L.farmyard || land === L.water) continue;
        if (city.onRoad(mx, mz, 1.4) || city.onRoad(px, pz, 1.0) || city.onRoad(qx, qz, 1.0) || city.inWater(mx, mz)) continue;
        if (city.kit?.occupied?.(mx, mz, 1.5) || city.host?.buildingNear?.(mx, mz, 2)) continue;
        if (W.snowedAt?.(mx, mz) || W.volcanicAt?.(mx, mz) || W.moorAt?.(mx, mz) || W.desertAt?.(mx, mz, 0)) continue;
        const y0 = W.surfaceH(px, pz), y1 = W.surfaceH(qx, qz);
        if (!Number.isFinite(y0) || !Number.isFinite(y1) || Math.max(y0, y1) > maxY) continue;
        // (a cutting or an embankment: the road's level well off the ground's — no bank on a slope that steep)
        const ry = W.surfaceH(ax, az); if (Math.abs((y0 + y1) / 2 - ry) > 2.6) continue;
        // ([cdb polish 2, 12 Dec] owner: "a wooden gate on the grass by Port-Lanterne's quay") a field gate only where its hedge
        //  could stand — it was placed before the tests above, so gates stood alone in town, on the quays and by the water
        if (atGate) { if (Math.abs(s - gs) < SEG / 2 + .01 && s < gs && !city.urban?.(mx, mz) && !city.waterNear?.(mx, mz)) out.push({ gate: true, ax, az, nx, nz, tx, tz, off, at: gs - s }); continue; }
        // a stretch's kind: walls in about a third of the ~60 m stretches (more on the higher ground)
        const st = Math.floor(s / 60), high = Math.max(0, Math.min(1, ((y0 + y1) / 2 - 120) / 300));
        const wall = H2(eid * 3 + side, st) < wallShare + high * .25;
        out.push({ wall, px, py: y0, pz, qx, qy: y1, qz, nx, nz, seed: wall ? eid * 13 + s : eid * 17 + s * 3 + side, h: .7 + .25 * H2(eid * 17 + s * 3 + side, 1) });
      }
    }
  }
  return out;
}

/** The hedge on the banks: shrubs of the hedgerow on each bank piece's top (the tree engine's understory, so they look
 *  like the woods' edge), a hedgerow tree now and then. push(x, y, z, name, scale, seed); tree(x, z, seed). */
export function hedgePlants(pieces, push, tree, names) {
  for (const p of pieces) {
    if (p.wall || p.gate) continue;
    const len = Math.hypot(p.qx - p.px, p.qz - p.pz), tx = (p.qx - p.px) / len, tz = (p.qz - p.pz) / len;
    const fam = names[Math.floor(H2(Math.floor(p.px / 40) * 7.3 + Math.floor(p.pz / 40) * 3.1, 5) * names.length)];
    for (let k = 0; k < 2; k++) {
      if (H2(p.seed, 10 + k) < .08) continue;   // (a thin place in the hedge)
      const u = (k + .2 + .6 * H2(p.seed, 20 + k)) / 2 * len, b = (H2(p.seed, 30 + k) - .5) * .5;
      const x = p.px + tx * u + p.nx * b, z = p.pz + tz * u + p.nz * b, y = p.py + (p.qy - p.py) * u / len + p.h - .1;
      push(x, y, z, fam[Math.floor(H2(p.seed, 40 + k) * fam.length)], .55 + .27 * H2(p.seed, 50 + k), p.seed * 7 + k);
    }
    if (H2(p.seed, 60) < .045) tree(p.px + tx * len / 2 + p.nx * .2, p.pz + tz * len / 2 + p.nz * .2, p.seed);
  }
}

/** The banks, the walls and the gate posts of a tile's pieces, into M (the tile's street-furniture builder). */
export function drawBocage(M, W, pieces) {
  for (const p of pieces) {
    if (p.gate) gatePosts(M, W, p.ax, p.az, p.nx, p.nz, p.tx, p.tz, p.off, p.at);
    else if (p.wall) { stoneWall(M, p.px, p.py, p.pz, p.qx, p.qy, p.qz, p.nx, p.nz, p.seed); if (globalThis.BF_DEBUG_BOCAGE) globalThis.__bfWall ||= p; }
    else hedgeBank(M, p.px, p.py, p.pz, p.qx, p.qy, p.qz, p.nx, p.nz, p.seed, p.h);
  }
  return pieces.length;
}

/** An earth bank (a trapezoid, ~0.8 m high, 2.2 m at its foot) with a hedge of shrub masses on it, p → q. */
function hedgeBank(M, px, py, pz, qx, qy, qz, nx, nz, seed, h) {
  const len = Math.hypot(qx - px, qz - pz), tx = (qx - px) / len, tz = (qz - pz) / len, yaw = Math.atan2(tx, tz);
  const wb = 1.15, wt = .55;
  // the bank: two sloped faces and the top, a grass green darker at the foot (the bramble)
  const P = (a, b, y) => [a[0] + nx * b, y, a[1] + nz * b], A = [px, pz], B = [qx, qz];
  const rows = [[-wb, -.25, '#4a5a2c'], [-wt, h, '#647a38'], [wt, h, '#647a38'], [wb, -.25, '#4a5a2c']];
  for (let r = 0; r < 3; r++) {
    const [b0, y0, c0] = rows[r], [b1, y1, c1] = rows[r + 1];
    const v = [P(A, b0, py + y0), P(B, b0, qy + y0), P(B, b1, qy + y1), P(A, b1, py + y1)];
    const ex = v[1][0] - v[0][0], ey = v[1][1] - v[0][1], ez = v[1][2] - v[0][2], fx = v[3][0] - v[0][0], fy = v[3][1] - v[0][1], fz = v[3][2] - v[0][2];
    let ux = ey * fz - ez * fy, uy = ez * fx - ex * fz, uz = ex * fy - ey * fx; const ul = Math.hypot(ux, uy, uz) || 1; ux /= ul; uy /= ul; uz /= ul;
    const flip = uy < 0; if (flip) { ux = -ux; uy = -uy; uz = -uz; }
    const base = M.p.length / 3;
    for (let q = 0; q < 4; q++) { M.color(q < 2 ? c0 : c1); M.vertex(v[q][0], v[q][1], v[q][2], ux, uy, uz); }
    if (flip) { M.tri(base, base + 2, base + 1); M.tri(base, base + 3, base + 2); } else { M.tri(base, base + 1, base + 2); M.tri(base, base + 2, base + 3); }
  }
  // the bramble and the nettles at the bank's foot, darker: a low lumpy mass here and there (the shrubs are the
  // tree engine's: hedgePlants)
  if (H2(seed, 3) < .35) blob(M, px + (qx - px) * .5 + nx * (wb - .2), py + (qy - py) * .5 + .05, pz + (qz - pz) * .5 + nz * (wb - .2), .45, .38, .9 + .4 * H2(seed, 4), yaw, GREENS[5], seed, H2(seed, 5) < .3 ? [pickFlower(H2(seed, 6)), .3] : null);
}
const pickFlower = (r) => { let a = 0; for (const [c, w] of FLOWER) { a += w; if (r < a) return c; } return FLOWER[0][0]; };

/** A dry-stone wall p → q: a battered core following the ground (its ends at each end's height), a row of upright
 *  coping stones on it, leaning and uneven, a stone's face standing proud here and there. */
function stoneWall(M, px, py, pz, qx, qy, qz, nx, nz, seed) {
  const len = Math.hypot(qx - px, qz - pz), tx = (qx - px) / len, tz = (qz - pz) / len, yaw = Math.atan2(tx, tz);
  const h = 1.0, wb = .4, wt = .28;   // (half widths at the foot and the top: the batter)
  // the core: two battered faces and the top, p → q, each end at its own ground (a ribbon: no steps between pieces)
  const E = (a, b, y) => [a[0] + nx * b, y, a[1] + nz * b], A = [px - tx * .02, pz - tz * .02], B = [qx + tx * .02, qz + tz * .02];
  const face = (v, col, wx, wy, wz) => {   // (w: the way it should face — the winding turned to match)
    const ex = v[1][0] - v[0][0], ey = v[1][1] - v[0][1], ez = v[1][2] - v[0][2], fx = v[3][0] - v[0][0], fy = v[3][1] - v[0][1], fz = v[3][2] - v[0][2];
    let ux = ey * fz - ez * fy, uy = ez * fx - ex * fz, uz = ex * fy - ey * fx; const ul = Math.hypot(ux, uy, uz) || 1; ux /= ul; uy /= ul; uz /= ul;
    const flip = ux * wx + uy * wy + uz * wz < 0; if (flip) { ux = -ux; uy = -uy; uz = -uz; }
    const base = M.p.length / 3; M.color(col);
    for (let q = 0; q < 4; q++) M.vertex(v[q][0], v[q][1], v[q][2], ux, uy, uz);
    if (flip) { M.tri(base, base + 2, base + 1); M.tri(base, base + 3, base + 2); } else { M.tri(base, base + 1, base + 2); M.tri(base, base + 2, base + 3); }
  };
  const c0 = _c.copy(STONES[Math.floor(H2(seed, 2) * STONES.length)]).multiplyScalar(.82).clone();
  // (each face wound so its normal points out: from the wall's middle line)
  const out1 = [E(A, wb, py - .35), E(B, wb, qy - .35), E(B, wt, qy + h), E(A, wt, py + h)];
  const out2 = [E(B, -wb, qy - .35), E(A, -wb, py - .35), E(A, -wt, py + h), E(B, -wt, qy + h)];
  const top = [E(A, wt, py + h), E(B, wt, qy + h), E(B, -wt, qy + h), E(A, -wt, py + h)];
  face(out1, c0, nx, .3, nz); face(out2, c0, -nx, .3, -nz); face(top, c0, 0, 1, 0);
  // the coping: upright stones on edge, close set, uneven and leaning
  const n = Math.round(len / .27);
  for (let k = 0; k < n; k++) {
    const f = (k + .5) / n, u = f * len, x = px + tx * u, z = pz + tz * u, y = py + (qy - py) * f + h - .02;
    M.color(_c.copy(STONES[Math.floor(H2(seed, 10 + k) * STONES.length)]).multiplyScalar(.7 + .25 * H2(seed, 30 + k)));
    M.box(x, y, z, .5 + .12 * H2(seed, 50 + k), .2 + .2 * H2(seed, 70 + k), .13 + .08 * H2(seed, 90 + k), yaw + (H2(seed, 110 + k) - .5) * .5);
  }
  // a few face stones proud of the core, both faces, and lichen-pale ones
  for (let k = 0; k < 5; k++) {
    const u = (.08 + .84 * H2(seed, 130 + k)) * len, sd = k % 2 ? 1 : -1, hy = .05 + H2(seed, 150 + k) * (h - .35), f = u / len;
    M.color(_c.copy(STONES[Math.floor(H2(seed, 170 + k) * STONES.length)]).multiplyScalar(.78 + .35 * H2(seed, 190 + k)));
    const b = sd * (wb - (wb - wt) * hy / h + .02);
    M.box(px + tx * u + nx * b, py + (qy - py) * f + hy, pz + tz * u + nz * b, .1, .16 + .12 * H2(seed, 210 + k), .3 + .25 * H2(seed, 230 + k), yaw);
  }
}

/** A field gate's granite posts either side of the gap (centre at along-offset `at` from (ax, az)). */
function gatePosts(M, W, ax, az, nx, nz, tx, tz, off, at) {
  const P = [];
  for (const s of [-2.1, 2.1]) {
    const x = ax + tx * (at + s) + nx * (off - .6), z = az + tz * (at + s) + nz * (off - .6), y = W.surfaceH(x, z);
    if (!Number.isFinite(y)) continue;
    M.color('#8d877c'); M.box(x, y - .2, z, .32, 1.55, .32, Math.atan2(tx, tz));
    P.push([x, y, z]);
  }
  // ([11 Dec] user: "field gates in the hedgerows") the gate: five weathered bars and a brace, hung on the first post —
  // shut across the gap, or (two in five) swung back into the field
  if (P.length < 2) return;
  const [hx, hy, hz] = P[0], seed = Math.abs(Math.round(ax * 3.7 + az * 1.3)), open = (seed % 5) < 2;
  const a = open ? 1.25 : 0, cx = Math.cos(a), sx = Math.sin(a);
  const ux = tx * cx + nx * sx, uz = tz * cx + nz * sx, L = 3.75, yaw = Math.atan2(ux, uz);
  M.color(seed % 3 ? '#8a7558' : '#9a9384');   // (oak gone silver-grey, or a newer one still brown)
  for (let b = 0; b < 5; b++) { const y = hy + .25 + b * .26; M.box(hx + ux * (.2 + L / 2), y, hz + uz * (.2 + L / 2), .06, .09, L, yaw); }
  M.box(hx + ux * .28, hy + .2, hz + uz * .28, .09, 1.3, .1, yaw);
  M.box(hx + ux * (L + .1), hy + .2, hz + uz * (L + .1), .09, 1.3, .1, yaw);
  // the brace: from the hinge's foot to the latch's top, in short steps along the gate
  for (let k = 0; k < 6; k++) { const f = (k + .5) / 6; M.box(hx + ux * (.3 + f * (L - .3)), hy + .25 + f * 1.0 - .05, hz + uz * (.3 + f * (L - .3)), .05, .12, L / 6 + .05, yaw); }
}
