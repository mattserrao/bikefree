// The salt flat's crust as geometry [route polish 2, 17 Dec 2026] (owner, on Uyuni: "make a 3D model of the salt formations").
// Each plate of the flat is a cell of a jittered hexagon pattern; its rim is raised here in rings of crust, the crest on the cell's
// edge (shared with the next plate, so there is no gap), the foot just under the flat. salt-flat.js draws the same cells in its
// shader: both read one table of random numbers (saltTable) and the same three functions (saltCells, saltNoise, saltH), which are
// written twice below, in GLSL and in JS. Change one, change the other: test/salt-ridges.test.mjs holds the JS to the geometry.
import * as THREE from '../../../../vendor/three.js';

export const PLATE_M = 2.1;   // (a decimal point always: it goes into GLSL as a float) [uyuni treatment, 24 Dec 2026] (1.35 before: a little larger than life, so that the six sides read from the saddle; and laid more evenly, .52 before)
const N = 256, JIT = .34; export const WARP = .13;
/** How far the ridges reach (m) and how finely those by the rider are made, by graphics setting. */
export const RIDGE_REACH = { low: { r: 14, fineM: 3 }, balanced: { r: 28, fineM: 11 }, high: { r: 38, fineM: 15 }, ultra: { r: 46, fineM: 19 } };

let table = null;
export function saltTable() {
  if (table) return table;
  const data = new Uint8Array(N * N * 4); let a = 6404;
  for (let i = 0; i < data.length; i++) { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; data[i] = (t ^ (t >>> 14)) & 255; }
  const texture = new THREE.DataTexture(data, N, N, THREE.RGBAFormat); texture.minFilter = texture.magFilter = THREE.NearestFilter; texture.wrapS = texture.wrapT = THREE.RepeatWrapping; texture.needsUpdate = true;
  return (table = { data, texture });
}

export const SALT_GLSL = /* glsl */`
  uniform sampler2D uSaltTab;
  vec4 saltT(vec2 k) { return texelFetch(uSaltTab, ivec2(mod(k, ${N}.)), 0); }
  vec2 saltNoise(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(saltT(i).zw, saltT(i + vec2(1., 0.)).zw, f.x), mix(saltT(i + vec2(0., 1.)).zw, saltT(i + 1.).zw, f.x), f.y); }
  // the plate at P: distance to its nearest edge (in plates), the direction to that edge, a random number of its own
  vec4 saltCells(vec2 P) {
    vec2 p = P / ${PLATE_M} + (saltNoise(P * .9) - .5) * ${WARP}; float row = floor(p.y / .866 + .5), d1 = 9., d2 = 9.; vec2 c1 = vec2(0.), c2 = vec2(0.); float id = 0.;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
      float r = row + float(j); vec2 k = vec2(floor(p.x - r * .5 + .5) + float(i), r); vec4 t = saltT(k);
      vec2 c = vec2(k.x + r * .5, r * .866) + (t.xy - .5) * ${JIT}; float d = distance(p, c);
      if (d < d1) { d2 = d1; c2 = c1; d1 = d; c1 = c; id = t.z; } else if (d < d2) { d2 = d; c2 = c; }
    }
    vec2 n = normalize(c2 - c1 + 1e-5);
    return vec4(abs(dot((c1 + c2) * .5 - p, n)), n, id);
  }
  // the crust's height at P (m), td metres from the wheel track
  float saltH(vec2 P, float td) { return (.024 + .038 * saltNoise(P * 1.3).x) * (.55 + .85 * saltNoise(P * .17 + 9.).y) * (.62 + .76 * saltNoise(P * 6.3).y) * mix(.1, 1., smoothstep(1.2, 3.2, td)); }
`;

