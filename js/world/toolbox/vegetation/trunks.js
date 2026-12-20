// Toolbox vegetation: the shared trunk kit (trunks v2; owner, 20 Dec 2026: "improve the believability and variation of
// trunks and limbs … region appropriate and available in the toolbox; do not insert them into the active routes").
//
// Every tree builder in the game (the grown broadleaves of upstate-trees.js grow(), the tiered conifers of
// packs/northern-rockies.js conifer(), and the regional forms in vegetation/*-forms.js) asks this file for its trunk
// and limbs. With the switch off, which is every route today, each builder draws exactly what it drew before (same
// geometry, the same random draws); test/trunks.test.mjs holds that to the byte. With it on, a scene's trees get:
//   · a base done right: the trunk sunk into the ground, a soft flare widening into the soil, root buttresses where the
//     kind has them (oaks a little, cedars and spruces more, figs and kapoks as tall flanges), a palm's swollen foot;
//   · limb collars: a limb swells where it leaves its parent instead of looking pushed into it;
//   · real conifer limbs: whorls of drooping or rising limbs under the lowest tiers, dead lower branches below the
//     crown, broken stubs on a pruned pine bole;
//   · shape variety: a sweep at the foot, a bowed or crooked stem, a slight lean, out-of-round sections, lobes that
//     twist up an old olive or juniper;
//   · bark by region (decorateTreeMaterial's new surface kinds, procedural, no image memory): 9 mottled and peeling
//     (plane, gum, zelkova), 10 ringed (palms), 11 deep ridged (oak, ash, chestnut, olive, elm), 12 smooth with
//     lenticels (beech, cherry, rowan).
//
// Turn it on for a scene:            "trees": { "trunks": "v2" }   (stylized-terrain.js passes it to the kits)
// Or for any kit build in code:      withTrunks('v2', () => makeUpstateTrees({ … }))
// New species that only exist with it (vegetation/trunk-species.js: olive, kapok, ghost gum, …) are built when a scene
// names them in its suite.trees, or for every kit while the switch is on.
//
// Budget (held, owner 8 Dec: near trees judged on the M4 Air): the base rings, collars and conifer limbs are near-tier
// only (lod 0, a little at lod 1); lod 2 and the far cards are unchanged in cost. tools/trunk-gallery.html counts them.
import * as THREE from '../../../../vendor/three.js';
import { cyl } from '../core/model-builder.js';

let MODE = 0;
/** Build with trunks v2 on ('v2') or off (anything else) for the length of fn(). */
export function withTrunks(mode, fn) { const was = MODE; MODE = mode === 'v2' || mode === 2 || mode === true ? 2 : 0; try { return fn(); } finally { MODE = was; } }
/** Is trunks v2 on for the build in progress? */
export const trunksV2 = () => MODE === 2;

// surface kinds (decorateTreeMaterial): the old ones, and the four bark kinds trunks v2 adds
export const KIND = { bark: 1, cedar: 2, pine: 3, birch: 4, dead: 7, mottled: 9, ringed: 10, ridged: 11, lenticel: 12 };
/** A form's bark kind: the named v2 kind while trunks v2 is on, else the old one (default plain bark). */
export const barkKind = (name, old = 1) => MODE === 2 ? (KIND[name] ?? old) : old;

/**
 * Stem styles: how a kind's trunk meets the ground and how its section runs.
 *   flare   extra radius at ground level (× the base radius), dying away over flareH metres
 *   lobes   root buttresses round the foot (count), lobe their height (× radius), lobeH how far up they run (m),
 *           sharp how narrow each flange is, twist turns of the lobes per metre up (gnarled kinds)
 *   oval    how out of round the section is; bow how far the stem bows from straight (× its length, ends kept)
 *   sink    how far the stem runs on below the ground (m), so it never shows a lip on a slope
 *   bulb    a palm's or bottle tree's swollen foot (× radius over the lowest ~1.2 m)
 */
