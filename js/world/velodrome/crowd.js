// Every seat in the velodrome taken: people drawn at three levels of detail by how far off they are, one drawing per piece of the stands. They sit and clap; whoever you come
// by gets up with his arms in the air and sits down again behind you, so that a wave runs round the hall with you; for a record or the last lap all of them stand. The few right
// beside the rail are the figures that walk every town here. [velodrome treatment, 26 Dec 2026] (from Roubaix's bowl: js/world/toolbox/life/bowl-crowd.js)
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';
import { Crowd, CLIP, randomLook, clipRate } from '../toolbox/life/figures/people.js';
import { ringAt, RING, RING_M, standBase, LOWER, UPPER, TUNNEL, LOOP_X } from '../../velodrome/ring.js';
import { TRACK } from '../../velodrome/track.js';
import { SECTORS, aisle } from './hall.js';

const rng = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** How full each side is, and who stands. */
const FULL = { finish: .97, far: .95, east: .93, bridge: .84, back: .80, west: .97 };
/** Everyone's place: { x, y, z, yaw, stand, row, sector }        pure */
export function seats({ low = false } = {}) {
  const r = rng(31), out = [], q = {}, pitch = low ? .92 : .62;
  for (let row = 0; row < RING.rows; row++) for (let m = r() * pitch; m < RING_M; m += pitch * (.93 + .14 * r())) {
    if (aisle(m)) continue; ringAt(m / RING_M, RING.front + row * RING.depth + .30, q); if (r() > FULL[q.zone] - (row > 11 ? .12 : 0)) continue;
    // (the inside of the ring's corners is shorter than its outside: nobody sits in another's lap there)
    const k = TRACK.R + RING.front; void k; out.push({ x: q.x, y: standBase(q.s) + row * RING.rise + .01, z: q.z, yaw: Math.atan2(-q.nx, -q.nz) + (r() - .5) * .3, stand: q.zone === 'west' ? 1 : r() < .06 ? 1 : 0, row, zone: q.zone, sector: Math.min(SECTORS - 1, Math.floor((m / RING_M) * SECTORS)) });
  }
  // the fans over the tunnel: at the rail above its mouth, along both sides of the bridge's track
  const put = (a, d, yaw, row) => { const x = LOWER.x * a + LOWER.rx * d, z = LOWER.z * a + LOWER.rz * d, b = Math.abs(x * UPPER.rx + z * UPPER.rz); if (b > TRACK.width / 2 + .75 && r() < .96) out.push({ x, y: TUNNEL.top + .01, z, yaw: yaw + (r() - .5) * .35, stand: 1, row, zone: 'gate', sector: SECTORS }); };
  const back = Math.atan2(-LOWER.x, -LOWER.z);
  for (const e of [-1, 1]) for (let k = 0; k < 4; k++) for (let d = -TUNNEL.halfW; d <= TUNNEL.halfW; d += .6) put(e * (TUNNEL.halfM - .45 - k * .8), d + (k & 1) * .3, e < 0 ? back : back + Math.PI, k);
  for (let a = -TUNNEL.halfM + 3.6; a < TUNNEL.halfM - 3; a += .62) for (const d of [-3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9]) { const x = LOWER.x * a + LOWER.rx * d, z = LOWER.z * a + LOWER.rz * d, s = x * UPPER.rx + z * UPPER.rz; put(a, d, Math.atan2(-UPPER.rx * Math.sign(s), -UPPER.rz * Math.sign(s)), 1); }
  // the loops: five steps that look out over the track in the east; the crowd round the stage in the west
  const more = (x, z, y, yaw, stand, zone, a) => out.push({ x, y, z, yaw: yaw + (r() - .5) * .3, stand, row: 9, zone, sector: SECTORS + 1 + (zone === 'west' ? 4 : 0) + Math.min(3, Math.floor((((a / 6.2832) % 1 + 1) % 1) * 4)) });
  for (let k = 0; k < INNER.rows; k++) { const R = INNER.r1 - k * INNER.depth; for (let a = 0; a < 6.2832; a += (low ? .95 : .64) / R) { if (innerGap(a) || r() < .12) continue; more(LOOP_X + Math.cos(a) * R, Math.sin(a) * R, .42 + k * INNER.rise, Math.atan2(Math.cos(a), Math.sin(a)), r() < .1 ? 1 : 0, 'east', a); } }
  for (let k = 0; k < (low ? 380 : 980); k++) { const a = r() * 6.2832, R = 11.2 + 15.5 * Math.sqrt(r()); more(-LOOP_X + Math.cos(a) * R, Math.sin(a) * R, 0, Math.atan2(-Math.cos(a), -Math.sin(a)), 1, 'west', a); }
  // six steps against the foot of the bridge's ramps, over the points of both loops: they look across to the lower straight
  for (const e of [-1, 1]) for (let k = 0; k < FOOT.rows; k++) for (let t = FOOT.from; t < FOOT.to; t += low ? .95 : .66) { if (t % 13 < 1.1 || r() < .10) continue; const p = foot(e, t, k + .35); out.push({ x: p.x, y: .30 + (FOOT.rows - 1 - k) * FOOT.rise, z: p.z, yaw: Math.atan2(p.fx, p.fz) + (r() - .5) * .3, stand: r() < .15 ? 1 : 0, row: 9, zone: e < 0 ? 'finish' : 'back', sector: SECTORS + (e < 0 ? 9 : 10) }); }
  return out;
}
/** The steps at the foot of the ramps: e −1 on the climb (the east loop), +1 on the way down (the west); t metres from the crossing, k rows out from the ramp. */
export const FOOT = { rows: 6, from: 23, to: 104, depth: .82, rise: .46 };
export function foot(e, t, k) { const fx = UPPER.rx * -e, fz = UPPER.rz * -e, d = TRACK.width / 2 + .45 + k * FOOT.depth; return { x: UPPER.x * e * t + fx * d, z: UPPER.z * e * t + fz * d, fx, fz }; }
/** The low stand in the middle of the east loop: its outer radius, steps and their size; four ways in. */
export const INNER = { r1: 24.5, rows: 6, depth: .92, rise: .44 };
export const innerGap = (a) => { const q = ((a / 6.2832 * 6) % 1 + 1) % 1; return q < .10; };

