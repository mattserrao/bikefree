// A grove of old cherries in full flower along a road, and what they let fall. [tokyo's park, 19 Dec 2026]
// (owner: "Focus on the portion riding through the park"; before: "the pink flowering trees are not high quality" — they were leaf-shaped cards the size of a hand on bare stumps)
// The trees: tools/blender/nippon/tokyo_sakura.py → models/nippon/sakura.json; their flower, modelled petal by petal and path-traced: sakura-bloom.webp.
//
//   "sakura": { rows: [{ fromM, toM, side, lateralM, everyM, scale? }], carpet: [{ fromM, toM, k? }], rafts: [{ fromM, toM, side, lat: [from, to], y }], uplight? (0–1) }
//   const plan = planGrove(cfg, { route, index, groundAt, buildings })      [{ x, y, z, rot, s, v }]   (+X of a tree reaches over the road)
//   const G = await loadGrove(); new SakuraGrove(parent, G, plan, { low, uplight }) · .tick(dt, camera) · .dispose()
//   new PetalFall(parent, cfg, { frameAt, groundAt, heightAt, low })        petals lying on road, paths and grass, and rafts of them on the water
//
// Three trees at three levels of detail, each level one draw a tree kind; a tree melts from one level to the next (dithered, the two levels sharing the pixels), so nothing pops.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { roadFrame } from '../roadside/details.js';
import { randomSequence } from '../core/random.js';
import { roadNear } from '../core/geo.js';

const bytes = (t, T) => { const b = Uint8Array.from(atob(t), (c) => c.charCodeAt(0)); return new T(b.buffer); };
const BAND = { full: [[-9, -8, 30, 40], [30, 40, 100, 122], [100, 122, 900, 1000]], low: [[-9, -8, 13, 18], [13, 18, 60, 74], [60, 74, 560, 640]] };

export async function loadGrove(path = 'models/nippon/sakura.json') {
  const at = (p) => new URL(`../../../../${p}`, import.meta.url), d = await (await fetch(at(path))).json();
  const trees = Object.values(d.trees).map((ls) => ls.map((L) => {
    const P = bytes(L.p, Int16Array), p = new Float32Array(L.n * 3), U = bytes(L.u, Uint16Array), u = new Float32Array(L.n * 2), C = bytes(L.c, Uint8Array), g = new THREE.BufferGeometry();
    for (let i = 0; i < L.n; i++) { for (let j = 0; j < 3; j++) p[i * 3 + j] = P[i * 4 + j] / L.s; const w = C[i * 4 + 3] ? 1 : 8; u[i * 2] = U[i * 2] / 65535; u[i * 2 + 1] = U[i * 2 + 1] / 65535 * w; }
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(bytes(L.m, Int8Array), 4, true)); g.setAttribute('aC', new THREE.BufferAttribute(C, 4, false)); g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); g.setIndex(new THREE.BufferAttribute(bytes(L.i, Uint16Array), 1)); return g;
  }));
  const tex = await new Promise((ok) => new THREE.TextureLoader().load(at(d.sheet).href, ok, undefined, () => ok(null))); if (tex) { tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; }
  return { trees, tex };
}

