// Great rock sculpted beforehand (cliffs in terraces, sea stacks, an arch), kept small: corners and colours in one packed file, a cliff's faces not stored at all but told by its grid. Three levels each, the near one only close by. [vik treatment, 25 Dec 2026]
//
//   scene "sculptedRock": { "file": "models/<route>/rock.bin.gz", "nearM": the finest level up to so many metres from its middle, 420; "farM": the middle one up to here, 1300; "reachM": and none past this, 9000; "phone": { "_crag": its paint's share of brightness on the phone renderer, 1 } by the end of a rock's name }; "phoneBeds": true or how strongly: there, beds, joints and stains drawn by the surface itself [monaco 3]; "overLand": true: a mountain laid over the land as a skin: where the far land, in its coarse cells, stands a little over it, it is not taken for the inside of a hill (black) [aoraki treatment]
//   The file (tools/vik/rock_kit.py writes one): gzip of [uint32 length of the JSON][JSON, padded to 4][bytes]. JSON: { "scale": metres a step, "rocks": [{ "name": …, "at": [lat, lon], "y": height of its own zero over the sea, "reachM": how far off this one is still drawn (an island on the horizon; else the scene's reachM), "levels": [{ "v": [offset, corners], "c": offset of the colours, "grid": [columns, rows] or "i": [offset, corners of triangles, 2 or 4 bytes] }, or { "thin": [every how many columns, rows] } of the first level's grid: the same corners, fewer of them] }] }
//   Corners are int16 x (east), y (up), z (south), each less the one before it; colours three bytes, likewise. A name that ends in _crag wears the engine's own stone (js/engine/adopt.js), with turf where it lies level.
//   const R = await sculptedRock(parent, cfg, { toLocal, low, gain: how much brighter it is painted (a renderer without a stone skin of its own) })      R.tick(dt, camera) · R.dispose()
import * as THREE from '../../../../vendor/three.js';

/** one level's corners, colours and triangles out of the packed bytes        pure */
export function unpackLevel(q, bytes, scale) {
  const [o, n] = q.v, d = new Int16Array(bytes.slice(o, o + n * 6).buffer), pos = new Float32Array(n * 3), col = new Float32Array(n * 3), c = bytes.subarray(q.c, q.c + n * 3); const at = [0, 0, 0], ink = [0, 0, 0];
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { at[k] = ((at[k] + d[k * n + i] + 32768) & 65535) - 32768; pos[i * 3 + k] = at[k] * scale; ink[k] = (ink[k] + c[k * n + i]) & 255; const v = ink[k] / 255; col[i * 3 + k] = v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }
  let index; if (q.grid) { const [w, h] = q.grid; index = new Uint32Array((w - 1) * (h - 1) * 6); let j = 0; for (let a = 0; a < w - 1; a++) for (let b = 0; b < h - 1; b++) { const k = a * h + b; index.set([k, k + h, k + h + 1, k, k + h + 1, k + 1], j); j += 6; } }
  else { const [a, m, size] = q.i, raw = bytes.slice(a, a + m * size).buffer, e = size === 2 ? new Int16Array(raw) : new Int32Array(raw); index = new Uint32Array(m); let was = 0; for (let j = 0; j < m; j++) index[j] = was = size === 2 ? (was + e[j]) & 65535 : was + e[j]; }
  return { pos, col, index };
}

/** the triangles of a grid when only every a-th column and b-th row is kept, its edges (and a cliff's rim, the last three rows) always        pure */
export function thinGrid([w, h], [a, b]) {
  const I = [], K = [], out = []; for (let i = 0; i < w; i++) if (i % a === 0 || i === w - 1) I.push(i); for (let j = 0; j < h; j++) if (j % b === 0 || j >= h - 3) K.push(j);
  for (let i = 1; i < I.length; i++) for (let j = 1; j < K.length; j++) { const p = I[i - 1] * h, q = I[i] * h, c = K[j - 1], d = K[j]; out.push(p + c, q + c, q + d, p + c, q + d, p + d); } return new Uint32Array(out);
}

