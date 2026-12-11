// Toolbox: ground cover on every lawn and field near the rider (fidelity plan, step 6). The verge already has its grass
// (grass-cards.js along the road edges); this is the rest — lawns, parks, yards, pasture — as tufts of the same soft
// picture cards, in fixed cells round the camera:
//   - cells of CELL m; the ones within RADIUS are planted, the rest let go (chunked instancing: one test per cell, no
//     per-tuft culling); each cell's tufts come from a hash of its position, so a cell planted again looks the same
//   - one InstancedMesh for every tuft (one draw call), its instances rewritten only when a cell comes or goes
//   - a tuft fades (scales) to nothing toward RADIUS, so the edge of the field never shows
//   - what grows where is the map's: isGrass(x, z) → 0 (none) … 1 (full), or { d, cell, tint: [r, g, b], h, w } — a
//     card cell of grass-cards.js (one mesh draws every kind: the shader shifts each tuft to its cell), its colour,
//     height and width [plants phase 3: the desert's grasses, forbs and, near the rider, its shrubs at their real
//     cover] (read at once: the map may hand back one object it fills each call); heightAt(x, z) the ground
// Cost (Balanced): ~6–9 k tufts × 8 triangles (both faces) ≈ 60 k triangles, one draw. Not on Phone.
//
//   const gc = new GroundCover({ parent, material: grassMaterial(...), isGrass, heightAt, density, radius, tint })
//   gc.tick(cameraPosition[, sliceMs]); gc.dispose()   (new cells planted a few a frame; a jump plants all at once)
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { grassCard, CARD } from './grass-cards.js';
import { due, drain, runSlice } from '../core/jobs.js';

const CELL = 12, STRIDE = 12, BANDS = 1024;
// [culling, 4 Dec] the view's wedge: the camera's horizontal half-angle + VIEW_MARGIN (a turn of up to VIEW_STEP before the
// list is rewritten stays covered, with room for the chase camera's sway), and every tuft within NEAR_KEEP m round it
const VIEW_STEP = 15 * Math.PI / 180, VIEW_MARGIN = 28 * Math.PI / 180, NEAR_KEEP = 4;   // (a tuft: x, y, z, turn, size, shade, card cell, height, r, g, b — r < 0: the default tint — width)
// (1 − smoothstep(d, .55 R, R): the tufts' fade toward the edge of reach — [test ride 28 Nov] spread wider, from .7 R,
//  so they grow in gradually rather than at a ring)
const FADE_IN = .55;
const hash = (x, z, k) => { const s = Math.sin(x * 127.1 + z * 311.7 + k * 74.7) * 43758.5453; return s - Math.floor(s); };

/** The tuft: three crossed pairs of turf cards round a point (a clump, not a single blade). */
export function tuftGeometry(single = false) {   // ([8 Dec] single: each card once — drawn two-sided by the material: half the triangles)
  const M = new MeshBuilder({ aGlow: 1 });
  for (let k = 0; k < 2; k++) {
    const a = k * 1.1, r = k ? .12 : 0;
    grassCard(M, Math.cos(a) * r, 0, Math.sin(a) * r, CARD.turf, .5, .24 + k * .07, a * 1.7, new THREE.Color(1, 1, 1));
  }
  // (both faces as front faces, drawn single-sided: a double-sided card's back came out lit as if facing down — every
  //  tuft half near-black against a low sun, 27 Nov)
  const g = M.geometry(); if (single) return g;
  const ix = g.index.array, both = new (ix.constructor)(ix.length * 2);
  both.set(ix); for (let k = 0; k < ix.length; k += 3) { both[ix.length + k] = ix[k]; both[ix.length + k + 1] = ix[k + 2]; both[ix.length + k + 2] = ix[k + 1]; }
  g.setIndex(new THREE.BufferAttribute(both, 1));
  return g;
}

const GROW0 = 4096;   // (the instance buffers' first size: GroundCover._grow)

