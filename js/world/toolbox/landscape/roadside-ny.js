// Upstate New York country-road edges (CNY, SKAN): the cross-section a town highway crew leaves behind, and what
// grows and stands in it.
//
//   road edge ─ sandy lip ─ mowed shoulder ─ foreslope ─ ditch bottom ─ backslope ─ berm ─ brush ─ fence line
//      0          .2            .9             1.9          2.5           3.1        3.8   4–6       5.5   (m from the edge)
//
// The ditch is its own strip mesh laid over the ground (the ground mesh's 12.8 m cells can't carry a 2 m swale): its
// bottom sits just on the ground and the berm rises above it, so the swale reads by its shape and shading wherever
// the ground beside the road is a shelf under the road (not on an embankment). Driveways cross it on a culvert.
//
// Brush (goldenrod, Queen Anne's lace, chicory, tall grass, cattails in the wet bottoms) and the utility poles go
// into a MeshBuilder; sumac thickets come from the tree engine (graph-city's _ruralTrees).
import * as THREE from '../../../../vendor/three.js';
import { hash } from '../core/mesh-builder.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------ the cross-section
/** The profile's stations: [m from the road edge, colour]; heights from profileY. */
const DITCH = [
  [.2, '#9a9479'],    // sandy lip: winter sand and gravel swept off the road
  // ([tester feedback 29 Nov] "harsh transitions": the stations closer in tone — the shoulder less lime, the bottom
  //  less dark — so the strip reads as one gently shaded swale, not bands)
  [.9, '#74944a'],    // mowed shoulder
  [1.9, '#6d8e43'],   // foreslope
  [2.5, '#62813e'],   // the bottom: damp, darker
  [3.1, '#6a8a41'],   // backslope
  [3.8, '#788f48'],   // the berm: rougher, unmowed
  [4.8, '#7ea045'],   // back down into the field
];
/** [out-west] The desert's: the same profile in red sand and gravel, the bottom a darker wash (no mown grass). */
/** [cdb polish, 11 Dec] Côte des Brumes' Breton lanes (review item 23, "a bright green strip along every road edge"): the
 *  same profile in a duller, darker summer green, the lip grey granite grit. */
export const DITCH_BRETON = ['#87826f', '#5d6e3f', '#58693a', '#4f6036', '#556639', '#5c6b3c', '#617440'];
export const DITCH_DESERT = ['#b4936c', '#b98258', '#b27a52', '#9f6b47', '#ad774f', '#b98459', '#c08a5c'];
/** Height at d m from the edge, given the road's surface rY and the ground's surface base. */
export function profileY(d, rY, base) {
  const bottom = base + .02, lip = rY - .05, shoulder = rY - .15, berm = base + .42;
  const P = [[.2, lip], [.9, shoulder], [1.9, bottom + (shoulder - bottom) * .38], [2.5, bottom], [3.1, bottom + .12], [3.8, berm], [4.8, base - .06]];
  if (d <= P[0][0]) return lip;
  for (let k = 1; k < P.length; k++) if (d <= P[k][0]) { const [d0, y0] = P[k - 1], [d1, y1] = P[k], t = (d - d0) / (d1 - d0); return y0 + (y1 - y0) * (t * t * (3 - 2 * t)); }
  return base;
}
/** Whether a ditch can be cut here: the ground a shelf under the road (not an embankment, not up at the road). */
export function ditchFits(rY, base) { const drop = rY - base; return drop > .22 && drop < 1.25; }

const _edge = new THREE.Color();
/** A smooth value noise (0–1) for the strips' slow shading. */
function smooth(x, z) {
  const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, f = (t) => t * t * (3 - 2 * t), H = (a, b) => hash(a * 127.1 + b * 311.7);
  const a = H(i, j), b = H(i + 1, j), c = H(i, j + 1), d = H(i + 1, j + 1), fu = f(u), fv = f(v);
  return a + (b - a) * fu + (c - a) * fv + (a - b - c + d) * fu * fv;
}
/**
 * The ditch strips: runs of stations along one side of a road. rows: [{ x, z, nx, nz, rY, base }] (nx, nz: outward);
 * consecutive rows join. Returns a BufferGeometry (vertex colours, smooth across the profile) or null.
 */