const D = saltTable().data, T = (x, y, c) => D[((y & 255) << 10) | ((x & 255) << 2) | c] / 255;   // (N = 256)
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const noise1 = (x, y, c) => {
  const i = Math.floor(x), j = Math.floor(y), r0 = (j & 255) << 10, r1 = ((j + 1) & 255) << 10, k0 = ((i & 255) << 2) | c, k1 = (((i + 1) & 255) << 2) | c; let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g);
  return ((D[r0 | k0] * (1 - f) + D[r0 | k1] * f) * (1 - g) + (D[r1 | k0] * (1 - f) + D[r1 | k1] * f) * g) / 255;
};
export const saltNoise = (x, y) => [noise1(x, y, 2), noise1(x, y, 3)];
export function trackD(track, x, z) {
  let d = 1e4;
  for (let i = 0; i + 1 < track.length; i++) { const a = track[i], ex = track[i + 1].x - a.x, ez = track[i + 1].y - a.y, t = Math.max(0, Math.min(1, ((x - a.x) * ex + (z - a.y) * ez) / (ex * ex + ez * ez || 1))); d = Math.min(d, Math.hypot(x - a.x - ex * t, z - a.y - ez * t)); }
  return d;
}
export const saltH = (x, z, td) => (.024 + .038 * noise1(x * 1.3, z * 1.3, 2)) * (.55 + .85 * noise1(x * .17 + 9, z * .17 + 9, 3)) * (.62 + .76 * noise1(x * 6.3, z * 6.3, 3)) * (.1 + .9 * smooth(1.2, 3.2, td));

