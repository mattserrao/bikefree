// The fans beside the road in the engine: smooth stylised people, built here, posed and animated by the graphics card. [fans and animation, 30 Dec 2026] (owner: reacting to him, new actions,
// better drawing, groups and characters; "Tour de France wild"; made from the first crowd, which lived in race.js)
//
// They hear you coming: calm far off, heads round, on their feet as you come up, wild as you pass, applause at your back, and calm again. Everyone in his own time, so it runs along the road as
// a wave. How loud: from how hard you ride (rideSpot.effort), the climb and the last kilometre. You wave: they wave back. All of it is worked out in the shader from where you are; only
// the few who run beside you are moved here.
//
//   const F = makeFans(land, course, race, { place, sheet: { map, at: { flag, sign0 … } } })     F.group · F.close (figures of the pavements' own kind, R.real) · F.update(cam, fwd, tan) · F.share(k)
import * as THREE from '../../vendor/three.js';
import { lit, G } from './lit.js';
import { Crowd, CLIP, randomLook, clipRate } from '../world/toolbox/life/figures/people.js';
import { PERSON_GLSL, PERSON_UNIFORMS } from '../world/toolbox/life/figures/person-light.js';
import { rider as rideSpot } from '../world/toolbox/core/ride-spot.js';
import { fanAt } from '../world/toolbox/life/fan-run.js';

const rng = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.max(a, Math.min(b, x));

/** What each one does (aQ.y). ALONE: the shares of those who stand by themselves; a hand held out only without barriers, the boards only behind them. */
export const DO = { clap: 0, jump: 1, wave: 2, film: 3, bang: 4, fist: 5, shout: 6, over: 7, bell: 8, flag: 9, sign: 10, sticks: 11, kid: 12, carry: 13, point: 14, calm: 15, hand: 16, run: 17, mateL: 18, mateR: 19 };
export const ALONE = [['clap', .13], ['jump', .18], ['wave', .11], ['film', .10], ['fist', .11], ['shout', .09], ['over', .09], ['bell', .05], ['flag', .055], ['sign', .035], ['sticks', .035], ['point', .06], ['calm', .035]];
const SUM = ALONE.reduce((a, q) => a + q[1], 0);
export function pickDo(x) { let k = x * SUM; for (const [n, w] of ALONE) { if (k < w) return DO[n]; k -= w; } return DO.clap; }
/** How loud they are for the ride he rides: 0.8 rolling by … 1.5.        pure */
export function loud(e, { finish = false } = {}) { if (!e) return .95; const share = (e.power || 0) / (e.ftp || 220), climb = (e.grade || 0) > 5 ? .14 : 0; return clamp(.82 + .42 * clamp((share - .55) / .75, 0, 1) + climb + (finish ? .2 : 0), .8, 1.5); }
/** What they answer to an emote: 1 they wave back, 2 their arms go up.        pure */
export const answerTo = (name) => (['wave', 'view', 'bow', 'bacio', 'sante', 'the', 'whistle'].includes(name) ? 1 : 2);

// ---------- the people: 1.75 m, a little big in the head and hands, one smooth skin per part. aB: what it wears (0 skin, 1 top, 2 legs, 3 hair, 4 shoes, 5 dark, 6 white, 7 hat, 8 the
// thing's colour, 10 – 12 a costume's), its joint (0 body, ±1 upper arm, ±2 forearm and palm, ±7 fingers, 3 head, ±4 leg), its height along the part
class Figure { constructor(q, far = false) { this.q = q; this.far = far; this.p = []; this.n = []; this.b = []; this.i = []; this.u = []; }
  loft(rings, wear, joint, seg = null) { if (this.far && rings.length > 3) { const n = rings.length; rings = (n > 7 ? [0, 2, 4, 6, n - 1] : [0, n >> 1, n - 1]).map((k) => rings[k]); } const S = this.far ? 5 : seg || (this.q ? 12 : 6), o = this.p.length / 3, R = rings.length, v = V();
    rings.forEach(([x, y, z, a, b], k) => { const A = rings[Math.max(0, k - 1)], B = rings[Math.min(R - 1, k + 1)], L = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]) || 1, slope = ((A[3] + A[4]) - (B[3] + B[4])) / 2 / L, up = Math.sign(B[1] - A[1]) || 1; for (let s = 0; s <= S; s++) { const t = (s / S) * 6.28318, c = Math.cos(t), d = Math.sin(t); this.p.push(x + c * a, y, z + d * b); v.set(c * b, slope * up * (a + b) / 2, d * a).normalize(); this.n.push(v.x, v.y, v.z); this.b.push(wear, joint, k / (R - 1)); this.u.push(0, 0); } });
    for (let k = 0; k < R - 1; k++) for (let s = 0; s < S; s++) { const q = o + k * (S + 1) + s, up = rings[k + 1][1] >= rings[k][1]; if (up) this.i.push(q, q + S + 1, q + 1, q + 1, q + S + 1, q + S + 2); else this.i.push(q, q + 1, q + S + 1, q + 1, q + S + 2, q + S + 1); } }
  ball(x, y, z, a, b, c, wear, joint, keep = null, seg = null) { if (this.far && (Math.max(a, b, c) < .07 || (joint === 3 && wear === 0 && c < .1))) return; const g = new THREE.SphereGeometry(1, ...(this.far ? (keep ? [7, 5] : [6, 4]) : seg || (this.q ? [11, 7] : [7, 4]))), P = g.attributes.position, o = this.p.length / 3, v = V(); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); this.p.push(x + v.x * a, y + v.y * b, z + v.z * c); v.set(v.x / a, v.y / b, v.z / c).normalize(); this.n.push(v.x, v.y, v.z); this.b.push(wear, joint, .5); this.u.push(0, 0); } const I = g.index; for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; if (keep && !t.every((k) => keep(P.getX(k), P.getY(k), P.getZ(k)))) continue; this.i.push(...t.map((k) => o + k)); } g.dispose(); }
  /** Any small geometry, for what they hold; uv kept where it is printed. */
  put(g, wear, joint) { const P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, o = this.p.length / 3; for (let i = 0; i < P.count; i++) { this.p.push(P.getX(i), P.getY(i), P.getZ(i)); this.n.push(N.getX(i), N.getY(i), N.getZ(i)); this.b.push(wear, joint, U ? U.getX(i) : .5); this.u.push(U ? U.getX(i) : 0, U ? U.getY(i) : 0); } if (g.index) for (const i of g.index.array) this.i.push(o + i); else for (let i = 0; i < P.count; i++) this.i.push(o + i); g.dispose(); }
  geo(uv = false) { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('aB', new THREE.Float32BufferAttribute(this.b, 3)); if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setIndex(this.i); return g; } }

