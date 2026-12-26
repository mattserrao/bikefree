// A volcano that burns: fountains of lava that throw glowing clots high over a crater, smoke lit red from below, rivers of lava, sparks and ash in the air, and the light of all this on the road, the rocks and the riders. [timanfaya treatment, 25 Dec 2026]
//
//   scene "lavaFire": { "rivers": [{ "line": [[lat, lon, half its width in m, height of its surface, or nothing: it lies on the ground], …] downstream, "rag": 0–1 how torn its edges are, "bank": height of the walls of crust it has built, m, "liftM": then so far above it, .2, "lamp": true lights the road like the first one, "hot": 0–1 how much of it lies open, .5 }],
//     "fountains": [{ "at": [lat, lon], "y": height of its vent, "highM": 220, "wideM": 26, "clots": 900, "lean": [m east, m south] the wind carries it, "fromM", "fullM": between these metres of the ride it grows, "part": a clock of its own, 0–1, "seenM": not drawn from farther off }],
//     "smoke": { "at", "y", "highM", "wideM", "puffs", "wind": [m east, m south] }, "steam": [{ "at", "y", "highM", "wideM", "puffs" }] red-lit steam, where lava meets the sea,
//     "nightM": [from, to] metres between which its light takes over from the day's, "sparks": [from, to, how many] metres where sparks and ash fall round the rider, "k": strength of its light, 1 }
//   const F = new LavaFire(parent, cfg, { toLocal, whereAt, uTime, low, engine })      F.tick(dt, camera) · F.light(sun, sky) · F.dispose()
// The strength of a fountain follows from where the rider is. Three lamps (two on phones): two walk along the nearest river beside the rider, one stands over the fountains. One draw a river, two a fountain, one each for smoke, steam, sparks. Silent.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { LavaRiver, LAVA_GLSL } from './lava-river.js';
import { SoftPuffs } from './soft-puffs.js';

const clamp = (v) => Math.max(0, Math.min(1, v)), ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** how strong a fountain plays at time t (0.55–1): long swells with short bursts on them        pure */
export const fountainPulse = (t, part = 0) => .76 + .14 * Math.sin(t * .43 + part * 6.28) + .10 * Math.sin(t * 1.7 + part * 11);
/** how far a fountain has grown when the ride is at metre s        pure */
export const grownAt = (s, { fromM = 0, fullM = 1 }) => ss(fromM, Math.max(fromM + 1, fullM), s);

const HEAD = '#include <common>\n#include <logdepthbuf_pars_vertex>\n', FHEAD = '#include <common>\n#include <logdepthbuf_pars_fragment>\n', TAIL = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}';
// clots: thrown up in a cone, stretched along their flight, cooling from white-gold to dull red as they fall
const CLOT_V = /* glsl */`${HEAD}attribute vec4 aS; uniform float uT, uH, uW, uK, uPx; uniform vec2 uLean; varying vec2 vQ; varying float vHeat, vA;
void main(){ float life = 2.4 * sqrt(uH / 60.) * (.55 + .60 * aS.x), t = fract(uT / life + aS.y), top = uH * (.22 + .80 * aS.x * aS.x) * uK, a = aS.z * 6.2832, r = uW * (.10 + .9 * aS.w) * (.35 + .65 * aS.x);
  float g = 4. * top, y = g * t * (1. - t * .985) - max(0., t - .82) * uH * .12; vec3 p = vec3(cos(a) * r * t * 1.5 + uLean.x * t * t * aS.x, y, sin(a) * r * t * 1.5 + uLean.y * t * t * aS.x), v = vec3(cos(a) * r * 1.5, g * (1. - 1.97 * t), sin(a) * r * 1.5);
  vec4 q = modelViewMatrix * vec4(p, 1.); vec2 d = (modelViewMatrix * vec4(v, 0.)).xy; float sp = length(d); d = sp > 1e-3 ? d / sp : vec2(0., 1.); float size = max(uH * .0085 * (.45 + 1.3 * aS.w * aS.w), -q.z * uPx * .9), len = size * (1. + min(3.2, sp / uH * .95));
  q.xy += d * position.y * len + vec2(-d.y, d.x) * position.x * size; vQ = position.xy; vHeat = mix(1.12, .40, pow(t, .8)) - .12 * aS.w; vA = smoothstep(0., .03, t) * smoothstep(1., .90, t) * step(.02, uK); gl_Position = projectionMatrix * q; vec4 mvPosition = q;
#include <logdepthbuf_vertex>
}`;
const CLOT_F = /* glsl */`${FHEAD}uniform float uGain; varying vec2 vQ; varying float vHeat, vA; ${HASH_GLSL}${LAVA_GLSL}
void main(){
#include <logdepthbuf_fragment>
  float d = length(vQ * vec2(1., .92)), a = (1. - smoothstep(.45, 1., d)) * vA; if (a < .02) discard; gl_FragColor = vec4(lavaHue(vHeat * (1.05 - .35 * d)) * uGain * a, a);${TAIL}`;
