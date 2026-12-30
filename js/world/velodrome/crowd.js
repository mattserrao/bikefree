// Every seat in the velodrome taken: people modelled in two levels near by, and beyond as photographs of the same figure on flat cards (crowd-cards.js; Light: two simple figures). They sit and clap; whoever you come by gets up with his arms in the air and sits down again behind
// you, so that a wave runs round the hall with you; for a record or the last lap all of them stand. [velodrome treatment, 26 Dec 2026] (from Roubaix's bowl:
// js/world/toolbox/life/bowl-crowd.js)
// [28 Dec 2026, the owner: "fans in the velodrome have bad pop-in"] Each person changes level by himself, at a distance of his own, and every level has the same clothes, hair and
// movement: nobody is swapped for somebody else. (Before, five hundred changed at once, and the nearest gave way to other figures in other clothes who stood where they had sat.)
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';
import { ringAt, RING, RING_M, standBase, LOWER, UPPER, TUNNEL, LOOP_X } from '../../velodrome/ring.js';
import { TRACK } from '../../velodrome/track.js';
import { SECTORS, aisle } from './hall.js';
import { PENS, inPen, PEN_PITCH } from '../../velodrome/pens.js';
import { fanSheets, cardGeometry, CARD_V, CARD_F } from './crowd-cards.js';
import { Supporters } from './supporters.js';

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
  // the crowd round the stage in the west loop
  const more = (x, z, y, yaw, stand, zone, a) => out.push({ x, y, z, yaw: yaw + (r() - .5) * .3, stand, row: 9, zone, sector: SECTORS + 1 + (zone === 'west' ? 4 : 0) + Math.min(3, Math.floor((((a / 6.2832) % 1 + 1) % 1) * 4)) });
  for (let k = 0; k < (low ? 380 : 980); k++) { const a = r() * 6.2832, R = 11.2 + 15.5 * Math.sqrt(r()); more(-LOOP_X + Math.cos(a) * R, Math.sin(a) * R, 0, Math.atan2(-Math.cos(a), -Math.sin(a)), 1, 'west', a); }
  // the pens inside the track, on their feet at the fence (js/velodrome/pens.js)
  if (!low) for (const p of PENS) for (let k = 0; k < p.rows; k++) for (let a = -p.w / 2 + .3 + (k & 1) * .3; a < p.w / 2 - .2; a += .66) { if (r() < .07 + k * .06) continue; const [x, z] = inPen(p, a + (r() - .5) * .16, -.45 - k * PEN_PITCH - r() * .16); out.push({ x, y: 0, z, yaw: p.yaw + (r() - .5) * .5, stand: 1, row: 1 + k, zone: p.side > 0 ? 'east' : 'west', sector: SECTORS + (p.side > 0 ? 11 : 13) + (p.z < 0 ? 0 : 1) }); }
  return out;
}
/** One person; part: 0 top, 1 trousers, 2 skin, 3 hair; limb: ±1 an arm (modelled upwards), ±2 a leg, 3 long hair, 4 the peak of a cap, 0 the rest; the shader bends them at elbow, hip and knee.
 *  far: 0 beside you, 1 near by, 2 across the track, 3 the other side of the hall. held: with what a hand may hold (part 6 a telephone, 6.5 its little lamp, 7 the stick and 8 the cloth of a small flag: HELD says who has one); without it for the photographs, which everybody shares. [fidelity budget, 30 Dec 2026] */
