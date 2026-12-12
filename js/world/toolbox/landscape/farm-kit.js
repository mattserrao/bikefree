// Toolbox landscape: the farm kit — the rural maps' fields and roadsides close up (CNY, SKAN; user, 22 Nov 2026:
// "grass + farms need to improve"; chose grass near the rider, 3D crops near the road, fences + stone walls, and the
// roadside verge). Early fall: the corn tall and gone tan, soybeans gold, hay cut and baled.
//   crops       standing corn (and soybeans) as alpha-cut row cards along the field's own rows, built per tile and
//               shown near the camera; beyond, the ground shader's rows carry on
//   bales       round bales on the hay fields and the cut stubble — straw, or wrapped white
//   roadside    along the country roads, in runs: a wire or a board fence where the land beside is pasture or hay,
//               an old fieldstone wall by the woods and the crops; a verge of mown grass tufts and wildflowers
//               (chicory, Queen Anne's lace, goldenrod, asters); the odd farm stand with pumpkins by a farmhouse
// Everything is built once per tile (static), the small near things in a mesh shown only near the camera.
import * as THREE from '../../../../vendor/three.js';
import { litMaterial } from '../materials/lit.js';
import { due } from '../core/jobs.js';
import { hash } from '../core/mesh-builder.js';
import { anchor } from '../core/shader-patch.js';   // [review 27 Nov] T8: a missing shader anchor throws

// ------------------------------------------------------------------ the GLSL noise, in JS (to agree with the ground)
const fract = (x) => x - Math.floor(x);
const gwH = (x, y) => fract(Math.sin(x * 127.1 + y * 311.7) * 43758.5453);
function gwN(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y); let fx = x - ix, fy = y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  const a = gwH(ix, iy), b = gwH(ix + 1, iy), c = gwH(ix, iy + 1), d = gwH(ix + 1, iy + 1);
  return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fy;
}
/** SKAN's WorldCover cropland (code 10): which crop the ground shader draws at (x, z), and its rows' heading. */
export function skanCrop(x, z) {
  // ([test ride 28 Nov] "farmers' fields are too precisely uniform": the fields' edges wander more (a second, finer
  //  warp), and each field's rows run its own way, not only east-west or north-south — graph-ground.js agrees)
  const ox = (gwN(x * .004, z * .004) - .5) * 130 + (gwN(x * .013 + 4, z * .013 + 4) - .5) * 26, oz = (gwN(x * .004 + 9, z * .004 + 9) - .5) * 130 + (gwN(x * .013 + 7, z * .013 + 7) - .5) * 26;
  const fx = Math.floor((x + ox) / 165), fz = Math.floor((z + oz) / 120);
  const f = gwH(fx + 7.3, fz + 7.3), g = gwH(fx - 2.7, fz - 2.7);
  return { crop: f < .3 ? 'corn' : f < .48 ? 'soy' : f < .62 ? 'hay' : f < .78 ? 'stubble' : 'plough', heading: g * Math.PI };
}
/** [test ride 28 Nov] How well a crop stands at (x, z), ~0.7–1.15: patchy stands — wetter and drier ground, thin
 *  corners — in the 3D rows and the ground shader alike (graph-ground.js cropGrow). */
export function cropGrow(x, z) { return .62 + .5 * (gwN(x * .025 + 1.3, z * .025 + 1.3) * .7 + gwN(x * .11 + 5.1, z * .11 + 5.1) * .3); }

// ------------------------------------------------------------------ crops
/** The row card texture: its top band left half corn (tall stalks, arching leaves, tassels, a few ears), right half
 *  soybeans; its bottom band ([11 Dec, Long Valley] user: "sunflowers") two variants of a row of sunflowers. */
