// The moment a square's lamps come on: a landmark lit from its foot to its top, then a hundred lamps one after the other ahead of the rider, and they stay on for the rest of the evening, later laps too. [marrakech treatment, 25 Dec 2026]
//
//   scene "lampRise": { "flood": [{ "kit": a street kit's file, "asset", "at": [lat, lon], "y": its foot, m above the sea, "yaw", "scale", "highM": how high it is, "fromM", "fullM": the ride's metres between which the light climbs it, "k": 1, "rest": .1 how much of it shows before }],
//                       "lamps": { "fromM", "fullM", "points": [[lat, lon, m over the ground], …], "colors", "sizeM": .5, "k": 1 }, "pool": { "at": [lat, lon], "r": m, "k": .5 } (the ground under them; needs a scene with fireworks: street-light.js pool), "wakeAt": .5, "seenToM": 6000 }
//   const L = new LampRise(parent, cfg, { toLocal, heightAt, metre, dusk, light, low })      L.tick(dt, camera) · L.dispose()      riseAt(s, was, { fromM, fullM }) pure
// "wakeAt": it is only evening enough from this level of the city's lamps on (cityBlocks.live); under it all is out, so a new ride begins in daylight again. "seenToM": a lap's metres up to which it is only dark when the lap has been ridden before: there all is on. A version of the game without that level has everything on. One draw for the lamps, one for each landmark.
import * as THREE from '../../../../vendor/three.js';
import { StreetKit, loadStreetKit } from '../city/tokyo-street.js';

/** how far the light has come (0–1) with the ride at metre s: it climbs between the two metres and never goes back; more than 300 m past the end it has not been seen, and counts as done        pure */
export const riseAt = (s, was, { fromM, fullM }) => { const k = Math.max(0, Math.min(1, (s - fromM) / Math.max(1, fullM - fromM))); return Math.max(was, k); };
const POINT_V = '#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aC; attribute float aI; uniform float uK, uS, uH; varying vec3 vC; varying float vA; void main(){ vec4 v = viewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * v; float px = uS * uH / max(1., -v.z), t = clamp((uK - aI * .92) / .08, 0., 1.); gl_PointSize = clamp(px * 5., 3.6, 46.) * (1. + .7 * sin(t * 3.1416)); vC = aC; vA = t * clamp(.35 + px, .35, 1.) * smoothstep(3., 9., -v.z);\n#include <logdepthbuf_vertex>\n}';
const POINT_F = '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uB; varying vec3 vC; varying float vA; void main(){\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; float a = ((1. - smoothstep(.06, .22, r)) + .30 * (1. - smoothstep(0., 1., r))) * vA; if (a < .006) discard; gl_FragColor = vec4(vC * uB * 1.5, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}';
/** the kit's own glow, but only as high as the light has climbed */
function climb(m, U) {
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey, was = 'vK4.r * 1.15'; m.userData.live = 1;
  m.onBeforeCompile = (s, r) => { prev.call(m, s, r); if (!s.fragmentShader.includes(was)) { console.warn('lamp rise: the kit\'s glow did not take the light'); return; } s.uniforms.uLrFront = U; s.fragmentShader = `uniform vec4 uLrFront;\n${s.fragmentShader}`.replace(was, 'vK4.r * (uLrFront.z + uLrFront.w * (1. - smoothstep(uLrFront.x - uLrFront.y, uLrFront.x, vKw.y)))'); };
  m.customProgramCacheKey = () => `${key.call(m)}|lamp-rise`; m.needsUpdate = true;
}

export class LampRise {
  constructor(parent, cfg, { toLocal, heightAt, metre, dusk = null, light = () => null, low = false }) {
    this.c = cfg; this.o = { metre, dusk, light, low }; this.group = new THREE.Group(); this.group.name = 'Lamps that come on'; parent.add(this.group); this.floods = []; this.k = 0; this.gone = false;
    for (const f of cfg.flood || []) loadStreetKit(f.kit).then((K) => {
      if (this.gone || !K.get(f.asset)) return; const p = toLocal(...f.at), y = f.y ?? heightAt(p.x, p.z), U = { value: new THREE.Vector4(y, (f.highM || 60) * .16, f.rest ?? .1, f.k ?? 1) }, S = new StreetKit(this.group, K, [{ asset: f.asset, x: p.x, y, z: p.z, rot: f.yaw || 0, scale: f.scale || 1, foot: false }], { low, name: 'Floodlit landmark' });
      climb(S.material, U); this.floods.push({ f, y, U, S, k: 0 }); });
    const L = cfg.lamps, P = L?.points || []; if (!P.length) return;
    const pos = [], col = [], id = [], C = new THREE.Color(), tones = L.colors || ['#ffc97a', '#ffb658', '#ffdca0'], n = low ? P.length >> 1 : P.length;
    for (let i = 0; i < n; i++) { const q = toLocal(P[i][0], P[i][1]); pos.push(q.x, heightAt(q.x, q.z) + P[i][2], q.z); C.set(tones[i % tones.length]); col.push(C.r, C.g, C.b); id.push(i / n); }      // (in the order the scene names them)
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('aI', new THREE.Float32BufferAttribute(id, 1)); g.computeBoundingSphere();
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uK: { value: 0 }, uS: { value: L.sizeM ?? .5 }, uB: { value: L.k ?? 1 }, uH: { value: 900 } }, vertexShader: POINT_V, fragmentShader: POINT_F }); this.p = new THREE.Points(g, this.m); this.p.name = 'Lamps one by one'; this.p.visible = false; this.group.add(this.p);
    const q = cfg.pool && toLocal(...cfg.pool.at); this.at = q ? { x: q.x, z: q.z } : null;
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; const s = this.o.metre(c), D = this.o.dusk?.(), all = D == null, up = all || D > (this.c.wakeAt ?? .5); if (s == null && !all) return;
    const past = up && s < (this.c.seenToM ?? -1), go = (q, k) => (all || past ? 1 : up ? riseAt(s, k, q) : 0);
    for (const q of this.floods) { q.k = go(q.f, q.k); const e = q.k * q.k * (3 - 2 * q.k), H = (q.f.highM || 60) * (q.f.scale || 1); q.U.value.x = q.y - 1 + e * (H * 1.2 + 2); q.U.value.w = q.k > 0 ? q.f.k ?? 1 : 0; q.S.tick(dt, camera); }
    if (!this.p) return; this.k = go(this.c.lamps, this.k); this.m.uniforms.uK.value = this.k; this.p.visible = this.k > 0;
    if (camera?.projectionMatrix && globalThis.innerHeight) this.m.uniforms.uH.value = globalThis.innerHeight * camera.projectionMatrix.elements[5] / 2;
    if (this.at) this.o.light()?.pool(this.at.x, this.at.z, this.c.pool.r || 60, (this.c.pool.k ?? .5) * this.k);
  }
  dispose() { this.gone = true; for (const q of this.floods) q.S.dispose(); this.g?.dispose(); this.m?.dispose(); this.group.removeFromParent(); }
}