const AX = .205;      // (the arms hang straight down here; the card bends them)
function arms(F, { sleeve = 0, skin = 0, cuff = 1, fat = 1, glove = 0 }) {
  for (const s of [-1, 1]) {
    if (sleeve < 2) F.loft([[AX * s, 1.25, 0, .045 * fat, .048 * fat], [AX * s, 1.18, 0, .042 * fat, .045 * fat], [AX * s, 1.105, 0, .039 * fat, .041 * fat]], skin, s);      // (what the sleeve leaves bare)
    F.loft([[AX * s, 1.125, 0, .037 * fat, .039 * fat], [AX * s, 1.06, 0, .040 * fat, .042 * fat], [AX * s, .96, 0, .034 * fat, .035 * fat], [AX * s, .86, 0, .0245 * fat, .027 * fat], [AX * s, .84, 0, .024 * fat, .027 * fat]], sleeve > 1 ? cuff : skin, 2 * s); F.ball(AX * s, 1.110, 0, .039 * fat, .040 * fat, .041 * fat, sleeve > 1 ? cuff : skin, s, null, F.q ? [10, 6] : null);
    if (sleeve) F.loft([[(AX - .035) * s, 1.446, 0, .020, .034], [(AX - .012) * s, 1.432, 0, .040 * fat, .050 * fat], [AX * s, 1.385, 0, .054 * fat, .058 * fat], [AX * s, 1.29, 0, .056 * fat, .059 * fat], [AX * s, sleeve > 1 ? 1.10 : 1.215, 0, (sleeve > 1 ? .043 : .058) * fat, (sleeve > 1 ? .045 : .061) * fat], ...(sleeve > 1 ? [] : [[AX * s, 1.216, 0, .046, .049]])], 1, s);
    // the hand: palm in, thumb ahead, four fingers that close
    if (F.q) { F.ball(AX * s, .800, .000, .0155, .046, .037, glove, 2 * s, null, [10, 7]); [-.0285, -.0095, .0095, .028].forEach((z, i) => { const L = [.060, .070, .074, .064][i]; F.loft([[AX * s, .775, z, .0100, .0105], [AX * s, .775 - L * .5, z * 1.06, .0096, .0098], [AX * s, .775 - L * .88, z * 1.10, .0082, .0082], [AX * s, .775 - L, z * 1.10, .0030, .0030]], glove, 7 * s, 6); });
      F.loft([[AX * s, .822, .026, .0125, .0115], [(AX - .006) * s, .792, .047, .0110, .0105], [(AX - .010) * s, .762, .056, .0085, .0085], [(AX - .010) * s, .754, .057, .003, .003]], glove, 2 * s, 6); } else F.ball(AX * s, .785, .006, .022, .068, .038, glove, 2 * s);
  }
}
/** Trousers, shorts or bare under a skirt; legs: 0 bare, 1 shorts, 2 long. */
function legs(F, kind, { fat = 1, skin = 0, wear = 2 } = {}) {
  for (const s of [-1, 1]) { const x = .098 * s, J = 4 * s;
    if (kind < 2) F.loft([[x, .05, -.004, .037, .043], [x, .12, -.006, .036, .041], [x, .28, -.016, .052, .057], [x, .40, -.008, .047, .051], [x, .49, .004, .050, .056], [x, .62, .004, .066 * fat, .074 * fat], ...(kind ? [] : [[x * .90, .80, 0, .064 * fat, .078 * fat]])], skin, J);
    else F.loft([[x, .045, .000, .054 * fat, .060 * fat], [x, .20, -.004, .054 * fat, .060 * fat], [x, .34, -.010, .058 * fat, .064 * fat], [x, .48, .002, .058 * fat, .064 * fat], [x, .62, .003, .072 * fat, .080 * fat], [x * .90, .80, 0, .076 * fat, .094 * fat], [x * .74, .93, 0, .066 * fat, .096 * fat]], wear, J);
    if (kind === 1) F.loft([[x, .53, .004, .060, .066], [x, .525, .004, .081 * fat, .088 * fat], [x, .66, .003, .083 * fat, .092 * fat], [x * .92, .80, 0, .079 * fat, .096 * fat], [x * .74, .93, 0, .066 * fat, .098 * fat]], wear, J);
    F.ball(x, .040, .040, .046, .044, .120, 4, J); if (F.q) F.ball(x, .013, .042, .049, .015, .126, 6, J); }
}
/** The head: jaw, ears, nose, eyes and brows; the mouth is painted by the shader. */
const HY = 1.662;
function head(F, { shades = false, big = 1, skin = 0 } = {}) {
  const q = F.q; F.loft([[0, 1.43, -.012, .064, .062], [0, 1.50, -.006, .051, .053], [0, 1.58, .002, .052, .056]], skin, 0);
  F.ball(0, HY, .004, .100 * big, .124 * big, .114 * big, skin, 3, null, q ? [18, 13] : null); F.ball(0, HY - .062, .026, .074 * big, .064 * big, .084 * big, skin, 3);
  if (!q) return; for (const s of [-1, 1]) { F.ball(.101 * s, HY - .008, -.004, .015, .029, .019, skin, 3, null, [8, 6]); if (!shades) { F.ball(.039 * s, HY + .006, .1085, .0125, .0170, .0095, 5, 3, null, [10, 8]); F.ball(.0425 * s, HY + .0115, .1165, .0040, .0045, .0028, 6, 3, null, [6, 5]); } F.ball(.041 * s, HY + .047, .1015, .0225, .0050, .0095, 3, 3, null, [8, 5]); }
  F.ball(0, HY - .022, .1195, .0135, .0165, .0160, skin, 3, null, [10, 8]);
}
const BODY = {
  man: [[0, .86, 0, .184, .134], [0, .935, 0, .170, .126], [0, 1.03, .003, .148, .113], [0, 1.14, .006, .156, .113], [0, 1.26, .008, .180, .121], [0, 1.35, .003, .200, .118], [0, 1.41, -.004, .200, .100], [0, 1.448, -.010, .160, .084], [0, 1.482, -.012, .080, .068]],
  woman: [[0, .87, 0, .174, .132], [0, .94, 0, .156, .118], [0, 1.03, .002, .127, .098], [0, 1.13, .008, .136, .104], [0, 1.25, .020, .160, .126], [0, 1.34, .006, .178, .110], [0, 1.41, -.003, .184, .092], [0, 1.448, -.010, .144, .078], [0, 1.482, -.012, .072, .064]],
  stout: [[0, .85, .010, .200, .154], [0, .93, .022, .194, .162], [0, 1.04, .034, .186, .172], [0, 1.15, .028, .182, .158], [0, 1.27, .012, .190, .136], [0, 1.35, .004, .206, .124], [0, 1.41, -.004, .204, .104], [0, 1.448, -.010, .164, .086], [0, 1.482, -.012, .082, .070]],
};
const hips = (F, wear) => F.loft([[0, .80, 0, .120, .096], [0, .855, 0, .140, .106], [0, .92, 0, .128, .094]], wear, 0);
/** A country's own hat; wear 13 straw, 14 dark felt, 15 cream, 16 its bright one. */
function hat(F, k) {
  const y = HY + .050, crown = (w, a = .108, h = .085) => F.ball(0, y, -.002, a, h, a * 1.08, w, 3, (_, v) => v > -.05, F.q ? [18, 9] : null), brim = (w, r, up = 0) => F.loft([[0, y + .012, 0, .100, .108], [0, y + .010 + up * .3, 0, r * .72, r * .76], [0, y + .004 + up, 0, r, r * 1.04], [0, y - .004 + up, 0, r * .99, r * 1.03], [0, y - .004, 0, .100, .108]], w, 3, 18);
  if (k === 'cone') F.loft([[0, HY - .005, 0, .215, .215], [0, HY + .075, 0, .125, .125], [0, HY + .165, 0, .012, .012]], 13, 3, 18);
  else if (k === 'bowler') { crown(14, .100, .115); brim(14, .150); } else if (k === 'wide') { crown(13, .100, .135); brim(13, .285, .035); } else if (k === 'straw') { crown(13, .104, .095); brim(13, .190); F.loft([[0, y + .010, 0, .108, .116], [0, y + .040, 0, .104, .112]], 14, 3, 14); }
  else if (k === 'bush') { crown(17, .106, .100); brim(17, .195, .020); } else if (k === 'felt') { crown(18, .102, .110); brim(18, .150); F.ball(.098, y + .070, -.02, .006, .070, .018, 16, 3, null, [6, 5]); }
  else if (k === 'beret') F.ball(.022, HY + .098, -.012, .138, .038, .136, 14, 3, null, F.q ? [18, 8] : null); else if (k === 'flat') { F.ball(0, HY + .082, .004, .122, .050, .130, 17, 3, null, F.q ? [18, 8] : null); F.ball(0, HY + .066, .112, .080, .010, .050, 17, 3); }
  else if (k === 'band') F.loft([[0, HY + .028, .002, .1075, .1185], [0, HY + .062, .002, .1035, .1140]], 16, 3, 18); else if (k === 'wool') { F.ball(0, HY + .036, -.002, .112, .118, .124, 16, 3, (_, v) => v > .05, F.q ? [18, 10] : null); F.loft([[0, HY + .030, -.002, .115, .127], [0, HY + .070, -.002, .113, .124]], 15, 3, 16); F.ball(0, HY + .160, -.004, .030, .028, .030, 15, 3); }
  else if (k === 'peak') F.loft([[0, HY + .045, 0, .114, .124], [0, HY + .100, 0, .108, .114], [0, HY + .235, 0, .040, .042], [0, HY + .255, 0, .006, .006]], 15, 3, 14); else if (k === 'roll') { F.loft([[0, HY + .035, 0, .112, .122], [0, HY + .050, 0, .130, .140], [0, HY + .080, 0, .128, .138], [0, HY + .094, 0, .108, .116]], 17, 3, 16); F.ball(0, HY + .090, 0, .108, .030, .116, 17, 3); }
  else if (k === 'wrap') { F.ball(0, HY + .030, -.010, .116, .118, .126, 15, 3, (_, v, z) => v > .12 || z < -.35, F.q ? [18, 12] : null); F.loft([[0, HY + .02, -.050, .112, .085], [0, HY - .12, -.040, .125, .095], [0, HY - .22, -.030, .150, .100]], 15, 3, 14); F.loft([[0, HY + .050, 0, .118, .128], [0, HY + .070, 0, .117, .127]], 14, 3, 16); }
}
/** Six who may stand anywhere, and one dressed as people are here (LOCALS); cold: dressed for snow; 'mild': a cool evening (long sleeves and trousers, no scarf, gloves or woollen hat). */
export const KINDS = 6, LOCALS = 6;
export function person(kind, q, wear = false, far = false, local = { hat: 'straw' }) {
  const mild = wear === 'mild', cold = !!wear, snow = cold && !mild, F = new Figure(q, far), W = kind === 1 || kind === 4, skirt = kind === 1, stout = kind === 5;
  legs(F, cold ? 2 : skirt ? 0 : kind === 2 || kind === 4 || kind === LOCALS || stout ? 2 : 1, { fat: stout ? 1.12 : W ? .94 : 1 }); if (!skirt && !far) hips(F, 2);
  if (skirt) F.loft([[0, .57, 0, .222, .196], [0, .565, 0, .240, .212], [0, .70, 0, .210, .180], [0, .84, 0, .162, .124], [0, .92, 0, .134, .098]], 2, 0);
  F.loft([[0, .875, stout ? .012 : 0, (BODY[stout ? 'stout' : W ? 'woman' : 'man'][0][3]) - .02, .100], ...BODY[stout ? 'stout' : W ? 'woman' : 'man']], 1, 0);
  arms(F, { sleeve: cold || (kind === LOCALS && local.long === 'robe') ? 2 : 1, fat: W ? .88 : stout ? 1.10 : 1, glove: snow ? 5 : 0 }); head(F, { shades: kind === 0 && !snow });
  if (kind === LOCALS) {      // something of the country's own (fan-dress.js)
    if (local.long) F.loft(local.long === 'cloth' ? [[0, .62, 0, .190, .160], [0, .80, 0, .186, .150], [0, 1.10, 0, .176, .136], [.02, 1.34, 0, .205, .130], [.05, 1.42, 0, .150, .100]] : [[0, local.long === 'robe' ? .16 : .34, 0, .215, .190], [0, .60, .015, .208, .192], [0, .90, .004, .180, .142], [0, 1.02, 0, .150, .112]], local.long === 'skirt' ? 2 : 1, 0);
    F.ball(0, HY + .004, -.020, .1125, .120, .112, 3, 3, (x, y, z) => z < .30 - Math.max(0, .3 - y) * .8 && y > -.62, q ? [18, 13] : null); hat(F, local.hat); return F.geo(); }
  if (snow) F.ball(0, 1.525, .004, .094, .048, .092, 7, 0);
  if (kind === 0 && !snow) { F.ball(0, HY + .008, .010, .108, .029, .112, 5, 3, (x, y, z) => z > .12); }                                                 // sunglasses
  if (snow) { F.ball(0, HY + .030, -.002, .113, .120, .124, 7, 3, (x, y) => y > -.02, q ? [20, 12] : null); F.ball(0, HY + .160, -.004, .036, .034, .036, 6, 3); F.ball(0, HY - .015, -.030, .107, .100, .098, 3, 3, (x, y, z) => z < .1 && y < .5); return F.geo(); }
  if (kind === 0 || kind === 2) {      // a cap; a sun hat
    F.ball(0, HY + .030, -.002, .1115, .118, .124, 7, 3, (x, y) => y > -.02, q ? [20, 12] : null); F.ball(0, HY - .015, -.028, .105, .100, .098, 3, 3, (x, y, z) => z < .1 && y < .5);
    if (kind === 0) F.ball(0, HY + .036, .142, .080, .011, .082, 7, 3); else F.ball(0, HY + .034, 0, .198, .011, .208, 7, 3, null, q ? [28, 6] : [10, 4]); return F.geo(); }
  if (stout) { F.ball(0, HY + .014, -.012, .1035, .112, .117, 3, 3, (x, y, z) => z < -.05 && y < .72 || Math.abs(x) > .86 && y < .5, q ? [18, 13] : null); F.ball(0, HY - .074, .034, .080, .062, .086, 3, 3, (x, y, z) => y < .10 && z > -.25, q ? [16, 11] : null); return F.geo(); }      // (thin on top, a beard)
  F.ball(0, HY + .024, -.010, .1125, .118, .124, 3, 3, (x, y, z) => y > .42 - Math.max(0, -z) * 1.5 || z < -.1, q ? [20, 14] : null); F.ball(.024, HY + .083, .050, .080, .046, .060, 3, 3, null, q ? [14, 9] : null);
  if (kind === 3 && q) for (const [x, y, z, r] of [[-.045, .100, .058, .038], [.0, .122, .010, .046], [-.055, .098, -.030, .042], [.058, .094, -.020, .044]]) F.ball(x, HY + y, z, r, r * .7, r, 3, 3, null, [9, 6]);      // (tousled)
  if (kind === 1) F.loft([[0, HY + .03, -.066, .092, .062], [0, HY - .07, -.082, .104, .056], [0, HY - .18, -.094, .100, .046], [0, HY - .27, -.094, .078, .032], [0, HY - .31, -.090, .030, .014]], 3, 3);
  if (kind === 4) { F.ball(0, HY + .050, -.124, .026, .024, .024, 7, 3); F.loft([[0, HY + .055, -.132, .022, .022], [0, HY - .02, -.168, .040, .034], [0, HY - .12, -.160, .034, .028], [0, HY - .20, -.142, .010, .008]], 3, 3); }      // (a ponytail)
  return F.geo();
}
/** One or two on a route, by the country (fan-dress.js): a dinosaur, a cow, a banana, a bear, a polar bear, a cockerel. Colours: aC the skin of it, aD its belly or muzzle. */
export const SUIT_NAMES = ['dino', 'cow', 'banana', 'bear', 'polar', 'cock'], SUITS = SUIT_NAMES.length, SUIT_COLORS = [['#4f9a3d', '#e3d98a'], ['#f1eee6', '#e9a3a0'], ['#f4cf2c', '#f1eee6'], ['#6b4428', '#c79a6a'], ['#f2f0ea', '#dfe6ea'], ['#e9e2d2', '#d2302c']];
export function suit(k, q = true) {
  const F = new Figure(q);
  if (k === 2) {      // the banana: legs and arms of his own, his face in the peel
    legs(F, 2, { wear: 5 }); arms(F, { sleeve: 2 }); head(F); F.loft([[0, .62, .02, .100, .090], [0, .74, .01, .185, .160], [0, .95, -.012, .222, .192], [0, 1.18, -.022, .232, .200], [0, 1.42, -.030, .220, .186], [0, 1.60, -.050, .190, .130], [0, 1.80, -.046, .168, .120], [0, 1.96, -.016, .115, .098], [0, 2.06, .020, .052, .050], [0, 2.14, .042, .030, .030], [0, 2.15, .042, .002, .002]], 10, 0, 16); F.ball(0, 2.15, .044, .031, .014, .031, 5, 0); return F.geo(); }
  const dino = k === 0, bear = k === 3 || k === 4, cock = k === 5, fur = dino || bear || cock ? 10 : 12; legs(F, 2, { fat: dino ? 1.45 : 1.22, wear: cock ? 11 : fur }); arms(F, { sleeve: 2, fat: dino ? 1.05 : 1.2, glove: dino ? 0 : 5 });
  F.loft([[0, .62, .01, .110, .100], [0, .72, .02, .215, .195], [0, .92, .032, dino ? .262 : .225, dino ? .245 : .198], [0, 1.14, .024, dino ? .250 : .220, dino ? .226 : .182], [0, 1.32, .004, .220, .165], [0, 1.43, -.004, .180, .130], [0, 1.54, -.004, .125, .115], [0, 1.66, 0, .110, .110]], fur, 0, 16);
  F.ball(0, .98, dino ? .115 : .085, dino ? .175 : .140, dino ? .275 : .20, dino ? .185 : .160, 11, 0, null, [16, 12]);
  if (dino) { F.loft([[0, .98, -.10, .150, .120], [0, .84, -.30, .120, .095], [0, .66, -.52, .082, .066], [0, .52, -.74, .046, .038], [0, .46, -.92, .010, .010]], 10, 0, 10); F.ball(0, 1.82, .02, .165, .175, .175, 10, 3, null, [18, 13]); F.ball(0, 1.79, .185, .125, .080, .150, 10, 3, null, [16, 11]); F.ball(0, 1.735, .165, .108, .050, .130, 11, 3, null, [14, 9]);
    for (const s of [-1, 1]) { F.ball(.098 * s, 1.895, .105, .040, .044, .034, 6, 3, null, [12, 9]); F.ball(.104 * s, 1.900, .134, .018, .024, .012, 5, 3); F.ball(.040 * s, 1.835, .325, .012, .010, .010, 5, 3); for (let i = 0; i < 4; i++) F.ball(.080 * s, 1.752, .185 + i * .036 - (i === 3 ? .012 : 0), .011, .018, .011, 6, 3, null, [6, 5]); }
    for (const [y, z, r] of [[2.00, -.03, .050], [1.90, -.145, .056], [1.72, -.150, .056], [1.52, -.150, .062], [1.32, -.185, .066], [1.12, -.225, .062]]) F.ball(0, y, z, .018, r * 1.15, r, 11, y > 1.65 ? 3 : 0, null, [8, 7]);
  } else if (cock) { F.ball(0, 1.78, .0, .140, .165, .145, 10, 3, null, [18, 13]); F.loft([[0, 1.765, .110, .046, .036], [0, 1.745, .200, .030, .024], [0, 1.725, .262, .005, .005]], 13, 3, 10); F.ball(0, 1.675, .135, .024, .055, .018, 11, 3); for (const [z, h] of [[.075, .055], [.015, .075], [-.050, .065], [-.105, .045]]) F.ball(0, 1.94 + h * .35, z, .017, h, .036, 11, 3, null, [8, 7]);
    for (const s of [-1, 1]) { F.ball(.085 * s, 1.830, .108, .022, .027, .016, 6, 3, null, [10, 8]); F.ball(.090 * s, 1.832, .122, .010, .013, .008, 5, 3); } for (const [a, h] of [[-.5, .42], [-.17, .52], [.17, .52], [.5, .42]]) F.loft([[a * .10, .98, -.16, .045, .030], [a * .28, 1.08 + h * .35, -.36, .060, .022], [a * .44, 1.02 + h * .55, -.50, .040, .016], [a * .50, .92 + h * .5, -.57, .006, .006]], Math.abs(a) < .3 ? 5 : 11, 0, 8);
  } else { F.ball(0, 1.80, .0, .150, .165, .155, fur, 3, null, [18, 13]); F.ball(0, 1.735, .130, .100, .072, .080, 11, 3, null, [14, 10]);
    for (const s of [-1, 1]) { F.ball(.040 * s, 1.745, .206, .014, .017, .008, 5, 3); F.ball(.062 * s, 1.835, .135, .021, .030, .016, 5, 3, null, [10, 8]); F.ball(.069 * s, 1.846, .149, .007, .008, .005, 6, 3); if (bear) { F.ball(.112 * s, 1.935, -.01, .052, .054, .026, 10, 3, null, [12, 8]); F.ball(.113 * s, 1.934, .008, .031, .033, .016, 11, 3, null, [10, 7]); continue; } F.ball(.190 * s, 1.830, -.005, .062, .030, .020, 12, 3, null, [10, 7]); F.loft([[.085 * s, 1.93, 0, .027, .027], [.118 * s, 1.985, 0, .022, .022], [.120 * s, 2.045, .01, .006, .006]], 6, 3, 8); } if (bear) { F.ball(0, 1.762, .205, .030, .022, .016, 5, 3, null, [10, 7]); F.ball(0, .86, -.21, .055, .055, .050, 10, 0); } else F.loft([[0, .96, -.185, .012, .012], [0, .70, -.235, .011, .011], [0, .55, -.23, .011, .011]], 12, 0, 6); if (!bear) F.ball(0, .52, -.23, .030, .046, .030, 5, 0); }
  return F.geo();
}
/** What they hold; wear 9: printed (the race's sheet, uv). In the right hand (−x) unless both. */
export const THINGS = ['bell', 'flag', 'sign', 'sticks', 'phone', 'cape'];
export function thing(k) {
  const F = new Figure(true), x = -AX;
  if (k === 'bell') { F.loft([[x, .745, .0, .034, .012], [x, .728, .0, .034, .012], [x, .715, 0, .024, .020], [x, .650, 0, .040, .033], [x, .585, 0, .052, .043], [x, .583, 0, .046, .037]], 8, -2, 14); F.ball(x, .588, 0, .014, .022, .014, 5, -2); }
  if (k === 'flag') { F.loft([[x, .93, 0, .010, .010], [x, -.22, 0, .009, .009]], 6, -2, 7); const g = new THREE.PlaneGeometry(.78, .52, 10, 4).rotateZ(Math.PI); g.translate(x - .40, .06, 0); F.put(g, 9, -2); }
  if (k === 'sign') { const g = new THREE.PlaneGeometry(.74, .52, 1, 1); g.translate(0, 2.13, .150); F.put(g, 9, 9); const b = new THREE.PlaneGeometry(.74, .52, 1, 1).rotateY(Math.PI); b.translate(0, 2.13, .146); F.put(b, 6, 9); }
  if (k === 'sticks') for (const s of [-1, 1]) { F.loft([[AX * s, .80, .012, .010, .010], [AX * s, .78, .012, .036, .036], [AX * s, .60, .012, .040, .040], [AX * s, .34, .012, .040, .040], [AX * s, .27, .012, .030, .030], [AX * s, .245, .012, .004, .004]], 8, 2 * s, 12); }
  if (k === 'phone') { const g = new THREE.BoxGeometry(.150, .076, .009); g.translate(0, 1.600, .355); F.put(g, 5, 0); const l = new THREE.CylinderGeometry(.008, .008, .004, 10).rotateX(Math.PI / 2); l.translate(-.055, 1.620, .361); F.put(l, 6, 0); }
  if (k === 'cape') { const g = new THREE.PlaneGeometry(.50, .86, 6, 7).rotateY(Math.PI), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const v = P.getY(i) / .86 + .5, u = P.getX(i) / .25; P.setXYZ(i, P.getX(i) * (.72 + .42 * (1 - v)), 1.43 - (1 - v) * .86, -.118 - .10 * (1 - v) + .055 * u * u * v); } g.computeVertexNormals(); F.put(g, 9, 8); }
  return F.geo(true);
}