function figure(far, held = false) {
  const P = [], N = [], K = [], I = [], add = (g, part, limb) => { const k = P.length / 3, p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); K.push(typeof part === 'function' ? part(p.getX(i), p.getY(i), p.getZ(i)) : part, limb); } for (const j of g.index ? g.index.array : p.array.map((_, i) => i).slice(0, p.count)) I.push(j + k); g.dispose(); };
  const tube = (r0, r1, h, y, flat, seg, x = 0) => { const g = new THREE.CylinderGeometry(r1, r0, h, seg, 1, true); g.scale(1, 1, flat); g.translate(x, y + h / 2, 0); return g; };
  const ball = (r, y, z, seg, rings, x = 0) => { const g = new THREE.SphereGeometry(1, seg, rings); g.scale(...r); g.translate(x, y, z); return g; }, legs = (seg) => { for (const s of [-2, 2]) { add(tube(.074, .088, .46, .42, 1, seg, .0475 * s), 1, s); add(tube(.052, .072, .40, .04, 1, seg, .0475 * s), 1, s); } };
  if (far === 2) { add(tube(.165, .19, .55, .32, .74, 5), 1, 0); add(tube(.178, .210, .50, .85, .60, 6), 0, 0); add(tube(.210, .165, .08, 1.35, .60, 6), 0, 0); add(tube(.165, .06, .07, 1.43, .66, 6), 0, 0); const h = new THREE.IcosahedronGeometry(1, 0); h.scale(.108, .138, .120); h.translate(0, 1.655, .005); add(h, (x, y, z) => (y > 1.70 || z < -.03 ? 3 : 2), 0); { const g = tube(.082, .108, .24, 1.43, .62, 4); g.translate(0, 0, -.052); add(g, 3, 3); } for (const s of [-1, 1]) { add(tube(.058, .048, .29, 1.40, 1, 4, .225 * s), 0, s); add(tube(.044, .040, .33, 1.69, 1, 4, .225 * s), 2, s); } }
  else if (far === 3) { add(tube(.17, .185, .37, .50, .70, 4), 1, 0); add(tube(.18, .215, .63, .87, .62, 4), 0, 0); const h = new THREE.OctahedronGeometry(.135, 0); h.translate(0, 1.655, 0); add(h, (x, y, z) => (y > 1.70 || z < -.04 ? 3 : 2), 0); for (const s of [-1, 1]) add(tube(.052, .042, .58, 0, 1, 3, .225 * s).translate(0, 1.40, 0), (x, y) => (y > 1.7 ? 2 : 0), s); }
  else {
    const fine = far === 0, n = fine ? 14 : 8, body = new THREE.LatheGeometry((fine ? [[.150, .795], [.205, .800], [.201, .835], [.180, .90], [.163, 1.03], [.174, 1.15], [.196, 1.26], [.202, 1.34], [.180, 1.405], [.122, 1.450], [.080, 1.472], [.078, 1.500], [.068, 1.502]] : [[.172, .81], [.163, 1.02], [.196, 1.26], [.198, 1.35], [.130, 1.445], [.068, 1.50]]).map(([r, y]) => new THREE.Vector2(r, y)), n); body.scale(1, 1, .62); add(body, 0, 0);
    legs(fine ? 8 : 5); add(tube(.166, .178, .12, .79, .70, n), 1, 0); add(tube(.053, .049, .11, 1.46, 1, fine ? 10 : 5), 2, 0);
    add(ball([.100, .128, .112], 1.655, .012, fine ? 14 : 8, fine ? 10 : 6), 2, 0); const hair = new THREE.SphereGeometry(1, fine ? 14 : 8, fine ? 7 : 4, 0, 6.2832, 0, 1.65); hair.scale(.113, .133, .128); hair.rotateX(-.55); hair.translate(0, 1.668, .001); add(hair, 3, 0); add(ball([.084, .009, .078], 1.728, .128, fine ? 10 : 6, 3), 3, 4);
    { const g = tube(.082, .108, .24, 1.43, .62, fine ? 10 : 6); g.translate(0, 0, -.052); add(g, 3, 3); }      // hair down to the shoulders: half of those without a cap wear it so
    if (fine) { add(ball([.071, .062, .078], 1.578, .036, 10, 5), 2, 0); add(ball([.016, .022, .022], 1.640, .122, 7, 5), 2, 0); for (const s of [-1, 1]) add(ball([.014, .030, .022], 1.652, .008, 5, 4, .100 * s), 2, 0); }
    for (const s of [-1, 1]) { const m = fine ? 8 : 5; add(ball([.066, .062, .064], 1.395, 0, fine ? 8 : 5, fine ? 5 : 3, .216 * s), 0, s); add(tube(.062, .052, .20, 1.40, 1, m, .225 * s), 0, s); add(tube(.049, .046, .09, 1.60, 1, m, .225 * s), 5, s); add(tube(.045, .036, .24, 1.69, 1, m, .225 * s), 5, s); add(ball([.034, .056, .022], 1.985, 0, fine ? 7 : 5, fine ? 5 : 3, .225 * s), 2, s); }
    if (held) { const box = (w, h, d, x, y, z, part, limb) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); add(g, part, limb); }; box(.074, .150, .010, .225, 2.045, .030, 6, 1); box(.020, .020, .004, .248, 2.098, .037, 6.5, 1); box(.010, .52, .010, -.225, 2.12, .024, 7, -1); const w = fine ? 6 : 2, g = new THREE.PlaneGeometry(.46, .30, w, 1), q = g.attributes.position; for (let i = 0; i < q.count; i++) q.setZ(i, Math.sin(q.getX(i) * 17) * .022); g.translate(-.225 - .235, 2.235, .024); const b = g.clone(); b.index.array.reverse(); b.computeVertexNormals(); add(g, 8, -1); add(b, 8, -1); }
    for (const s of [-2, 2]) { const g = ball([.048, .040, .125], .035, .045, fine ? 8 : 5, fine ? 5 : 3, .0475 * s); add(g, 4, s); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aPart', new THREE.Float32BufferAttribute(K, 2)); g.setIndex(I); return g;
}
/** A figure's own movement, for the fan in the stand and for his photograph (crowd-cards.js): limb: aPart.y; clap, one arm, up 0–1 (from the seat to his feet), e 0–1 the arms in the air; beat and
 *  quick −1–1. His feet stay where they are (.32 m before the seat): he bends forward, his weight comes over them, he straightens. [28 Dec 2026: the owner found the change "jarring"; the lower
 *  body had jumped half way and the feet had slid back under the seat] */
