// A salt flat in the engine: six-sided plates with raised rims to the horizon, wheel tracks polished into the crust in place of a road, and on the way home a skin of water that mirrors all that stands on it. [uyuni treatment, 24 Dec 2026]
//
//   routes.js  saltPan: { shore: metre of the road where the salt begins, tracks: [[metres right, sway, wavelength, start, strength], …], water: { fromM, fullM } }      level, colour: the scene's effects.saltFlat { levelM }
//   const P = new SaltPan(world, cfg)      P.frame(camera) before the picture · P.pan: the uniforms the ground and the road read (PAN_PARS) · P.dispose()
//
// One sheet at the salt's level from the rider to the horizon. The engine's ground goes under it past the shore, the road's own ribbon ends there (road.skip). The rims round the rider are real (toolbox/effects/salt-ridges.js), further off they are drawn,
// from the same table of numbers. The mirror is the scene drawn once more from under the water (toolbox/core/mirror-view.js), only while there is any.
import * as THREE from '../../vendor/three.js';
import { lit } from './lit.js';
import { SaltRidges, SALT_GLSL, PLATE_M, saltTable } from '../world/toolbox/effects/salt-ridges.js';
import { thin } from '../world/toolbox/effects/salt-flat.js';
import { PAN_PARS } from './salt-ground.js';
import { MirrorView } from '../world/toolbox/core/mirror-view.js';

const SIZE = { low: 512, balanced: 960, high: 1440 }, NEAR = 10, MAX = 64, f1 = (v) => { const s = (+v).toFixed(4); return s; };
export const TRACKS = [[0, 0, 1000, 0, 1], [6.6, 6.2, 1460, .4, .7], [-9.4, 8.6, 2130, 2.1, .55]];
/** Where track t runs at s m: metres right of the route's line.        pure (the same in GLSL below) */
export const lane = (t, s) => t[0] + t[1] * Math.sin(s * 6.28318 / t[2] + t[3]) + t[1] * .16 * Math.sin(s * 6.28318 / (t[2] * .23) + t[3] * 3.1);
/** How far a point s along, d right is from the nearest track's middle (the crust lies low there).        pure */
export const wheelM = (T, s, d) => { let m = 1e4; for (const t of T) m = Math.min(m, Math.abs(d - lane(t, s)) + (1 - t[4]) * 1.6); return m; };

const PARS = (T) => /* glsl */`${SALT_GLSL}${PAN_PARS}
  uniform sampler2D uMirT; uniform mat4 uMirM; uniform float uWet; uniform vec4 uLine[${NEAR}]; uniform int uLineN; uniform vec4 uRim; uniform float uRipT;
  float gWet = 0., gRut = 0., gRim = 0.;
  // along the route's line and right of it
  vec2 roadSD(vec2 p){ float b = 1e9; vec2 r = vec2(0., 1e4); for (int i = 0; i < ${NEAR - 1}; i++) { if (i >= uLineN - 1) break; vec2 a = uLine[i].xy, e = uLine[i + 1].xy - a, w = p - a; float L = max(length(e), .01); vec2 u = e / L; float t = clamp(dot(w, u), 0., L), q = distance(w, u * t); if (q < b) { b = q; r = vec2(uLine[i].z + t, dot(w, vec2(-u.y, u.x))); } } return vec2(r.x, sign(r.y) * b); }
  float lane(float s, vec4 t){ return t.x + t.y * sin(s * 6.28318 / t.z + t.w) + t.y * .16 * sin(s * 6.28318 / (t.z * .23) + t.w * 3.1); }
  // the wheels' two ruts of every track: how worn (x), how far the nearest track (y)
  vec2 ruts(float s, float d, float w){ vec2 r = vec2(0., 1e4); ${T.map((t) => `{ float q = d - lane(s, vec4(${t.slice(0, 4).map(f1).join(', ')})), e = abs(abs(q) - .84); r.x = max(r.x, ${f1(t[4])} * (smoothstep(.36 + w, .13, e) + .30 * smoothstep(1.9 + w, .7, abs(q)))); r.y = min(r.y, abs(q) + ${f1((1 - t[4]) * 1.6)}); }`).join(' ')} return r; }`;