function cropTexture() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const g = cv.getContext('2d');
  let s = 91; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  // corn: early fall, gone tan with some green left
  for (let k = 0; k < 13; k++) {
    const x = 10 + k * 19 + r() * 6, top = 18 + r() * 18, tan = r();
    const col = (a) => `rgb(${Math.round(150 + tan * 50 - a * 30)},${Math.round(135 + tan * 35 - a * 25)},${Math.round(70 + tan * 20 - a * 15)})`;
    g.strokeStyle = col(.2); g.lineWidth = 3; g.beginPath(); g.moveTo(x, 256); g.lineTo(x + (r() - .5) * 4, top); g.stroke();
    for (let l = 0; l < 7; l++) {
      const y = 220 - l * 26 - r() * 8, d = r() < .5 ? -1 : 1, L = 26 + r() * 18;
      g.strokeStyle = col(r() * .6); g.lineWidth = 3 + r() * 2;
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + d * L * .6, y - 16, x + d * L, y + 10 + r() * 10); g.stroke();
    }
    g.strokeStyle = col(.4); g.lineWidth = 2; for (let t = 0; t < 4; t++) { g.beginPath(); g.moveTo(x, top); g.lineTo(x + (t - 1.5) * 4, top - 12); g.stroke(); }
    if (r() < .8) { g.fillStyle = col(.5); g.beginPath(); g.ellipse(x + 4, 140 + r() * 30, 4, 14, .3, 0, 6.28); g.fill(); }
  }
  // soybeans: low, bushy, gold and tan, the pods brown
  for (let k = 0; k < 90; k++) {
    const x = 256 + r() * 256, y = 150 + r() * 100, gold = r();
    g.fillStyle = `rgb(${Math.round(190 + gold * 40)},${Math.round(160 + gold * 40)},${Math.round(60 + gold * 20)})`;
    g.beginPath(); g.ellipse(x, y, 8 + r() * 6, 5 + r() * 4, r() * 3, 0, 6.28); g.fill();
  }
  g.fillStyle = '#7a5a36'; for (let k = 0; k < 120; k++) { g.fillRect(256 + r() * 256, 175 + r() * 80, 2, 5); }
  // sunflowers (the bottom band, rows 256–511): stems, broad leaves, the heads turned to the morning sun — late summer,
  // the heads heavy and the outer leaves going brown
  for (let k = 0; k < 26; k++) {
    const x = 6 + k * 19.4 + r() * 6, top = 256 + 26 + r() * 26, brown = r() < .25;
    const green = (a) => brown ? `rgb(${120 - a * 20},${105 - a * 20},${50})` : `rgb(${Math.round(70 - a * 25)},${Math.round(115 - a * 30)},${Math.round(40 - a * 10)})`;
    g.strokeStyle = green(.3); g.lineWidth = 3.5; g.beginPath(); g.moveTo(x, 512); g.lineTo(x + (r() - .5) * 5, top + 12); g.stroke();
    for (let l = 0; l < 5; l++) {
      const y = 490 - l * 38 - r() * 10, d = l % 2 ? -1 : 1, L = 14 + r() * 8;
      g.fillStyle = green(r() * .6); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + d * L, y - 14, x + d * L * 1.3, y + 6); g.quadraticCurveTo(x + d * L * .5, y + 10, x, y); g.fill();
    }
    // the head: petals round a brown disc, a little foreshortened (turned toward the card's face)
    const hx = x + (r() - .5) * 4, hy = top + 4, R = 7 + r() * 3;
    g.fillStyle = brown ? '#b8902a' : '#f2c21c';
    for (let p = 0; p < 14; p++) { const a = p / 14 * 6.283; g.beginPath(); g.ellipse(hx + Math.cos(a) * R, hy + Math.sin(a) * R * .8, 4, 2, a, 0, 6.28); g.fill(); }
    g.fillStyle = '#4a2e14'; g.beginPath(); g.ellipse(hx, hy, R * .75, R * .62, 0, 0, 6.28); g.fill();
  }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