export class GroundCover {
  constructor({ parent, material, isGrass, heightAt, density = 1.6, radius = 40, tint = null, sliceMs = 1.5, geometry = null, name = 'Ground cover', depthSort = true, fade = null, farGeometry = null, farFromM = 15 }) {
    this.tint = tint;   // [evidence 27 Nov] (r, g, b) multiplier for the tufts' colour: the desert's are dry bunchgrass, not lawn
    this.parent = parent; this.isGrass = isGrass; this.heightAt = heightAt; this.radius = radius; this.density = density; this.sliceMs = sliceMs;
    const per = Math.ceil(CELL * CELL * density), cells = Math.ceil((2 * radius / CELL + 2) ** 2);
    this.capacity = per * cells;
    // ([10 Dec, shader/memory review] the instance buffers start small and grow to what's planted, up to that worst case:
    //  every cell full allocated 216,000 slots for the blades near and far, with ~730 and ~18,000 used — 27 MB of
    //  matrices, colours, cells and seeds in memory twice over, on the GPU and here)
    const c0 = Math.min(this.capacity, GROW0);
    this._capN = c0; this._capF = 0;
    this.mesh = new THREE.InstancedMesh(geometry || tuftGeometry(), material, c0);   // (geometry: the near blades' clumps, grass-blades.js)
    this.mesh.name = name; this.depthSort = depthSort;
    // [user 7 Dec: "grass pop in is distracting"] the fade toward the edge of reach in the vertex shader, from each
    // plant's distance this frame (COVER_FADE_GLSL): it had been baked into the instance scale at each rewrite (a new cell
    // or a turn), so the plants near the edge grew in steps. fade: { from: m, thin: [m, m] } (thin: the field thinned
    // past thin[0] to 45 % by thin[1], each plant by its own hash and shrinking out, not blinking)
    const F = fade || {};
    this.fadeU = { value: new THREE.Vector4(F.from ?? radius * FADE_IN, radius, F.thin?.[0] ?? radius * 2, F.thin?.[1] ?? radius * 3) };
    material.userData.coverFade = this.fadeU; material.defines = { ...(material.defines || {}), BF_COVER_FADE: 1 }; this.mesh.count = 0; this.mesh.frustumCulled = false; this.mesh.renderOrder = 2;
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.mesh.userData.dynamic = false; this.mesh.userData.bake = false;
    this.mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(c0 * 3), 3);
    this.cellAttr = new THREE.InstancedBufferAttribute(new Float32Array(c0), 1); this.cellAttr.setUsage(THREE.DynamicDrawUsage);
    this.mesh.geometry.setAttribute('iCell', this.cellAttr);
    // ([7 Dec] grass items 1 and 2) each plant's own hash (its thinning: cover-fade.js reads it, and _write drops the
    // plants the thinning hides before they're sent — they had been drawn at zero size); and a simpler model past
    // farFromM (the blades: 5 two-segment blades for 9 three-segment ones), a second mesh drawing the far ones
    this.seedAttr = new THREE.InstancedBufferAttribute(new Float32Array(c0), 1); this.seedAttr.setUsage(THREE.DynamicDrawUsage);
    this.mesh.geometry.setAttribute('iSeed', this.seedAttr);
    // (user, 7 Dec: "grass and shrubs do not get shadows") no live shadow, cast or taken; the bake lights each plant at its
    // root (baked-light.js bakeAtRoot): no moving, pixel-sized shadow on the blades
    this.mesh.castShadow = false; this.mesh.receiveShadow = false; this.mesh.userData._rs = 1;
    parent.add(this.mesh);
    this.farFromM = farFromM;
    if (farGeometry) {
      this._capF = c0;
      const fm = this.farMesh = new THREE.InstancedMesh(farGeometry, material, c0);
      fm.name = `${name} far`; fm.count = 0; fm.frustumCulled = false; fm.renderOrder = this.mesh.renderOrder;
      fm.instanceMatrix.setUsage(THREE.DynamicDrawUsage); fm.userData.dynamic = false; fm.userData.bake = false;
      fm.castShadow = false; fm.receiveShadow = false; fm.userData._rs = 1;
      fm.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(c0 * 3), 3);
      this.farCell = new THREE.InstancedBufferAttribute(new Float32Array(c0), 1); this.farCell.setUsage(THREE.DynamicDrawUsage);
      this.farSeed = new THREE.InstancedBufferAttribute(new Float32Array(c0), 1); this.farSeed.setUsage(THREE.DynamicDrawUsage);
      fm.geometry.setAttribute('iCell', this.farCell); fm.geometry.setAttribute('iSeed', this.farSeed);
      parent.add(fm);
    }
    this.cells = new Map(); this._at = null;
    // [review 27 Nov] the scratch of a rewrite, made once (it had made a [d, cell, k] array for every tuft, ~10–20 k, at
    // every cell crossed, and sorted them): the tufts' distances, their cell and offset, their far-to-near order
    this._want = new Set(); this._todo = []; this._job = null; this._dirty = false; this._live = [];
    this._seed = new Float32Array(per * STRIDE);
    this._d = new Float32Array(this.capacity); this._c = new Uint16Array(this.capacity); this._k = new Uint32Array(this.capacity);
    this._band = new Uint16Array(this.capacity); this._order = new Uint32Array(this.capacity); this._count = new Uint32Array(BANDS + 1);
  }
  _plant(ci, cj) {
    const out = this._seed, n = Math.round(CELL * CELL * this.density);
    let w = 0;
    for (let k = 0; k < n; k++) {
      const x = (ci + hash(ci, cj, k)) * CELL, z = (cj + hash(ci, cj, k + 999)) * CELL;
      const o = this.isGrass(x, z), g = typeof o === 'object' && o ? o.d : o;   // (o read here and let go: a map may hand back the same object each call)
      if (!(g > 0) || hash(x, z, 3) > g) continue;
      const y = this.heightAt(x, z);
      if (!Number.isFinite(y)) continue;
      const T = o?.tint, t9 = hash(x, z, 9);
      out[w] = x; out[w + 1] = y; out[w + 2] = z; out[w + 3] = hash(x, z, 5) * 6.283; out[w + 4] = .7 + .6 * hash(x, z, 7); out[w + 5] = t9; out[w + 6] = o?.cell || 0; out[w + 7] = o?.h || 1;
      out[w + 8] = T ? T[0] * (.9 + .2 * t9) : -1; out[w + 9] = T ? T[1] * (.9 + .2 * t9) : 0; out[w + 10] = T ? T[2] * (.92 + .16 * t9) : 0; out[w + 11] = o?.w || 1;
      w += STRIDE;
    }
    return out.slice(0, w);
  }
  /** [review 27 Nov] the cells still to plant, a few a frame (crossing a cell planted a row of 7–9 at once: ~460 isGrass
   *  a cell, each 2 road tests + the land + the ground on the desert — a spike of tens of ms on the main thread). The
   *  new cells are at the edge of reach, where the tufts fade to nothing, so a few frames late never shows. */
  *_planter() {
    while (this._todo.length) {
      const c = this._todo.pop();
      if (this._want.has(c.key) && !this.cells.has(c.key)) { this.cells.set(c.key, { i: c.i, j: c.j, tufts: this._plant(c.i, c.j) }); this._dirty = true; }
      if (this._todo.length && due()) yield;
    }
  }
  /** Plant the cells that came within reach (sliced: _planter), let go of the ones that left; rewrite the instances
   *  once the new ones are in. A jump (the start, a teleport: more than one cell) plants everything at once. */
  tick(cam, ms = this.sliceMs, view = null) {
    // [culling, 4 Dec] (Project doc claude/culling-review-2026-12-04.md, item 1) with the camera (`view`), only the tufts
    // in its view's wedge are written: the list is rewritten as the camera turns, not only as it crosses a cell
    // (74–99 % of the tufts had been drawn off screen — behind and beside the camera, ~125–270k triangles a frame)
    if (view) {
      const e = view.matrixWorld.elements, fx = -e[8], fz = -e[10], fl = Math.hypot(fx, fz);
      if (fl > 1e-4) {
        const yaw = Math.atan2(fx, fz), V = (this._view ||= { yaw: null, fx: 0, fz: 1, cos: -1 });
        let dy = V.yaw == null ? Math.PI : Math.abs(yaw - V.yaw); if (dy > Math.PI) dy = 2 * Math.PI - dy;
        if (dy > VIEW_STEP) {
          const half = Math.atan(Math.tan((view.fov ?? 60) * Math.PI / 360) * (view.aspect ?? 1.78));
          V.yaw = yaw; V.fx = fx / fl; V.fz = fz / fl; V.cos = Math.cos(Math.min(Math.PI, half + VIEW_MARGIN));
          this._dirty = true;
        }
      }
    }
    const ci0 = Math.floor(cam.x / CELL), cj0 = Math.floor(cam.z / CELL);
    if (!this._at || this._at[0] !== ci0 || this._at[1] !== cj0) {
      const jump = !this._at || Math.abs(this._at[0] - ci0) > 1 || Math.abs(this._at[1] - cj0) > 1;
      (this._at ||= [0, 0])[0] = ci0; this._at[1] = cj0;
      const r = Math.ceil(this.radius / CELL), want = this._want;
      want.clear(); this._todo.length = 0;
      for (let i = ci0 - r; i <= ci0 + r; i++) for (let j = cj0 - r; j <= cj0 + r; j++) {
        const dx = Math.max(0, Math.abs((i + .5) * CELL - cam.x) - CELL / 2), dz = Math.max(0, Math.abs((j + .5) * CELL - cam.z) - CELL / 2);
        const dd = Math.hypot(dx, dz);
        if (dd > this.radius) continue;
        const key = i * 100003 + j; want.add(key);
        if (!this.cells.has(key)) this._todo.push({ key, i, j, dd });
      }
      for (const key of this.cells.keys()) if (!want.has(key)) { this.cells.delete(key); this._dirty = true; }   // (a Map's keys may be deleted while iterating it)
      this._todo.sort((a, b) => b.dd - a.dd);   // (popped nearest first)
      this._job = this._todo.length ? this._planter() : null;
      if (jump && this._job) { drain(this._job); this._job = null; }
    }
    if (this._job) { if (!runSlice(this._job, ms).done) return; this._job = null; }
    if (this._dirty) { this._dirty = false; this._write(cam); }
  }
  /** The instances, far to near, each tuft scaled down toward the edge of reach (no visible edge). */
  _write(cam) {
    const V = this._view && this._view.cos > -1 ? this._view : null;
    const R = this.radius, live = this._live, D = this._d, C = this._c, K = this._k, B = this._band, O = this._order, cnt = this._count, cap = this.capacity;
    const thinZ = this.fadeU.value.z, thinW = this.fadeU.value.w;
    live.length = 0;
    let N = 0;
    for (const c of this.cells.values()) {
      const ci = live.length, tf = c.tufts; live.push(c);
      for (let k = 0; k < tf.length && N < cap; k += STRIDE) {
        const dx = tf[k] - cam.x, dz = tf[k + 2] - cam.z, d = Math.sqrt(dx * dx + dz * dz);
        if (d >= R) continue;
        // ([culling] outside the view's wedge — its half-width plus VIEW_MARGIN, everything within NEAR_KEEP m kept)
        if (V && d > NEAR_KEEP && (dx * V.fx + dz * V.fz) < V.cos * d) continue;
        // ([7 Dec] grass item 1) a plant the thinning hides (cover-fade.js: hidden where its hash is over the field's keep
        // there) left out — reckoned a cell and a half nearer than it is (the camera may come that much closer before the
        // next rewrite), so nothing that could show is dropped
        if (thinZ < thinW) { const dn = Math.max(0, d - CELL * 1.5), keep = 1 - Math.min(1, Math.max(0, (dn - thinZ) / (thinW - thinZ))) ** 2 * (3 - 2 * Math.min(1, Math.max(0, (dn - thinZ) / (thinW - thinZ)))) * .55; if (tf[k + 5] > keep) continue; }
        D[N] = d; C[N] = ci; K[N] = k; N++;
      }
    }
    // (drawn far to near: the tufts write no depth — the screen-space contact shading read each tuft's back card as a
    //  crease behind its front one and painted it near-black, 27 Nov — so they're laid painter's-fashion instead.
    //  [review 27 Nov] a counting sort by BANDS distance bands (R / 1024: 4–6 cm) in place of a comparison sort of arrays)
    cnt.fill(0);
    for (let n = 0; n < N; n++) { const f = Math.min(BANDS - 1, Math.floor(D[n] / R * BANDS)), b = this.depthSort ? BANDS - 1 - f : f; B[n] = b; cnt[b + 1]++; }   // (opaque blades, depthSort false: near to far, the cheaper overdraw)
    for (let b = 1; b <= BANDS; b++) cnt[b] += cnt[b - 1];
    for (let n = 0; n < N; n++) O[cnt[B[n]]++] = n;
    // (the matrix written straight in — a turn about Y, the scale, the place: what compose() makes of them, without its
    //  quaternion — and the colour likewise: ~12 k tufts on High)
    const T = this.tint, FM = this.farMesh;
    // (the far model's plants: those past farFromM — the order runs near to far when depthSort is off, so they're a tail)
    let nNear = N;
    if (FM && !this.depthSort) { nNear = 0; while (nNear < N && D[O[nNear]] < this.farFromM) nNear++; }
    this._grow(false, nNear); if (FM) this._grow(true, N - nNear);
    for (let o = 0; o < N; o++) {
      const far = o >= nNear, j = far ? o - nNear : o, M = far ? FM : this.mesh;
      const IM = M.instanceMatrix.array, IC = M.instanceColor.array, A = (far ? this.farCell : this.cellAttr).array, SD = (far ? this.farSeed : this.seedAttr).array;
      const n = O[o], tf = live[C[n]].tufts, k = K[n];
      const f = tf[k + 4], sw = f * tf[k + 11], a = tf[k + 3], cs = Math.cos(a), sn = Math.sin(a), e = j * 16;
      IM[e] = cs * sw; IM[e + 1] = 0; IM[e + 2] = -sn * sw; IM[e + 3] = 0;
      IM[e + 4] = 0; IM[e + 5] = f * tf[k + 7]; IM[e + 6] = 0; IM[e + 7] = 0;
      IM[e + 8] = sn * sw; IM[e + 9] = 0; IM[e + 10] = cs * sw; IM[e + 11] = 0;
      IM[e + 12] = tf[k]; IM[e + 13] = tf[k + 1]; IM[e + 14] = tf[k + 2]; IM[e + 15] = 1;
      const t = tf[k + 5], c3 = j * 3;
      SD[j] = t;
      if (tf[k + 8] >= 0) { IC[c3] = tf[k + 8]; IC[c3 + 1] = tf[k + 9]; IC[c3 + 2] = tf[k + 10]; }   // (its kind's own colour)
      else { IC[c3] = (.6 + .16 * t) * (T ? T[0] : 1); IC[c3 + 1] = (.74 + .14 * t) * (T ? T[1] : 1); IC[c3 + 2] = (.5 + .08 * (1 - t)) * (T ? T[2] : 1); }   // (a shade darker than the cards' green: tufts sit in the lawn)
      A[j] = tf[k + 6];
    }
    live.length = 0;
    const send = (M, cell, seed, n) => {
      M.count = n;
      M.instanceMatrix.clearUpdateRanges(); M.instanceMatrix.addUpdateRange(0, n * 16); M.instanceMatrix.needsUpdate = true;
      M.instanceColor.clearUpdateRanges(); M.instanceColor.addUpdateRange(0, n * 3); M.instanceColor.needsUpdate = true;
      for (const at of [cell, seed]) { at.clearUpdateRanges(); at.addUpdateRange(0, n); at.needsUpdate = true; }
    };
    send(this.mesh, this.cellAttr, this.seedAttr, nNear);
    if (FM) send(FM, this.farCell, this.farSeed, N - nNear);
  }
  /** The near (or far) mesh's instance buffers grown to hold n (doubling, up to the worst case): new attributes, the
   *  rewrite then sends them whole. (The old ones' GPU buffers go with their WebGLBuffer objects when collected.) */
  _grow(far, n) {
    const have = far ? this._capF : this._capN; if (n <= have) return;
    const M = far ? this.farMesh : this.mesh, c = Math.min(this.capacity, Math.max(n, have * 2, GROW0));
    M.instanceMatrix = new THREE.InstancedBufferAttribute(new Float32Array(c * 16), 16); M.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    M.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(c * 3), 3);
    const cell = new THREE.InstancedBufferAttribute(new Float32Array(c), 1), seed = new THREE.InstancedBufferAttribute(new Float32Array(c), 1);
    cell.setUsage(THREE.DynamicDrawUsage); seed.setUsage(THREE.DynamicDrawUsage);
    M.geometry.setAttribute('iCell', cell); M.geometry.setAttribute('iSeed', seed);
    if (far) { this.farCell = cell; this.farSeed = seed; this._capF = c; } else { this.cellAttr = cell; this.seedAttr = seed; this._capN = c; }
  }
  get stats() { return { tufts: this.mesh.count + (this.farMesh?.count || 0), far: this.farMesh?.count || 0, cells: this.cells.size, planting: this._todo.length }; }
  dispose() {
    this._job = null; this.parent.remove(this.mesh); this.mesh.geometry.dispose(); this.mesh.material.dispose?.(); this.mesh.dispose();
    if (this.farMesh) { this.parent.remove(this.farMesh); this.farMesh.geometry.dispose(); this.farMesh.dispose(); }
  }
}
