// Crags: stones that stand out of steep ground near the road — outcrops and ledges on cuts and cliffs, blocks fallen at their feet. [shared rocks, 19 Dec 2026]
// The ground is a height field: however good its picture, its edge against the sky is smooth. These give a cliff its broken outline, its overhangs and its shadows.
//
//   const R = await loadRocks()       models/rocks/rocks.json (tools/blender/rocks/rocks.py): three families, four shapes each, three levels of detail
//   const list = planCrags(cfg, { route, index, frameAt, heightAt, solid, stretches, low })      pure: [{ asset, x, y, z, rot, tilt, scale, s, d }]
//   const crags = new Crags(parent, R, list, { cfg, palette, low, uniforms })      crags.tick(camera) · crags.dispose()        one draw (a BatchedMesh)
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { lightUploads } from '../core/batch-upload.js';
import { ROCK_KINDS, ROCK_PARS } from '../materials/rock.js';

const bytes = (t, T) => { const b = Uint8Array.from(atob(t), (c) => c.charCodeAt(0)); return new T(b.buffer); };
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const soft = (a, b) => { const i = Math.floor(a), f = a - i, u = f * f * (3 - 2 * f); return h01(i, b) * (1 - u) + h01(i + 1, b) * u; };
export async function loadRocks(path = 'models/rocks/rocks.json') {
  const d = await (await fetch(new URL(`../../../../${path}`, import.meta.url))).json(), out = new Map();
  for (const [name, a] of Object.entries(d.assets)) out.set(name, { size: a.size, geos: a.lods.map((L) => { const P = bytes(L.p, Int16Array), p = new Float32Array(L.n * 3), g = new THREE.BufferGeometry(); for (let i = 0; i < L.n; i++) for (let j = 0; j < 3; j++) p[i * 3 + j] = P[i * 4 + j] / 1000; g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(bytes(L.m, Int8Array), 4, true)); g.setAttribute('aO', new THREE.BufferAttribute(bytes(L.a, Uint8Array), 1, true)); g.setIndex(new THREE.BufferAttribute(bytes(L.i, Uint16Array), 1)); g.computeBoundingBox(); g.computeBoundingSphere(); return g; }) });
  return out;
}