// the body of the fountain: a curtain of liquid fire turned to the eye, and the glow of the air round it
const BODY_V = /* glsl */`${HEAD}uniform float uH, uW, uK; uniform vec2 uLean; varying vec2 vP; void main(){ vP = vec2(position.x, position.y); vec4 c = modelViewMatrix * vec4(0., 0., 0., 1.), u = modelViewMatrix * vec4(0., 1., 0., 0.); vec2 up = normalize(u.xy + 1e-4); float h = uH * 1.5; vec4 q = c; q.xy += up * (position.y * h - uH * .22) + vec2(up.y, -up.x) * position.x * h * .62; q.z += uW * .4; gl_Position = projectionMatrix * q; vec4 mvPosition = q;
#include <logdepthbuf_vertex>
}`;
const BODY_F = /* glsl */`${FHEAD}uniform float uT, uGain, uK, uSeed, uNight; varying vec2 vP; ${HASH_GLSL}${LAVA_GLSL}
void main(){
#include <logdepthbuf_fragment>
  vec2 p = vec2(vP.x * .93, (vP.y * 1.5 - .22)); float y = p.y, x = p.x, top = .80 * uK; vec3 col = vec3(0.); float n = vn2(vec2(x * 15. + uSeed, y * 5. - uT * 2.1)) * .55 + vn2(vec2(x * 34. - uSeed, y * 11. - uT * 3.3)) * .30 + vn2(vec2(x * 70., y * 21. - uT * 4.6)) * .15;
  float sway = (vn2(vec2(y * 3. - uT * .9, uSeed)) - .5) * .10 * y, w = mix(.045, .165, smoothstep(0., .8, y / max(top, .05))) * (.75 + .5 * n), k = 1. - smoothstep(w * .22, w, abs(x + sway)), cut = 1. - smoothstep(top * .45, top * (.72 + .5 * n), y); float body = k * cut * smoothstep(-.045, .0, y); float holes = smoothstep(.22, .62, n + .34 * (1. - y / max(top, .05))); body *= holes;
  col += lavaHue(.62 + .50 * body * (1. - .45 * y / max(top, .05))) * body * 1.05; float r = length(vec2(x * 1.05, y - top * .30)), halo = exp(-r * r * 26.) * .30 + exp(-r * 5.2) * .15; halo *= smoothstep(.62, .30, r) * uK * uNight; col += vec3(1., .20, .028) * halo * (.86 + .14 * sin(uT * 2.3 + uSeed)); float a = clamp(body * 1.0, 0., 1.); if (a + halo < .004) discard; gl_FragColor = vec4(col * uGain, a * .8);${TAIL}`;
const SPARK_V = /* glsl */`${HEAD}attribute vec4 aS; uniform float uT, uN, uH; uniform vec3 uC; varying float vA, vE; void main(){ vec3 B = vec3(46., 17., 46.), p = aS.xyz * B + vec3(uT * (1.2 + aS.w), -uT * (.7 + 1.3 * fract(aS.w * 7.1)), uT * .5) + vec3(sin(uT * .8 + aS.w * 40.), 0., cos(uT * .7 + aS.w * 31.)) * .7; p = mod(p - uC + B * .5, B) - B * .5 + uC; vec4 q = viewMatrix * vec4(p, 1.); vE = step(.52, fract(aS.w * 13.7)); float d = -q.z; gl_Position = projectionMatrix * q; gl_PointSize = clamp((vE > .5 ? .036 : .05) * uH / max(d, .5), 1.6, 9.); vA = uN * smoothstep(1.2, 3.5, d) * smoothstep(24., 14., d) * (vE > .5 ? .55 + .45 * sin(uT * 6. + aS.w * 90.) : .8); vec4 mvPosition = q;
#include <logdepthbuf_vertex>
}`;
const SPARK_F = `${FHEAD}uniform float uGain; varying float vA, vE; void main(){\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2., a = (1. - smoothstep(.4, 1., r)) * vA; if (a < .02) discard; gl_FragColor = vE > .5 ? vec4(vec3(1.9, .50, .07) * uGain, a) : vec4(vec3(.020, .017, .016), a * .75);${TAIL}`;