// ---------- how they move
/** uBeat: the crowd's own clock, a little faster when it is loud. (Never multiply the time by something that changes: ten minutes into a ride a small change of pace made them shake thirty times a second.) uFan: the way he rides (x, z), how loud, whether that way is known; uAns: what they answer (1 a wave, 2 arms up) and how much of it now. */
export const FAN = { uFan: { value: new THREE.Vector4(0, 1, .95, 0) }, uAns: { value: new THREE.Vector2(0, 0) }, uBeat: { value: 0 } };
const POSE = /* glsl */`
attribute vec3 aB; attribute vec4 aP, aQ; attribute vec4 aC, aD; attribute float aE; varying vec3 vB, vC1, vC2; varying vec4 vQ; varying vec3 vO, vR; varying float vHot; flat varying float vKid; uniform vec4 uFan; uniform vec2 uAns; uniform float uBeat;
vec3 rx(vec3 p, float a){ float c = cos(a), s = sin(a); return vec3(p.x, c * p.y - s * p.z, s * p.y + c * p.z); }
vec3 ry(vec3 p, float a){ float c = cos(a), s = sin(a); return vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); }
vec3 rz(vec3 p, float a){ float c = cos(a), s = sin(a); return vec3(c * p.x - s * p.y, s * p.x + c * p.y, p.z); }
/** a bone from its rest (straight down from r) to J, along dir, its elbow towards e */
void bone(inout vec3 p, inout vec3 n, vec3 r, vec3 J, vec3 dir, vec3 e){ vec3 Y = -dir, Z = -e; Z = normalize(Z - Y * dot(Z, Y) + vec3(0., 0., 1e-4)); vec3 X = cross(Y, Z), q = p - r; p = J + X * q.x + Y * q.y + Z * q.z; n = X * n.x + Y * n.y + Z * n.z; }
void pose(inout vec3 p, inout vec3 n){
  float seed = aQ.z, md = aQ.y, J = aB.y, aj = abs(J), s = J < 0. ? -1. : 1., r1 = fract(seed * 5.31), r2 = fract(seed * 23.7), r3 = fract(seed * 61.3), t = uTime + seed * 17., tb = uBeat + seed * 17., loud = uFan.z;
  vec2 rel = aP.xz - uRider.xz; float d = length(rel), ahead = uFan.w > .5 ? dot(rel, uFan.xy) : d;
  // the wave: they see him, get going, and calm down behind him, everyone in his own time; some are never quiet
  float see = smoothstep(118. - 40. * r1, 70. - 25. * r1, d), up = ahead > 0. ? smoothstep(66. - 26. * r1, 32. - 12. * r1, d) : 1. - smoothstep(9. + 11. * r1, 24. + 16. * r1, d), aft = ahead < 0. ? smoothstep(8. + 6. * r1, 18. + 8. * r1, d) * (1. - smoothstep(42., 70., d)) : 0.;
  float ever = step(.66, r3) * .55, e = clamp(max(up * (.62 + .42 * loud), ever), 0., 1.), w = 6.6 + 2.6 * r2, b = sin(tb * w), b2 = sin(tb * w * 2.);
  // the others of the race, or on the road (aC.w: how near they are, eased; aE: where to look for them): cheered like him, looked at until he is there himself
  float oth = aC.w; e = max(e, oth * (.55 + .40 * loud)); aft *= 1. - oth;
  float want = atan(uRider.x - aP.x, uRider.z - aP.z) - aQ.x; want = clamp(atan(sin(want), cos(want)), -1.3, 1.3) * see; want = mix(want, aE, oth * (1. - up));
  // no barriers: the first row crowds in to see him, opens for him as he comes, and closes behind him — on its feet: a step for every third of a metre
  float far1 = .4 + .6 * r2, in1 = aQ.w < 0. ? uFan.w * (1. - oth) * (.62 * smoothstep(84., 52., d) * smoothstep(13., 27., d) * step(0., ahead) + .50 * smoothstep(-7., -16., ahead) * (1. - smoothstep(26., 44., d))) : 0., stepM = in1 * far1, walk = sin(3.14159 * clamp(in1 / .56, 0., 1.)), gone = stepM / .33 * 3.14159;
  float ans = uAns.y * smoothstep(52., 34., d) * step(md, 7.5) + uAns.y * smoothstep(52., 34., d) * step(13.5, md) * step(md, 16.5); bool jumps = md == 1. || md > 17.5 || (md == 5. && r2 > .5) || (md == 7. && r2 > .4);
  float air = jumps ? 1. : md == 13. || md == 12. || md == 3. ? 0. : .22, hop = max(0., b) * (.10 + .13 * r3) * air * e * loud, dip = (max(0., -b) * .52 * air * e + (md == 4. ? .10 : .03)) * loud, run = md == 17. ? 1. : 0.;
  // ---- arms: where the wrists are (each one's rest, applause, and what he does), and the elbows
  if (aj == 1. || aj == 2. || aj == 7.) {
    bool R = s < 0.; vec3 A, P1 = vec3(s, -.35, -.35), T0, P0 = vec3(s * .5, 0., -1.), C, E1 = vec3(s, -.9, -.1); float curl = .25, c0 = .45, tw = 0., k;
    // at rest: hanging, on the hips, folded, or a slow applause
    if (r3 < .40) T0 = vec3(.232 * s, .862, .045 + .02 * sin(t * 1.1 + s)); else if (r3 < .58) { T0 = vec3(.172 * s, .985, .050); P0 = vec3(s, .1, -.5); c0 = 1.2; } else if (r3 < .76) { T0 = vec3(-.085 * s, 1.155 + (R ? .03 : 0.), R ? .185 : .215); P0 = vec3(s, -1., .1); c0 = .3; } else { k = .5 + .5 * cos(t * 9.); T0 = vec3((.030 + .075 * k) * s, 1.13, .29); P0 = E1; c0 = .1; }
    k = pow(.5 + .5 * cos(t * (11. + 3. * r2)), .7); C = vec3((.026 + .100 * k) * s, 1.20 + .05 * r1, .315); A = C;
    if (md == 0.) { A.y += .06; P1 = E1; curl = .05; }
    else if (md == 1.) { A = vec3((.30 + .07 * b2) * s, 1.86 + .06 * b, .05); P1 = vec3(s, -.1, -.3); curl = r2 > .5 ? 1.5 : .05; }
    else if (md == 2. || md == 14.) { if (R) { if (md == 2.) { A = vec3((.30 + .17 * sin(tb * w * .95)) * s, 1.83 - .04 * abs(b), .12); P1 = vec3(s, -.5, -.1); curl = 0.; } else { A = vec3(.20 * s, 1.44 + .04 * b, .52); P1 = vec3(s, -.6, 0.); curl = .9; } } else { A = vec3(.18 * s, 1.0, .05); P1 = vec3(s, .1, -.5); curl = 1.2; } }
    else if (md == 3.) { A = vec3(.085 * s, 1.535, .305); P1 = vec3(s, -1., 0.); curl = 1.1; T0 = mix(T0, A - vec3(0., .16, .02), .9 * see); P0 = P1; }
    else if (md == 4.) { k = max(0., sin(tb * w * 1.1 + (R ? 0. : 3.14))); A = vec3(.22 * s, 1.115 + .16 * k, .34); P1 = vec3(s, .2, -.6); curl = .5; }
    else if (md == 5.) { k = .5 + .5 * sin(tb * w * .8); k *= k; if (R) { A = vec3((.24 - .05 * k) * s, 1.52 + .36 * k, .17 - .06 * k); P1 = vec3(s, -.8, -.1); } else { A = vec3(.20 * s, 1.16 + .05 * k, .23); P1 = vec3(s, -.6, -.5); } curl = 1.7; }
    else if (md == 6.) { A = vec3(.092 * s, 1.545, .185); P1 = vec3(s, -.35, -.1); curl = .55; }
    else if (md == 7.) { k = pow(.5 + .5 * cos(tb * w), .7); A = vec3((.030 + .19 * k) * s, 1.915 - .05 * k, .10); P1 = vec3(s, 0., -.2); curl = .05; }
    else if (md == 8.) { if (R) { A = vec3(.21 * s, 1.52 + .13 * sin(tb * w * 1.7), .30); P1 = vec3(s, -1., -.1); T0 = vec3(.21 * s, 1.18 + .03 * b, .27); P0 = P1; } else { A = vec3(.27 * s, 1.66 + .10 * b, .15); P1 = vec3(s, -.5, -.2); } curl = 1.6; c0 = 1.6; }
    else if (md == 9.) { if (R) { A = vec3((.20 + .24 * sin(t * 2.3)) * s, 1.80 - .05 * abs(sin(t * 2.3)), .16 + .08 * cos(t * 2.3)); P1 = vec3(s, -.4, -.4); T0 = vec3((.24 + .05 * sin(t * 1.1)) * s, 1.42, .20); P0 = P1; } else { A = vec3(.26 * s, 1.45 + .18 * b, .18); P1 = vec3(s, -.8, -.2); } curl = 1.6; c0 = 1.6; }
    else if (md == 10.) { A = vec3(.285 * s, 1.885 + .06 * b, .125); P1 = vec3(s, -.2, -.1); curl = 1.3; c0 = 1.3; T0 = A - vec3(0., .42 + .06 * b, -.10); P0 = P1; }
    else if (md == 11.) { k = .5 + .5 * cos(tb * w * 1.3); A = vec3((.10 + .16 * k) * s, 1.50 + .10 * r1, .30); P1 = vec3(s, -.9, -.1); T0 = vec3(.20 * s, 1.12, .26); P0 = P1; curl = c0 = 1.6; }
    else if (md == 12.) { A = vec3((.30 + .10 * b2) * s, 1.84 + .05 * b, .08); T0 = vec3(.13 * s, 1.24, .24); P0 = P1 = vec3(s, -.4, -.2); }
    else if (md == 13.) { A = T0 = vec3(.105 * s, 1.295, .205); P0 = P1 = vec3(s, -.7, .1); curl = c0 = 1.2; }
    else if (md == 15.) { A = mix(C, T0, step(.5, r2)); P1 = mix(E1, P0, step(.5, r2)); }
    else if (md == 16.) { if (R) { float close = smoothstep(17., 7., d) * step(-3., ahead); A = mix(vec3(.26 * s, 1.62 + .10 * b, .22), vec3(.17 * s, 1.36, .545), close); P1 = vec3(s, -.7, -.1); curl = 0.; } else { A = vec3(.24 * s, 1.40 + .12 * b, .20); P1 = vec3(s, -.7, -.3); curl = 1.6; } }
    else if (md == 17.) { k = sin(t * 9.4 + (R ? 0. : 3.14)); A = R && r2 > .35 ? vec3(.24 * s, 1.72 + .10 * k, .22) : vec3(.20 * s, 1.18 + .10 * k, .10 + .24 * k); P1 = vec3(s * .5, -.6, -.9); curl = 1.5; }
    else if (md > 17.5) { bool inner = (md == 18.) == (s > 0.); if (inner) { A = vec3(.50 * s, 1.43 + .03 * b, -.075); P1 = vec3(s * .1, -.5, -1.); T0 = A; P0 = P1; curl = .5; c0 = .5; } else { A = vec3((.30 + .03 * b2) * s, 1.84 + .09 * b, .10); P1 = vec3(s, -.3, -.2); curl = 1.6; } }
    if (ans > 0.) { bool wv = uAns.x < 1.5; if (!wv || R) { A = mix(A, wv ? vec3((.30 + .17 * sin(tb * w)) * s, 1.85, .12) : vec3((.27 + .06 * b2) * s, 1.88 + .05 * b, .07), ans); P1 = mix(P1, vec3(s, -.4, -.2), ans); curl = mix(curl, 0., ans); } e = max(e, ans); }
    float hold = (md > 7.5 && md < 13.5) || md == 3. || md > 16.5 ? 0. : aft * (1. - ans) * (1. - ever); vec3 T = mix(mix(T0, A, e), C, hold), Q = normalize(mix(mix(P0, P1, e), E1, hold)); curl = mix(mix(c0, curl, e), .05, hold);
    vec3 Sh = vec3(${AX.toFixed(3)} * s, 1.405, 0.), D = T - Sh; float L = clamp(length(D), .14, .558), l1 = .300, l2 = .262; D = normalize(D); float a = (l1 * l1 - l2 * l2 + L * L) / (2. * L), h = sqrt(max(l1 * l1 - a * a, 1e-5)); vec3 el = normalize(Q - D * dot(Q, D)), El = Sh + D * a + el * h, Wr = Sh + D * L;
    if (aj == 1.) bone(p, n, vec3(Sh.x, 1.405, 0.), Sh, normalize(El - Sh), el);
    else { if (aj == 7.) { vec3 K = vec3(Sh.x, .775, 0.); float c = -curl * s * mix(.55, 1.15, clamp((.775 - p.y) / .05, 0., 1.)); p = K + rz(p - K, c) * vec3(1., mix(1., .8, clamp(curl - .8, 0., 1.)), 1.); n = rz(n, c); }
      bone(p, n, vec3(Sh.x, 1.105, 0.), El, normalize(Wr - El), el); }
  }
  // ---- legs: knees bent under a leap, running, or astride somebody's shoulders
  float th = dip, kn = dip * 2.05, down = .42 * (1. - cos(th)) + .42 * (1. - cos(kn - th));
  if (run > .5) { float q = t * 9.4 + (J < 0. ? 3.14159 : 0.), c = sin(q); th = .30 + .62 * c; kn = .45 + .75 * max(0., cos(q + .5)); down = .055 + .035 * cos(t * 18.8); hop = 0.; }
  if (walk > .01) { float q = gone + (J < 0. ? 3.14159 : 0.); th = mix(th, .06 + .40 * sin(q), walk); kn = mix(kn, .14 + .55 * max(0., cos(q)), walk); down = mix(down, .012, walk); hop *= 1. - walk; }
  if (md == 12.) { th = 1.42; kn = 1.42 + .12 * sin(t * 5. + s); down = 0.; hop = 0.; }
  if (aj == 4.) { vec3 H = vec3(.098 * s, .90, 0.), K = vec3(.098 * s, .485, 0.), N = vec3(.098 * s, .075, 0.); float f = run > .5 || walk > .3 ? 0. : (th - kn) * smoothstep(.14, .06, p.y), g = kn * smoothstep(.55, .42, p.y); p = N + rx(p - N, f); n = rx(n, f); p = K + rx(p - K, g); n = rx(n, g); float hi = th * smoothstep(.98, .80, p.y); p = H + rx(p - H, -hi); n = rx(n, -hi); if (md == 12.) p.x += .055 * s; }
  if (aB.x == 2. && aj == 0. && p.y < .95) p.z += (p.z > 0. ? .85 : .25) * th * (.95 - p.y);      // (a skirt goes with the knees)
  if (aj == 9.) { p.y += (e - 1.) * .42 + .06 * b * e; p.z += (1. - e) * .10; p = vec3(0., p.y, 0.) + rz(vec3(p.x, 0., p.z), .06 * sin(t * 2.1)); }
  if (aj == 8.) { float v = clamp((1.43 - p.y) / .86, 0., 1.); p.z -= v * (.05 + .10 * e + .05 * sin(t * 5. + p.x * 7. + v * 3.) + run * .35); p.x += v * .04 * sin(t * 3.1); }
  if (aB.x == 9. && aj == 2.) { float v = clamp((-p.x) * 0. + aB.z, 0., 1.); p += (vec3(0., -.05, 0.) + vec3(.03, .02, .07) * sin(t * 7. - v * 5.)) * v * v; }      // (a flag in his hand flies out)
  // the head: to him, thrown back to shout, nodding with it
  if (aj == 3.) { vec3 H = vec3(0., 1.530, -.01); float nod = .06 * b * e - (md == 6. ? .20 : md == 1. ? .10 : .02) * e + (md == 3. ? .06 : 0.); p = H + ry(rx(rz(p - H, .05 * sin(t * 2.3) * (.3 + e)), nod), want * .55); n = ry(rx(n, nod), want * .55); }
  // the body: weight from foot to foot, leaning out to see him come, over the boards
  float sway = mix(.016 * sin(t * 1.2), .036 * sin(tb * w * .5), e), lean = (md == 4. ? .20 : .015) + .10 * see * (1. - e) + (md == 16. ? .16 * smoothstep(18., 8., d) : 0.) + run * .20 + (md == 6. ? .07 * e : 0.);
  if (p.y > .86) { float v = p.y - .86; p.x += sway * v; p.z += lean * v; }
  p.y += (md == 12. ? 0. : hop - down); vKid = step(aP.w, .85); vHot = e * (md == 6. ? 1. : .35 + .55 * max(0., sin(tb * w * .8 + r2 * 6.))); vO = p;
  float wd = abs(aQ.w); p.x *= wd; p.z *= mix(1., wd, .8); float a = aQ.x + want * .42; p = ry(p * aP.w, a) + aP.xyz; n = ry(n, a);
  p.xz += vec2(sin(aQ.x), cos(aQ.x)) * stepM; p.y += aD.w * clamp(stepM / .6, 0., 1.);      // (aD.w: how much higher the ground lies there)
}`;
const COMMON_V = 'uniform float uTime; uniform vec3 uRider;';
const FAR_M = 85;      // (from here on a spectator is a figure of about a quarter of the triangles [paris, 23 Dec 2026])
const REAL_M = 30, THING_M = 120;
/** (the figures of the pavements' own kind, close by where a route has them, R.real: what they do instead) */
const CLIPS = { [DO.clap]: 'clap', [DO.jump]: 'cheer', [DO.wave]: 'wave', [DO.film]: 'photo', [DO.bang]: 'cheer', [DO.fist]: 'cheer', [DO.shout]: 'cheer', [DO.over]: 'clap', [DO.point]: 'wave', [DO.calm]: 'chat', [DO.hand]: 'wave', [DO.mateL]: 'cheer', [DO.mateR]: 'cheer' };
/** [new regions, 22 Dec 2026] A country's own skin and hair colours in even shares (route-race.js look), as GLSL. */
const crowdTones = (list, s) => list.map((h, i) => { const c = new THREE.Color(h), v = `vec3(${[c.r, c.g, c.b].map((q) => Math.max(q, .012).toFixed(3)).join(', ')})`; return i < list.length - 1 ? `${s} < ${((i + 1) / list.length).toFixed(3)} ? ${v} : ` : v; }).join('');