/** One person; part: 0 top, 1 trousers, 2 skin, 3 hair; arm −1 | 0 | 1; the arms are modelled upwards and let down by the shader. */
/** far: 0 near by, 1 across the track, 2 the other side of the hall. */
function figure(far) {
  const P = [], N = [], K = [], I = [], add = (g, part, arm) => { const k = P.length / 3, p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); K.push(typeof part === 'function' ? part(p.getX(i), p.getY(i), p.getZ(i)) : part, arm); } for (const j of g.index ? g.index.array : p.array.map((_, i) => i).slice(0, p.count)) I.push(j + k); g.dispose(); };
  const tube = (r0, r1, h, y, flat, seg, x = 0) => { const g = new THREE.CylinderGeometry(r1, r0, h, seg, 1, true); g.scale(1, 1, flat); g.translate(x, y + h / 2, 0); return g; };
  if (far === 1) { add(tube(.165, .19, .55, .32, .74, 5), 1, 0); add(tube(.178, .210, .50, .85, .60, 6), 0, 0); add(tube(.210, .165, .08, 1.35, .60, 6), 0, 0); add(tube(.165, .06, .07, 1.43, .66, 6), 0, 0); const h = new THREE.IcosahedronGeometry(1, 0); h.scale(.108, .138, .120); h.translate(0, 1.655, .005); add(h, (x, y, z) => (y > 1.70 || z < -.03 ? 3 : 2), 0); for (const s of [-1, 1]) { add(tube(.058, .048, .30, 1.40, 1, 4, .225 * s), 0, s); add(tube(.044, .040, .33, 1.69, 1, 4, .225 * s), 2, s); } }
  else if (far) { add(tube(.18, .215, 1.0, .50, .64, 4), 0, 0); const h = new THREE.OctahedronGeometry(.135, 0); h.translate(0, 1.655, 0); add(h, (x, y, z) => (y > 1.70 || z < -.04 ? 3 : 2), 0); for (const s of [-1, 1]) add(tube(.052, .042, .58, 0, 1, 3, .225 * s).translate(0, 1.40, 0), (x, y) => (y > 1.7 ? 2 : 0), s); }
  else {
    add(tube(.165, .185, .50, .36, .74, 7), 1, 0); add(tube(.175, .19, .12, .86, .66, 8), 0, 0); add(tube(.185, .212, .30, .98, .60, 9), 0, 0); add(tube(.212, .205, .10, 1.28, .60, 9), 0, 0); add(tube(.205, .150, .055, 1.38, .60, 9), 0, 0); add(tube(.150, .062, .05, 1.435, .72, 9), 0, 0); add(tube(.058, .056, .10, 1.47, 1, 6), 2, 0);
    const head = new THREE.SphereGeometry(1, 9, 7); head.scale(.100, .128, .112); head.translate(0, 1.655, .012); add(head, 2, 0); const hair = new THREE.SphereGeometry(1, 9, 5, 0, 6.2832, 0, 1.75); hair.scale(.111, .132, .122); hair.rotateX(-.42); hair.translate(0, 1.672, -.006); add(hair, 3, 0);
    for (const s of [-1, 1]) { add(tube(.060, .050, .29, 1.40, 1, 6, .225 * s), 0, s); add(tube(.045, .036, .26, 1.68, 1, 6, .225 * s), 2, s); const h = new THREE.SphereGeometry(1, 6, 4); h.scale(.042, .058, .034); h.translate(.225 * s, 1.985, 0); add(h, 2, s); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aPart', new THREE.Float32BufferAttribute(K, 2)); g.setIndex(I); return g;
}
const MOVE = /* glsl */`uniform float uCrT, uCrRoar, uCrNear, uCrReact, uCrReach; uniform vec3 uCrEye, uCrAt; attribute vec2 aPart; attribute vec4 aAt; attribute vec3 aShirt; attribute vec3 aWho; varying vec3 vPaint, vLoc; varying float vPart;
  float wild(){ float d = distance(aAt.xz, uCrEye.xz), s = aWho.x; return max(uCrReact * smoothstep((34. + 16. * s) * uCrReach, (15. + 9. * s) * uCrReach, d), smoothstep(s * .8, s * .8 + .2, uCrRoar)); }
  void stand(inout vec3 p, inout vec3 n){ float s = aWho.x, e = wild(), up = max(aWho.z, smoothstep(0., .7, e)), t = uCrT * (.85 + .35 * fract(s * 7.3)) + s * 41., beat = sin(t * 5.2), sd = aPart.y; vec3 b = p;
    if (abs(sd) > .5) { float k = fract(s * 3.7), rest = k < .40 ? 1.95 + .09 * sin(t * 6.) : 2.72, one = fract(s * 5.9) < .34 && sd < 0. ? .62 : 0., a = mix(rest, .26 + one * 2.1 + .22 * (.5 + .5 * beat) + .10 * sin(t * 2.1 + sd), e), c = cos(a), q = sin(a); vec3 S = vec3(.215 * sd, 1.40, 0.), v = p - vec3(.225 * sd, 1.40, 0.); vec3 dir = normalize(vec3(sd * q * mix(k < .40 ? -.10 : .30, 1., e), c, q * mix(k < .40 ? 1. : .45, .22, e) + .05)); float h = v.y * (1. - .12 * (1. - e)); p = S + dir * h + vec3(v.x, 0., v.z); n = normalize(vec3(n.x, 0., n.z) + dir * .01); }
    p.y -= .43 * (1. - up); p.y += max(0., beat) * .07 * e * step(.45, fract(s * 9.1)); if (p.y > .8) { p.x += .022 * sin(t * 1.1) * (p.y - .8) * (1. + e); p.z += .06 * (p.y - .8); }
    if (up < .5 && b.y < 1. && abs(sd) < .5) p.z += .16 * (1. - b.y);
    p *= aWho.y; float c = cos(aAt.w), q = sin(aAt.w); p = vec3(p.x * c + p.z * q, p.y, -p.x * q + p.z * c) + aAt.xyz; n = vec3(n.x * c + n.z * q, n.y, -n.x * q + n.z * c); if (distance(aAt.xyz, uCrAt) < uCrNear) p = aAt.xyz; }`;
const SKIN = ['#e0b08f', '#c98d6a', '#ecc3a4', '#8a5a3c', '#5f3b28', '#d49a78'], HAIR = ['#2a2019', '#4a3324', '#1c1816', '#8a6236', '#a39c92', '#c8282f', '#f4f1ea', '#22408c'], LEGS = ['#26324a', '#3a3f45', '#5b4636', '#2a2c30', '#8a8372'];
const SHIRTS = { finish: ['#d8382e', '#f3efe4', '#f2b024', '#f3efe4', '#23366b', '#d86a2a', '#ffffff', '#8c2430'], east: ['#1fa38f', '#f3efe4', '#1b5f8a', '#ffffff', '#f2cf3a', '#2b8f5a', '#e8e3d2', '#e06a3a'], back: ['#2f56b0', '#f3efe4', '#5f86d6', '#26324a', '#e7e2d3', '#c9d6ee', '#d8a53a'], west: ['#8a45c9', '#f3efe4', '#e0559a', '#3a2a78', '#ffffff', '#f2b024', '#4bb0d8'] };
SHIRTS.far = SHIRTS.finish; SHIRTS.bridge = SHIRTS.back; SHIRTS.gate = ['#ff7a1a', '#ffffff', '#f2cf3a', '#1f2a44', '#d8382e', '#1fa38f'];

export class HallCrowd {
  constructor(group, { quality = 'high' } = {}) {
    const low = quality === 'low', r = rng(77), P = seats({ low }), C = new THREE.Color(), near = figure(0), mid = figure(1), far = figure(2), glsl = (L) => `vec3[${L.length}](${L.map((h) => { C.set(h); return `vec3(${C.r.toFixed(3)}, ${C.g.toFixed(3)}, ${C.b.toFixed(3)})`; }).join(', ')})`;
    this.U = { uCrT: { value: 0 }, uCrRoar: { value: 0 }, uCrReact: { value: 1 }, uCrReach: { value: 1 }, uCrNear: { value: 0 }, uCrEye: { value: new THREE.Vector3() }, uCrAt: { value: new THREE.Vector3() } }; this.count = P.length; this.nearM = low ? 15 : quality === 'high' ? 30 : 18; this.midM = low ? 42 : quality === 'high' ? 62 : 46; this.closeN = low ? 0 : quality === 'high' ? 150 : 80;
    const mat = this.mat = indoor(new THREE.MeshStandardMaterial({ roughness: .85 }), { key: 'hall-crowd', uniforms: this.U, vpars: MOVE, vnormal: 'vec3 hcP = position; stand(hcP, objectNormal);', vertex: `transformed = hcP; vLoc = position; vPart = aPart.x; { float s = aWho.x; int a = int(fract(s * 13.7) * ${SKIN.length}.), b = int(fract(s * 23.1) * ${HAIR.length}.), c = int(fract(s * 31.7) * ${LEGS.length}.); vPaint = aPart.x < .5 ? aShirt : aPart.x < 1.5 ? ${glsl(LEGS)}[c] : aPart.x < 2.5 ? ${glsl(SKIN)}[a] : ${glsl(HAIR)}[b]; }`,
      pars: 'varying vec3 vPaint, vLoc; varying float vPart;', surface: /* glsl */`alb = vPaint * mix(.40, 1., smoothstep(.35, 1.15, vLoc.y)); rough = .85; wash = .60; house = .62;
        if (vPart > 1.6 && vPart < 2.4 && vLoc.y < 1.9 && abs(vLoc.x) < .14 && vLoc.z > .04) { vec2 q = vec2(abs(vLoc.x), vLoc.y); float eye = smoothstep(.020, .010, length((q - vec2(.040, 1.668)) * vec2(1., 1.2))), brow = smoothstep(.012, .004, abs(q.y - 1.700)) * step(abs(q.x - .042), .024), mouth = smoothstep(.014, .006, length((q - vec2(0., 1.600)) * vec2(.36, 1.))); alb = mix(alb, vec3(.03), max(eye, brow * .7)); alb = mix(alb, vec3(.30, .06, .05), mouth * .8); }` });
    this.parts = []; const by = Array.from({ length: SECTORS + 11 }, () => []); for (const p of P) by[p.sector].push(p);
    for (const L of by) { if (!L.length) continue; const A = new Float32Array(L.length * 4), S = new Uint8Array(L.length * 3), W = new Float32Array(L.length * 3), box = new THREE.Box3(), v = new THREE.Vector3();
      L.forEach((p, i) => { p.seed = r(); p.h = .93 + .14 * r(); p.shirt = SHIRTS[p.zone][Math.floor(r() * SHIRTS[p.zone].length)]; A.set([p.x, p.y, p.z, p.yaw], i * 4); C.set(p.shirt); const k = .8 + .3 * r(); S.set([C.r, C.g, C.b].map((q) => Math.min(255, Math.round(q * k * 255))), i * 3); W.set([p.seed, p.h, p.stand], i * 3); box.expandByPoint(v.set(p.x, p.y, p.z)); });
      const at = [new THREE.InstancedBufferAttribute(A, 4), new THREE.InstancedBufferAttribute(S, 3, true), new THREE.InstancedBufferAttribute(W, 3)]; box.min.addScalar(-1); box.max.add(v.set(1, 2.6, 1)); const ball = box.getBoundingSphere(new THREE.Sphere());
      const [a, c, b] = [near, mid, far].map((q) => { const g = new THREE.InstancedBufferGeometry(); g.index = q.index; for (const k of ['position', 'normal', 'aPart']) g.setAttribute(k, q.attributes[k]); ['aAt', 'aShirt', 'aWho'].forEach((k, i) => g.setAttribute(k, at[i])); g.instanceCount = L.length; g.boundingSphere = ball; g.boundingBox = box; return g; });
      const m = new THREE.Mesh(b, mat); m.name = 'velodrome-crowd'; m.matrixAutoUpdate = false; group.add(m); this.parts.push({ mesh: m, near: a, mid: c, far: b, box, list: L }); }
    this.close = null; if (this.closeN) { this.uT = { value: 0 }; this.close = new Crowd(group, { uTime: this.uT, name: 'velodrome-front row', capacity: this.closeN, nearM: 14, nearCapacity: 90, shadows: false }); for (const m of new Set(this.close.bands.map((b) => b.material))) indoor(m, { key: 'front row' }); }
    this.n = 0; this.pick = [];
  }
  /** cam: the camera; rider: where you are; roar 0–1: how many stand whatever you do; react 0–1: whether those beside you get up; reach: how far round you, 1 as a rule. */
  tick(dt, cam, rider, roar, react = 1, reach = 1) {
    const U = this.U, t = U.uCrT.value = (U.uCrT.value + dt) % 2000; U.uCrRoar.value = roar; U.uCrReact.value = react; U.uCrReach.value += (reach - U.uCrReach.value) * Math.min(1, dt * .9); U.uCrEye.value.copy(rider); const c = cam.position;
    if (this.n++ % 5 === 0) {
      const all = []; for (const p of this.parts) { const d = p.box.distanceToPoint(c); p.mesh.geometry = d < this.nearM * (this.busy ? .4 : 1) ? p.near : d < this.midM * (this.busy ? .6 : 1) ? p.mid : p.far; if (this.close && d < 29) for (const q of p.list) { const e = (q.x - c.x) ** 2 + (q.y - c.y) ** 2 + (q.z - c.z) ** 2; if (e < 784) all.push([e, q]); } }
      if (this.close) { all.sort((a, b) => a[0] - b[0]); const n = Math.min(this.closeN, all.length); this.pick = all.slice(0, n).map((q) => q[1]); U.uCrNear.value = n ? Math.sqrt(n < all.length ? all[n][0] : 790) - .001 : 0; U.uCrAt.value.copy(c); }
    }
    if (!this.close) return; this.uT.value = t; this.close.begin(c);
    for (const q of this.pick) { if (!q.look) { const r = rng(Math.floor(q.seed * 1e9)); q.look = randomLook(r, { kids: q.stand ? .05 : .1 }); q.look.shirt = new THREE.Color(q.shirt); q.clip = [CLIP.cheer, CLIP.clap, CLIP.cheer, CLIP.wave, CLIP.clap, CLIP.photo][Math.floor(r() * 6)]; } this.close.add(q.look, q.x, q.y, q.z, q.yaw, q.clip, q.seed, clipRate(q.clip) * .8); }
    this.close.end();
  }
  dispose() { this.close?.dispose?.(); for (const p of this.parts) { p.near.dispose(); p.mid.dispose(); p.far.dispose(); } this.mat.dispose(); }
}
