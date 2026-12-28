// The lighting rig under the roof (not on Light and phones): box trusses along both straights and a ring of them over each loop, hung on wires; moving heads below them, which point where their
// beams go; hung loudspeakers; the pools their light leaves on the infield's floor. The heads breathe in the calm and sweep together, a wave along each truss, on the last lap. No head ever
// blinks. [velodrome, 28 Dec 2026]
//
//   HEADS                         every head: { x, y, z, lean: [x, z], phase, tint, beam: whether its beam is drawn in the haze }     pure
//   AIM                           GLSL shared with the beams (velodrome-arena.js lightShow): which way a head looks
//   rig(group, u, mat)            u: the light show's uniforms (uSw how far the swing has gone, uAmp how wide, uK how bright, uGold)
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';
import { LOWER, UPPER, LOOP_X, roofY } from '../../velodrome/ring.js';
import { TRACK } from '../../velodrome/track.js';
import { SIDE } from './hall.js';
import { Build } from './build.js';

export const RIG = { y: 17.05, half: .38, bay: 1.5, off: 10, to: 100, ringR: 27, headY: 16.1 };
/** The straight trusses: { ax, az (along), px, pz (a point of the axis at 0), from, to, in: whether over the infield } */
export const TRUSSES = [LOWER, UPPER].flatMap((A) => [-1, 1].flatMap((e) => [-1, 1].map((k) => {
  const d = k * RIG.off, mid = { x: A.x * e * 70 + A.rx * d, z: A.z * e * 70 + A.rz * d }, inside = Math.abs(mid.z) < Math.abs(A.z * 70); return { ax: A.x * e, az: A.z * e, px: A.rx * d, pz: A.rz * d, from: inside ? 40 : 24, to: RIG.to, in: inside }; })));
const tintAt = (x, z) => [SIDE.finish, SIDE.east, SIDE.back, SIDE.west][Math.abs(x) > 88 ? (x > 0 ? 1 : 3) : z < 0 ? 0 : 2].tint;
export const HEADS = (() => { const L = [];
  TRUSSES.forEach((T, q) => { let i = 0; for (let a = T.from + 4; a < T.to; a += 8.6, i++) { const x = T.px + T.ax * a, z = T.pz + T.az * a, n = Math.hypot(T.px, T.pz), side = i & 1 ? .16 : .44, s = T.in ? 1 : -1; L.push({ x, y: RIG.headY, z, lean: [T.px / n * side * s * (T.in ? 1 : 1), T.pz / n * side * s], phase: (i * .085 + q * .125) % 1, tint: tintAt(x, z), beam: (i + q) % 2 === 0 }); } });
  for (const e of [-1, 1]) for (let i = 0; i < 14; i++) { const t = (i + .5) / 14 * Math.PI * 2, x = e * LOOP_X + Math.cos(t) * RIG.ringR, z = Math.sin(t) * RIG.ringR; L.push({ x, y: RIG.headY, z, lean: [Math.cos(t) * .5, Math.sin(t) * .5], phase: i / 14, tint: tintAt(x, z), beam: i % 2 === 0 }); }
  return L; })();
export const AIM = /* glsl */`uniform float uSw, uAmp; vec3 aimAt(vec2 lean, float phase){ float w = phase * 6.28319; vec2 L = lean + vec2(sin(uSw + w), cos(uSw * .83 + w)) * uAmp; return normalize(vec3(L.x, -1., L.y)); }`;