const POSE = /* glsl */`/** Bones a then b, bent at length k: v is the place on the limb (y along it). */
  void limb(inout vec3 p, inout vec3 n, vec3 S, vec3 v, vec3 a, vec3 b, float k, vec3 ref){ vec3 d = v.y < k - .0125 ? a : b, x = normalize(cross(d, ref)), z = cross(x, d); p = S + a * min(v.y, k) + b * max(v.y - k, 0.) + x * v.x + z * v.z; n = normalize(x * n.x + d * n.y + z * n.z); }
  void pitch(inout vec3 p, inout vec3 n, float y, float a){ float c = cos(a), s = sin(a); vec2 q = vec2(p.y - y, p.z); p.y = y + q.x * c - q.y * s; p.z = q.x * s + q.y * c; n = vec3(n.x, n.y * c - n.z * s, n.y * s + n.z * c); }
  void fanPose(inout vec3 p, inout vec3 n, float sd, float clap, float one, float up, float e, float beat, float quick, float slow, float vary, bool cap, bool lng){ float kind = abs(sd); vec3 b = p;
    float hy = .45 + .43 * smoothstep(.10, 1., up), hz = .30 * smoothstep(0., .80, up), lean = .06 + .60 * sin(3.14159 * pow(up, .8)) * (1. - .5 * up);
    if (kind > 1.5 && kind < 2.5) { float X = .0475 * sd; vec3 S = vec3(X, hy, hz), F = vec3(X, 0., .32); if (b.y < .085) { p = F + vec3(b.x - X, b.y, b.z); return; }
      vec3 D = F - S; float L = min(length(D), .8799), ca = clamp((.0352 + L * L) / (.92 * L), -1., 1.); vec3 u = normalize(D), a = u * ca + vec3(0., u.z, -u.y) * sqrt(1. - ca * ca), c = normalize(F - S - a * .46), v = p - vec3(X, .88, 0.), d = -v.y < .4475 ? a : c;
      n.y = -n.y; n.x = -n.x; limb(p, n, S, vec3(-v.x, -v.y, v.z), a, c, .46, vec3(0., d.z, -d.y)); return; }
    if (kind > .5 && kind < 1.5) { float a = mix(mix(2.86, 2.50, clap), .26 + (sd < 0. ? one : 0.) * 2.1 + .22 * (.5 + .5 * beat) + .10 * slow + .5 * (vary - .5) * (sd > 0. ? 1. : -.6), e), q = sin(a), front = 4. * e * (1. - e); vec3 S = vec3(.215 * sd, 1.40, 0.), U = normalize(vec3(sd * q * mix(.25, 1., e) * (1. - .72 * front), cos(a), q * mix(mix(.5, .9, clap), .22, e) + .03 + .95 * front));   // (up past his chest, not out at his sides)
      vec3 hand = mix(vec3(.10 * sd, mix(.93, .86, up), mix(.34, .16, up)), vec3((.030 + .075 * (.5 + .5 * quick)) * sd, 1.22, .35), clap), F = normalize(mix(normalize(hand - S - U * .29), normalize(U + vec3(-.22 * sd, .25, .08)), smoothstep(0., .6, e)));
      limb(p, n, S, p - vec3(.225 * sd, 1.40, 0.), U, F, .29, vec3(.60 * sd, .50, .62)); }
    else if (kind > 2.5) { if (kind > 3.5 ? !cap : !lng) p = vec3(0., 1.6, 0.); }
    if (kind < .5 && b.y < .74) { p.y -= .88 - hy; p.z += .16 * (1. - b.y) * (1. - up) + hz; return; }      // (the simple figures' legs, in one piece)
    if (b.y > 1.46 && (kind < .5 || kind > 2.5)) pitch(p, n, 1.46, -.65 * (lean - .06));      // (he keeps looking at the race)
    pitch(p, n, .88, lean); p.y -= .88 - hy; p.z += hz; }`;