export const STYLES = {
  // [clean pass, owner 20 Dec: "clean work rather than accuracy … a nice root flare and bend in the trunk"] soft, wide
  // feet with few, round lobes (each carried by three or more sides, so none reads as a wedge), and a bend in the stem
  plain: { flare: .45, flareH: 1, lobes: 4, lobe: .1, lobeH: .8, sharp: 1, oval: .04, bow: .03, sink: .4 },
  oak: { flare: .6, flareH: 1.2, lobes: 4, lobe: .14, lobeH: 1, sharp: 1.2, oval: .05, bow: .035, sink: .45 },
  beech: { flare: .55, flareH: 1.2, lobes: 4, lobe: .12, lobeH: 1.1, sharp: 1, oval: .03, bow: .02, sink: .4 },
  birch: { flare: .22, flareH: .55, lobes: 0, lobe: 0, lobeH: .4, sharp: 1, oval: .03, bow: .04, sink: .3 },
  willow: { flare: .6, flareH: 1.1, lobes: 4, lobe: .14, lobeH: 1.1, sharp: 1, oval: .06, bow: .05, sink: .45 },
  conifer: { flare: .5, flareH: .9, lobes: 0, lobe: 0, lobeH: .7, sharp: 1, oval: .03, bow: .015, sink: .4 },
  cedar: { flare: .75, flareH: 1.4, lobes: 5, lobe: .18, lobeH: 1.5, sharp: 1.4, oval: .04, bow: .01, sink: .5 },
  pine: { flare: .35, flareH: .75, lobes: 0, lobe: 0, lobeH: .5, sharp: 1, oval: .04, bow: .03, sink: .35 },
  palm: { flare: .35, flareH: .5, lobes: 0, lobe: 0, lobeH: 1, sharp: 1, oval: .02, bow: .03, sink: .35, bulb: .28 },
  gum: { flare: .5, flareH: 1.3, lobes: 3, lobe: .12, lobeH: 1.3, sharp: 1, oval: .06, bow: .05, sink: .45 },
  fig: { flare: .9, flareH: 2, lobes: 5, lobe: .3, lobeH: 2.2, sharp: 1.6, oval: .04, bow: .05, sink: .5 },
  kapok: { flare: .7, flareH: 2.4, lobes: 5, lobe: .45, lobeH: 3, sharp: 2, oval: .03, bow: .01, sink: .5 },
  gnarled: { flare: .45, flareH: 1, lobes: 3, lobe: .16, lobeH: 3, sharp: 1, twist: .35, oval: .1, bow: .07, sink: .4 },
  none: { flare: 0, flareH: 1, lobes: 0, lobe: 0, lobeH: 1, sharp: 1, oval: 0, bow: 0, sink: .3 },
};
/** [clean pass] Sides a grounded stem needs near the camera: three or more per lobe (at least ten with lobes), seven without. */
export const sidesFor = (st, seg, lod) => lod ? seg : st.lobes && st.lobe ? Math.max(seg, 10, Math.min(16, st.lobes * 3)) : Math.max(seg, 7);
/** The stem style for an old bark kind (the default when a species names none). */
export const styleOfKind = (kind) => ({ 2: 'cedar', 3: 'pine', 4: 'birch', 7: 'pine', 9: 'gum', 10: 'palm', 11: 'oak', 12: 'beech' })[kind] || 'plain';

// a hash of numbers → 0–1 (the v2 shapes draw from their own inputs, never from a builder's random sequence: with the
// switch off nothing else may change, and with it on every other draw stays where it was)
export function hash01(...n) {
  let h = 2166136261;
  for (const v of n) { h ^= Math.round(v * 1000) | 0; h = Math.imul(h, 16777619); h ^= h >>> 13; }
  return ((h >>> 0) % 100003) / 100003;
}