/** Everybody along the course: { x, y, z, a, s, d, h, w, do, seed, kind, top, leg, … }        (pure but for `place`, `land`, `course`) */
export function crowdOf(land, course, R, place) {
  const r = rng(44), all = [], pick = (a) => a[Math.floor(r() * a.length)], C = (h) => new THREE.Color(h);
  const tops = R.tops ? R.tops.map(C) : R.winter ? ['#8f1f28', '#1f5a38', '#2c3b60', '#3a3f45', '#d8d4ca', '#c9a24a', '#7a2f36', '#23262c', '#3f5a6b', '#b8482e', '#5a3f6b'].map(C) : ['#2563eb', '#f08a1c', '#f3f1ea', '#12806f', '#d2303a', '#f2c230', '#1f2c46', '#e8748a', '#6cb7d9', '#7a4fa0', '#f3f1ea', '#3f8f4e', '#e2562a', ...(R.shirts || [])].map(C), legs = ['#26324a', '#c9b48e', '#3d5674', '#2a2c30', '#8a8f86', '#e6e1d3', '#5b4636'].map(C); if (!R.tops && !R.winter && R.local?.tops) tops.push(...R.local.tops.map(C), ...R.local.tops.map(C));      // (two in three in the country's own colours)
  const spot = (s, d) => { const p = place(s, d), y = land.heightAt(p.x, p.z); return y < p.y - 1.7 || y > p.y + (course.bankM ?? 1.6) || course.free?.(p.x, p.z) === false ? null : { p, y: Math.max(y, Math.abs(d) < 4.5 ? p.y : -99) - .01 }; };
  const tame = !!R.real, club = ['#f2c230', '#d2303a', '#f08a1c', '#2563eb', '#f3f1ea', '#3f8f4e'].map(C);
  for (const Z of R.zones) { const [a, b, side, fenced, per, rows, lat0] = Z, own = Z.tops?.map(C) || tops; let clubTo = -1, clubTop = null, clubDo = 0;
    for (let row = 0; row < rows; row++) { clubTo = -1; for (let s = a + r(); s < b; s += (1 / per) * rows * (.35 + r() * 1.3) * .62) {
      const d = side * ((fenced ? LAT + .50 : lat0 || 4.95) + row * .74 + r() * (row ? .5 : fenced || lat0 ? .22 : .85)), at = spot(s, d), kid = r() < .11 && row === 0; if (!at || r() < .1 + .30 * Math.max(0, Math.sin(s * .37 + row * 2.1 + side * 1.3) * Math.sin(s * .11 + row))) continue;      /* (they stand in knots with gaps between, not in even rows) */
      if (s > clubTo && r() < .045) { clubTo = s + 3 + r() * 7; clubTop = pick(Z.tops ? own : club); clubDo = pick([DO.jump, DO.fist, DO.over, DO.sticks, DO.jump]); }      // (a fan club: some metres of one colour doing one thing)
      const inClub = s <= clubTo, m = r(); let what = pickDo(m); if (inClub && r() < .7) what = clubDo; if (row === 0 && fenced && r() < .20) what = DO.bang; else if (row === 0 && !fenced && r() < .16) what = DO.hand; if (tame && what >= 8 && what < 14) what = DO.jump;
      const face = at.p.a + (side > 0 ? Math.PI / 2 : -Math.PI / 2) + (r() - .5) * .5, step = !fenced && !lat0 && row === 0 && r() < .72 ? -1 : 1;
      const one = (o = {}) => { const q = { x: at.p.x, y: at.y, z: at.p.z, h: .93 + r() * .14, a: face, do: what, seed: r(), w: step * (.92 + r() * r() * .22), s, d, top: inClub ? clubTop : pick(own), leg: pick(legs), kind: Math.floor(r() * KINDS), on: 0, off: 0, ...o };
        if (R.trousers && q.kind === 1) q.kind = 3;      // ([hunza treatment] raceDay.trousers: nobody in a skirt)
        if (R.hats != null && (q.kind === 0 || q.kind === 2) && q.seed * 7.31 % 1 > R.hats) q.kind = q.kind ? 4 : 3; if (q.do === DO.film) q.thing = 'phone'; else if (q.do === DO.bell) q.thing = 'bell'; else if (q.do === DO.flag) q.thing = 'flag'; else if (q.do === DO.sign) q.thing = 'sign'; else if (q.do === DO.sticks) q.thing = 'sticks'; if (!q.thing && !tame && !kid && q.seed * 97.3 % 1 < .035) q.cape = true; all.push(q); return q; };
      if (kid) { one({ h: .62 + r() * .16, do: what === DO.bang || what === DO.sign || what === DO.film ? DO.jump : what, kind: r() < .5 ? 3 : r() < .5 ? 4 : 0 }); continue; }
      const g = r();
      if (!tame && row === 0 && g < .045) {      // a father, his child on his shoulders
        const f = one({ do: DO.carry, kind: pick([0, 3, 5]), h: .99 + r() * .06 }), k = one({ do: DO.kid, h: .60, kind: r() < .5 ? 3 : 4, a: f.a, w: Math.abs(f.w) }); f.thing = k.thing = null; f.w = Math.abs(f.w); f.cape = k.cape = false; k.y = f.y + 1.455 * f.h - .90 * k.h + .03; k.up = k.y - f.y; k.x -= Math.sin(f.a) * .05; k.z -= Math.cos(f.a) * .05; continue; }
      if (g < .17) {      // two friends, arm in arm
        const s2 = s + .50, to = spot(s2, d); if (to && s2 < b) { const face2 = at.p.a + (side > 0 ? Math.PI / 2 : -Math.PI / 2), f = one({ do: side > 0 ? DO.mateR : DO.mateL, a: face2, h: .98 + r() * .04 }), k = one({ do: side > 0 ? DO.mateL : DO.mateR, a: face2, h: f.h, x: to.p.x, y: to.y, z: to.p.z, s: s2 }); f.w = k.w = 1; f.cape = k.cape = false; k.seed = f.seed + .0004; if (r() < .5) k.top = f.top; s += .5; continue; } }
      one();
    } } }
  // what they have on: by the warmth where they stand (0 summer, 1 long sleeves, 2 for snow), and one in seven as people dress here
  const wear = R.wear || (() => (R.winter ? 2 : R.mild ? 1 : 0)); for (const q of all) { q.cold = wear(q.y, q.seed); if (R.local?.hat && !tame && q.h > .9 && q.cold < 2 && q.seed * 53.9 % 1 < .15) { q.kind = LOCALS; if (R.local.long) { q.do = [DO.clap, DO.wave, DO.shout, DO.point, DO.clap, DO.film][Math.floor(q.seed * 211 % 6)]; q.thing = q.do === DO.film ? 'phone' : null; q.cape = false; q.w = Math.abs(q.w); } q.leg = C(['#3a2f2a', '#26324a', '#7a2f36', '#e8e0cc'][Math.floor(q.seed * 401 % 4)]); } }
  // characters: one now and then where it is busy, two kinds on a route
  if (!tame && !R.plain) { const kinds = (R.suits || ['dino', 'banana']).map((n) => SUIT_NAMES.indexOf(n)).filter((k) => k >= 0); let last = -1e9, n = 0; const row0 = all.filter((q) => q.h > .9 && q.do !== DO.carry && q.do < 18 && q.do !== DO.bang).sort((p, q) => p.s - q.s); for (const q of row0) if (q.s - last > 260 + 340 * (q.seed * 3.7 % 1)) { last = q.s; const k = kinds[n++ % kinds.length], [c, e] = SUIT_COLORS[k]; Object.assign(q, { suit: k, top: C(c), leg: C(e), do: [DO.jump, DO.wave, DO.over][n % 3], thing: null, cape: false, w: Math.sign(q.w), kind: 3, h: 1 }); } }
  // who runs beside him: on a stretch without barriers, on a climb
  const runners = [], runner = (o) => runners.push({ h: .95 + r() * .1, w: 1, seed: r(), top: pick(club), leg: pick(legs), kind: pick([0, 3, 4, 3]), cape: r() < .4, wide: r() * .5, cold: 0, ...o });
  for (const q of R.runs || []) { const n = q.count || 8, L = q.toM - q.fromM; for (let k = 0; k < n; k++) runner({ m0: q.fromM + (L - 40) * (k / n) + r() * 6, lead: 2.5 + r() * 5, far: 40 + r() * 45, side: k % 2 ? 1 : -1, end: q.toM + 40, lat: q.lat, ...(q.tops?.length ? { top: C(pick(q.tops)) } : {}) }); }      // (a scene's own "fanRun")
  if (!R.runs?.length && !R.noRun && !tame) { let last = -1e9; const free = R.zones.filter((z) => z.people && !z[3] && !z[6] && z[1] - z[0] > 70).sort((p, q) => p[0] - q[0]); for (const [a, b, side] of free) { if (a - last < 500) continue; const g = (place(Math.min(b, a + 60), 0).y - place(a, 0).y) / Math.min(60, b - a); if (g < .035) continue; last = a; const n = 3 + Math.floor(r() * 3); for (let k = 0; k < n; k++) { const m0 = a + 14 + (b - a - 60) * (k / n) + r() * 5; runner({ m0, lead: 2.5 + r() * 5, far: 38 + r() * 34, side: k % 3 ? side : -side, end: b }); } } }
  for (const q of runners) q.cold = Math.min(1, wear(place(q.m0, 0).y, q.seed));
  return { all, runners };
}
const LAT = 4.02;