const site = (col, row) => [col + row * .5 + (T(col, row, 0) - .5) * JIT, row * .866 + (T(col, row, 1) - .5) * JIT];
/** A plate's corners, in the pattern's own (unwarped) plane: its site's Voronoi cell. */
export function plate(col, row) {
  const [cx, cy] = site(col, row); let poly = [[cx - 2, cy - 2], [cx + 2, cy - 2], [cx + 2, cy + 2], [cx - 2, cy + 2]];
  for (let j = -2; j <= 2; j++) for (let i = -2 - Math.ceil(j / 2); i <= 2 - Math.floor(j / 2); i++) {
    if (!i && !j) continue;
    const [sx, sy] = site(col + i, row + j), nx = sx - cx, ny = sy - cy, w = (nx * (sx + cx) + ny * (sy + cy)) / 2, out = [];
    for (let k = 0; k < poly.length; k++) {
      const a = poly[k], b = poly[(k + 1) % poly.length], da = nx * a[0] + ny * a[1] - w, db = nx * b[0] + ny * b[1] - w;
      if (da <= 0) out.push(a);
      if ((da < 0 && db > 0) || (da > 0 && db < 0)) { const t = da / (da - db); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
    }
    poly = out;
  }
  return { c: [cx, cy], poly };
}
/** From the pattern's plane to the ground (m): the warp undone. */
export function toGround(qx, qy) {
  let x = qx * PLATE_M, z = qy * PLATE_M;
  for (let k = 0; k < 8; k++) { const a = noise1(x * .9, z * .9, 2), b = noise1(x * .9, z * .9, 3); x = PLATE_M * (qx - (a - .5) * WARP); z = PLATE_M * (qy - (b - .5) * WARP); }
  return [x, z];
}

// the rim's rings, from the crest inwards: [m from the edge, share of the crest's height]
const FINE = [[0, 1], [.045, .82], [.11, .44], [.22, 0]], COARSE = [[0, 1], [.09, .5], [.23, 0]];
const CHUNK = 8;   // (plates a side; a chunk is about 11 × 9 m: 1–4 ms to build, some twenty in view)

/** One chunk's crust: { position, normal, index } round the origin (ox, oz). */
export function buildRidges(ci, cj, { track = [], fine = true, ox = 0, oz = 0, dry = null, wheelM = null } = {}) {   // (wheelM(x, z): how far from the nearest wheel track, where there are more than the route's own)
  const pos = [], idx = [], rings = fine ? FINE : COARSE, per = fine ? 7 : 3;
  for (let j = 0; j < CHUNK; j++) for (let i = 0; i < CHUNK; i++) {
    const row = cj * CHUNK + j, col = ci * CHUNK + i - Math.floor(row / 2), { c, poly } = plate(col, row), [gx, gz] = toGround(c[0], c[1]);
    if (dry && !dry(gx, gz)) continue;
    const td = wheelM || ((x, z) => trackD(track, x, z)), far = td(gx, gz) > 5, pts = [], n = poly.length, dist = poly.map((a, k) => { const b = poly[(k + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return Math.abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / l; });
    for (let k = 0; k < n; k++) {
      const a = poly[k], b = poly[(k + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.round(L / .6 * per));
      for (let s = 0; s < m; s++) { const t = s / m; pts.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, s ? dist[k] : (dist[k] + dist[(k + n - 1) % n]) / 2]); }
    }
    const base = pos.length / 3, M = pts.length, side = (col * 13 + row * 29) % 97;   // (each side of a crest has its own)
    pts.forEach(([x, y, d], k) => {
      const [X, Z] = toGround(x, y), h = saltH(X, Z, far ? 9 : td(X, Z)), wob = saltNoise(X * 4.6 + side, Z * 4.6);   // (lumps run on from point to point: drawn at random they made a saw's edge)
      for (let r = 0; r < rings.length; r++) {
        const rnd = r ? wob[r % 2] : .5, f = Math.min(.55, rings[r][0] * (.72 + .56 * rnd) / PLATE_M / Math.max(.12, d));
        const gX = r ? X + (gx - X) * f : X, gZ = r ? Z + (gz - Z) * f : Z;
        pos.push(gX - ox, r === rings.length - 1 ? -.004 : h * rings[r][1] * (r ? .78 + .44 * rnd : 1), gZ - oz);
      }
    });
    const R = rings.length;
    for (let k = 0; k < M; k++) for (let r = 0; r + 1 < R; r++) { const a = base + k * R + r, b = base + ((k + 1) % M) * R + r; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

/** The chunks round the rider, built as they come into reach. */
export class SaltRidges {
  constructor(world, { levelM, quality, track, material, near, wheelM = null, dry = null }) {
    Object.assign(this, { world, level: levelM, track, material, near, wheelM, isDry: dry, on: true, chunks: new Map() });
    this.set = RIDGE_REACH[quality] || RIDGE_REACH.balanced;
    this.group = new THREE.Group(); this.group.name = 'Salt crust'; this.group.position.y = levelM; this.group.userData.bake = false; world.scene.add(this.group);
  }
  tick(c, dry) {
    const { r, fineM } = this.set; this.group.visible = this.on && dry && c.y - this.level < r;
    if (!this.group.visible) { this.near.set(c.x, c.z, -2, -1); if (this.chunks.size) { for (const v of this.chunks.values()) this._drop(v); this.chunks.clear(); } return; }   // (from high up, or under water: the drawn pattern alone)
    const W = CHUNK * PLATE_M, H = CHUNK * .866 * PLATE_M, ci = Math.floor(c.x / W), cj = Math.floor(c.z / H), reach = Math.ceil(r / H) + 1, want = new Map(), todo = [];
    for (let j = -reach; j <= reach; j++) for (let i = -reach; i <= reach; i++) {
      const a = ci + i, b = cj + j, dx = Math.max(0, a * W - c.x, c.x - (a + 1) * W), dz = Math.max(0, b * H - c.z, c.z - (b + 1) * H), d = Math.hypot(dx, dz), key = `${a},${b}`, have = this.chunks.get(key);
      if (d > r + (have ? 4 : 1)) continue;
      const fine = d < fineM + (have?.fine ? 2 : 0); want.set(key, 1); if (!have || have.fine !== fine) todo.push([d, key, a, b, fine, have]);
    }
    for (const [k, v] of this.chunks) if (!want.has(k)) { this._drop(v); this.chunks.delete(k); }
    todo.sort((p, q) => p[0] - q[0]); const first = !this.chunks.size, t0 = performance.now();
    for (const [, key, a, b, fine, have] of todo) {
      const ox = a * W, oz = b * H, L = this.world.terrain?.landscape, g = buildRidges(a, b, { track: this.track, fine, ox, oz, wheelM: this.wheelM, dry: this.isDry || (L?.heightAt ? (x, z) => L.heightAt(x, z) < this.level - .05 : null) });
      const mesh = new THREE.Mesh(g, this.material); mesh.position.set(ox, 0, oz); mesh.name = 'Salt crust'; mesh.receiveShadow = true; mesh.castShadow = false; mesh.renderOrder = 2; mesh.userData.bake = false;
      if (have) this._drop(have); this.group.add(mesh); this.chunks.set(key, { mesh, fine });
      if (!first && performance.now() - t0 > 2) break;
    }
    this.near.set(c.x, c.z, r * .5, r - 1.5);
  }
  _drop({ mesh }) { mesh.removeFromParent(); mesh.geometry.dispose(); }
  dispose() { for (const v of this.chunks.values()) this._drop(v); this.chunks.clear(); this.group.removeFromParent(); this.material.dispose(); }
}