/** The section multiplier of a style at height y above the ground (m; negative below it) and angle a round the stem. */
export function sectionAt(st, y, a, phase = 0, base = 1, lod = 0) {
  const yy = Math.max(0, y);
  let m = 1 + st.flare * Math.exp(-yy / st.flareH);
  if (st.bulb) m *= 1 + st.bulb * Math.exp(-yy * yy / 1.1);
  if (st.lobes && st.lobe && !lod) {   // (the mid tier: the flare alone — its few sides would make the lobes wedges)
    const l = st.lobe * Math.exp(-yy / st.lobeH), c = Math.max(0, Math.cos(st.lobes * (a + phase + (st.twist || 0) * yy)));
    // (a flange's height in metres grows with the trunk's size only up to a point: a small tree's are small)
    m *= 1 + l * Math.min(1, base * 2.2) * (Math.pow(c, st.sharp) - .25);
  }
  if (st.oval) m *= 1 + st.oval * Math.cos(2 * (a - phase * 1.7));
  return m;
}

/**
 * A tube through pts (parallel-transport frames) with radius radii[i], `seg` sides, each section shaped by
 * shape(i, a) (a multiplier; null: round). Smooth normals. The grown trees' tube with a section of its own.
 */
export function shapedTube(pts, radii, seg, shape = null) {
  const n = pts.length, pos = [], idx = [];
  let T = pts[1].clone().sub(pts[0]).normalize(), N = Math.abs(T.y) < .9 ? new THREE.Vector3(0, 1, 0).cross(T).normalize() : new THREE.Vector3(1, 0, 0).cross(T).normalize();
  // (a near-vertical stem: start the frame from world x, so the lobes' angle is the stem's own, not its lean's)
  if (Math.abs(T.y) > .9) N = new THREE.Vector3(1, 0, 0).addScaledVector(T, -T.x).normalize();
  for (let i = 0; i < n; i++) {
    if (i > 0) {
      const T2 = (i < n - 1 ? pts[i + 1].clone().sub(pts[i - 1]) : pts[i].clone().sub(pts[i - 1])).normalize();
      const ax = T.clone().cross(T2), l = ax.length();
      if (l > 1e-6) N.applyAxisAngle(ax.divideScalar(l), Math.acos(Math.max(-1, Math.min(1, T.dot(T2)))));
      T = T2;
    }
    const B = T.clone().cross(N).normalize();
    for (let k = 0; k < seg; k++) {
      const a = k / seg * Math.PI * 2, r = radii[i] * (shape ? shape(i, a) : 1), c = Math.cos(a) * r, s = Math.sin(a) * r;
      pos.push(pts[i].x + N.x * c + B.x * s, pts[i].y + N.y * c + B.y * s, pts[i].z + N.z * c + B.z * s);
    }
  }
  for (let i = 0; i + 1 < n; i++) for (let k = 0; k < seg; k++) {
    const a = i * seg + k, b = i * seg + (k + 1) % seg, c = a + seg, d = b + seg;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

/**
 * A stem from p to q (r0 at p, r1 at q), `seg` sides, as one smooth tube. Grounded (p at or under the ground, rising):
 * it runs on `sink` below, widens into its flare and buttresses, and may bow (ends kept, so what sits on top stays
 * put). A limb: an optional collar where it leaves its parent. o: { style, bow, crook, collar, lod, rings, phase }.
 */
export function stemGeometry(p, q, r0, r1, seg, o = {}) {
  const st0 = STYLES[o.style || 'plain'] || STYLES.plain, st = r0 < .15 ? { ...st0, lobes: 0, lobe: 0, flare: st0.flare * .6 } : st0, d = q.clone().sub(p), L = d.length(), u = d.clone().divideScalar(L || 1);   // (a thin stem: a soft flare only, at its own sides)
  const grounded = o.grounded ?? (p.y <= .06 && u.y > .6), lod = o.lod || 0;
  const side = Math.abs(u.y) < .9 ? new THREE.Vector3(0, 1, 0).cross(u).normalize() : new THREE.Vector3(1, 0, 0).cross(u).normalize(), side2 = u.clone().cross(side);
  const ha = hash01(p.x, p.y, p.z, q.x, q.y, q.z, r0), phase = o.phase ?? ha * 6.283;
  const bowA = ha * 13.7, bow = (o.bow ?? (grounded ? st.bow : 0)) * L, crook = (o.crook ?? 0) * L;
  const off = (t) => side.clone().multiplyScalar(Math.cos(bowA)).addScaledVector(side2, Math.sin(bowA)).multiplyScalar(bow * Math.sin(Math.PI * t) + crook * Math.sin(2 * Math.PI * t));
  // where the rings stand along the stem (s: 0 at p, L at q): denser at a grounded foot, where the flare turns
  const ss = [];
  if (grounded) {
    const sink = st.sink / Math.max(.3, u.y);
    // (the mid tier and lean builds, o.groundRing false: no ring at the ground itself — the sunk ring carries the flare)
    ss.push(-sink); if (!lod && o.groundRing !== false) ss.push(0);
    if (!lod) for (const f of [.3, .75, 1.6]) if (f * st.flareH < L * .45) ss.push(f * st.flareH / Math.max(.3, u.y));
    if (st.lobe && st.lobeH > 2 && !lod) for (const f of [.45, .75]) if (st.lobeH * f > ss[ss.length - 1] + .5 && st.lobeH * f < L * .6) ss.push(st.lobeH * f);
    ss.sort((a, b) => a - b);
  } else ss.push(0);
  if (!grounded && o.collar) ss.push(Math.min(L * .2, r0 * 1.6));
  const upper = o.rings ?? (lod ? 1 : Math.max(2, Math.min(5, Math.round(L / 3.5))));   // (mid tier: the sink and the ground ring only, +1 ring on the old cylinder)
  const s0 = ss[ss.length - 1];
  for (let k = 1; k <= upper; k++) ss.push(s0 + (L - s0) * k / upper);
  // (a stem that another piece continues, o.overlap: runs on a little inside it, so no crack opens at the joint)
  if (o.overlap) ss.push(L + Math.min(.25, L * .06));
  const pts = [], radii = [], ys = [];
  for (const s of ss) {
    const t = Math.max(0, s / L);
    pts.push(p.clone().addScaledVector(u, s).add(off(Math.min(1, t))));
    let r = (r0 + (r1 - r0) * Math.min(1, t)) * (t > 1 ? .94 : 1);   // (the overlap ring a little thinner: inside the next piece)
    if (!grounded && o.collar && s === 0) r = r0 * 1.32;
    radii.push(r); ys.push(p.y + s * u.y);
  }
  // (the section eases back to round at the top ring: whatever continues the stem there — the next piece of a palm's or
  //  pine's trunk, the crown — meets a round end, with no crack)
  const ease = (i) => { const t = Math.min(1, Math.max(0, ss[i] / L)); return 1 - Math.min(1, Math.max(0, (t - .72) / .28)) ** 2; };
  const shape = grounded && st0 !== STYLES.none ? (i, a) => 1 + (sectionAt(st, ys[i] - Math.max(0, p.y), a, phase, r0, lod) - 1) * (ss[i] < L * .5 ? 1 : ease(i))
    : st.oval ? (i, a) => 1 + st.oval * .6 * Math.cos(2 * (a - phase)) * ease(i) : null;
  const g = shapedTube(pts, radii, grounded && r0 >= .15 ? sidesFor(st, seg, lod) : seg, shape);
  g.userData.stem = { pts, radii };
  return g;
}

/** A trunk standing at the origin, rBot at the ground to rTop at h: cyl() with the switch off, a v2 stem with it on. */
export function trunkGeometry(rTop, rBot, h, seg, style = 'plain', o = {}) {
  if (MODE !== 2 || o.lod === 2) return cyl(rTop, rBot, h, seg);   // (far models keep their cylinder: no cost added out there)
  return stemGeometry(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, h, 0), rBot, rTop, seg, { style, ...o });
}

const UP = new THREE.Vector3(0, 1, 0);
/**
 * A limb from p to q for the forms' own limb(b, p, q, r0, r1, seg, colour) helpers: the old cylinder with the switch
 * off; with it on, a grounded stem (flare, buttress, sink) when it rises from the ground, else the old cylinder with a
 * collar when asked (o.collar). Far models (o.lod 2) keep the cylinder. Returns { geometry, matrix } for Builder.add.
 */
export function limbPiece(p, q, r0, r1, seg, o = {}) {
  const d = q.clone().sub(p), L = d.length();
  if (MODE === 2 && o.lod !== 2) {
    const u = d.clone().divideScalar(L || 1);
    if (o.grounded || (p.y <= .06 && u.y > .6 && o.ground !== false) || o.collar) return { geometry: stemGeometry(p, q, r0, r1, seg, { overlap: true, ...o, bow: o.bow ?? 0 }), matrix: new THREE.Matrix4() };
  }
  return { geometry: cyl(r1, r0, L, seg), matrix: new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.normalize()), new THREE.Vector3(1, 1, 1)) };
}

