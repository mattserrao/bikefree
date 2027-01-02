// The spectators' bodies: MakeHuman's man, woman and a stout man (CC0), stood and cut by tools/people/build_fans.py into the six pieces the fans' shader moves (js/engine/fans.js).
// [riders and fans, 1 Jan 2027] (owner: spectators "do not look good at all"; a review of our own: tubes and balls, big round heads, sausage arms.) A body is dressed by saying what each
// zone wears: every corner has a place as skin and a place as cloth, and where the two meet at a hem a narrow band joins them.
//
//   BODY.ax · BODY.hem · BODY.face (where the eyes, the mouth and the neck's pivot are: the same for every body)
//   putBody(F, shape, level, outfit)      F: a Figure of fans.js (arrays p, n, b, i, u); shape: 'man' | 'woman' | 'stout'; level: 'near' | 'light'
//     outfit: { zone: [wear, cloth?] } for the zones head, neck, torso, armUp, armLow, hand, hip, legLow, foot (eyes need none); sleeve: where the sleeve ends (y), for the cuffs
import { FAN_BODIES as D } from './fan-bodies-data.js';

const ZONE = Object.fromEntries(D.zones.map((z, i) => [z, i])), cache = {};
const bytes = (s) => { if (typeof atob === 'function') { const b = atob(s), o = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) o[i] = b.charCodeAt(i); return o; } return new Uint8Array(Buffer.from(s, 'base64')); };
const piece = (q) => { const f = (k, T, d = 1) => { const b = bytes(q[k]), a = new T(b.buffer, b.byteOffset, b.byteLength / T.BYTES_PER_ELEMENT); return d === 1 ? a : Float32Array.from(a, (v) => v / d); }; return { n: q.n, pos: f('pos', Int16Array, 4000), cloth: f('cloth', Int16Array, 4000), nrm: f('nrm', Int8Array, 127), zone: f('zone', Uint8Array), idx: f('idx', Uint16Array), bands: f('bands', Uint16Array) }; };
const body = (shape, level) => (cache[`${shape} ${level}`] ||= Object.fromEntries(Object.entries(D.bodies[shape][level]).map(([k, q]) => [k, piece(q)])));
export const BODY = { ax: D.ax, hem: D.hem, face: D.bodies.man.face, zones: D.zones, shapes: Object.keys(D.bodies) };
/** The joint a corner turns about (aB.y of fans.js): 0 the body, ∓1 an arm, ∓2 a hand, ∓7 its fingers, 3 the head, ∓4 a leg; s: −1 the right side (x < 0), +1 the left. */
const jointOf = (name, zone, y, s) => (name === 'head' ? 3 : name === 'trunk' ? 0 : name === 'legR' ? 4 * s : zone !== ZONE.hand ? s : y < .765 ? 7 * s : 2 * s);

export function putBody(F, shape, level, outfit, { sleeve = D.hem.sleeve } = {}) {
  const B = body(D.bodies[shape] ? shape : 'man', level), wearOf = new Float32Array(D.zones.length), clothed = new Uint8Array(D.zones.length);
  for (const [z, [w, c]] of Object.entries(outfit)) { wearOf[ZONE[z]] = w; clothed[ZONE[z]] = c ? 1 : 0; } wearOf[ZONE.eyeW] = 6; wearOf[ZONE.eyeD] = 5;
  for (const [name, q] of Object.entries(B)) for (const s of name === 'armR' || name === 'legR' ? [-1, 1] : [0]) {
    const o = F.p.length / 3, m = s > 0 ? -1 : 1;      // (the pieces are the right side's: mirrored for the left)
    // [third round] cloth comes down to the skin at its hem over three centimetres (a sleeve's end, a short leg's), so nothing stands off in a step: the step's band came out ragged
    const H = D.hem, S = (x) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); }, Z = ZONE;
    for (let i = 0; i < q.n; i++) { const z = q.zone[i], y0 = q.pos[i * 3 + 1]; let w = clothed[z] ? 1 : 0;
      if (w) { if (z === Z.armUp && !clothed[Z.armLow]) w = S((y0 - H.sleeve) / .030); else if (z === Z.armLow && !clothed[Z.hand]) w = S((y0 - H.wrist) / .022); else if (z === Z.hip && !clothed[Z.legLow] && name === 'legR') w = S((y0 - H.knee) / .030); }
      const x = q.pos[i * 3] + (q.cloth[i * 3] - q.pos[i * 3]) * w, y = y0 + (q.cloth[i * 3 + 1] - y0) * w, zz = q.pos[i * 3 + 2] + (q.cloth[i * 3 + 2] - q.pos[i * 3 + 2]) * w; F.p.push(x * m, y, zz);
      F.n.push(q.nrm[i * 3] * m, q.nrm[i * 3 + 1], q.nrm[i * 3 + 2]);
      F.b.push(wearOf[z], jointOf(name, z, y, s), name === 'armR' ? Math.max(0, Math.min(1, (1.45 - y) / (1.45 - sleeve))) : .5); F.u.push(0, 0); }
    const tri = (a, b, c) => (m < 0 ? F.i.push(o + a, o + c, o + b) : F.i.push(o + a, o + b, o + c));
    for (let t = 0; t < q.idx.length; t += 3) tri(q.idx[t], q.idx[t + 1], q.idx[t + 2]);
  }
  return F;
}