const MOVE = /* glsl */`uniform float uCrT, uCrReach, uCrWin; uniform vec3 uCrRoar; uniform vec2 uCrBand; uniform vec3 uCrEye, uCrAt; attribute vec2 aPart; attribute vec4 aAt; attribute vec3 aShirt; attribute vec3 aWho; varying vec3 vPaint, vLoc; varying float vPart, vWho;
  /** How far he is on his way up, 0 seated to 1 on his feet with his arms in the air: some two seconds, whether you come by fast or slowly (uCrWin: the metres you ride in a second), or the whole
   *  hall is called up (uCrRoar: the share on its feet before, now, and the seconds since: nobody is left half way). */
  float rise(){ float s = aWho.x, d = distance(aAt.xz, uCrEye.xz), D = (34. + 16. * s) * uCrReach, k = clamp((uCrRoar.z - .9 * fract(s * 7.1)) / 2.1, 0., 1.), o = fract(s * 13.1);
    return max(step(.20, fract(s * 19.7)) * clamp((D - d) / min(2.2 * uCrWin, D * .8), 0., 1.), mix(step(o, uCrRoar.x), step(o, uCrRoar.y), k)); }
${POSE}
  /** Whether he holds what this corner belongs to: a telephone in one of four, a small flag in one of six (never both). */
  bool empty(float part, float s){ if (part < 5.75) return false; float k = fract(s * 67.9); return part < 6.75 ? k > .25 : k < .84; }
  /** What a fan is doing now. */
  struct Fan { float clap, one, up, e, t, beat, hop, vary; bool cap, lng; };
  Fan fanNow(){ float s = aWho.x, q = rise(); Fan f; f.e = smoothstep(.42, 1., q); float u = smoothstep(0., .55, q); f.up = max(aWho.z, u); f.t = uCrT * (.85 + .35 * fract(s * 7.3)) + s * 41.; f.beat = sin(f.t * 5.2); f.clap = step(fract(s * 3.7), .40) * (1. - smoothstep(0., .2, u)); f.one = fract(s * 5.9) < .34 ? .62 : 0.; f.hop = step(.45, fract(s * 9.1)); f.cap = fract(s * 23.1) >= .625; f.lng = fract(s * 51.7) <= .5 && !f.cap; f.vary = fract(s * 11.3); return f; }      // (HAIR's last three are caps)
  void stand(inout vec3 p, inout vec3 n){ float s = aWho.x, far = distance(aAt.xyz, uCrAt) * (.90 + .20 * fract(s * 17.3)); if (far < uCrBand.x || far >= uCrBand.y || empty(aPart.x, s)) { p = aAt.xyz; return; }
    Fan f = fanNow(); fanPose(p, n, aPart.y, f.clap, f.one, f.up, f.e, f.beat, sin(f.t * 6.), sin(f.t * 2.1 + aPart.y), f.vary, f.cap, f.lng); p.z -= .30 * aWho.z;      // (who has no seat stands on his own spot)
    p.y += max(0., f.beat) * .07 * f.e * f.hop; if (p.y > .8) p.x += .022 * sin(f.t * 1.1) * (p.y - .8) * (1. + f.e);
    { float b = fract(s * 37.1), k = b < .22 ? .90 : b > .74 ? 1.13 : 1.; if (p.y < 1.44) p.xz *= vec2(k, mix(k, k * k, step(1., k))); } p *= aWho.y; float c = cos(aAt.w), q = sin(aAt.w); p = vec3(p.x * c + p.z * q, p.y, -p.x * q + p.z * c) + aAt.xyz; n = vec3(n.x * c + n.z * q, n.y, -n.x * q + n.z * c); }`;
const SKIN = ['#e0b08f', '#c98d6a', '#ecc3a4', '#8a5a3c', '#5f3b28', '#d49a78'], HAIR = ['#2a2019', '#4a3324', '#1c1816', '#8a6236', '#a39c92', '#c8282f', '#f4f1ea', '#22408c'], LEGS = ['#26324a', '#3a3f45', '#5b4636', '#2a2c30', '#8a8372'];
const SHIRTS = { finish: ['#d8382e', '#f3efe4', '#f2b024', '#f3efe4', '#23366b', '#d86a2a', '#ffffff', '#8c2430'], east: ['#1fa38f', '#f3efe4', '#1b5f8a', '#ffffff', '#f2cf3a', '#2b8f5a', '#e8e3d2', '#e06a3a'], back: ['#2f56b0', '#f3efe4', '#5f86d6', '#26324a', '#e7e2d3', '#c9d6ee', '#d8a53a'], west: ['#8a45c9', '#f3efe4', '#e0559a', '#3a2a78', '#ffffff', '#f2b024', '#4bb0d8'] };
const FLAGS = ['#ff7a1a', '#f4f1ea', '#d8382e', '#2f56b0', '#f2cf3a', '#1fa38f'];
SHIRTS.far = SHIRTS.finish; SHIRTS.bridge = SHIRTS.back; SHIRTS.gate = ['#ff7a1a', '#ffffff', '#f2cf3a', '#1f2a44', '#d8382e', '#1fa38f'];