export function rig(group, u, mat) {
  const B = new Build(), h = RIG.half, dark = '#34373e', pale = '#c9ccd2', V = (x, y, z) => [x, y, z];
  // a piece of truss from p to q (level): four tubes, a zigzag on both sides and underneath
  const truss = (p, q) => { const L = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.round(L / RIG.bay)), ux = (q[0] - p[0]) / L, uz = (q[1] - p[1]) / L, at = (a, r, y) => V(p[0] + ux * a - uz * r, RIG.y + y, p[1] + uz * a + ux * r); for (const r of [-h, h]) for (const y of [-h, h]) B.beam(at(0, r, y), at(L, r, y), .095, .095, pale); for (let i = 0; i < n; i++) { const a = i / n * L, b = (i + 1) / n * L, k = i & 1 ? 1 : -1; for (const r of [-h, h]) B.beam(at(a, r, -h * k), at(b, r, h * k), .055, .055, pale); B.beam(at(a, -h * k, -h), at(b, h * k, -h), .055, .055, pale); } B.beam(at(0, h + .05, h * .4), at(L, h + .05, h * .4), .07, .05, '#17181c'); };
  const wire = (x, z) => { const y = roofY(x, z); if (y > RIG.y + .4) B.beam([x, RIG.y + h, z], [x, y + .2, z], .035, .035, '#777'); };
  for (const T of TRUSSES) { const at = (a) => [T.px + T.ax * a, T.pz + T.az * a]; truss(at(T.from), at(T.to)); for (let a = T.from + 2; a < T.to; a += 12) wire(...at(a));
    // the loudspeakers at both ends: a hung row of boxes, bowed towards the stands
    if (!T.in) for (const a of [T.from + 1.5, T.to - 3]) { const [x, z] = at(a), n = Math.hypot(T.px, T.pz), nx = T.px / n, nz = T.pz / n, yaw = Math.atan2(nx, nz); B.box(x, RIG.y - .45, z, 1.0, .1, .5, yaw, dark); let y = RIG.y - .75, out = 0; for (let k = 0; k < 6; k++) { const tilt = .05 + k * .075, m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(tilt, yaw, 0, 'YXZ')).setPosition(x + nx * out, y, z + nz * out); B.add(new THREE.BoxGeometry(1.05, .36, .55), m, '#15161a'); B.add(new THREE.BoxGeometry(.97, .29, .02).translate(0, 0, .285), m, '#2b2d33'); y -= .37 * Math.cos(tilt); out -= .37 * Math.sin(tilt); } } }
  for (const e of [-1, 1]) { const n = 20; for (let i = 0; i < n; i++) { const p = (k) => [e * LOOP_X + Math.cos(k / n * 6.28319) * RIG.ringR, Math.sin(k / n * 6.28319) * RIG.ringR]; truss(p(i), p(i + 1)); if (i % 3 === 0) wire(...p(i)); } }
  // each head's foot and yoke hang still; its body turns (below)
  for (const q of HEADS) { B.box(q.x, q.y + .50, q.z, .56, .28, .56, 0, '#17181c'); B.box(q.x, q.y + .35, q.z, .68, .07, .18, 0, dark); for (const s of [-1, 1]) B.box(q.x + s * .32, q.y + .10, q.z, .05, .52, .18, 0, dark); }
  const frame = B.mesh(mat, 'velodrome-rig'); group.add(frame);

  // ---- the heads' bodies, turned by the shader
  const body = [new THREE.CylinderGeometry(.13, .16, .20, 14).translate(0, .13, 0), new THREE.CylinderGeometry(.165, .15, .24, 14).translate(0, -.09, 0), new THREE.CylinderGeometry(.145, .145, .012, 18).translate(0, -.215, 0)], P = [], N = [], K = [], A = [], L = [], C = [], I = [], c = new THREE.Color();
  for (const q of HEADS) { c.set(q.tint); body.forEach((g, k) => { const o = P.length / 3, p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); K.push(k === 2 ? 1 : 0); A.push(q.x, q.y, q.z, q.phase); L.push(...q.lean); C.push(c.r, c.g, c.b); } for (const i of g.index.array) I.push(o + i); }); }
  const g = new THREE.BufferGeometry(); for (const [k, v, w] of [['position', P, 3], ['normal', N, 3], ['aLens', K, 1], ['aLamp', A, 4], ['aLean', L, 2], ['aTint', C, 3]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, w)); g.setIndex(I); for (const q of body) q.dispose();
  const hm = indoor(new THREE.MeshStandardMaterial({ roughness: .45 }), { key: 'heads', uniforms: u, vpars: `${AIM}\nattribute float aLens; attribute vec4 aLamp; attribute vec2 aLean; attribute vec3 aTint; varying vec3 vTint; varying float vLens;`,
    vnormal: 'vec3 hcP; { vec3 d = -aimAt(aLean, aLamp.w), x = normalize(cross(d, vec3(.31, .2, .93))), z = cross(x, d); hcP = aLamp.xyz + (x * position.x + d * position.y + z * position.z) * 1.55; objectNormal = x * normal.x + d * normal.y + z * normal.z; }', vertex: 'transformed = hcP; vTint = aTint; vLens = aLens;', pars: 'uniform float uK, uGold; varying vec3 vTint; varying float vLens;',
    surface: 'alb = vec3(.02, .021, .025); if (vLens > .5) { alb = vec3(.01); glow = mix(vTint, vec3(1., .70, .32), uGold * .85) * (.25 + 5.5 * uK) + vec3(1., .95, .85) * uK * 1.2; }' });
  const heads = new THREE.Mesh(g, hm); heads.name = 'velodrome-heads'; heads.frustumCulled = false; heads.matrixAutoUpdate = false; group.add(heads);

  // ---- their light on the infield's floor: soft rounds that wander with the heads, only between the tracks
  const Q = [], QA = [], QL = [], QC = [], QI = []; HEADS.filter((q, i) => q.beam || i % 3 === 0).forEach((q) => { const o = Q.length / 3; c.set(q.tint); for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { Q.push(a, 0, b); QA.push(q.x, q.y, q.z, q.phase); QL.push(...q.lean); QC.push(c.r, c.g, c.b); } QI.push(o, o + 2, o + 1, o, o + 3, o + 2); });
  const pg = new THREE.BufferGeometry(); for (const [k, v, w] of [['position', Q, 3], ['aLamp', QA, 4], ['aLean', QL, 2], ['aTint', QC, 3]]) pg.setAttribute(k, new THREE.Float32BufferAttribute(v, w)); pg.setIndex(QI);
  const cot = (TRACK.R / Math.tan(TRACK.thetaDeg * Math.PI / 180)).toFixed(3), lx = LOWER.x.toFixed(5), lz = Math.abs(LOWER.z).toFixed(5);
  const pools = new THREE.Mesh(pg, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3,
    vertexShader: `${AIM}\nattribute vec4 aLamp; attribute vec2 aLean; attribute vec3 aTint; varying vec2 vP, vAt; varying vec3 vTint; void main(){ vec3 d = aimAt(aLean, aLamp.w); vec2 at = aLamp.xz + d.xz / -d.y * aLamp.y; vec2 f = normalize(d.xz + 1e-4); float s = 1. / -d.y; vec2 o = f * position.x * 3.4 * s + vec2(-f.y, f.x) * position.z * 3.4; vP = position.xz; vAt = at + o; vTint = aTint; gl_Position = projectionMatrix * viewMatrix * vec4(vAt.x, .012, vAt.y, 1.); }`,
    fragmentShader: `uniform float uK, uGold; varying vec2 vP, vAt; varying vec3 vTint; void main(){ vec2 p = vec2(abs(vAt.x), abs(vAt.y)); vec2 c = p - vec2(${LOOP_X.toFixed(3)}, 0.); float d = dot(p, vec2(${lx}, ${lz})) < ${cot} ? p.x * ${lz} - p.y * ${lx} : ${TRACK.R.toFixed(1)} - length(c); float r = dot(vP, vP), k = exp(-r * 3.2) * smoothstep(1., .6, r) * smoothstep(3.8, 4.6, d); gl_FragColor = vec4(mix(vTint, vec3(1., .70, .32), uGold * .85) * k * uK * .20, 1.); }` }));
  pools.name = 'velodrome-pools'; pools.frustumCulled = false; pools.matrixAutoUpdate = false; pools.renderOrder = 1; group.add(pools);
  return { heads, pools, dispose() { hm.dispose(); pools.material.dispose(); } };
}