export function planGrove(cfg, { route, index, groundAt, buildings = [], shores = [] }) {
  const out = [], end = (route.turnS || route.total) - 1, inside = (pts, x, z) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if (b > z !== e > z && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };
  (cfg.rows || []).forEach((w, n) => {
    const R = randomSequence(5300 + n * 13), sides = w.side === 'left' ? [-1] : w.side === 'right' ? [1] : [-1, 1];
    for (const sd of sides) for (let m = w.fromM; m <= Math.min(end, w.toM); m += (w.everyM || 10) * (.88 + R() * .24)) {
      const a = R(), b = R(), v = Math.floor(R() * 3), lat = (w.lateralM || 9) + (a - .5) * (w.jitterM ?? .8), { position: p } = roadFrame(route, index, Math.max(1, Math.min(end, m)), sd * lat), { position: q } = roadFrame(route, index, Math.max(1, Math.min(end, m)), 0);
      if (roadNear(index, p.x, p.z, 4.6) || buildings.some((h) => h.pts && Math.hypot(h.x - p.x, h.z - p.z) < h.r + 4 && inside(h.pts, p.x, p.z)) || out.some((t) => Math.hypot(t.x - p.x, t.z - p.z) < (w.minM || 5.5))) continue;
      out.push({ x: p.x, y: groundAt(p.x, p.z) - .12, z: p.z, rot: Math.atan2(-(q.z - p.z), q.x - p.x) + (b - .5) * .7, s: (w.scale || 1) * (.9 + a * .22), v });
    }
  });
  // and along a far shore (the avenue's "banks"), leaning out over the water
  for (const q of shores) q.pts.forEach((a, i) => { const b = q.pts[i + 1]; if (!b || Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2]) > 30) return; for (const t of [.1, .75]) { const h = (Math.sin(a.m * 7.3 + t * 91) * 43758.5) % 1, r = Math.abs(h), x = a.p[0] + (b.p[0] - a.p[0]) * t, z = a.p[2] + (b.p[2] - a.p[2]) * t; if (out.some((o) => Math.hypot(o.x - x, o.z - z) < 6)) continue; out.push({ x, y: a.p[1] - .1, z, rot: Math.atan2(-(a.w[2] - a.p[2]), a.w[0] - a.p[0]) + (r - .5) * .6, s: 1.0 + r * .25, v: Math.floor(r * 2.99) }); } });
  return out;
}

function groveMaterial(tex, band, uplight, u) {
  const m = new THREE.MeshStandardMaterial({ map: tex, roughness: .9, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uGvBand: { value: new THREE.Vector4(...band) }, uGvT: u.t, uGvUp: { value: uplight } });
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aC; uniform vec4 uGvBand; uniform float uGvT; varying vec4 vGc; varying vec2 vGf; varying vec3 vGl;')
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        vGc = vec4(pow(aC.rgb / 255., vec3(2.2)), min(1., aC.a)); vGl = position; vec3 gO = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xyz; float gD = distance(gO.xz, cameraPosition.xz); vGf = vec2(smoothstep(uGvBand.x, uGvBand.y, gD), smoothstep(uGvBand.z, uGvBand.w, gD));
        { float a = uGvT * 1.1 + gO.x * .13 + gO.z * .11 + position.y * .5, k = min(1., aC.a) * .035 * smoothstep(1.5, 6., position.y); transformed += vec3(sin(a + position.x), .4 * sin(a * 1.7 + position.z * 2.), cos(a * .8 + position.z)) * k; }`);
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uGvUp; varying vec4 vGc; varying vec2 vGf; varying vec3 vGl;\n${HASH_GLSL}`)
      .replace(anchor('#include <map_fragment>'), `float gN = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); if (gN >= vGf.x || gN < vGf.y || gN >= smoothstep(.7, 2.2, length(vViewPosition))) discard;
        if (vGc.a > .5) { vec4 t = texture2D(map, vMapUv); vec2 px = fwidth(vMapUv) * 1024.; float lod = max(0., log2(max(px.x, px.y))); if (t.a * (1. + lod * .22) < .46) discard; diffuseColor.rgb = mix(t.rgb, vec3(1., .93, .94), .42) * vGc.rgb; }
        else { float ring = vn2(vec2(vMapUv.x * 9., vMapUv.y * 60.)) * .6 + .4 * vn2(vec2(vMapUv.x * 22., vMapUv.y * 9.)); diffuseColor.rgb = mix(vGc.rgb * (.55 + .85 * ring), vec3(.42, .3, .32), .62 * smoothstep(3.2, 5.4, vGl.y)); }`)
      .replace(anchor('#include <normal_fragment_begin>'), 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;')
      // flower lets the sky through; the festival's lamps at the roots light the crown from under, strongest low down and near the trunk
      .replace(anchor('#include <emissivemap_fragment>'), `#include <emissivemap_fragment>
        { float lo = smoothstep(6.6, 1.4, vGl.y), near = smoothstep(7.5, .5, length(vGl.xz)); totalEmissiveRadiance += vGc.a > .5 ? diffuseColor.rgb * (vec3(.2, .19, .23) + uGvUp * vec3(1., .78, .66) * (.16 + .85 * lo * (.35 + .65 * near))) : diffuseColor.rgb * uGvUp * vec3(1., .7, .45) * 1.5 * smoothstep(4.5, .2, vGl.y); }`);
  };
  m.customProgramCacheKey = () => 'bf-sakura-grove-3'; return m;
}