/** The most people the two near levels may hold, and how far (m) the camera may go before they are gathered anew. */
export const NEAR_MAX = [520, 2100], SLACK = 1.5;
/** From how far off each level begins (m), nearest first; a level that begins where the next does is left out. */
export const LEVELS = { high: [0, 10, 23, 23], balanced: [0, 6.5, 17, 17], low: [0, 0, 12, 40] };
/** Whether the fans beyond the second level are cards (Light and phones keep the two simple figures: see-through edges cost most there). */
export const CARDS = { high: [72, 120], balanced: [54, 90], low: null };
/** What is sewn on a top, near by and on the cards alike: k the share of cloth here, y the height on the body, x from its middle (−1..1 of half a chest), front 0–1. A club's scarf in the side's two colours, a stripe, a zip, a print. */
const CLOTH = /* glsl */`vec3 cloth(vec3 c, float who, float y, float x, float front, float aa){ float w = fract(who * 43.3), z = fract(who * 29.9);
    if (w < .14) c *= mix(1., .45, smoothstep(.055 + aa, .055 - aa, abs(y - 1.17)) * smoothstep(.06, .02, aa)); else if (w < .24) c = mix(c, vec3(.62, .60, .55), smoothstep(-.1 - aa * 9., .1 + aa * 9., sin(y * 62.)) * smoothstep(.03, .008, aa));
    else if (w < .44) c = mix(c, c * .35 + .02, smoothstep(.10, .06, abs(x)) * front * smoothstep(.04, .01, aa)); else if (w < .62) c = mix(c, vec3(.80, .78, .72), smoothstep(.06 + aa, .06 - aa, abs(y - 1.24)) * smoothstep(.55, .45, abs(x)) * front * .85);
    if (z < .34) { float q = y - 1.415 + .035 * front, tail = step(abs(x - .36), .13) * front * step(1.06, y) * step(y, 1.40), on = max(smoothstep(.036, .030, abs(q)), tail); vec3 A = z < .17 ? vec3(.62, .05, .05) : vec3(.05, .13, .42), B = vec3(.80, .77, .66); c = mix(c, mix(A, B, smoothstep(-.2, .2, sin((tail > .5 ? y * 110. : x * 14. + y * 20.)))), on); }
    return c; }`;