/**
 * A conifer's own limbs (v2, near tier): a whorl of n thin limbs from the trunk at height y out to reach r, drooping
 * (droop > .3: spruces, hemlocks), level (pines) or rising at the tips (firs). Returns pieces for Builder.add.
 */
export function whorlLimbs(cx, y, cz, rTrunk, reach, droop, n, seed) {
  const out = [];
  for (let k = 0; k < n; k++) {
    const a = k / n * 6.283 + hash01(seed, k, y) * 1.1, l = reach * (.7 + hash01(seed, y, k) * .25);
    const fall = droop > .3 ? -droop * l * .55 : droop < .15 ? l * .12 : -l * .12;
    const p = new THREE.Vector3(cx, y, cz), q = new THREE.Vector3(cx + Math.cos(a) * l, y + fall, cz + Math.sin(a) * l);
    const d = q.clone().sub(p);
    out.push({ geometry: cyl(.015, Math.max(.04, rTrunk * .35), d.length(), 3), matrix: new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.normalize()), new THREE.Vector3(1, 1, 1)) });
  }
  return out;
}

/**
 * Dead lower branches (v2): bare grey twigs below a crown, between y0 and y1, longer low down where they died first,
 * round the stem centreAt(y) → { x, z, r }; blunt: broken-off stubs (a broadleaf's lost limbs) in place of twigs. Pieces for Builder.add (the caller sets the deadwood kind).
 */