/** The crop cards' material: alpha-cut, two-sided, swaying a little at the top. */
export function cropMaterial(uTime) {
  const m = litMaterial({ map: cropTexture(), alphaTest: .5, side: THREE.DoubleSide });
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = uTime;
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uTime;')
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        float vy = uv.y >= .5 ? (uv.y - .5) * 2. : uv.y * 2.04;   /* (the card's own height: the corn/soy band is v .5–1, the sunflowers' v 0–.49) */
        if (vy > .5) { vec3 wp = (modelMatrix * vec4(position, 1.)).xyz; transformed.xz += vec2(sin(uTime * 1.7 + wp.x * .3 + wp.z * .2), cos(uTime * 1.3 + wp.z * .25)) * .07 * (vy - .5); }`);
  };
  m.customProgramCacheKey = () => 'farm-kit-crops-2';
  return m;
}
/**
 * The tile's crop cards: rows `per` m apart along the field's heading, one card every ~4 m of row, within the tile
 * (x0, z0, size). crop(x, z) → { crop: 'corn' | 'soy' | …, heading (rad, the rows' direction), per } | null.
 */
/** cropCards as a job (yields between the 12 m grid's columns when the frame's slice is used up): out.geo. */
export function* cropCardsJob(x0, z0, size, crop, groundH, out) {
  const it = cropCardsGen(x0, z0, size, crop, groundH);
  let r = it.next(); while (!r.done) { if (due()) yield; r = it.next(); }
  out.geo = r.value;
}
function* cropCardsGen(x0, z0, size, crop, groundH) {
  const pos = [], uv = [], nrm = [];
  const seen = new Map();
  const quad = (ax, az, bx, bz, ya, yb, h, u0, band) => {
    const v0 = band ? 0 : .5, v1 = band ? .49 : 1;   // (band 1: the sunflowers' half of the texture)
    const P = [[ax, ya, az], [bx, yb, bz], [bx, yb + h, bz], [ax, ya + h, az]], U = [[u0, v0], [u0 + .5, v0], [u0 + .5, v1], [u0, v1]];
    const nx = -(bz - az), nz = bx - ax, l = Math.hypot(nx, nz) || 1;
    for (const k of [0, 1, 2, 0, 2, 3]) { pos.push(...P[k]); uv.push(...U[k]); nrm.push(nx / l, .35, nz / l); }
  };
  // sample the tile on a 12 m grid for fields; each field's rows are laid on its own lattice
  for (let gx = x0; gx < x0 + size; gx += 12) for (let gz = z0; gz < z0 + size; gz += 12) {
    yield;   // (a 12 m cell: the job checks its slice here)
    const c = crop(gx + 6, gz + 6); if (!c || (c.crop !== 'corn' && c.crop !== 'soy' && c.crop !== 'sunflower')) continue;
    const ux = Math.cos(c.heading), uz = Math.sin(c.heading), vx = -uz, vz = ux, per = c.per || (c.crop === 'corn' ? .9 : c.crop === 'sunflower' ? .8 : .76);
    const corn = c.crop === 'corn', sun = c.crop === 'sunflower', h = corn ? 2.5 : sun ? 1.75 : .75, seg = corn ? 4 : sun ? 4 : 3;
    // rows crossing this 12 m cell: in the field's frame
    const cu = (gx + 6) * ux + (gz + 6) * uz, cv0 = (gx + 6) * vx + (gz + 6) * vz;
    for (let rv = Math.ceil((cv0 - 8.5) / per) * per; rv < cv0 + 8.5; rv += per) {
      for (let ru = Math.floor((cu - 8.5) / seg) * seg; ru < cu + 8.5; ru += seg) {
        const key = `${Math.round(ru / seg)},${Math.round(rv / per)},${c.crop}`; if (seen.has(key)) continue;
        const mx = ru * ux + rv * vx + ux * seg / 2, mz = ru * uz + rv * vz + uz * seg / 2;
        if (mx < x0 || mx >= x0 + size || mz < z0 || mz >= z0 + size) continue;
        const cc = crop(mx, mz); if (!cc || cc.crop !== c.crop) continue;
        seen.set(key, 1);
        const j = (hash(mx * 1.7 + mz * .3) - .5) * .25, ax = ru * ux + rv * vx, az = ru * uz + rv * vz, bx = ax + ux * seg, bz = az + uz * seg;
        // ([test ride 28 Nov] not every row alike: the stand's height follows the ground's patchiness, a run missing now
        //  and then where it's thin)
        const grow = cropGrow(mx, mz), hr = hash(mx * .37 + mz * 1.9);
        if (hr < .03 + Math.max(0, .82 - grow) * .6) continue;
        quad(ax + vx * j, az + vz * j, bx + vx * j, bz + vz * j, groundH(ax, az) - .05, groundH(bx, bz) - .05, h * grow * (.9 + hash(mx + mz) * .2), sun ? (hash(mx * 3.1 + mz) < .5 ? 0 : .5) : corn ? 0 : .5, sun ? 1 : 0);
      }
    }
  }
  if (!pos.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.computeBoundingSphere();
  return g;
}

// ------------------------------------------------------------------ bales, fences, walls, verge (into a MeshBuilder)
/** A round bale lying on its side: straw (rolled rings at the ends) or wrapped in white plastic. */
export function bale(M, x, y, z, yaw, wrapped, seed) {
  const c = Math.cos(yaw), s = Math.sin(yaw), r = .75, L = 1.2;
  // (wrap: mostly white, some green or black — user, 23 Nov cheap wins)
  const wrapC = seed < .55 ? '#eceeea' : seed < .7 ? '#dfe3e0' : seed < .85 ? '#4f6b45' : '#25282a';
  const body = wrapped ? wrapC : seed < .5 ? '#c8a964' : '#b9995a', end = wrapped ? wrapC : '#a8884c';
  const A = new THREE.Vector3(x - c * L / 2, y + r - .05, z + s * L / 2), B = new THREE.Vector3(x + c * L / 2, y + r - .05, z - s * L / 2);
  M.color(body).beam(A, B, r * 1.85, r * 1.85);
  M.color(end).beam(A.clone().lerp(B, -.01), A.clone().lerp(B, .04), r * 1.5, r * 1.5).beam(B.clone().lerp(A, .04), B.clone().lerp(A, -.01), r * 1.5, r * 1.5);
}
/** [cdb polish, 11 Dec] A round bale as a round bale (Côte des Brumes' Breton kit; bale() is a box): a 12-sided drum
 *  lying on its side, ~1.5 m across and 1.2 m long, its curved face a little lighter on top; the ends the rolled straw's
 *  rings (a darker centre); wrapped ones in plastic, the ends puckered. */
export function roundBale(M, x, y, z, yaw, wrapped, seed) {
  const r = .74 + seed * .06, L = 1.2, N = 12, c = Math.cos(yaw), s = Math.sin(yaw), cy = y + r - .06;
  const wrapC = seed < .55 ? '#e6e8e3' : seed < .7 ? '#d9ddd9' : seed < .85 ? '#4c6643' : '#26292b';
  const body = new THREE.Color(wrapped ? wrapC : seed < .5 ? '#bfa266' : '#b39860'), endC = new THREE.Color(wrapped ? wrapC : '#a68a55'), core = new THREE.Color(wrapped ? wrapC : '#8f7546');
  const ax = c, az = -s;   // (along the drum)
  const P = (a, u, rr) => { const ca = Math.cos(a), sa = Math.sin(a); return [x + ax * u + (-az) * ca * rr, cy + sa * rr, z + az * u + ax * ca * rr]; };
  const tmp = new THREE.Color();
  // the curved face
  for (let k = 0; k < N; k++) {
    const a0 = k / N * Math.PI * 2, a1 = (k + 1) / N * Math.PI * 2, am = (a0 + a1) / 2, base = M.p.length / 3;
    tmp.copy(body).multiplyScalar(.82 + .22 * (Math.sin(am) * .5 + .5) + (hash(seed * 31 + k) - .5) * .06); M.color(tmp);
    const nx = -az * Math.cos(am), ny = Math.sin(am), nz = ax * Math.cos(am);
    for (const [a, u] of [[a0, -L / 2], [a0, L / 2], [a1, L / 2], [a1, -L / 2]]) { const p = P(a, u, r); M.vertex(p[0], p[1], p[2], nx, ny, nz); }
    M.tri(base, base + 1, base + 2); M.tri(base, base + 2, base + 3);   // (outward: counter-clockwise seen from outside)
  }
  // the two ends: a fan of rings, darker at the core
  for (const e of [-1, 1]) {
    const u = e * L / 2, base = M.p.length / 3;
    M.color(core); { const p = P(0, u + e * .01, 0); M.vertex(p[0], p[1], p[2], ax * e, 0, az * e); }
    for (let k = 0; k <= N; k++) { const a = k / N * Math.PI * 2, p = P(a, u, r * (wrapped ? .97 : 1)); tmp.copy(endC).multiplyScalar(.9 + .14 * hash(seed * 17 + k)); M.color(tmp); M.vertex(p[0], p[1], p[2], ax * e, 0, az * e); }
    for (let k = 0; k < N; k++) { if (e > 0) M.tri(base, base + 2 + k, base + 1 + k); else M.tri(base, base + 1 + k, base + 2 + k); }
  }
}
const FLOWERS = ['#8090b8', '#d9d5c8', '#c2a444', '#8a7aa6', '#cfcabc', '#a98a3e'];   // (muted, September: user, 23 Nov)
/** A clump of roadside wildflowers (chicory blue, Queen Anne's lace white, goldenrod, asters), or a grass tuft. */
export function verge(M, x, y, z, seed, flower, s = 1) {
  // grass: a tuft of thin blades, leaning out; a flower clump: stems with a head each (one triangle each: the verge's
  // material draws both faces — user, 23 Nov: "simplify their models")
  const n = flower ? 3 : 3 + Math.floor(seed * 4), V = THREE.Vector3;
  for (let k = 0; k < n; k++) {
    const a = k * 2.4 + seed * 6, d = .05 + hash(seed * 9 + k) * .2, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d;
    const h = (flower ? .4 + hash(seed * 3 + k) * .5 : .15 + hash(seed * 5 + k) * .3) * s, w = flower ? .02 : .04, lean = .1 + hash(seed + k) * .16;
    const ca = Math.cos(a + 1.57) * w, sa = Math.sin(a + 1.57) * w, tx = px + Math.cos(a) * lean, tz = pz + Math.sin(a) * lean;
    M.color(flower ? '#6f8650' : ['#5a7a3c', '#6a8644', '#7e8f4a', '#9a9a5a'][(k + Math.floor(seed * 4)) % 4]);
    M.triangle(new V(px - ca, y - .02, pz - sa), new V(px + ca, y - .02, pz + sa), new V(tx, y + h, tz));
    if (flower) { M.color(FLOWERS[Math.floor(hash(seed * 7) * FLOWERS.length + (k % 2)) % FLOWERS.length]); const r = .07; M.triangle(new V(tx - r, y + h - .03, tz), new V(tx + r * .5, y + h - .03, tz + r * .87), new V(tx + r * .5, y + h - .03, tz - r * .87)); }
  }
}
/** One fence or wall bay from a to b (ground heights ya, yb): 'wire' | 'board' | 'stone'. */
export function bay(M, kind, a, b, ya, yb, seed) {
  const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz); if (L < .3) return;
  const yaw = Math.atan2(dx, dz);
  if (kind === 'stone') {
    // an old fieldstone wall: grey stones piled ~0.8 m, lichen-pale and mossy, tumbling here and there
    const n = Math.max(2, Math.round(L / .55));
    for (let k = 0; k < n; k++) {
      const t = (k + .5) / n, x = a.x + dx * t, z = a.z + dz * t, y = ya + (yb - ya) * t, h0 = hash(seed * 31 + k);
      const tumble = hash(seed * 7 + Math.floor(k / 4)) < .12;
      M.color(['#8d8a82', '#9a968c', '#7e7b74', '#a29d90', '#86836f'][Math.floor(h0 * 5)]).box(x + (h0 - .5) * .1, y - .15, z, .55 + h0 * .25, tumble ? .3 : .45 + h0 * .2, .55 + h0 * .2, yaw + h0);
      if (!tumble && h0 > .35) M.color(h0 > .8 ? '#6f7a52' : '#999488').box(x, y + .3 + h0 * .1, z + (h0 - .5) * .1, .42, .3, .45, yaw - h0);
    }
    return;
  }
  const post = kind === 'board' ? '#ece9e0' : '#6b5a45';
  M.color(post).box(a.x, ya - .2, a.z, .12, kind === 'board' ? 1.55 : 1.45, .12, yaw);
  const rails = kind === 'board' ? [.5, .9, 1.25] : [.45, .8, 1.15];
  M.color(kind === 'board' ? '#ece9e0' : '#7d7f7a');
  for (const h of rails) {
    const A = new THREE.Vector3(a.x, ya + h, a.z), B = new THREE.Vector3(b.x, yb + h, b.z);
    if (kind === 'board') M.beam(A, B, .04, .14); else M.beam(A, B, .015, .015);
  }
}
/** A farm stand at a farmhouse's drive: a small roofed table, pumpkins and squash on it and in front, a sign. */
export function farmStand(M, x, y, z, yaw) {
  const c = Math.cos(yaw), s = Math.sin(yaw), at = (a, b) => [x + a * c + b * s, z - a * s + b * c];
  M.color('#8a6a48');
  for (const [a, b] of [[-1.2, -.5], [1.2, -.5], [-1.2, .5], [1.2, .5]]) { const [px, pz] = at(a, b); M.box(px, y - .2, pz, .1, 2.2, .1, yaw); }
  { const [px, pz] = at(0, 0); M.box(px, y + .75, pz, 2.6, .08, 1.2, yaw); M.color('#7a2a22').box(px, y + 1.95, pz, 2.9, .1, 1.6, yaw); }
  { const [px, pz] = at(0, -1.6); M.color('#f1ede2').box(px, y - .1, pz, 1.1, .7, .06, yaw); M.color('#6b5a45').box(px, y - .3, pz, .08, .5, .08, yaw); }
  for (let k = 0; k < 9; k++) {
    const h0 = hash(x * 3 + k), [px, pz] = at((h0 - .5) * 2.2, k < 4 ? 0 : -.9 - hash(z + k) * .5), on = k < 4 ? .83 : 0, r = .2 + hash(k + z) * .14;
    M.color(h0 < .7 ? '#d9772a' : h0 < .85 ? '#e9dcb2' : '#5b7a3a').cylinder(px, y + on, pz, r, r * 1.3, 8, r * .8);
  }
}

/** A hay wagon: a flat rack on four wheels, a tongue, a few square bales stacked on it (user, 23 Nov: cheap wins). */
export function hayWagon(M, x, y, z, yaw, seed) {
  const c = Math.cos(yaw), s = Math.sin(yaw), at = (u, v) => [x + s * u + c * v, z + c * u - s * v];
  M.color('#7a6048').box(x, y + .75, z, 2.2, .12, 4.6, yaw);
  M.color('#6b5340'); for (const v of [-1.05, 1.05]) { const [ax, az] = at(-2.3, v); M.box(ax, y + .85, az, .1, 1.4, .1, yaw); const [bx, bz] = at(2.3, v); M.box(bx, y + .85, bz, .1, 1.4, .1, yaw); }
  M.color('#2a2a2a'); for (const u of [-1.6, 1.6]) for (const v of [-1, 1]) { const [wx, wz] = at(u, v); M.cylinder(wx, y + .05, wz, .35, .15, 10); }
  M.color('#5a4a3a'); { const [tx, tz] = at(3.3, 0); M.box(tx, y + .4, tz, .1, .1, 1.6, yaw); }
  const n = 3 + Math.floor(seed * 5);
  for (let k = 0; k < n; k++) { const [bx, bz] = at(-1.6 + (k % 3) * 1.1, (Math.floor(k / 3) % 2 ? .5 : -.5)); M.color(k % 2 ? '#c8ad68' : '#bfa25e').box(bx, y + .81 + Math.floor(k / 6) * .4, bz, .9, .4, .45, yaw); }
}