export function ditchGeometry(runs, palette = null) {
  const pos = [], nor = [], col = [], idx = [];
  const c = new THREE.Color();
  for (const rows of runs) {
    if (rows.length < 2) continue;
    const S = DITCH.length, v0 = pos.length / 3;
    for (const r of rows) {
      const ys = DITCH.map(([d]) => profileY(d, r.rY, r.base));
      for (let k = 0; k < S; k++) {
        const d = DITCH[k][0], y = ys[k];
        pos.push(r.x + r.nx * d, y, r.z + r.nz * d);
        // the profile's normal in the (out, up) plane, from its neighbours
        const ka = Math.max(0, k - 1), kb = Math.min(S - 1, k + 1), dd = DITCH[kb][0] - DITCH[ka][0], dy = ys[kb] - ys[ka], l = Math.hypot(dd, dy) || 1;
        const no = -dy / l, nu = dd / l;
        nor.push(r.nx * no, nu, r.nz * no);
        // ([tester feedback 29 Nov] "harsh transitions": the shade drifts along the road in a slow noise, not a new
        //  random shade every row; a muddy stretch fades in and out; and the strip's outer stations take on the ground
        //  beyond (r.edge: its cover's colour), so the strip's edge melts into the field instead of a line)
        const h = smooth(r.x * .11 + k * .7, r.z * .11), mud = smooth(r.x * .05 + 9.1, r.z * .05 - 3.3);
        c.set(palette ? palette[k] : DITCH[k][1]).multiplyScalar(.92 + h * .16);
        if (k === 3) c.lerp(new THREE.Color('#5d5a3e'), .35 * Math.max(0, Math.min(1, (mud - .55) / .2)));
        if (r.edge && k >= 4) c.lerp(_edge.set(r.edge), k === 4 ? .2 : k === 5 ? .5 : .88);
        col.push(c.r, c.g, c.b);
      }
    }
    for (let i = 0; i + 1 < rows.length; i++) for (let k = 0; k + 1 < S; k++) {
      const a = v0 + i * S + k, b = a + 1, d = a + S, e = d + 1;
      // wound to face up whichever side of the road (nx, nz outward)
      const flip = rows[i].side < 0;
      if (flip) idx.push(a, d, b, b, d, e); else idx.push(a, b, d, b, e, d);
    }
  }
  if (!idx.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeBoundingSphere();
  return g;
}

/** A corrugated steel culvert's end showing in the ditch beside a driveway: the pipe runs along the road (dir). */
export function culvertEnd(M, x, y, z, dx, dz, seed) {
  const r = .3 + seed * .1, L = .7;
  const a = V(x, y + r * .6, z), b = V(x + dx * L, y + r * .6, z + dz * L);
  M.color(seed < .5 ? '#8f9290' : '#7d7a70').beam(a, b, r * 1.9, r * 1.9);
  M.color('#2b2b28').beam(b.clone().addScaledVector(V(dx, 0, dz), -.05), b.clone().addScaledVector(V(dx, 0, dz), .02), r * 1.5, r * 1.5);   // the dark bore
}

// ------------------------------------------------------------------ brush (into a MeshBuilder)
// (user, 23 Nov: "simplify their models"): every blade, stem and head is one triangle — the verge's material draws
// both faces (graph-city vergeMat) — and every plant takes a height scale `s` (the placement varies it).
const blade = (M, x, y, z, a, h, w, lean, colour) => {
  const ca = Math.cos(a + 1.57) * w, sa = Math.sin(a + 1.57) * w, tx = x + Math.cos(a) * lean, tz = z + Math.sin(a) * lean;
  M.color(colour);
  M.triangle(V(x - ca, y - .03, z - sa), V(x + ca, y - .03, z + sa), V(tx, y + h, tz));
  return [tx, y + h, tz];
};
/** A small head: two crossed triangles (a plume, a seed head, a flower). */
const head = (M, x, y, z, a, w, h, colour) => {
  M.color(colour);
  for (const b of [a, a + 1.57]) { const c = Math.cos(b) * w / 2, d = Math.sin(b) * w / 2; M.triangle(V(x - c, y, z - d), V(x + c, y, z + d), V(x, y + h, z)); }
};
/** Goldenrod: a clump of stiff stems, each with an arching yellow plume (in bloom: it's September). */
export function goldenrod(M, x, y, z, seed, s = 1) {
  const n = 4 + Math.floor(seed * 4);
  for (let k = 0; k < n; k++) {
    const a = k * 2.4 + seed * 9, d = hash(seed * 7 + k) * .5, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d;
    const h = (.7 + hash(seed * 3 + k) * .65) * s, [tx, ty, tz] = blade(M, px, y, pz, a, h, .03, .08 + hash(k + seed) * .14, k % 3 ? '#5f7238' : '#6d7a3e');
    const going = hash(seed * 11 + k) < .2;
    head(M, tx + Math.cos(a) * .07, ty - .24, tz + Math.sin(a) * .07, a, .2, .28, going ? '#9c8840' : k % 2 ? '#c9ae46' : '#b89d3e');
  }
}
/** Queen Anne's lace (white, flat-topped umbels; some curled into brown bird's nests by now) and chicory (blue). */
export function laceAndChicory(M, x, y, z, seed, s = 1) {
  const n = 2 + Math.floor(seed * 3);
  for (let k = 0; k < n; k++) {
    const a = k * 2.1 + seed * 7, d = hash(seed * 5 + k) * .4, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d;
    const chicory = hash(seed * 13 + k) < .35, h = ((chicory ? .5 : .65) + hash(seed + k * 3) * .45) * s;
    const [tx, ty, tz] = blade(M, px, y, pz, a, h, .02, .06, '#6a7d45');
    if (chicory) head(M, tx, ty - .22, tz, a, .09, .2, '#8395c0');
    else { const nest = hash(seed * 17 + k) < .3; M.color(nest ? '#8b7552' : '#dedbd0'); const r = .12; M.triangle(V(tx - r, ty - .02, tz), V(tx + r * .5, ty - .02, tz + r * .87), V(tx + r * .5, ty - .02, tz - r * .87)); }
  }
}
/** Tall unmowed grass (orchard grass, timothy): blades past the knee, tan seed heads. */
export function tallGrass(M, x, y, z, seed, s = 1) {
  const n = 6 + Math.floor(seed * 6);
  for (let k = 0; k < n; k++) {
    const a = k * 2.4 + seed * 6, d = hash(seed * 9 + k) * .45;
    const h = (.4 + hash(seed * 4 + k) * .6) * s, tone = ['#7f9446', '#8e9a52', '#a8a064', '#6f8c40', '#b3a46c'][(k + Math.floor(seed * 5)) % 5];
    const [tx, ty, tz] = blade(M, x + Math.cos(a) * d, y, z + Math.sin(a) * d, a, h, .05 + hash(seed * 2 + k) * .03, .16 + hash(seed + k) * .2, tone);
    if (k % 3 === 0) blade(M, tx, ty - .16, tz, a, .18, .025, .02, '#b5a676');
  }
}
/** Cattails in a wet ditch bottom: straps and a brown head or two. */
export function cattails(M, x, y, z, seed, s = 1) {
  for (let k = 0; k < 6; k++) {
    const a = k * 2.4 + seed * 5, d = hash(seed * 3 + k) * .25;
    const h = (1 + hash(seed * 7 + k) * .6) * s, [tx, ty, tz] = blade(M, x + Math.cos(a) * d, y, z + Math.sin(a) * d, a, h, .035, .1, k % 2 ? '#6b7a3c' : '#7e8648');
    if (k === 0) M.color('#5a3e27').cylinder(tx, ty - .45, tz, .05, .22, 5);
  }
}

// ------------------------------------------------------------------ utility poles and wires
/** A wooden utility pole: weathered, a crossarm with three insulators, now and then a transformer can. */
export function utilityPole(M, x, y, z, yaw, seed) {
  const H = 10.5 + seed * 1.5, c = Math.cos(yaw), s = Math.sin(yaw);
  M.color(seed < .5 ? '#6e6152' : '#5f5446').cylinder(x, y - .5, z, .16, H + .5, 7, .11);
  const top = y + H, arm = (u) => [x + c * u, z - s * u];
  M.color('#6b5c49').box(x, top - .55, z, 2.4, .1, .1, yaw);
  for (const u of [-1.05, 0, 1.05]) { const [px, pz] = arm(u); M.color('#8c8e88').cylinder(px, u ? top - .5 : top - .1, pz, .05, .2, 5); }
  M.color('#4a4a46').box(x, top - 2.4, z, .06, .06, .3, yaw);   // the neutral's bracket
  if (seed > .72) { M.color('#8d9190').cylinder(x + s * .35, top - 2.1, z + c * .35, .24, .75, 8); }
  return { top, attach: [arm(-1.05), [x, z], arm(1.05)], neutral: [x, top - 2.4, z] };
}
/** The span between two poles: the primaries (three) and the neutral, each a sagging catenary of thin beams. */
export function wires(M, A, B) {
  M.color('#2a2a28');
  const span = (a, b, sag) => {
    const n = 6; let p = a;
    for (let k = 1; k <= n; k++) {
      const t = k / n, q = V(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t - sag * 4 * t * (1 - t), a.z + (b.z - a.z) * t);
      M.beam(p, q, .025, .025); p = q;
    }
  };
  for (let k = 0; k < 3; k++) span(V(A.attach[k][0], A.top - (k === 1 ? 0 : .38), A.attach[k][1]), V(B.attach[k][0], B.top - (k === 1 ? 0 : .38), B.attach[k][1]), .7);
  span(V(...A.neutral), V(...B.neutral), .9);
}

/** A low scrub clump on a canal bank (red osier dogwood, willow scrub, a sapling or two): a few leafy masses on
 *  thin stems, 0.6–1.6 m, greens with the first reds and yellows of September. */
export function scrubClump(M, x, y, z, seed, s = 1) {
  const n = 2 + Math.floor(seed * 3), tones = ['#4f6b33', '#5a7538', '#62773a', '#7d2f24', '#8f7a35', '#45612f', '#6e3a2a', '#77703a'];
  for (let k = 0; k < n; k++) {
    const a = k * 2.3 + seed * 7, d = .15 + hash(seed * 11 + k) * .55, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d;
    const h = (.5 + hash(seed * 5 + k) * 1.1) * s, w = (.4 + hash(seed * 3 + k) * .45) * Math.min(1.2, s);
    blade(M, px, y, pz, a, h * .55, .03, .08, hash(seed * 13 + k) < .5 ? '#7a3328' : '#5e4a36');   // (a stem)
    // a leafy mass (user, 26 Nov — the 4-sided pyramids, then mushrooms on stalks, read as toys): a low lumpy mound
    // sitting on the ground, leafy to the bottom, in three overlapping lumps of neighbouring tones
    const base = y - .05, mh = h * .85;
    for (let j = 0; j < 3; j++) {
      const b2 = j * 2.1 + a, off = j ? w * (.35 + hash(seed * 23 + k * 3 + j) * .25) : 0, sc = j ? .55 + hash(seed * 29 + k + j) * .25 : 1;
      const ox = px + Math.cos(b2) * off, oz = pz + Math.sin(b2) * off, ww = w * sc, hh = mh * sc;
      M.color(tones[Math.floor(hash(seed * 17 + k + j * 5) * tones.length)]);
      M.cylinder(ox, base, oz, ww * .72, hh * .38, 7, ww); M.cylinder(ox, base + hh * .38, oz, ww, hh * .36, 7, ww * .72); M.cylinder(ox, base + hh * .74, oz, ww * .72, hh * .26, 7, ww * .2);
    }
  }
}

/** [out-west] A desert verge's clump: sagebrush or rabbitbrush — low, rounded grey-green mounds on woody stems (the
 *  desert profile's stand-in for scrubClump's sumac and dogwood). */
export function sageClump(M, x, y, z, seed, s = 1) {
  const n = 1 + Math.floor(seed * 2.4), tones = ['#8f8e74', '#9a977c', '#85856b', '#a29c7c', '#948f66', '#aa9c62'];
  for (let k = 0; k < n; k++) {
    const a = k * 2.3 + seed * 7, d = .1 + hash(seed * 11 + k) * .5, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d;
    const h = (.28 + hash(seed * 5 + k) * .42) * s, w = (.28 + hash(seed * 3 + k) * .3) * Math.min(1.1, s);
    M.color(tones[Math.floor(hash(seed * 17 + k) * tones.length)]);
    M.cylinder(px, y - .05, pz, w * .7, h * .5, 8, w); M.cylinder(px, y + h * .45, pz, w, h * .35, 8, w * .7); M.cylinder(px, y + h * .8, pz, w * .7, h * .2, 8, w * .25);
  }
}

/** A road sign on its post (user, 23 Nov: cheap wins): 'speed' (a white plate, its black figures), 'curve' or 'deer'
 *  (a yellow diamond, a black symbol). yaw: the way it faces (toward the traffic it's for). */
export function roadSign(M, x, y, z, yaw, kind) {
  const c = Math.cos(yaw), s = Math.sin(yaw), fx = s * .05, fz = c * .05;   // (a nudge out of the plate's face)
  M.color('#8e9092').box(x, y, z, .07, 2.3, .07, yaw);
  if (kind === 'speed') {
    M.color('#f1f1ec').box(x, y + 1.75, z, .62, .78, .03, yaw);
    M.color('#1d1d1d').box(x + fx, y + 2.33, z + fz, .5, .08, .01, yaw).box(x + fx - c * .12, y + 1.9, z + fz + s * .12, .14, .26, .01, yaw).box(x + fx + c * .12, y + 1.9, z + fz - s * .12, .14, .26, .01, yaw);
    return;
  }
  // the diamond: a square turned 45° in the plate's plane (four triangles both ways), its black border and symbol
  const C = (u, v, d = 0) => new THREE.Vector3(x + c * u + fx * d, y + 1.95 + v, z - s * u + fz * d);
  M.color('#e8b923');
  for (const [a, b] of [[[0, .42], [.42, 0]], [[.42, 0], [0, -.42]], [[0, -.42], [-.42, 0]], [[-.42, 0], [0, .42]]]) { M.triangle(C(0, 0), C(...a), C(...b)); M.triangle(C(0, 0), C(...b), C(...a)); }
  M.color('#1d1d1d');
  if (kind === 'curve') { M.triangle(C(-.05, -.25, 1), C(.05, -.25, 1), C(.05, .1, 1)); M.triangle(C(-.05, -.25, 1), C(.05, .1, 1), C(-.05, .1, 1)); M.triangle(C(-.05, .1, 1), C(.18, .18, 1), C(.05, .25, 1)); }
  else { M.triangle(C(-.2, -.05, 1), C(.18, -.05, 1), C(.12, .08, 1)); M.triangle(C(-.2, -.05, 1), C(.12, .08, 1), C(-.15, .08, 1)); M.triangle(C(.12, .08, 1), C(.22, .25, 1), C(.16, .08, 1)); for (const u of [-.15, .1]) M.triangle(C(u, -.25, 1), C(u + .04, -.25, 1), C(u + .02, -.05, 1)); }
}

/** [fidelity step 10: the roadside kit] A delineator: a white flexible post at the shoulder with its reflector (amber on
 *  the left of the traffic, white on the right; it glows a little at night in the headlights' stead). */
export function delineator(M, x, y, z, yaw, amber = false) {
  M.color('#eeeeea').box(x, y, z, .1, 1.15, .05, yaw);
  M.color(amber ? '#e8a321' : '#f4f4f0').set({ aGlow: [.6] }).box(x, y + .85, z, .11, .22, .055, yaw).set({ aGlow: [0] });
}
/** A mile marker: a small green plate on a post, the mile in white (suggested). */
export function mileMarker(M, x, y, z, yaw) {
  const c = Math.cos(yaw), s = Math.sin(yaw);
  M.color('#7a7c7e').box(x, y, z, .06, 1.25, .06, yaw);
  M.color('#1f6a3d').box(x, y + 1.15, z, .3, .55, .02, yaw);
  M.color('#f2f2ee').box(x + s * .015, y + 1.25, z + c * .015, .12, .26, .01, yaw);
}