const SIZE = { face: [11, 7, 7.5], ledge: [14, 6, 3.6], slab: [13, 7, 4], rib: [12, 5, 5], stack: [6, 5.5, 8], dome: [7, 6, 6], tooth: [4.5, 4, 8], block: [4, 3.4, 2.7] };
const SHAPES = { bed: ['face', 'ledge', 'stack', 'block'], mass: ['face', 'slab', 'dome', 'block'], blade: ['face', 'rib', 'tooth', 'block'] };
/** Where they stand. The road's sides are looked over every few metres; only ground steep enough carries an outcrop, only flat ground under a cliff the blocks fallen from it. */
export function planCrags(cfg, { end, index, frameAt, heightAt, solid = [], stretches = [], low = false }) {
  const amount = cfg.crags ?? 1, fam = ROCK_KINDS[cfg.kind] || 'mass', [FACE, LONG, TALL, BLOCK] = SHAPES[fam], out = [], taken = new Map(), G = 14, key = (x, z) => `${Math.floor(x / G)},${Math.floor(z / G)}`; if (!(amount > 0)) return out;
  const grad = (x, z, e) => { const a = heightAt(x + e, z), b = heightAt(x - e, z), c = heightAt(x, z + e), d = heightAt(x, z - e); return [(a - b) / (2 * e), (c - d) / (2 * e)]; };
  const block = new Map(); for (const q of solid) { const k = key(q.x, q.z); block.set(k, [...(block.get(k) || []), q]); } const near = (M, x, z, f) => { const i = Math.floor(x / G), j = Math.floor(z / G); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const q of M.get(`${i + a},${j + b}`) || []) if (f(q)) return true; return false; };
  const LAT = low ? [8.5, 14, 24, 40] : [7.5, 11, 16, 23, 33, 48, 70], STEP = low ? 9 : 5;
  stretches = [...stretches, ...(cfg.clear || []).map(([fromM, toM]) => ({ fromM, toM }))];      // ([run 3] cfg.clear: [[fromM, toM]] — where a famous view is, no rock stands in it)
  for (let s = 20; s < end - 20; s += STEP) {
    if (stretches.some((q) => s > q.fromM - 25 && s < q.toM + 25)) continue; const f = frameAt(s); if (!f) continue;
    for (const sd of [-1, 1]) LAT.forEach((l0, j) => {
      const r = h01(s * .71 + sd * 3.3, j * 5.1), lat = l0 * (.9 + .25 * h01(s, j + sd * 7)), x = f.x - f.fz * sd * lat + f.fx * (r - .5) * STEP, z = f.z + f.fx * sd * lat + f.fz * (r - .5) * STEP, y = heightAt(x, z); if (!Number.isFinite(y)) return;
      const [gx, gz] = grad(x, z, 3.5), t = Math.hypot(gx, gz), here = soft(s / 60, sd * 2 + 5) * .6 + soft(s / 17, sd * 3 + 9) * .4;      // (they come in groups)
      let kind = null, scale = 1, sink = 0, p = 0;
      if (t > 1.9 && lat < 13) return;      // (a sheer wall at the road: nothing hangs over the rider)
      if (t > .62) { p = (.2 + .75 * Math.min(1, (t - .62) / .7)) * (here > .42 ? 1 : .3); const big = lat > 14 ? 1 : .5; kind = r < .5 ? FACE : r < .9 ? LONG : TALL; scale = (.55 + .65 * h01(s, j + 20)) * big * (1 + Math.min(.9, lat / 60)); sink = .34; }
      else if (t > .3) { p = .22 * (here > .52 ? 1 : .12); kind = r < .4 ? LONG : r < .8 ? BLOCK : TALL; scale = .3 + .4 * h01(s, j + 30); sink = .42; }
      else if (lat < 30) { const u = heightAt(x - f.fz * sd * 10, z + f.fx * sd * 10) - y; if (u > 5) { p = .2; kind = BLOCK; scale = .2 + .42 * h01(s, j + 40) ** 2; sink = .3; } }
      if (!kind || h01(s * 1.37 + j * 9.7, sd + 4) > p * amount * (j ? .62 : .8) * (low ? 1.3 : 1)) return;
      const [W, D, H] = SIZE[kind], R = W * scale * .5, n = index.nearest(x, z, 60), clear = 6 + (kind === BLOCK ? .5 : .9) * R; if (n && n.d < clear) { if (lat + clear - n.d > 40) return; scale *= Math.max(0, (n.d - 6) / (clear - 6)); if (scale < .22) return; }
      // (a road below never has one hanging over it; nothing stands in a house or in another)
      if (near(block, x, z, (q) => Math.hypot(q.x - x, q.z - z) < (q.r || 4) + R * .9) || near(taken, x, z, (q) => Math.hypot(q.x - x, q.z - z) < (q.R + R) * .62)) return;
      const steep = Math.min(1.1, Math.atan(t)), rot = t > .12 ? Math.atan2(-gx, -gz) : r * 6.28, q = { asset: `${fam}_${kind}`, x, y: y + H * scale * (.5 - sink) - (t > .62 ? 0 : t * D * scale * .18), z, rot: rot + (h01(x, z) - .5) * .5, tilt: t > .62 ? -(Math.PI / 2 - steep) * .62 : Math.atan(t) * .5, scale, s, R, tone: .84 + .3 * h01(z, x), flip: h01(x, 3) < .5 ? -1 : 1 };
      if (t > .62) { const L = D * scale * .3; q.x += gx / t * L; q.z += gz / t * L; const y2 = heightAt(q.x, q.z); if (Number.isFinite(y2)) q.y = (y + y2) / 2 + H * scale * .08; }      // (its back goes into the hill)
      { // [route QC, 20 Dec 2026] never above the lowest ground under it: on a sharpened slope the drawn ground (a mesh of cells) lies below the
        // heights read at its middle, and the stone hung metres in the air (KM18 km 8.3, 12.3, 16.3). Its foot goes to the ground's lowest point
        // round it; the uphill side runs into the hill, as an outcrop does
        let lo = Infinity; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; for (const k of [.45, .9]) { const g = heightAt(q.x + Math.cos(a) * R * k, q.z + Math.sin(a) * R * k); if (Number.isFinite(g)) lo = Math.min(lo, g); } }
        const top = lo + H * scale * (.5 - sink * .6); if (Number.isFinite(lo) && q.y > top) q.y = top;
      }
      out.push(q); const k = key(x, z); taken.set(k, [...(taken.get(k) || []), q]);
    });
  }
  return out;
}