export class SakuraGrove {
  constructor(parent, G, plan, { low = false, uplight = .6, bands = null } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Cherry grove'; parent.add(this.group); this.plan = plan; this.t = 0; this.u = { t: { value: 0 } }; this.bands = !low && bands || BAND[low ? 'low' : 'full'];      // ([kyoto treatment] "bands": how far off each level of detail comes and goes, [in from, in to, out from, out to] three times: short ones melt quickly, so no crown stands half dotted)
   
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3(); for (const t of plan) t.m = M.compose(P.set(t.x, t.y, t.z), Q.setFromEuler(E.set(0, t.rot, 0)), S.set(t.s, t.s, t.s)).clone();
    this.materials = this.bands.map((b) => groveMaterial(G.tex, b, uplight, this.u)); this.sets = [];
    G.trees.forEach((ls, v) => ls.forEach((g, l) => { const list = plan.filter((t) => t.v === v); if (!list.length) return; const cap = l === 0 ? Math.min(list.length, 24) : list.length, mesh = new THREE.InstancedMesh(g, this.materials[l], cap); mesh.name = `Cherry ${v}, detail ${l}`; mesh.frustumCulled = false; mesh.userData.bake = false; mesh.castShadow = false; mesh.receiveShadow = true; mesh.count = 0; this.group.add(mesh); this.sets.push({ mesh, list, l, cap }); }));
  }
  tick(dt, camera, force = false) {
    this.u.t.value += Math.min(.1, dt || 0); if (!force && this.t++ % 6) return; const c = camera.position || camera, f = this._f ||= new THREE.Vector3();
    const look = camera.getWorldDirection ? camera.getWorldDirection(f) : null;
    for (const { mesh, list, l, cap } of this.sets) { const b = this.bands[l]; let n = 0; for (const t of list) { const dx = t.x - c.x, dz = t.z - c.z, d = Math.hypot(dx, dz); if (d < b[0] - 5 || d > b[3] + 5 || n >= cap || look && d > 26 && dx * look.x + dz * look.z < -.1 * d - 12) continue; mesh.setMatrixAt(n++, t.m); } mesh.count = n; mesh.visible = n > 0; mesh.instanceMatrix.needsUpdate = true; }
  }
  dispose() { for (const { mesh } of this.sets) { mesh.geometry.dispose(); mesh.dispose(); } this.materials.forEach((m) => m.dispose()); this.group.removeFromParent(); }
}