export function deadBranches(centreAt, y0, y1, n, reach, seed, blunt = false) {
  const out = [];
  for (let k = 0; k < n; k++) {
    const t = (k + hash01(seed, k)) / n, y = y0 + (y1 - y0) * t, a = k * 2.39996 + hash01(k, seed) * 1.4, l = reach * (.35 + .5 * (1 - t)) * (.7 + hash01(seed, k, 3) * .6);
    const tilt = -.15 + hash01(seed, k, 9) * .5, c = centreAt(y);
    const p = new THREE.Vector3(c.x + Math.cos(a) * c.r * .5, y, c.z + Math.sin(a) * c.r * .5);
    const q = p.clone().add(new THREE.Vector3(Math.cos(a) * l, l * tilt, Math.sin(a) * l)), d = q.clone().sub(p);
    const rb = Math.max(.02, Math.min(blunt ? .09 : .05, c.r * (blunt ? .3 : .25)));   // (blunt: a broken-off limb's stub, short and thick)
    out.push({ geometry: cyl(blunt ? rb * .6 : .008, rb, d.length() * (blunt ? .45 : 1), blunt ? 4 : 3), matrix: new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.normalize()), new THREE.Vector3(1, 1, 1)) });
  }
  return out;
}
/** The centre and radius of a polyline stem at height y (for deadBranches). */
export const stemCentre = (pts, radii) => (y) => {
  let i = 0; while (i < pts.length - 2 && pts[i + 1].y < y) i++;
  const a = pts[i], b = pts[i + 1], t = Math.max(0, Math.min(1, (y - a.y) / Math.max(1e-4, b.y - a.y)));
  return { x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, r: radii[i] + (radii[i + 1] - radii[i]) * t };
};