const SURFACE = (rim) => /* glsl */`{
  vec2 P = vW.xz; float dist = distance(vW, uCam), ps = panShore(P); vec2 Px = dFdx(P), Py = dFdy(P); vec4 n7 = texture2D(uNoise, P / 730.), n2 = texture2D(uNoise, P / 211.), n6 = texture2D(uNoise, P / 61.), n1 = texture2D(uNoise, P / 9.3), n0 = texture2D(uNoise, P / 1.7);
  ${rim ? '' : 'if (ps + (n1.r - .5) * 7. + (n0.g - .5) * 2.4 < 0.) discard;'}
  vec2 sd = dist < 2600. ? roadSD(P) : vec2(0., 1e4); float wd = length(vec2(dot(Px, normalize(vec2(1.))), dot(Py, normalize(vec2(1.))))); vec2 ru = abs(sd.y) < 26. ? ruts(sd.x, sd.y, min(.5, dist * .0011)) : vec2(0., 1e4); ru.x *= smoothstep(2500., 1500., dist) * smoothstep(-30., 40., ps + 30.);
  float rk = (1. - smoothstep(uRim.z, uRim.w, distance(P, uRim.xy))) * (1. - smoothstep(.0, .06, uWet)), on = smoothstep(20., 120., ps);
  // the water: first in the hollows, then over everything; the highest rims last
  float lie = n2.r * .42 + n6.g * .34 + n1.g * .10 + .07; gWet = uWet <= .001 ? 0. : smoothstep(1. - uWet * 1.18, 1.09 - uWet * 1.18, lie + uWet * .16) * smoothstep(30., 130., ps);
  vec3 c = SALTC * (.83 + .13 * n7.g + .05 * n2.g) * mix(vec3(1.), vec3(.985, 1., 1.02), n2.a); vec2 tilt = vec2(0.);
  vec4 cell = dist < 520. ? saltCells(P) : vec4(1., 0., 0., .5); float m = cell.x * ${f1(PLATE_M)}; vec2 e = cell.yz; float w = length(vec2(dot(Px, e), dot(Py, e))), see = smoothstep(2.0, .42, w), seeW = see * smoothstep(520., 260., dist), low = mix(1., .62, clamp(ru.x * 1.2, 0., 1.)) * on, rq = rk * smoothstep(1.1, 2.9, ru.y);      // (rq: where the rims are real and stand up; on the tracks they are worn down to a line)
 
  float hum = saltNoise(P * .17 + 9.).y, H = .55 + .85 * hum;
  // each plate a tone of its own, paler to its rim, a little dished
  c *= mix(.93, .80 + .20 * cell.w, seeW * on); c *= mix(1., mix(.93, 1.03, smoothstep(.55, .10, m)), seeW * on * .9); tilt += e * smoothstep(.75, .12, m) * smoothstep(0., .1, m) * .045 * seeW;
  ${rim ? `gRim = smoothstep(.006, .034, vRimY); c = mix(c * mix(vec3(1.), vec3(.62, .68, .77), smoothstep(-.004, .003, vRimY) * on * smoothstep(1.3, 2.9, ru.y)), SALTC * 1.16, max(gRim, smoothstep(.15, .05, m) * low * .95 * smoothstep(2.9, 1.3, ru.y)));` : `
  float rw = .055 + .05 * n0.r + w * .5, crest = smoothstep(rw + .08, rw * .3, m) * low * (1. - rq) * seeW; vec2 sd2 = normalize(uSunDir.xz + 1e-4); float to = dot(sd2, e), reach = .062 * H * max(to, 0.) * sqrt(max(0., 1. - uSunDir.y * uSunDir.y)) / max(uSunDir.y, .12);
  float shade = smoothstep(reach * 1.5 + .05 + w * .6, reach * .5, m) * smoothstep(.02, .3, to) * low * (1. - rq) * seeW; c *= mix(vec3(1.), vec3(.60, .66, .76), shade * .7 * (1. - crest));
  c *= mix(vec3(1.), vec3(.64, .70, .79), smoothstep(rw + .20 + w, rw + .03, m) * (1. - crest) * smoothstep(.75, 1., low) * (1. - rq) * seeW * .8); c = mix(c, SALTC * 1.16, crest * .95); tilt -= e * crest * .5 * (1. - smoothstep(0., .5, w)) * smoothstep(0., .05 + w * 2., m); gRim = crest;
  // under the real rims: their shade on the plates
  if (rk > .01 && m < .8) { float hh = saltH(P, ru.y), run = to * m, up = m * uSunDir.y / max(1e-3, dot(uSunDir.xz, e)), sh = run > 0. ? 1. - smoothstep(hh * .55, hh * 1.2 + w, up) : 0.; c *= mix(vec3(1.), vec3(.68, .74, .85), sh * rq * on); c *= 1. - exp(-m / .10) * min(1., hh * 11.) * .22 * rq; }`}
  // the crust close by: pitted, with crystals; salt dust lying in low ripples further off
  float gk = smoothstep(15., 3., dist) * (1. - .75 * ru.x); if (gk > .01) { vec4 ga = texture2D(uNoise, P / 1.37), gb = texture2D(uNoise, P.yx / .53 + .3); tilt += ((ga.rg - .5) * .34 + (gb.rg - .5) * .26) * gk; c *= 1. + ((ga.b - .5) * .20 + (gb.b - .5) * .16) * gk; }
  // polished ruts: greyer, smooth, combed along the way by the tyres
  float comb = texture2D(uNoise, vec2(sd.x / 23., sd.y * .9)).r * .6 + texture2D(uNoise, vec2(sd.x / 7.1, sd.y * 2.3)).g * .4; c = mix(c, SALTC * vec3(.60, .625, .66) * (.78 + .46 * comb), clamp(ru.x, 0., 1.) * .88 * (1. - .7 * gRim)); tilt *= 1. - .6 * ru.x;
  alb = c; float dampE = uWet > .001 ? smoothstep(1. - uWet * 1.5, 1.12 - uWet * 1.5, lie + uWet * .2) : 0.; alb *= mix(vec3(1.), vec3(.86, .88, .92), dampE * .5);
  nW = ${rim ? 'normalize(nW + vec3(tilt.x, 0., tilt.y) * .8)' : 'normalize(vec3(tilt.x, 1., tilt.y))'}; nW = normalize(mix(nW, vec3(0., 1., 0.), gWet * .85)); rough = mix(mix(.86, .52, ru.x), .5, dampE); ao = 1.; thru = ${rim ? 'c * .30 * gRim' : 'vec3(0.)'}; bfGloss = mix(.55, .25, gWet); }`;