/** Fallen petals: single ones near the eye, a pink bloom on the ground further off; thick in the gutters and under the trees, thin where wheels pass. */
export class PetalFall {
  constructor(parent, cfg, { frameAt, groundAt, heightAt, low = false }) {
    const p = [], w = [], idx = [], quad = (Q, k) => { const b = p.length / 3; for (let i = 0; i < 4; i++) { p.push(...Q[i]); w.push(k[i]); } idx.push(b, b + 2, b + 1, b, b + 3, b + 2); }, at = (s, l, up = .05) => { const f = frameAt(s), x = f.x - f.fz * l, z = f.z + f.fx * l; return [x, Math.abs(l) < 3.7 ? f.y + .115 : groundAt(x, z) + up, z]; };
    const L = low ? [-9, -6.6, -3.75, -3, 0, 3, 3.75, 6.6, 9] : [-15, -12, -9, -6.65, -3.85, -3.6, -2.4, 0, 2.4, 3.6, 3.85, 6.65, 9, 12, 15], K = (l) => { const a = Math.abs(l); return a < 2 ? .1 : a < 2.8 ? .2 : a < 3.7 ? .95 : a < 4 ? .75 : a < 8 ? .5 : a < 11 ? .7 : 0; };
    for (const z of cfg.carpet || []) for (let s = z.fromM; s < z.toM; s += 5) { const k = (m) => (z.k ?? 1) * Math.min(1, (m - z.fromM) / 40, (z.toM - m) / 40); for (let i = 0; i + 1 < L.length; i++) { const Q = [at(s, L[i]), at(s + 5, L[i]), at(s + 5, L[i + 1]), at(s, L[i + 1])]; if (Math.max(...Q.map((q) => q[1])) - Math.min(...Q.map((q) => q[1])) > 1.6) continue; quad(Q, [K(L[i]) * k(s), K(L[i]) * k(s + 5), K(L[i + 1]) * k(s + 5), K(L[i + 1]) * k(s)]); } }
    for (const z of cfg.rafts || []) { const sd = z.side === 'left' ? -1 : 1, [a, b] = z.lat, d = 5; for (let s = z.fromM; s < z.toM; s += 5) for (let l = a; l < b; l += d) { const q = (m, u) => { const f = frameAt(m); return [f.x - f.fz * sd * u, z.y + .16, f.z + f.fx * sd * u]; }, Q = [q(s, l), q(s + 5, l), q(s + 5, l + d), q(s, l + d)]; if (Q.some((v) => heightAt(v[0], v[2]) > z.y - .25)) { if (Q.every((v) => heightAt(v[0], v[2]) > z.y)) continue; } const e = (u) => -(1.05 - .6 * (u - a) / (b - a)); quad(Q, [e(l), e(l), e(l + d), e(l + d)]); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(w, 1)); g.setIndex(idx); const N = new Float32Array(p.length); for (let i = 1; i < N.length; i += 3) N[i] = 1; g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    const m = this.material = new THREE.MeshStandardMaterial({ color: '#f7cfdb', roughness: .9, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), u = this.u = { uPfT: { value: 0 } };
    m.onBeforeCompile = (s) => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute float aK; varying float vPk; varying vec3 vPw;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvPk = aK; vPw = (modelMatrix * vec4(position, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uPfT; varying float vPk; varying vec3 vPw;\n${HASH_GLSL}
        float pfPetal(vec2 w, float cell, float dens, out float tone) { vec2 i = floor(w / cell), best = vec2(0.); float a = 0.; tone = 1.; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 c = i + vec2(float(x), float(y)); float h = hw21(c), h2 = hw21(c + 19.7), h3 = hw21(c + 71.3); if (h > dens) continue; vec2 q = w / cell - c - vec2(.2 + .6 * h2, .2 + .6 * h3); float r = h3 * 6.283; q = vec2(q.x * cos(r) - q.y * sin(r), q.x * sin(r) + q.y * cos(r)); float d = length(q * vec2(1., 1.45 + .5 * h2)) * 2.9 + .35 * max(0., q.x * 3.); float v = 1. - smoothstep(.86, 1., d); if (v > a) { a = v; tone = .84 + .26 * h2; } } return a; }`)
        .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { float water = vPk < -.02 ? 1. : 0., k = abs(vPk); vec2 w = vPw.xz + water * vec2(uPfT * .05, uPfT * .02); float px = length(fwidth(w)), big = vn2(w * .16) * .6 + vn2(w * .55) * .4, tone = 1., t2 = 1.;
          if (water > .5) { vec2 q = w + 3. * vec2(vn2(w * .07), vn2(w * .07 + 9.)); big = vn2(q * vec2(.09, .16)) * .62 + vn2(q * .5) * .38; big += .16 * (vn2(w * 1.4) - .5); k = smoothstep(.66 - .3 * k, .76 - .3 * k, big); } else k *= smoothstep(.12, .78, big) * 1.15;
          float a1 = pfPetal(w, .055, k * .8, tone), a2 = pfPetal(w + 4.1, .1, k * .28, t2), nearA = max(a1, a2), farA = clamp(k * (water > .5 ? .5 + .42 * smoothstep(.25, .7, vn2(w * vec2(1.1, 2.3)) * .5 + vn2(w * 5.) * .5) : .36 * smoothstep(.3, .75, vn2(w * 1.9) * .55 + vn2(w * 6.3) * .45) * 1.5), 0., 1.); float f = smoothstep(.009, .03, px); diffuseColor.a = mix(nearA, farA, f) * smoothstep(0., .06, k); diffuseColor.rgb *= mix(a1 > a2 ? tone : t2, .96, f); if (diffuseColor.a < .02) discard; }`); };
    m.customProgramCacheKey = () => 'bf-petal-fall-3'; this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Fallen petals'; this.mesh.renderOrder = 4; this.mesh.userData.bake = false; this.mesh.receiveShadow = true; this.mesh.castShadow = false; parent.add(this.mesh); this.count = idx.length / 6;
  }
  tick(dt) { this.u.uPfT.value += Math.min(.1, dt || 0); }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.material.dispose(); }
}