export class LavaFire {
  constructor(parent, cfg, { toLocal, whereAt, heightAt, roadNear, uTime, low = false, engine = true }) {
    this.c = cfg; this.whereAt = whereAt; this.group = new THREE.Group(); this.group.name = 'Burning volcano'; parent.add(this.group); this.t = 0; this.engine = engine; this.low = low; this.gain = engine ? .26 : .8; this.s = 0; const at = (p) => toLocal(p[0], p[1]);
    this.rivers = (cfg.rivers || []).map((r, i) => new LavaRiver(this.group, r.line.map((p) => { const q = at(p); return [q.x, q.z, p[2], p[3] ?? (heightAt?.(q.x, q.z) ?? 0) + (r.liftM ?? .20)]; }), { uTime, gain: this.gain, hot: r.hot ?? .5, speed: r.speed ?? 1, name: `Lava river ${i}`, step: r.lamp ? 2 : low ? 9 : 5, rag: r.rag ?? 0, bank: low ? 0 : r.bank ?? 0 }));
    this.rows = this.rivers.flatMap((r, i) => (i && !cfg.rivers[i].lamp ? [] : r.rows.filter((q, k) => k % 3 === 0 && !((roadNear?.(q.x, q.z, 30)?.d ?? 99) < q.half + 4.5)))); /* no lamp where lava runs under a bridge: it would stand on the road */ const quad = [-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], R = (n) => { let q = n; return () => (((q = (q * 16807) % 2147483647) - 1) / 2147483646); };
    this.fountains = (cfg.fountains || []).map((f, i) => {
      const q = at(f.at), U = { uT: { value: 0 }, uH: { value: f.highM ?? 200 }, uW: { value: f.wideM ?? 26 }, uK: { value: 0 }, uLean: { value: new THREE.Vector2(...(f.lean || [0, 0])) }, uGain: { value: this.gain * 1.5 }, uSeed: { value: i * 7.7 }, uNight: { value: 0 }, uPx: { value: .0016 } }, n = Math.round((f.clots ?? 900) * (low ? .4 : 1)), g = new THREE.InstancedBufferGeometry(), r = R(911 + i * 77), s = new Float32Array(n * 4); for (let k = 0; k < n * 4; k++) s[k] = r();
      g.setAttribute('position', new THREE.Float32BufferAttribute(quad, 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aS', new THREE.InstancedBufferAttribute(s, 4)); g.instanceCount = n;
      const clots = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, vertexShader: CLOT_V, fragmentShader: CLOT_F, side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor })), bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); bg.setIndex([0, 1, 2, 0, 2, 3]);
      const body = new THREE.Mesh(bg, new THREE.ShaderMaterial({ uniforms: U, vertexShader: BODY_V, fragmentShader: BODY_F, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }));
      for (const [m, name, o] of [[body, `Lava fountain ${i}`, 5], [clots, `Lava clots ${i}`, 6]]) { m.name = name; m.frustumCulled = false; m.renderOrder = o; m.userData.noShadow = true; m.userData.bake = false; m.position.set(q.x, f.y, q.z); this.group.add(m); } return { f, U, clots, body };
    });
    const puffs = (c, name, life) => { const q = at(c.at), n = Math.round((c.puffs ?? 90) * (low ? .5 : 1)), w = c.wind || [120, 90], P = new SoftPuffs({ max: n, color: c.color || '#6a625e', life, wind: w, alpha: c.alpha ?? .8, farM: 26000, periodic: true, name }), W = c.wideM ?? 60, H = c.highM ?? 400; for (let k = 0; k < n; k++) { const a = k * 2.4, r = W * .22 * ((k * .618) % 1); P.set(k, q.x + Math.cos(a) * r, c.y, q.z + Math.sin(a) * r, k / n, H * (.55 + .45 * ((k * .381) % 1)), W * (.7 + .6 * ((k * .271) % 1)), c.thick ?? .8); } P.commit(n); P.mesh.userData.bake = false; P.mesh.renderOrder = 4; this.group.add(P.mesh); return P; };
    this.smoke = cfg.smoke ? puffs(cfg.smoke, 'Volcano smoke', 34) : null; this.steam = (cfg.steam || []).map((c, i) => puffs({ wind: [40, 30], color: '#b9b0ac', ...c }, `Lava steam ${i}`, 9));
    const lamp = (d) => { const l = new THREE.PointLight('#ff7428', 0, d, 2); l.castShadow = false; l.name = 'Lava light'; this.group.add(l); return l; }; this.lamps = [lamp(120), ...(low ? [] : [lamp(120)])]; this.great = lamp(0); this.great.decay = 1;
    if (cfg.sparks) { const n = Math.round((cfg.sparks[2] ?? 420) * (low ? .4 : 1)), r = R(4711), s = new Float32Array(n * 4); for (let k = 0; k < n * 4; k++) s[k] = r(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aS', new THREE.Float32BufferAttribute(s, 4)); this.sparks = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uN: { value: 0 }, uC: { value: new THREE.Vector3() }, uH: { value: 900 }, uGain: { value: this.gain } }, vertexShader: SPARK_V, fragmentShader: SPARK_F, transparent: true, depthWrite: false })); this.sparks.name = 'Sparks and ash'; this.sparks.frustumCulled = false; this.sparks.renderOrder = 7; this.sparks.userData.bake = false; this.group.add(this.sparks); }
    this.day = [new THREE.Color(.5, .48, .44), new THREE.Color(.4, .45, .52)];
  }
  light(sun, sky) { this.day[0].copy(sun).multiplyScalar(.30); this.day[1].copy(sky).multiplyScalar(.95); }
  tick(dt, camera) {
    const e = camera?.position || camera; if (!e) return; const s = this.whereAt?.(e); if (s != null) this.s = s; this.t = (this.t + Math.min(dt, .25)) % 3600; const [a, b] = this.c.nightM || [0, 1], night = ss(a, b, this.s), k = this.c.k ?? 1; let power = 0;
    for (const q of this.fountains) { const on = grownAt(this.s, q.f), K = on * fountainPulse(this.t, q.f.part || 0); q.U.uT.value = this.t + (q.f.part || 0) * 30; q.U.uK.value = K; q.U.uNight.value = .25 + .75 * night; q.clots.visible = q.body.visible = K > .02 && (!q.f.seenM || Math.hypot(q.body.position.x - e.x, q.body.position.z - e.z) < q.f.seenM); power = Math.max(power, K * (q.f.highM ?? 200) / 200); }
    const red = night * Math.min(1.2, .25 + power);
    for (const P of [this.smoke, ...this.steam]) { if (!P) continue; P.time += dt; const U = P.U; U.uLit.value.copy(this.day[0]).multiplyScalar(1 - night).add(_c.setRGB(.95, .125, .018).multiplyScalar(red * (P === this.smoke ? .55 : .7))); U.uSky.value.copy(this.day[1]).multiplyScalar(1 - .55 * night).add(_c.setRGB(.20, .022, .006).multiplyScalar(red * .7)); if (night > .5) P.sun(0, -1, 0); else P.sun(-.9, .25, .1); }
    // the two lamps beside the rider: on the river, a little ahead and a little behind
    let best = null, bd = 1e9; for (const q of this.rows) { const d = (q.x - e.x) ** 2 + (q.z - e.z) ** 2; if (d < bd) { bd = d; best = q; } } const near = best && night > .01 ? ss(170, 60, Math.sqrt(bd)) : 0, i = this.rows.indexOf(best), flick = .90 + .07 * Math.sin(this.t * 3.1) + .05 * Math.sin(this.t * 7.7), kk = k * this.gain * (this.engine ? 3.85 : .5);
    this.lamps.forEach((l, n) => { const q = this.rows[Math.max(0, Math.min(this.rows.length - 1, i + (n ? 1 : -3)))]; if (near && q) l.position.set(q.x, q.y + 4.6, q.z); l.intensity = near * night * flick * 1300 * kk; });
    const f = this.fountains[0]; if (f) { this.great.position.set(f.body.position.x, f.f.y + (f.f.highM ?? 200) * .55, f.body.position.z); this.great.intensity = night * power * flick * (this.c.greatK ?? 900) * kk; }
    if (this.sparks) { const [f0, f1] = this.c.sparks, U = this.sparks.material.uniforms, n = ss(f0, f0 + 500, this.s) * ss(f1 + 200, f1, this.s); this.sparks.visible = n > 0; U.uN.value = n; U.uT.value = this.t; U.uC.value.copy(e); if (camera.projectionMatrix && globalThis.innerHeight) U.uH.value = globalThis.innerHeight * camera.projectionMatrix.elements[5] / 2; }
  }
  dispose() { for (const r of this.rivers) r.dispose(); for (const q of this.fountains) for (const m of [q.clots, q.body]) { m.geometry.dispose(); m.material.dispose(); } this.smoke?.dispose(); for (const p of this.steam) p.dispose(); this.sparks?.geometry.dispose(); this.sparks?.material.dispose(); this.group.removeFromParent(); }
}
const _c = new THREE.Color();
