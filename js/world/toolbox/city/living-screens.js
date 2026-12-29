// Great picture walls on a city's fronts, all in one draw: each plays a little scene of its own out of the shader, and one can show the rider, live. [lasvegas second round, 28 Dec 2026]
//
//   scene "livingScreens": { "leadM": 300 (how far ahead of the rider one comes on), "power": 1, "items": [{ "lat", "lon", "y" (its foot, over the sea), "faceDeg" (the bearing it looks to), "w", "h", "show", "color", "color2", "onM" (the ride's metre, over all laps, from which it plays), "youM": metre from which it shows the rider, live }] }
//     show: sun (a sun on the sea of stripes) · road (a road into the hills) · wave (ribbons of colour) · bloom (flowers that open) · disc (rings that turn) · stars (a night sky with a comet)
//   const S = new LivingScreens(parent, cfg, { toLocal, ride: () => metres over all laps | null, dusk: { value } | null, low })      S.tick(dt) · S.wantsLive(camera) → true while a live one is near and in front · S.live = a texture · S.dispose()
//   Nothing in them jumps: every movement takes seconds.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

export const SHOWS = ['sun', 'road', 'wave', 'bloom', 'disc', 'stars'];
/** A screen's four corners, seen from the front: left foot, right foot, right head, left head; face: the bearing it looks to, degrees (0 north, 90 east), x east and z south.        pure */
export function corners(x, y, z, w, h, faceDeg) { const a = faceDeg * Math.PI / 180, rx = Math.cos(a), rz = Math.sin(a), k = w / 2; return [[x + rx * k, y, z + rz * k], [x - rx * k, y, z - rz * k], [x - rx * k, y + h, z - rz * k], [x + rx * k, y + h, z + rz * k]]; }