export function makeFans(land, course, R, { place, sheet }) {
  const { all, runners } = crowdOf(land, course, R, place);
  let close = null; if (R.real) { const rand = rng(91), near = { value: new THREE.Vector4(0, 0, 0, REAL_M) }, group = new THREE.Group(); group.name = 'Close crowd'; for (const e of all) { e.look = randomLook(rand, { ...R.real, kids: e.h < .8 ? 1 : 0 }); if (e.h < .8) e.look.h = .74; else if (rand() < .07 && e.do !== DO.jump) { e.child = randomLook(rand, { ...R.real, kids: 1 }); e.child.h = .6; } }
    close = { group, near, crowd: new Crowd(group, { uTime: G.uTime, name: 'Spectators close by', capacity: 170, nearM: 15, nearCapacity: 70, farM: 26, shadows: false, card: { near, ease: { value: new THREE.Vector2(-2, -1) } } }) }; }
  const patch = (k) => { const q = sheet.at[k] || [0, 0, 1, 1]; return `vec4(${q.map((v) => v.toFixed(5)).join(', ')})`; };
  const mat = (cast, print = false) => { const o = { vcommon: true, vpars: `${POSE}${print ? ' varying vec2 vU;' : ''}`, vnormal: 'vec3 bfP = position; pose(bfP, objectNormal);', vertex: `vR = position; transformed = bfP; vB = aB; vC1 = aC.rgb; vC2 = aD.rgb; vQ = aQ;${print ? ` { vec4 q = aQ.y == 10. ? (fract(aQ.z * 9.1) < .5 ? (fract(aQ.z * 31.) < .5 ? ${patch('sign0')} : ${patch('sign1')}) : (fract(aQ.z * 31.) < .5 ? ${patch('sign2')} : ${patch('sign3')})) : ${patch('flag')}; vU = q.xy + (.01 + .98 * uv) * q.zw; }` : ''}` };
    if (cast) { const d = new THREE.MeshDepthMaterial(); d.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, G, FAN); sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${COMMON_V}\n${POSE}`).replace('#include <begin_vertex>', 'vec3 transformed = position; vec3 bfN = vec3(0., 1., 0.); pose(transformed, bfN);'); }; d.customProgramCacheKey = () => 'sc-fans-depth'; return d; }
    const faded = close && !print; return lit(new THREE.MeshStandardMaterial({ roughness: .7, ...(print ? { side: THREE.DoubleSide } : {}) }), { key: `fans${print ? ' things' : ''}${faded ? ' far' : ''}${R.look ? ` ${R.look.id}` : ''}${R.mild ? ' mild' : ''}`, ...o, twoSided: print, uniforms: { ...FAN, ...(faded ? PERSON_UNIFORMS : {}), ...(print ? { uSheet: sheet.map } : {}) }, ...(faded ? { vpars: `${POSE} varying float vReal;`, vertex: `${o.vertex} vReal = distance(aP.xyz, cameraPosition);` } : {}), pars: `varying vec3 vB, vC1, vC2, vO, vR; varying vec4 vQ; varying float vHot; flat varying float vKid; ${print ? 'uniform sampler2D uSheet; varying vec2 vU;' : ''} ${faded ? `varying float vReal; ${PERSON_GLSL}` : ''}`, surface: /* glsl */`${faded ? `if (bfDoor(gl_FragCoord.xy) >= bfCardShare(vReal, ${REAL_M.toFixed(1)})) discard;` : ''} { float w = floor(vB.x + .5), s = vQ.z, s2 = fract(s * 13.7), s3 = fract(s * 41.3) * (vKid > .5 ? .93 : 1.);
      ${print ? 'alb = w == 9. ? texture2D(uSheet, vU).rgb : w == 8. ? (vQ.y == 8. ? vec3(.62, .45, .12) : vC1) : w == 5. ? vec3(.012) : vec3(.72, .71, .68); rough = w == 8. ? .30 : w == 5. ? .2 : .6; metal = w == 8. && vQ.y == 8. ? .7 : 0.; thru = w == 9. ? alb * .35 : vec3(0.);' : `
      vec3 skin = ${R.look ? crowdTones(R.look.skin, 's2') : ''}${R.look ? ', hair = ' + crowdTones(R.look.hair, 's3') + '; //' : ''} s2 < .3 ? vec3(.68, .43, .30) : s2 < .55 ? vec3(.52, .30, .19) : s2 < .75 ? vec3(.33, .175, .10) : s2 < .9 ? vec3(.17, .085, .048) : vec3(.74, .50, .37), hair = s3 < .35 ? vec3(.022, .016, .013) : s3 < .6 ? vec3(.07, .035, .018) : s3 < .75 ? vec3(.20, .11, .045) : s3 < .87 ? vec3(.45, .30, .12) : s3 < .94 ? vec3(.26, .075, .025) : vec3(.42, .41, .39);
      vec3 top = vC1; float k = fract(s * 7.7); if (k < ${R.mild ? '.05' : '.18'}) top = mix(top, vec3(.82, .81, .77), step(.5, fract(vR.y * 10.))); else if (k < .32) top = mix(top, vC1 * .35, step(1.27, vR.y)); else if (k < .44) top = mix(top, vec3(.85, .84, .8), step(abs(vR.y - 1.29), .030)); else if (k < .54) top = mix(top, vec3(.86, .85, .8), step(abs(vR.x), .030) * step(0., vR.z));
      float cow = smoothstep(.02, -.02, sin(vR.x * 13. + 1.7 * sin(vR.y * 7.)) * sin(vR.y * 9.5 + 2.1 * vR.z * 5.) - .30 + .1 * sin(vR.z * 17.));
      alb = w == 0. ? skin : w == 1. ? top : w == 2. ? vC2 : w == 3. ? hair : w == 4. ? mix(vec3(.75, .74, .71), vec3(.05), step(.6, s3)) : w == 5. ? vec3(.012) : w == 6. ? vec3(.85) : w == 7. ? mix(mix(vC1, vec3(.80, .74, .60), step(.5, s2)), vec3(.05, .16, .55), step(.86, s3)) : w == 10. ? vC1 : w == 11. ? vC2 : w == 12. ? mix(vec3(.03), vC1, cow) : w == 13. ? vec3(.62, .44, .19) : w == 14. ? vec3(.035, .026, .022) : w == 15. ? vec3(.72, .68, .58) : w == 16. ? vec3(.55, .035, .03) : w == 17. ? vec3(.20, .13, .075) : w == 18. ? vec3(.055, .11, .06) : skin;
      // cloth is not all one tone: soft folds under the arms and at the waist
      if (w == 1. || w == 2.) { vec4 fo = texture2D(uNoise, vR.xy * vec2(.9, .45) + s * 7. + vR.z * .5); alb *= .86 + .28 * fo.r; }
      rough = w == 0. ? .52 : w == 5. ? .12 : w == 3. ? .45 : .82; if (w == 0. && vB.y > 2.5 && vB.y < 3.5 && vR.z > .03) { float ch = smoothstep(.034, .0, length(vec2(abs(vR.x) - .058, vR.y - 1.627))); alb = mix(alb, alb * vec3(1.2, .70, .64), ch * .6);
        // the mouth: a smile, open as he shouts
        float op = vHot, lx = abs(vR.x) / mix(.036, .031, op), top = 1.601 + .009 * lx * lx * (1. - .6 * op), bot = 1.601 - (.015 + .037 * op) * sqrt(max(0., 1. - lx * lx)), aa = fwidth(vR.y) + .0006; float m = step(lx, 1.) * smoothstep(-aa, aa, top - vR.y) * smoothstep(-aa, aa, vR.y - bot + .0015); vec3 lip = mix(vec3(.17, .018, .02), vec3(.86, .85, .82), smoothstep(top - .0085 - aa, top - .0085 + aa, vR.y) * step(lx, .86)); lip = mix(lip, vec3(.55, .12, .13), op * smoothstep(bot + .016 + aa, bot + .010, vR.y)); alb = mix(alb, lip, m); }`}
      ao = mix(.45, 1., smoothstep(0., .9, vO.y)) * (w == 0. && vB.y < .5 && vR.y > 1.4 ? .7 : 1.); float e = 1. - max(dot(nW, normalize(uCam - vW)), 0.); alb *= 1. + .55 * e * e; ${print ? '' : 'thru = w == 0. ? vec3(.10, .02, .012) : vec3(0.);'} }` }); };
  const M = mat(false), D = mat(true), group = new THREE.Group(), pools = [], ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false }); ghost.onBeforeCompile = (sh) => { sh.vertexShader = 'void main(){ gl_Position = vec4(2., 2., 2., 1.); }'; }; group.name = 'Spectators';
  const add = (g, cap, name, material, cast = false) => { const A = [['aP', 4], ['aQ', 4], ['aC', 4], ['aD', 4], ['aE', 1]].map(([n, w]) => { const b = new THREE.InstancedBufferAttribute(new Float32Array(cap * w), w); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); return b; }), m = new THREE.Mesh(g, cast ? ghost : material); m.frustumCulled = false; m.receiveShadow = true; m.castShadow = cast; m.customDepthMaterial = D; m.name = name; g.instanceCount = 0; group.add(m); const pool = { g, m, A, cap, n: 0, cast }; if (cast) { m.onBeforeShadow = () => { g.instanceCount = pool.n; }; m.onAfterShadow = () => { g.instanceCount = 0; }; } pools.push(pool); return pool; };
  // the sets of clothes this route needs (a pass is dressed for, the valley under it isn't); what stands nowhere near is not drawn
  const CLOTH = [false, 'mild', true], FOUR = [0, 1, 2, 5], four = (k) => (k < 3 ? k : k === 5 ? 3 : k === 4 ? 1 : 0), cap = (n, most) => Math.max(4, Math.min(most, n)), sets = CLOTH.map((cloth, c) => { const here = [...all, ...runners].filter((q) => q.cold === c); if (!here.length && !(R.lab && !c)) return null; const pool = (lod, most, name) => [...Array(KINDS + 1).keys()].map((k) => { const n = R.lab ? most : here.filter((q) => q.kind === k).length; return n ? add(person(k, lod === 0, cloth, lod === 2, R.local?.hat ? R.local : undefined), cap(n, most), name, M) : null; });
    return { near: pool(0, 60, 'Spectators near'), mid: pool(1, 280, 'Spectators'), far: pool(2, 280, 'Spectators far'), shade: FOUR.map((k) => add(person(k, false, cloth, true), 160, 'Spectators, their shadows', null, true)) }; });
  const has = (k) => R.lab || all.some((q) => q.thing === k || (k === 'cape' && q.cape)) || (k === 'cape' && runners.some((q) => q.cape)), P2 = mat(false, true), things = Object.fromEntries(THINGS.filter(has).map((k) => [k, add(thing(k), 90, `Spectators, a ${k}`, P2)])), suits = [...Array(SUITS).keys()].map((k) => (R.lab || all.some((q) => q.suit === k) ? add(suit(k), 6, 'Spectators in costume', M) : null));
  const write = (p, x, y, z, h, a, what, seed, w, top, leg, oth = 0, look = 0, rise = 0) => { if (!p || p.n >= p.cap) return false; const i = p.n++, [A, B, C, D2, E2] = p.A; E2.setX(i, look); A.setXYZW(i, x, y, z, h); B.setXYZW(i, a, what, seed, w); C.setXYZW(i, top.r, top.g, top.b, oth); D2.setXYZW(i, leg.r, leg.g, leg.b, rise); return true; };
  const show = (e, d2, x, y, z, a, what) => {      // one of them at his place, by how far off he is
    e.on = d2 < (e.on ? 26 * 26 : 24 * 24) ? 1 : 0; e.off = d2 > (e.off ? FAR_M - 4 : FAR_M) ** 2; others(e, d2, x, z, a); if (e.w < 0 && e.rise == null && d2 < 90 * 90) e.rise = riseAt(e);
    const S = sets[e.cold || 0] || sets.find(Boolean), args = [x, y, z, e.h, a, what, e.seed, e.w, e.top, e.leg, e.oth || 0, e.look1 || 0, e.rise || 0];
    if (e.suit != null && d2 < 130 * 130 && write(suits[e.suit], ...args)) { if (d2 < 55 * 55) write(S.shade[3], ...args); return; }
    if (!(e.on && write(S.near[e.kind], ...args))) write((e.off ? S.far : S.mid)[e.kind], ...args); if (d2 < 55 * 55) write(S.shade[four(e.kind)], ...args); if (d2 < THING_M * THING_M) { if (e.thing) write(things[e.thing], ...args); if (e.cape && d2 < 70 * 70) write(things.cape, ...args); } };
  /** How much higher the ground lies half a metre nearer the road. */
  const riseAt = (e) => { const h = (x, z) => course.drawn?.(x, z) ?? land.heightAt(x, z), u = h(e.x + Math.sin(e.a) * .6, e.z + Math.cos(e.a) * .6), v = h(e.x, e.z); return Number.isFinite(u - v) ? clamp(u - v, -.10, .35) : 0; };
  /** The others he may cheer: how near the nearest of them is (eased, so nobody starts), and which way that is. */
  let pack = [], dtNow = 0; const others = (e, d2, x, z, a) => { if (d2 > 260 * 260) return; let best = 1e9, bx = 0, bz = 0; for (const q of pack) { const u = q.x - x, v = q.z - z, D = u * u + v * v; if (D < best) { best = D; bx = u; bz = v; } } const D = Math.sqrt(best), r1 = e.seed * 5.31 % 1, want = best > 1e8 ? 0 : 1 - clamp((D - 15 - 9 * r1) / (18 + 8 * r1), 0, 1), k = 1 - Math.exp(-dtNow * (want > (e.oth || 0) ? 3.2 : 1.1)); e.oth = (e.oth || 0) + (want - (e.oth || 0)) * k; if (e.oth < .002) e.oth = 0;
    if (D < 60) { let l = Math.atan2(bx, bz) - a; l = clamp(Math.atan2(Math.sin(l), Math.cos(l)), -1.3, 1.3); e.look1 = (e.look1 || 0) + (l - (e.look1 || 0)) * (1 - Math.exp(-dtNow * 7)); } };
  const was = { x: null, z: null, t: null }, dir = V(0, 0, 0);
  /** What the shader is told of the ride: his way, how loud it is, what they answer. */
  const hear = () => { const u = G.uRider.value, t = G.uTime.value, dt = was.t == null ? 0 : clamp(t - was.t, 0, .25); if (was.x != null) { const x = u.x - was.x, z = u.z - was.z, L = Math.hypot(x, z); if (L > 6) dir.set(0, 0, 0); else if (L > .012) { dir.x += (x / L - dir.x) * Math.min(1, dt * 6 + .05); dir.z += (z / L - dir.z) * Math.min(1, dt * 6 + .05); } } was.x = u.x; was.z = u.z; was.t = t; dtNow = dt; pack = (rideSpot.pack || []).filter((q) => Math.hypot(q.x - u.x, q.z - u.z) > 9);      // (who rides at his side comes with him)
   
    const q = FAN.uFan.value; FAN.uBeat.value += dt * (.86 + .16 * q.z); const L = Math.hypot(dir.x, dir.z), s = rideSpot.ride; const want = loud(rideSpot.effort, { finish: R.finishM != null && s != null && s > R.finishM - 1000 && s < R.finishM + 80 }); q.set(L > .3 ? dir.x / L : 0, L > .3 ? dir.z / L : 0, q.z + (want - q.z) * Math.min(1, dt * .8), L > .3 ? 1 : 0);
    const em = rideSpot.emote, since = em ? (performance.now() - em.at) / 1000 : 99, on = since > .35 && since < 4.6; if (on) FAN.uAns.value.x = em.win ? 2 : answerTo(em.name); FAN.uAns.value.y += ((on ? 1 : 0) - FAN.uAns.value.y) * Math.min(1, dt * 4); };
  const state = { group, close, amount: 1, share(k) { state.amount = k; }, hear, pools, update(cam, fwd, tan) {
    hear(); const L = Math.hypot(fwd.x, fwd.z) || 1, fx = fwd.x / L, fz = fwd.z / L; for (const p of pools) p.n = 0; if (close) { close.near.value.set(cam.x, cam.y, cam.z, REAL_M); close.crowd.begin(cam); }
    for (const e of all) { const x = e.x - cam.x, z = e.z - cam.z, f = x * fx + z * fz; if (course.stand && !e.set && f < 160 && f > -3) { const y = course.stand(e); if (y != null) { e.set = true; e.y = Math.max(e.y, y - .01 + (e.up || 0)); } } if (f < -3 || f > 430 || e.seed > state.amount * (f > 210 ? .4 : f > 110 ? .7 : 1) || Math.abs(x * -fz + z * fx) > (f + 2) * tan + 2.5) continue; const d = x * x + z * z; if (course.drawn && d < 16900) { const y = course.drawn(e.x, e.z); if (y != null) e.y = y - .01 + (e.up || 0); }
      if (close && d < (REAL_M + 2) ** 2) { const u = G.uRider.value, q = Math.atan2(u.x - e.x, u.z - e.z) - e.a, yaw = e.a + clamp(Math.atan2(Math.sin(q), Math.cos(q)), -1.15, 1.15) * .5, c = CLIP[CLIPS[e.do] || 'cheer'], r = clipRate(c) * (.8 + .45 * e.seed); close.crowd.add(e.look, e.x, e.y, e.z, yaw, c, e.seed, r); if (e.child) close.crowd.add(e.child, e.x + Math.sin(yaw) * .02, e.y + 1.36 * e.look.h - .3, e.z + Math.cos(yaw) * .02, yaw, CLIP.sit, e.seed, .2); if (d < (REAL_M - 2) ** 2) { if (d < 26 * 26) write((sets[e.cold || 0] || sets.find(Boolean)).shade[four(e.kind)], e.x, e.y, e.z, e.h, e.a, e.do, e.seed, Math.abs(e.w), e.top, e.leg); continue; } }
      show(e, d, e.x, e.y, e.z, e.a, e.do); }
    const s = rideSpot.ride; if (s != null) for (const q of runners) { if (Math.abs(q.m0 - s) > 160) continue; const at = fanAt(q, Math.min(s, course.total ?? 1e9), q.lat ?? 2.75), m = Math.min(at.m, q.end - 2), p = place(m, q.side * at.lat), y = Math.max(land.heightAt(p.x, p.z), at.lat < 3.8 ? p.y : -1e9), x = p.x - cam.x, z = p.z - cam.z, f = x * fx + z * fz; if (f < -2 || Math.abs(x * -fz + z * fx) > (f + 2) * tan + 2.5) continue; const on = at.run > .12, back = p.a + (q.side > 0 ? Math.PI / 2 : -Math.PI / 2); show(q, x * x + z * z, p.x, Math.abs(y - p.y) < 1.2 ? y : p.y, p.z, on ? p.a - q.side * -.22 : back, on ? DO.run : DO.jump); }
    for (const p of pools) { p.g.instanceCount = p.cast ? 0 : p.n; p.m.visible = p.n > 0; for (const a of p.A) { a.clearUpdateRanges(); a.addUpdateRange(0, p.n * a.itemSize); a.needsUpdate = p.n > 0; } } close?.crowd.end(); }, count: all.length, all, runners };
  return state;
}