const WATER = /* glsl */`if (gWet > .001) { vec3 Vw = normalize(uCam - vW); float dist = distance(vW, uCam), rr = distance(vW.xz, uRider.xz);
    vec4 q = uMirM * vec4(vW, 1.); vec2 rip = (vec2(texture2D(uNoise, vW.xz / 3.1 + uTime * .010).r, texture2D(uNoise, vW.xz / 3.1 - uTime * .008 + .4).g) - .5) * .0045 * smoothstep(300., 8., dist);
    { vec2 a = vW.xz - uRider.xz; float ring = sin(rr * 9. - uTime * 11.) * exp(-rr * .55) * smoothstep(.2, .8, rr); rip += a / max(rr, .1) * ring * .006 * uRipT; }
    vec3 mir = texture2D(uMirT, clamp(q.xy / q.w + rip, .001, .999)).rgb; float F = mix(.34, 1., pow(1. - max(Vw.y, 0.), 2.4)); outgoingLight = mix(outgoingLight, mix(outgoingLight * .80 + mir * .12, mir * .97, F), gWet * (1. - gRim * .6)); }
  #include <opaque_fragment>`;

export class SaltPan {
  constructor(world, cfg) {
    const S = world.full.effects?.saltFlat || {}, R = world.route, I = world.index, end = R.turnIdx || R.dist.length - 1; this.w = world; this.cfg = cfg; this.level = S.levelM; this.T = cfg.tracks || TRACKS; this.group = new THREE.Group(); this.group.name = 'Engine salt';
    const line = []; for (let i = 0; i <= end; i++) if (R.dist[i] >= cfg.shore - 700) { const v = new THREE.Vector2(I.xs[i], I.zs[i]); v.s = R.dist[i]; line.push(v); } this.line = thin(line, MAX); { const a = this.line.at(-2), b = this.line.at(-1), u = b.clone().sub(a).normalize(), v = b.clone().addScaledVector(u, 1500); v.s = b.s + 1500; this.line.push(v); }      // (the tracks run on past the turn)
    const a = world.at(cfg.shore, 0), b = world.at(Math.min(R.dist[end], cfg.shore + 1500), 0), L = Math.hypot(b.x - a.x, b.z - a.z) || 1; this.pan = world.U; this.pan.uPan.value.set(a.x, a.z, (b.x - a.x) / L, (b.z - a.z) / L); this.pan.uPanY.value.set(this.level, 0);
    this.mirror = new MirrorView(); this.u = { ...world.U, uSaltTab: { value: saltTable().texture }, uMirT: { value: null }, uMirM: { value: this.mirror.matrix }, uWet: { value: 0 }, uLine: { value: Array.from({ length: NEAR }, () => new THREE.Vector4()) }, uLineN: { value: 0 }, uRim: { value: new THREE.Vector4(0, 0, -2, -1) }, uRipT: { value: 1 } };
    const mat = (rim) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, metalness: 0 }); m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <opaque_fragment>', WATER); if (!sh.fragmentShader.includes('gWet > .001')) console.warn('salt pan: the water did not take'); }; m.customProgramCacheKey = () => 'salt-pan';
      return lit(m, { key: `salt-pan${rim ? '-rim' : ''}`, uniforms: this.u, ground: true, vpars: rim ? 'varying float vRimY; uniform vec4 uRim; uniform float uWet;' : '', vnormal: rim ? 'vec2 rP = (modelMatrix * vec4(position, 1.)).xz; float rK = (1. - smoothstep(uRim.z, uRim.w, distance(rP, uRim.xy))) * (1. - smoothstep(.0, .06, uWet)); objectNormal.xz *= rK; objectNormal = normalize(objectNormal);' : '', vertex: rim ? 'vRimY = position.y; transformed.y = (position.y + .004) * rK - .004;' : '', pars: `${rim ? 'varying float vRimY;' : ''}${PARS(this.T)}`, surface: SURFACE(rim) }); };
    // rings widening to the horizon round the eye
    const pos = [], nor = [], idx = [], seg = 72, radii = [0]; for (let r = 5; r < 40000; r *= 1.6) radii.push(r); radii.push(40000); for (const r of radii) for (let k = 0; k < seg; k++) { pos.push(Math.cos(k / seg * 6.283185) * r, 0, Math.sin(k / seg * 6.283185) * r); nor.push(0, 1, 0); } for (let i = 0; i + 1 < radii.length; i++) for (let k = 0; k < seg; k++) { const p = i * seg + k, q = i * seg + (k + 1) % seg; idx.push(p, q, p + seg, q, q + seg, p + seg); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); this.sheet = new THREE.Mesh(g, mat(false)); this.sheet.name = 'Engine salt sheet'; this.sheet.frustumCulled = false; this.sheet.receiveShadow = true; this.sheet.renderOrder = 2; this.sheet.position.y = this.level; this.sheet.userData.bake = false; this.group.add(this.sheet);
    const P = this.pan.uPan.value, past = (x, z) => (x - P.x) * P.z + (z - P.y) * P.w; this.ridges = new SaltRidges({ scene: this.group, terrain: null }, { levelM: this.level, quality: world.qualityKey, track: [], material: mat(true), near: this.u.uRim.value, wheelM: (x, z) => { const [s, d] = this.along(x, z); return wheelM(this.T, s, d); }, dry: (x, z) => past(x, z) > 130 }); this.ridges.group.name = 'Engine salt rims';
    this.past = past;
  }
  /** [metres along, metres right] of the route's line. */
  along(x, z) { let b = 1e9, s = 0, d = 1e4; const L = this.line; for (let i = 0; i + 1 < L.length; i++) { const a = L[i], ex = L[i + 1].x - a.x, ez = L[i + 1].y - a.y, l = Math.hypot(ex, ez) || 1, ux = ex / l, uz = ez / l, t = Math.max(0, Math.min(l, (x - a.x) * ux + (z - a.y) * uz)), q = Math.hypot(x - a.x - ux * t, z - a.y - uz * t); if (q < b) { b = q; s = a.s + t; d = q * Math.sign((x - a.x) * -uz + (z - a.y) * ux); } } return [s, d]; }
  /** How far the water is up, 0–1, by the metres ridden (out and home counted on). */
  water(s) { const W = this.cfg.water; if (!W) return 0; const k = Math.max(0, Math.min(1, (s - W.fromM) / (W.fullM - W.fromM))); return k * k * (3 - 2 * k); }
  frame(c) {
    const w = this.w, p = c.position, U = this.u, on = this.past(p.x, p.z) > -9000; this.group.visible = on; if (!on) return; this.sheet.position.x = Math.round(p.x / 4) * 4; this.sheet.position.z = Math.round(p.z / 4) * 4;
    const look = w.lookKey2, wet = U.uWet.value = look === 'own' ? this.water(w.s || 0) : look === 'rain' || look === 'golden' ? 1 : 0;
    // the plain's herds are kilometres behind out here, and would be drawn twice over
    if (!((this.n = (this.n || 0) + 1) % 45 - 1)) { const far = this.past(p.x, p.z) > 1600; if (far || this.hid) w.scene.traverse((o) => { if (/^Kit herd /.test(o.name)) o.layers.set(far ? 31 : 0); }); this.hid = far; }
    // the stretch of the line round the eye
    const [s] = this.along(p.x, p.z), L = this.line; let i = 0; while (i < L.length - 2 && L[i + 1].s < s) i++; let a = Math.max(0, i - ((NEAR >> 1) - 1)); a = Math.max(0, Math.min(a, L.length - NEAR)); let n = 0; for (let k = a; k < Math.min(L.length, a + NEAR); k++) U.uLine.value[n++].set(L[k].x, L[k].y, L[k].s, 0); U.uLineN.value = n;
    this.ridges.tick(p, wet < .06); U.uRipT.value = w.frozen ? .6 : Math.min(1, (w.speed || 6) / 8);
    this.drawn = false; if (wet > .001 && p.y > this.level) { this.drawn = this.mirror.draw(w.renderer, w.scene, c, this.level, SIZE[w.qualityKey] || 960, { before: () => { this.group.visible = false; if (w.under) w.under.group.visible = false; }, after: () => { this.group.visible = true; if (w.under) w.under.group.visible = true; } }); U.uMirT.value = this.mirror.texture; }
  }
  dispose() { this.ridges.dispose(); this.sheet.geometry.dispose(); this.sheet.material.dispose(); this.mirror.dispose(); this.group.removeFromParent(); }
}