export function cragMaterial(uniforms, palette = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: .95, metalness: 0 });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, uniforms, { rkGrass: { value: new THREE.Color(palette.grass || '#6f8a4a') } });
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute float aO; varying float vRo; varying vec3 vRw; varying vec3 vRn;')
      .replace(anchor('#include <project_vertex>'), `#include <project_vertex>
        { vec4 rp = vec4(transformed, 1.); vec3 rn = objectNormal;
        #ifdef USE_BATCHING
          rp = batchingMatrix * rp; rn = mat3(batchingMatrix) * rn;
        #endif
          vRo = aO; vRw = (modelMatrix * rp).xyz; vRn = rn; }`);
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying float vRo; varying vec3 vRw; varying vec3 vRn; uniform vec3 rkGrass; vec3 rkNw = vec3(0.);\n${ROCK_PARS}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { vec3 n = normalize(vRn); bool top = n.y > .8, byZ = abs(n.x) > abs(n.z); vec3 X = dFdx(vRw), Y = dFdy(vRw); vec2 q = top ? vRw.xz : byZ ? vRw.zy : vRw.xy, gx = top ? X.xz : byZ ? X.zy : X.xy, gy = top ? Y.xz : byZ ? Y.zy : Y.xy;
          vec4 r = rkP.x > 0. ? rkFace(q, gx, gy) : vec4(0., 0., 1., .5); diffuseColor.rgb *= clamp(r.z, .3, 1.7) * mix(.45, 1.06, vRo);
          float moss = rkP.z * smoothstep(.55, .85, n.y + (r.w - .5) * .7) * .85; diffuseColor.rgb = mix(diffuseColor.rgb, rkGrass * (.5 + .45 * r.z) * mix(.6, 1., vRo), moss);
          rkNw = (top ? vec3(r.x, 0., r.y) : (byZ ? vec3(0., 0., 1.) : vec3(1., 0., 0.)) * r.x + vec3(0., r.y, 0.)) * (1. - moss * .6); }`)
      .replace(anchor('#include <normal_fragment_maps>'), '#include <normal_fragment_maps>\nnormal = normalize(normal + (viewMatrix * vec4(rkNw, 0.)).xyz * .8);')
      .replace(anchor('#include <aomap_fragment>'), '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= mix(.35, 1.05, vRo); reflectedLight.indirectSpecular *= vRo;');
  };
  m.customProgramCacheKey = () => 'bf-crags-1'; return m;
}

const LOD_M = [42, 130];
export class Crags {
  constructor(parent, R, list, { cfg = {}, palette = {}, low = false, uniforms }) {
    this.group = new THREE.Group(); this.group.name = 'Crags'; parent.add(this.group); this.low = low; this.items = list.filter((q) => R.has(q.asset)); this.t = 0; this.material = cragMaterial(uniforms, palette); if (!this.items.length) return;
    const used = [...new Set(this.items.map((q) => q.asset))]; let v = 0, i = 0; for (const n of used) for (const g of R.get(n).geos) { v += g.attributes.position.count; i += g.index.count; }
    const B = this.mesh = new THREE.BatchedMesh(this.items.length, v, i, this.material); B.name = 'Crags'; B.castShadow = B.receiveShadow = true; B.sortObjects = false; B.frustumCulled = false; B.perObjectFrustumCulled = true; lightUploads(B); this.group.add(B);
    const id = new Map(used.map((n) => [n, R.get(n).geos.map((g) => B.addGeometry(g))])), m = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YXZ'), P = new THREE.Vector3(), S = new THREE.Vector3(), c = new THREE.Color(), base = new THREE.Color(cfg.color || palette.cutRock || palette.cliff || palette.rock || '#9a9184');
    for (const q of this.items) { q.ids = id.get(q.asset); q.lod = 2; q.on = true; q.i = B.addInstance(q.ids[2]); B.setMatrixAt(q.i, m.compose(P.set(q.x, q.y, q.z), Q.setFromEuler(E.set(q.tilt, q.rot, 0)), S.setScalar(q.scale))); B.setColorAt(q.i, c.copy(base).multiplyScalar(q.tone)); }
  }
  tick(camera, force = false) {
    if (!this.mesh || !force && this.t++ % 14) return; const c = camera.position || camera, k = this.low ? .5 : 1, reach = this.low ? 420 : 1400;
    for (const q of this.items) { const d = Math.hypot(q.x - c.x, q.z - c.z) / Math.sqrt(Math.max(.5, q.scale)), on = d < reach, l = d < LOD_M[0] * k ? 0 : d < LOD_M[1] * k ? 1 : 2; if (on !== q.on) { q.on = on; this.mesh.setVisibleAt(q.i, on); } if (on && l !== q.lod) { q.lod = l; this.mesh.setGeometryIdAt(q.i, q.ids[l]); } }
  }
  dispose() { this.mesh?.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