/**
 * [grow() v2] A grown trunk's foot: the skeleton's points (pts, radii; pts[0] on the ground) given rings below the
 * ground and up through the flare, in new arrays (the caller keeps its own for placing the limbs, so the crown grows
 * where it did). Returns { pts, radii, shape } for shapedTube.
 */
export function stemBase(pts, radii, style, lod, seed) {
  const st = STYLES[style] || STYLES.plain, p0 = pts[0], y0 = p0.y;
  const out = [p0.clone().add(new THREE.Vector3(0, -st.sink, 0))], rr = [radii[0]];
  if (lod) {   // (the mid tier: the foot moved down into the ground, no ring added — the same cost as before)
    const pr = pts.map((q) => q.clone()); pr[0] = out[0];
    return { pts: pr, radii, shape: st === STYLES.none ? null : (i, a) => sectionAt(st, pr[i].y - y0, a, hash01(seed, 3) * 6.283, radii[0], 1) };
  }
  const marks = lod ? [] : [.3, .75, 1.6];
  let j = 1;
  for (const f of [0, ...marks.map((m) => m * st.flareH)]) {
    const y = y0 + f;
    while (j < pts.length && pts[j].y <= y + .05) { out.push(pts[j].clone()); rr.push(radii[j]); j++; }
    if (j >= pts.length) break;
    if (f === 0) { out.push(p0.clone()); rr.push(radii[0]); continue; }
    const a = pts[j - 1], b = pts[j], t = (y - a.y) / Math.max(1e-4, b.y - a.y);
    if (t <= .08 || t >= .92) continue;
    out.push(a.clone().lerp(b, t)); rr.push(radii[j - 1] + (radii[j] - radii[j - 1]) * t);
  }
  for (; j < pts.length; j++) { out.push(pts[j].clone()); rr.push(radii[j]); }
  const phase = hash01(seed, 3) * 6.283, base = radii[0];
  return { pts: out, radii: rr, shape: st === STYLES.none ? null : (i, a) => sectionAt(st, out[i].y - y0, a, phase, base) };
}

/** [grow() v2] A sweep at the foot (a tree that grew up from a slope or out from under a neighbour): every point's
 *  offset, the foot staying on the origin and the stem above it shifted, so the trunk curves near the ground. */
export function sweepOf(seed, H, chance = .45) {
  if (hash01(seed, 21) > chance) return null;
  const amt = (.18 + hash01(seed, 22) * .4) * Math.min(1.4, H / 18), az = hash01(seed, 23) * 6.283, sH = Math.min(3.2, H * .16);
  return (y) => { const f = Math.max(0, 1 - Math.max(0, y) / sH); return new THREE.Vector3(Math.cos(az), 0, Math.sin(az)).multiplyScalar(amt * (f * f - 1)); };
}

/**
 * [clean pass] Wind growth: a grown stem bending away from the prevailing wind — nothing at the foot, the lean building
 * up the trunk (offset ∝ height^1.6), so the crown sits a little downwind of the foot. Returns offset(y) or null.
 */
export function windBend(seed, H, amt = .045) {
  const k = amt * (.5 + hash01(seed, 31)) * H, az = hash01(seed, 32) * 6.283, top = H * .9;
  return (y) => { const t = Math.max(0, Math.min(1.2, y / top)); return new THREE.Vector3(Math.cos(az), 0, Math.sin(az)).multiplyScalar(k * Math.pow(t, 1.6)); };
}

/** A small seeded tilt (radians, up to maxDeg) and its azimuth: a tree's lean. */
export const leanOf = (seed, maxDeg = 3) => [hash01(seed, 7) * maxDeg * Math.PI / 180, hash01(seed, 11) * 6.283];
/** Tilt a built geometry about its foot by [angle, azimuth] (a whole tree leaning). */
export function tiltGeometry(g, [ang, az]) {
  if (!ang) return g;
  const axis = new THREE.Vector3(-Math.sin(az), 0, Math.cos(az));
  g.applyMatrix4(new THREE.Matrix4().makeRotationAxis(axis, ang));
  g.computeBoundingSphere(); g.computeBoundingBox();
  return g;
}