/** Folds in a top and in trousers: soft creases that run in to the waist and the armpits, a hem, seams; each has his own. Gone where a crease is thinner than a pixel. */
const FOLDS = /* glsl */`float creases(vec3 q, float who){ float a = atan(q.x, q.z), up = smoothstep(.80, 1.30, q.y), s = who * 37.; float drape = sin(a * 5. + s + sin(q.y * 9. + s) * 1.1) * (.35 + .65 * (1. - up)), pull = sin((q.y * 34. + abs(q.x) * 46. + s) + sin(a * 3. + s) * 1.6) * smoothstep(.10, .17, abs(q.x)) * up; return drape * .6 + pull * .5 + .35 * sin(q.y * 21. + a * 2. + s * 1.7) * (1. - up); }`;
const FACE = /* glsl */`alb = vPaint * mix(.40, 1., smoothstep(.35, 1.15, vLoc.y)); rough = .85; wash = .60; house = .62;
  if (vPart > 5.75) { alb = vPaint; if (vPart > 6.25 && vPart < 6.75) glow = vec3(3.2, 3.3, 3.6); else if (vPart > 7.5) alb *= .82 + .18 * sin(vLoc.x * 34.); }
  else if (vPart < 1.5 || vPart > 4.5 && fract(vWho * 61.3) <= .55) { rough = 1.; bool arm = vLoc.y > 1.42 && abs(vLoc.x) > .15; float px = fwidth(vLoc.y) + fwidth(vLoc.x), k = smoothstep(.030, .006, px); if (k > 0.) { vec3 q = vLoc; if (arm) q = vec3((abs(q.x) - .225) * 3., 2.4 - q.y, q.z * 3.); float h = creases(q, vWho); vec3 dx = dFdx(vW), dy = dFdy(vW), up_ = cross(dy, nW), rt_ = cross(nW, dx); float det = dot(dx, up_); if (abs(det) > 1e-9) nW = normalize(nW - k * (arm ? .006 : .013) * clamp((dFdx(h) * up_ + dFdy(h) * rt_) / det, -90., 90.)); alb *= 1. - k * (arm ? .12 : .22) * smoothstep(.3, -1., h); } }
  if (vPart < .5) alb = cloth(alb, vWho, vLoc.y, vLoc.x / .20, smoothstep(-.02, .03, vLoc.z), fwidth(vLoc.y)); alb *= 1. - .30 * smoothstep(.10, .0, abs(vLoc.y - .82)) * step(vPart, 1.5);
  if (vPart > 1.6 && vPart < 2.4 && vLoc.y < 1.9 && abs(vLoc.x) < .14 && vLoc.z > .04) { vec2 q = vec2(abs(vLoc.x), vLoc.y); float g = fract(vWho * 77.1), white = smoothstep(.022, .015, length((q - vec2(.039, 1.668)) * vec2(.8, 1.5))), eye = smoothstep(.011, .006, length(q - vec2(.039, 1.668))), brow = smoothstep(.008, .003, abs(q.y - 1.698 - (q.x - .04) * .15)) * step(abs(q.x - .040), .022), open = step(.45, g), mouth = smoothstep(.014, .006, length((q - vec2(0., 1.598)) * vec2(.42, mix(1.6, .75, open)))), beard = step(g, .22) * smoothstep(1.625, 1.605, q.y);
    alb = mix(alb, alb * vec3(1.10, .86, .82), smoothstep(.030, .010, length(q - vec2(.058, 1.628))) * .5); alb = mix(alb, alb * .42, beard * .8); alb = mix(alb, vec3(.62, .60, .57), white); alb = mix(alb, vec3(.03, .02, .02), max(eye, brow * .75)); alb = mix(alb, vec3(.26, .05, .05), mouth * .85); alb = mix(alb, vec3(.70, .68, .64), smoothstep(.006, .003, abs(q.y - 1.603)) * step(q.x, .022) * open * .7); }`;