/** [monaco 3] Beds, joints and weather stains for a renderer without a stone skin of its own (phones): worked out from the place alone, no picture and no corners more, gone where they would be finer than a pixel. k: how strongly */
export function bedded(m, k = 1) {
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRkP; varying vec3 vRkN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRkP = (modelMatrix * vec4(position, 1.)).xyz; vRkN = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vRkP; varying vec3 vRkN;
float rkH(vec2 p) { p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float rkV(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(rkH(i), rkH(i + vec2(1., 0.)), f.x), mix(rkH(i + vec2(0., 1.)), rkH(i + 1.), f.x), f.y); }`).replace('#include <color_fragment>', `#include <color_fragment>
{ vec3 n = normalize(vRkN); float u = abs(n.x) > abs(n.z) ? vRkP.z : vRkP.x, wall = 1. - smoothstep(.45, .75, n.y), px = length(fwidth(vRkP)); float y = vRkP.y + 1.6 * rkV(vec2(u * .045, 3.)) + .35 * rkV(vec2(u * .5, vRkP.y * .3)), b = y / 2.3, i = floor(b), f = fract(b); float fine = 1. - smoothstep(.25, .9, px), mid = 1. - smoothstep(.9, 3.2, px);
  float line = smoothstep(.16, .03, min(f, 1. - f)) * (.15 + .85 * rkH(vec2(i, 7.))) * (.55 + .6 * rkV(vec2(u * .22, i))), v = u / (2.6 + 3.4 * rkH(vec2(i, 1.))) + rkH(vec2(i, 2.)) * 9. + .20 * rkV(vec2(u * .5, y * 1.1)), g = abs(fract(v) - .5), crack = smoothstep(.45, .49, g) * step(.58, rkH(vec2(floor(v), i))), stain = smoothstep(.52, .82, rkV(vec2(u * .55, y * .045))), tone = rkH(vec2(floor(v), i + 11.));
  diffuseColor.rgb *= mix(1., (1. - .42 * line * mid) * (1. - .36 * crack * fine) * (.92 + .15 * mix(.5, tone, mid)) * (1. - .22 * stain) * (.90 + .20 * rkV(vec2(u, y) * 1.7)), ${k.toFixed(2)} * wall); }`);
  }; m.customProgramCacheKey = () => `rock-beds-${k}`; return m;
}

export class SculptedRock {
  constructor(parent, cfg, data, { toLocal, low = false, gain = 1 }) {
    this.cfg = { nearM: 420, farM: 1300, reachM: 9000, ...cfg }; this.low = low; this.group = new THREE.Group(); this.group.name = 'Sculpted rock'; parent.add(this.group); this.mats = new Map();
    const stone = (name) => { const k = name.match(/_[a-z]+$/)?.[0] || ''; if (!this.mats.has(k)) { const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: 0 }); m.color.setScalar(gain * (gain > 1 ? this.cfg.phone?.[k] ?? 1 : 1)); if (gain > 1 && this.cfg.phoneBeds) bedded(m, this.cfg.phoneBeds === true ? 1 : this.cfg.phoneBeds); if (cfg.overLand) m.userData.overLand = true; if (cfg.thin) m.shadowSide = THREE.DoubleSide;      /* ([lemmon treatment] thin: walls of one skin cast from their back alone, and a line of light ran along their foot) */ this.mats.set(k, m); } return this.mats.get(k); };      // (one material for each kind of stone: the engine dresses a material once)
    const n = new DataView(data.buffer, data.byteOffset).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(data.subarray(4, 4 + n))), body = data.subarray(4 + n);
    this.rocks = J.rocks.map((r) => {
      const o = toLocal(...r.at); let whole = null; const levels = r.levels.map((q, k) => {
        if (low && k === 0 && !r.levels[1].thin) return null; const thin = q.thin && whole, { pos, col, index } = thin ? { index: thinGrid(r.levels[0].grid, q.thin) } : unpackLevel(q, body, J.scale), g = new THREE.BufferGeometry(); g.setIndex(new THREE.BufferAttribute(index, 1));
        if (thin) { for (const n of ['position', 'color', 'normal']) g.setAttribute(n, whole.getAttribute(n)); g.boundingSphere = whole.boundingSphere.clone(); } else { g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); g.computeBoundingSphere(); } if (k === 0) whole = g;
        const m = new THREE.Mesh(g, stone(r.name)); m.name = `Sculpted ${r.name}`; m.position.set(o.x, r.y, o.z); m.receiveShadow = true; m.castShadow = k < 2; m.visible = false; m.userData.bake = false; m.updateMatrix(); m.matrixAutoUpdate = false; this.group.add(m); return m; });
      if (low) levels[0] = levels[1]; const c = levels[1].geometry.boundingSphere; return { x: o.x + c.center.x, z: o.z + c.center.z, r: c.radius, reach: r.reachM, levels, on: null }; });
  }
  tick(dt, camera) {
    const p = camera?.position || camera; if (!p) return; const q = this.cfg;
    for (const r of this.rocks) { const d = Math.max(0, Math.hypot(r.x - p.x, r.z - p.z) - r.r), k = d > (r.reach ?? q.reachM) ? null : r.levels[d < q.nearM ? 0 : d < q.farM ? 1 : 2]; if (k === r.on) continue; if (r.on) r.on.visible = false; if (k) k.visible = true; r.on = k; }
  }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); for (const m of this.mats.values()) m.dispose(); this.group.removeFromParent(); }
}

export async function sculptedRock(parent, cfg, o) {
  const res = await fetch(new URL(`../../../../${cfg.file}`, import.meta.url)); if (!res.ok) throw new Error(`${cfg.file}: ${res.status}`); let b = new Uint8Array(await res.arrayBuffer());
  if (b[0] === 0x1f && b[1] === 0x8b) b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  return new SculptedRock(parent, cfg, b, o);
}