export class LivingScreens {
  constructor(parent, cfg, { toLocal, ride = () => null, dusk = null, low = false } = {}) {
    this.cfg = cfg; this.ride = ride; this.far = 0; this.you = []; this.u = { uT: { value: 0 }, uAt: { value: 0 }, uPow: { value: cfg.power ?? 1 }, uDusk: dusk || { value: 1 }, uLive: { value: null }, uLiveOn: { value: 0 } };
    const P = [], U = [], S = [], A = [], B = [], I = [], col = (h, a) => { const n = parseInt(h.slice(1), 16); a.push((n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255); };
    for (const [i, q] of (cfg.items || []).entries()) {
      const p = q.x != null ? q : { ...toLocal(q.lat, q.lon) }, y = q.y, C = corners(p.x, y, p.z, q.w, q.h, q.faceDeg), o = P.length / 3;
      C.forEach((c, k) => { P.push(...c); U.push(k === 0 || k === 3 ? 0 : 1, k < 2 ? 0 : 1, q.w / q.h, q.h); S.push(Math.max(0, SHOWS.indexOf(q.show)), i * .37 % 1, q.onM ?? 0, q.youM ?? 1e7); col(q.color || '#ff6a9c', A); col(q.color2 || '#46e0e0', B); }); I.push(o, o + 1, o + 2, o, o + 2, o + 3);
      if (q.youM != null) this.you.push({ x: p.x, z: p.z, y: y + q.h / 2, m: q.youM, a: q.faceDeg * Math.PI / 180 });
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aU', new THREE.Float32BufferAttribute(U, 4)); g.setAttribute('aS', new THREE.Float32BufferAttribute(S, 4)); g.setAttribute('aA', new THREE.Float32BufferAttribute(A, 3)); g.setAttribute('aB', new THREE.Float32BufferAttribute(B, 3)); g.setIndex(I); g.computeBoundingSphere();
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.DoubleSide,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec4 aU, aS; attribute vec3 aA, aB; varying vec4 vU, vS; varying vec3 vA, vB, vW;
        void main() { vU = aU; vS = aS; vA = aA; vB = aB; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w;
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        uniform float uT, uAt, uPow, uDusk, uLiveOn; uniform sampler2D uLive; varying vec4 vU, vS; varying vec3 vA, vB, vW;
        ${HASH_GLSL}
        float disc(vec2 p, float r, float s) { return smoothstep(r + s, r - s, length(p)); }
        void main() {
          #include <logdepthbuf_fragment>
          vec2 u = vU.xy, p = vec2((u.x - .5) * vU.z, u.y - .5); float t = uT + vS.y * 40., k = floor(vS.x + .5), s = max(.004, fwidth(p.y)); vec3 A = vA * vA, B = vB * vB, c;
          if (vS.w < uAt && uLiveOn > .5) { vec3 q = texture2D(uLive, u).rgb; float bars = smoothstep(0., .5, abs(u.x - .5) * 2.); c = q + mix(A, B, u.y) * .10 * bars; }
          else if (k < .5) { vec2 q = p - vec2(0., .02 + .06 * sin(t * .22)); float d = disc(q, .30, s), cut = smoothstep(.0, s * 2., abs(fract((q.y - .02) * 14.) - .5) - .5 + clamp(.95 + q.y * 3.4, .12, 1.)); c = mix(A * .22, B * .12, u.y); vec3 sun = mix(A, vec3(1., .75, .22), clamp(.5 + q.y * 2., 0., 1.)); c = mix(c, sun * 1.25, d * (q.y > .02 ? 1. : cut)); float w = p.y + .22 + .012 * sin(p.x * 22. + t * .9); if (w < 0.) { float l = smoothstep(.55, .95, sin((p.y * 90. + sin(p.x * 9. + t * .7) * 1.6) - t * .8)); c = mix(B * .10, mix(A, vec3(1., .7, .3), .5) * 1.1, l * smoothstep(.42, .02, abs(p.x)) + .10); } }
          else if (k < 1.5) { float h = p.y + .04, hill = .07 * sin(p.x * 5. + 1.) + .05 * sin(p.x * 11.) + .06; if (h > hill) { c = mix(A * .9, B * .16, clamp((h - .02) * 2.2, 0., 1.)); c += vec3(1., .72, .3) * disc(p - vec2(.0, .14), .11, s) * .9; } else if (h > 0.) c = B * .10; else { float z = .10 / max(.01, -h), x = p.x * z; c = B * .07 + A * .05; float road = smoothstep(.17, .15, abs(x)); float dash = step(.5, fract(z * .9 + t * .55)) * smoothstep(.014, .008, abs(x)) * smoothstep(12., 5., z); float edge = smoothstep(.025, .010, abs(abs(x) - .16)), grid = smoothstep(.06, .0, abs(fract(z * .9 + t * .55) - .5)) * (1. - road); c = mix(c, vec3(.012), road) + vec3(1., .85, .5) * dash + A * edge * 1.2 + B * grid * .55 * smoothstep(9., 2., z); } }
          else if (k < 2.5) { c = B * .05; for (int i = 0; i < 4; i++) { float f = float(i), y = .16 * sin(p.x * (2.1 + f * .5) + t * (.32 + .07 * f) + f * 1.9) + .07 * sin(p.x * 5.3 - t * .4 + f); float d = p.y - y + (f - 1.5) * .11; c += mix(A, B, f / 3.) * (exp(-d * d * 420.) * 1.05 + .30 * smoothstep(.0, -.30, d) * smoothstep(-.42, -.0, d)); } }
          else if (k < 3.5) { c = mix(B * .07, A * .10, u.y); for (int i = 0; i < 5; i++) { float f = float(i), h = hw31(vec3(f, 3., vS.y)), life = .5 - .5 * cos(t * (.16 + .05 * h) + f * 1.7); vec2 q = p - vec2((f - 2.) * .21 * vU.z, .16 * sin(f * 2.4)); float a = atan(q.y, q.x) + t * .06, r = length(q), R = (.10 + .13 * life) * (.62 + .38 * abs(cos(a * 3.5))); vec3 C = mix(A, B, fract(f * .41)); c = mix(c, C * (.45 + r / R * .75), smoothstep(R + s, R - s, r)); c = mix(c, vec3(1., .78, .25), disc(q, .032 + .012 * life, s)); } }
          else if (k < 4.5) { float r = length(p), a = atan(p.y, p.x); c = mix(A * .10, B * .08, u.x); float ring = floor(r * 13.), on = step(.40, fract(a / 6.2832 * (3. + mod(ring, 3.)) + t * (mod(ring, 2.) < 1. ? .05 : -.07) + ring * .3)); float line = smoothstep(.5, .36, abs(fract(r * 13.) - .5)); c += mix(A, B, mod(ring, 2.)) * on * line * smoothstep(.80, .1, r) * 1.15; c = mix(c, vec3(1., .82, .4), disc(p, .045, s)); }
          else { c = mix(A * .16, B * .05, u.y); vec2 g = p * 17., i = floor(g); float h = hw31(vec3(i, 1.)); vec2 o = fract(g) - .5 - .3 * vec2(h - .5, fract(h * 7.) - .5); c += vec3(1., .92, .8) * step(.62, h) * smoothstep(.10 + .06 * h, 0., length(o)) * (.55 + .45 * sin(t * (.5 + h) + h * 40.)); float x = mod(t * .10, 1.6) - .8; vec2 q = p - vec2(x * vU.z * .8, .18 - x * .16); float tail = smoothstep(-.42, 0., q.x) * step(q.x, 0.); c += mix(A, vec3(1.), .4) * (disc(q, .018, s) * 1.4 + tail * tail * smoothstep(.022 * tail + s, 0., abs(q.y + q.x * .16 / .8 / vU.z)) * .9); }
          // a wall of lamps: its dots show only from close by; a dark rim
          float px = fwidth(u.y) * vU.w; vec2 l = abs(fract(vec2(u.x * vU.z, u.y) * vU.w / .16) - .5); c *= mix(1., 1.35 * smoothstep(.5, .28, max(l.x, l.y)), smoothstep(.06, .02, px)); vec2 e = min(u, 1. - u) * vec2(vU.z, 1.) * vU.w; c *= smoothstep(.0, .22, min(e.x, e.y));
          float on = smoothstep(0., 25., uAt - vS.z); gl_FragColor = vec4(c * uPow * mix(.62, 1.25, uDusk) * mix(.05, 1., on), 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Living screens'; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.userData.bake = false; this.low = low; parent.add(this.mesh);
  }
  set live(t) { this.u.uLive.value = t; this.u.uLiveOn.value = t ? 1 : 0; }
  /** near one that shows the rider, and on the side it looks to        */
  wantsLive(c) { if (this.low || !this.you.length) return false; const at = this.u.uAt.value; return this.you.some((q) => { if (at < q.m) return false; const x = c.position.x - q.x, z = c.position.z - q.z, d = Math.hypot(x, z); return d < 260 && x * Math.sin(q.a) - z * Math.cos(q.a) > 0; }); }
  tick(dt) { this.u.uT.value = (this.u.uT.value + Math.min(.1, dt || 0)) % 7200; const s = this.ride(); if (s != null) { if (s > this.far || s < this.far - 400) this.far = s; this.u.uAt.value = this.far + (this.cfg.leadM ?? 300); } }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.material.dispose(); }
}