export class HallCrowd {
  constructor(group, { quality = 'high', renderer = null } = {}) {
    const low = quality === 'low', r = rng(77), P = seats({ low }), C = new THREE.Color(), glsl = (L) => `vec3[${L.length}](${L.map((h) => { C.set(h); return `vec3(${C.r.toFixed(3)}, ${C.g.toFixed(3)}, ${C.b.toFixed(3)})`; }).join(', ')})`, pick = (L, k) => `${glsl(L)}[int(fract(s * ${k}) * ${L.length}.)]`;
    this.levels = LEVELS[quality] || LEVELS.balanced; this.count = P.length; this.scale = 1;
    this.U = { uCrT: { value: 0 }, uCrRoar: { value: new THREE.Vector3(0, 0, 99) }, uCrWin: { value: 6 }, uCrReach: { value: 1 }, uCrEye: { value: new THREE.Vector3() }, uCrAt: { value: new THREE.Vector3() } }; this.last = null; this.v = 5;
    // (one shader, a material for each level: only the band of distances it draws is its own)
    this.bands = [0, 1, 2, 3].map(() => ({ value: new THREE.Vector2() })); this.figures = [0, 1, 2, 3].map((f) => figure(f, f < 2)); const px = renderer && CARDS[quality] ? CARDS[quality] : null; const bare = px ? figure(1) : null; this.sheets = px ? fanSheets(renderer, bare, POSE, { px }) : null; bare?.dispose(); if (px) { this.figures[3].dispose(); this.figures[3] = cardGeometry(); }
    this.mats = this.bands.map((uCrBand) => indoor(new THREE.MeshStandardMaterial({ roughness: .85 }), { key: 'hall-crowd', uniforms: { ...this.U, uCrBand }, vpars: MOVE, vnormal: 'vec3 hcP = position; stand(hcP, objectNormal);',
      vertex: `transformed = hcP; vLoc = position; vPart = aPart.x; { float s = vWho = aWho.x; vPaint = aPart.x < .5 ? aShirt : aPart.x < 1.5 ? ${pick(LEGS, 31.7)} : aPart.x < 2.5 || (aPart.x > 4.5 && aPart.x < 5.5 && fract(s * 61.3) > .55) ? ${pick(SKIN, 13.7)} : aPart.x > 7.5 ? ${pick(FLAGS, 83.3)} : aPart.x > 6.75 ? vec3(.55, .50, .42) : aPart.x > 6.25 ? vec3(1.) : aPart.x > 5.75 ? vec3(.02) : aPart.x > 4.5 ? aShirt : aPart.x < 3.5 ? ${pick(HAIR, 23.1)} : vec3(.30); }`, pars: `varying vec3 vPaint, vLoc; varying float vPart, vWho;\n${CLOTH}\n${FOLDS}`, surface: FACE }));
    if (px) { this.mats[3].dispose(); const u = { ...this.U, uCrBand: this.bands[3], uWho: { value: this.sheets.who }, uWay: { value: this.sheets.way } };
      this.mats[3] = indoor(new THREE.MeshStandardMaterial({ roughness: .85, alphaToCoverage: true, alphaTest: .45 }), { key: 'hall-cards', uniforms: u, vpars: `${MOVE.replace('varying vec3 vPaint, vLoc;', 'varying vec3 vLoc; flat varying vec3 vTop, vLegs, vSkin, vHair;')}\n${CARD_V}`, vnormal: 'vec3 hcP = position; card(hcP, objectNormal);',
        vertex: `transformed = hcP; { float s = vWho = aWho.x; vTop = aShirt; vLegs = ${pick(LEGS, 31.7)}; vSkin = ${pick(SKIN, 13.7)}; vHair = ${pick(HAIR, 23.1)}; }`, pars: `uniform sampler2D uWho, uWay; varying vec3 vLoc; varying float vWho; flat varying vec3 vTop, vLegs, vSkin, vHair; flat varying vec4 vCell; flat varying float vYaw, vMix; varying vec2 vOn;\n${CLOTH}`, surface: CARD_F }); }
    const cloth = (f, at) => { const q = this.figures[f], g = new THREE.InstancedBufferGeometry(); g.index = q.index; for (const k of ['position', 'normal', 'aPart']) if (q.attributes[k]) g.setAttribute(k, q.attributes[k]); ['aAt', 'aShirt', 'aWho'].forEach((k, i) => g.setAttribute(k, at[i])); return g; }, arrays = (n) => [new Float32Array(n * 4), new Uint8Array(n * 3), new Float32Array(n * 3)], attrs = ([A, S, W], u) => [[A, 4, false], [S, 3, true], [W, 3, false]].map(([a, k, norm]) => { const q = new THREE.InstancedBufferAttribute(a, k, norm); if (u) q.setUsage(THREE.DynamicDrawUsage); return q; });
    const show = (g, f) => { const m = new THREE.Mesh(g, this.mats[f]); m.name = 'velodrome-crowd'; m.matrixAutoUpdate = false; group.add(m); return m; };
    this.parts = []; const by = Array.from({ length: SECTORS + 15 }, () => []); for (const p of P) by[p.sector].push(p);
    // the two far levels: a drawing for each piece of the stands
    for (const L of by) { if (!L.length) continue; const D = arrays(L.length), [A, S, W] = D, box = new THREE.Box3(), v = new THREE.Vector3();
      L.forEach((p, i) => { p.seed = r(); const h = .93 + .14 * r(); A.set([p.x, p.y, p.z, p.yaw], i * 4); C.set(SHIRTS[p.zone][Math.floor(r() * SHIRTS[p.zone].length)]); const k = .8 + .3 * r(); S.set([C.r, C.g, C.b].map((q) => Math.min(255, Math.round(q * k * 255))), i * 3); W.set([p.seed, h, p.stand], i * 3); box.expandByPoint(v.set(p.x, p.y, p.z)); });
      const at = attrs(D); box.min.addScalar(-1); box.max.add(v.set(1, 2.6, 1)); const ball = box.getBoundingSphere(new THREE.Sphere()), mesh = [2, 3].map((f) => { const g = cloth(f, at); g.instanceCount = L.length; g.boundingSphere = ball; g.boundingBox = box; return show(g, f); });
      this.parts.push({ mid: mesh[0], far: mesh[1], box, D, n: L.length }); }
    // the two near ones: whoever is within reach, gathered as you move
    this.near = [0, 1].map((f) => { const max = this.levels[f + 1] > this.levels[f] ? NEAR_MAX[f] : 0; if (!max) return null; const D = arrays(max), at = attrs(D, true), g = cloth(f, at); g.instanceCount = 0; const m = show(g, f); m.frustumCulled = false; return { m, D, at, max, n: 0 }; });
    this.held = low ? null : new Supporters(group, P, this.U);      // (signs and great flags: supporters.js)
    this.from = new THREE.Vector3(1e6, 0, 0); this.way = new THREE.Vector3(); this._h = new THREE.Vector3(); this.band(1);
  }
  /** k: all distances times this. */
  band(k) { this.scale = k; const L = this.levels; this.bands.forEach((b, f) => b.value.set(L[f] * (f > 1 ? k : 1), f > 2 ? 1e6 : L[f + 1] * (f > 0 ? k : 1))); }
  /** c: the camera; h: the way it looks (whoever sits behind it is left out). */
  _gather(c, h) {
    this.from.copy(c); this.way.copy(h); const b = this.bands, R = [0, 1].map((f) => [Math.max(0, b[f].value.x / 1.1 - SLACK) ** 2, (b[f].value.y / .9 + SLACK) ** 2]); for (const q of this.near) if (q) q.n = 0; const reach = Math.sqrt(Math.max(R[0][1], R[1][1]));
    for (const p of this.parts) { if (p.box.distanceToPoint(c) > reach) continue; const [A, S, W] = p.D;
      for (let i = 0; i < p.n; i++) { if ((A[i * 4] - c.x) * h.x + (A[i * 4 + 2] - c.z) * h.z < -5) continue; const e = (A[i * 4] - c.x) ** 2 + (A[i * 4 + 1] - c.y) ** 2 + (A[i * 4 + 2] - c.z) ** 2; for (let f = 0; f < 2; f++) { const q = this.near[f]; if (!q || e < R[f][0] || e > R[f][1] || q.n >= q.max) continue; const j = q.n++, [a, s, w] = q.D; for (let k = 0; k < 4; k++) a[j * 4 + k] = A[i * 4 + k]; for (let k = 0; k < 3; k++) { s[j * 3 + k] = S[i * 3 + k]; w[j * 3 + k] = W[i * 3 + k]; } } } }
    for (const q of this.near) if (q) { q.m.geometry.instanceCount = q.n; q.m.visible = q.n > 0; q.at.forEach((t, i) => { t.clearUpdateRanges(); t.addUpdateRange(0, q.n * t.itemSize); t.needsUpdate = true; }); }
  }
  /** cam: the camera; rider: where you are; roar 0–1: how many stand whatever you do; react 0–1: how much those beside you care; reach: how far round you, 1 as a rule. */
  tick(dt, cam, rider, roar, react = 1, reach = 1) {
    const U = this.U, c = cam.position; U.uCrT.value = (U.uCrT.value + dt) % 2000; 
    // (the hall's share on its feet changes in one go of three seconds, each fan at his own moment; a new share waits until the last has been reached)
    const o = U.uCrRoar.value; o.z = Math.min(99, o.z + dt); if (Math.abs(roar - o.y) > .03 && o.z > 3.1) o.set(o.y, roar, 0);
    if (this.last && dt > 0) { const v = this.last.distanceTo(rider) / dt; if (v < 40) this.v += (v - this.v) * Math.min(1, dt * 1.5); } (this.last ||= new THREE.Vector3()).copy(rider); U.uCrWin.value = Math.max(1.6, Math.min(13, this.v));
     U.uCrReach.value += (reach * react - U.uCrReach.value) * Math.min(1, dt * .9); U.uCrEye.value.copy(rider); U.uCrAt.value.copy(c);
    const k = this.busy ? .6 : 1; if (this.scale !== k) { this.band(this.scale + Math.max(-dt * .2, Math.min(dt * .2, k - this.scale))); if (Math.abs(this.scale - k) < .002) this.band(k); this.from.x = 1e6; }      // (a bunch on the boards: the stands draw in over two seconds)
    const h = cam.getWorldDirection(this._h); h.y = 0; h.normalize(); if (c.distanceTo(this.from) > SLACK * .6 || h.dot(this.way) < .985) this._gather(c, h);
    const mid = this.bands[2].value; for (const p of this.parts) { const B = p.box, d = B.distanceToPoint(c), e = Math.hypot(Math.max(c.x - B.min.x, B.max.x - c.x), Math.max(c.y - B.min.y, B.max.y - c.y), Math.max(c.z - B.min.z, B.max.z - c.z)); p.mid.visible = mid.y > mid.x && d * .9 < mid.y && e * 1.1 >= mid.x; p.far.visible = e * 1.1 >= mid.y; }
  }
  dispose() { this.held?.dispose(); this.sheets?.dispose(); for (const g of this.figures) g.dispose(); for (const p of this.parts) { p.mid.geometry.dispose(); p.far.geometry.dispose(); } for (const q of this.near) q?.m.geometry.dispose(); for (const m of this.mats) m.dispose(); }
}
