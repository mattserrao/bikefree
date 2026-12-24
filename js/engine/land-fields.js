// Farmland in a patchwork, for lowland and rolling country [flanders treatment, 24 Dec 2026]: fields with straight edges, each one crop, a grass margin between two, hedges
// along some of the edges. Asked for in ENGINE_ROUTES like the kinds of land-kinds.js:
//   ground: { fields: { amount: 0–1, turn: degrees the grid is turned, long, wide: a field's sides (m), maxSlope, nearM: no field nearer the road than this, mix: [pasture, wheat, ploughed, rape, ridges] shares (the rest is hay),
//                       bells: [[x, z, r], …] circles (the world's own metres: x east, z south of the middle of the route's bounds) where bluebells carpet the ground;
//                       wheatC, soilC, rapeC, hayC, hedgeC } }
//   under: { more: ['fieldcrops'] }      what stands on them near by: young wheat, rapeseed in flower, beet on its ridges, the hedges
// The shader and the plants read the same grid (parcelAt here, parcel() there). A route that asks for neither gets the ground's shader as before, to the letter.
import * as THREE from '../../vendor/three.js';
import { Build, leaf, shrub, tuft, ss } from './plants.js';

const col = (h) => new THREE.Color(h), MIX = [.34, .24, .15, .11, .09];
/** Shares → where each crop's band ends among 0–1        pure */
export const bandsOf = (mix = MIX) => { let s = 0; return mix.slice(0, 5).map((v) => (s += v)); };
export const CROPS = ['pasture', 'wheat', 'ploughed', 'rape', 'ridges', 'hay'];
const cfg = (f) => ({ amount: f.amount ?? 1, a: (f.turn ?? 24) * Math.PI / 180, long: f.long ?? 210, wide: f.wide ?? 118, maxSlope: f.maxSlope ?? .34, nearM: f.nearM ?? 6.4, bands: bandsOf(f.mix) });
/**
 * The field at (x, z): { crop (a place in CROPS), v (0–1, its own number), ed (m to its nearest edge), across (true: that edge is a long side), hedge (0–1: that edge's number) }.
 * plot(i, j): the noise picture's red at a whole texel (under.js)        pure
 */
export function parcelAt(x, z, f, plot) {
  const q = cfg(f), c = Math.cos(q.a), s = Math.sin(q.a), u = c * x + s * z, w = -s * x + c * z, row = Math.floor(w / q.wide), P = (i, j) => plot(i & 511, j & 511), fr = (v) => v - Math.floor(v);
  const uu = u + P(row, 77) * 3 * q.long, colm = Math.floor(uu / q.long), t = P(colm, row), fu = uu / q.long - colm, fw = w / q.wide - row, split = fr(t * 41.7) > .5 ? .38 + .24 * fr(t * 97.3) : 2, half = fu > split ? 1 : 0;
  const v = fr(t * 17.3 + half * .437), lo = half ? split : 0, hi = half || split > 1 ? 1 : split, eu = Math.min(fu - lo, hi - fu) * q.long, ew = Math.min(fw, 1 - fw) * q.wide, across = ew < eu, crop = q.bands.findIndex((b) => v < b);
  const hedge = across ? fr(P(colm + (half ? 311 : 0), row + (fw > .5 ? 1 : 0)) * 23.1) : fr(P(colm + 157 + (fu - lo > hi - fu ? 1 : 0) + (half ? 90 : 0), row) * 23.1);
  return { crop: crop < 0 ? 5 : crop, v, ed: Math.min(eu, ew), across, hedge, u, w, dirU: across ? 0 : fu - lo < hi - fu ? -1 : 1, dirW: across ? (fw < .5 ? -1 : 1) : 0, c, s };
}
const HEDGED = .40;      // (this share of the edges has a hedge)

export const fieldUniforms = (p) => (p.fields ? (() => { const f = p.fields, q = cfg(f), b = q.bands; return { uBell: { value: Array.from({ length: 12 }, (_, i) => new THREE.Vector3(...([...(f.bells || []), ...(f.clear || [])][i] || [0, 0, 0]))) }, uFieldA: { value: new THREE.Vector4(q.amount, Math.cos(q.a), Math.sin(q.a), q.maxSlope) }, uFieldB: { value: new THREE.Vector4(q.long, q.wide, q.nearM, b[4]) }, uFieldC: { value: new THREE.Vector4(b[0], b[1], b[2], b[3]) },
  cWheat: { value: col(f.wheatC || '#4f7a34') }, cPlough: { value: col(f.soilC || '#6a5340') }, cRape: { value: col(f.rapeC || '#d8c02c') }, cHay: { value: col(f.hayC || '#a59a5c') }, cHedge: { value: col(f.hedgeC || '#31481f') } }; })() : {});

export const FIELD_PARS = /* glsl */`uniform vec4 uFieldA, uFieldB, uFieldC; uniform vec3 uBell[12]; uniform vec3 cWheat, cPlough, cRape, cHay, cHedge;
  float fplot(float i, float j){ return texelFetch(uNoise, ivec2(int(i), int(j)) & 511, 0).r; }
  /** the field here: x its number, y metres to its edge, z that edge's number, w whether the edge is a long side; uw: metres along and across */
  vec4 parcel(vec2 p, out vec2 uw){ uw = vec2(uFieldA.y * p.x + uFieldA.z * p.y, -uFieldA.z * p.x + uFieldA.y * p.y); float row = floor(uw.y / uFieldB.y), uu = uw.x + fplot(row, 77.) * 3. * uFieldB.x, cl = floor(uu / uFieldB.x), t = fplot(cl, row), fu = uu / uFieldB.x - cl, fw = uw.y / uFieldB.y - row, split = fract(t * 41.7) > .5 ? .38 + .24 * fract(t * 97.3) : 2., half_ = step(split, fu);
    float lo = half_ * min(split, 1.), hi = half_ > .5 || split > 1. ? 1. : split, eu = min(fu - lo, hi - fu) * uFieldB.x, ew = min(fw, 1. - fw) * uFieldB.y, al = step(ew, eu);
    return vec4(fract(t * 17.3 + half_ * .437), min(eu, ew), al > .5 ? fract(fplot(cl + half_ * 311., row + step(.5, fw)) * 23.1) : fract(fplot(cl + 157. + step(hi - fu, fu - lo) + half_ * 90., row) * 23.1), al); }`;
/** Goes in the ground's surface before its rock (ground.js), with p, far, road, sl, nz, nm, nb, built, wood as there. */
export const FIELD_GLSL = /* glsl */`
      { float bw = 0.; for (int i = 0; i < 12; i++) if (uBell[i].z > 0.) bw = max(bw, smoothstep(1., .8, distance(p, uBell[i].xy) / uBell[i].z)); float fk = uFieldA.x * (1. - bw) * (1. - built) * (1. - smoothstep(.24, .30, wood)) * smoothstep(uFieldA.w + .10, uFieldA.w, sl) * smoothstep(uFieldB.z, uFieldB.z + 1.1, road + (nz.r - .5) * .9) * smoothstep(1., .8, wet) * (1. - smoothstep(4200., 7000., far)); if (fk > .01) {
        vec2 uw; vec4 F_ = parcel(p, uw); float v = F_.x, px = max(fwidth(uw.y), fwidth(uw.x)), edg = F_.y + (nz.b - .5) * .7, own = fract(v * 53.7), in_ = smoothstep(.7, 1.3 + px, edg), near = 1. - smoothstep(.10, .34, px); vec2 wd = vec2(-uFieldA.z, uFieldA.y);
        float fine = texture2D(uNoise, p / 5.3).g, tone = .86 + .30 * own; Surf q = s;
        if (v < uFieldC.x) { q.a *= mix(.84, 1.16, own); q.a = mix(q.a, q.a * vec3(1.18, 1.06, .72), smoothstep(.5, .7, fract(v * 91.)) * .5); }
        else if (v < uFieldC.y) { float r_ = abs(fract(uw.y / .26) - .5) * 2., tram = 1. - smoothstep(.20, .42 + px, min(abs(mod(uw.y, 15.) - 6.6), abs(mod(uw.y, 15.) - 8.4))); q = tint(flatS(p, 1.2, 2.), 2., mix(cWheat, cWheat * vec3(1.35, 1.22, .72), nm.g) * tone * (.80 + .36 * fine), .35); q.a *= mix(1., .74 + .34 * r_, near); q = mixS(q, tint(flatS(p, 1.6, 7.), 7., cPlough * .85, .5), tram * .75 * (1. - smoothstep(.5, 1.6, px))); }
        else if (v < uFieldC.z) { float fr_ = fract(uw.y / .86), r_ = abs(fr_ - .5) * 2.; q = tint(flatS(p, 1.5, 7.), 7., mix(cPlough, cPlough * vec3(1.22, 1.13, 1.02), nm.b) * (.80 + .40 * nz.r), .5); q.a *= mix(1., .62 + .56 * r_, near * .9); q.n = normalize(vec3(q.n.xy + wd * sign(fr_ - .5) * -.55 * near, 1.)); q.o *= mix(1., .6 + .4 * r_, near); float pass_ = floor(uw.y / 17.2); q.a *= .95 + .10 * hash12(vec2(pass_, floor(v * 512.))); }
        else if (v < uFieldC.w) { q = tint(flatS(p, 1.1, 2.), 2., mix(cWheat * .62, cRape, mix(.10, 1., smoothstep(34., 62., far)) * smoothstep(.24, .46, fine * .5 + nz.g * .3 + .22)) * (.86 + .24 * nm.r), .3); float tram = 1. - smoothstep(.22, .46 + px, min(abs(mod(uw.y, 24.) - 11.), abs(mod(uw.y, 24.) - 13.))); q.a *= 1. - .55 * tram * (1. - smoothstep(.5, 1.6, px)); }
        else if (v < uFieldB.w) { float fr_ = fract(uw.y / .75), r_ = 1. - abs(fr_ - .5) * 2.; Surf e_ = tint(flatS(p, 1.4, 7.), 7., cPlough * vec3(1.08, 1.04, 1.) * (.78 + .4 * nz.r), .5); float leaf_ = smoothstep(.62, .80, r_) * smoothstep(.34, .5, texture2D(uNoise, vec2(uw.x / 9., floor(uw.y / .75) * .37)).b); q = e_; q.a = mix(q.a, cWheat * 1.1, mix(.42, leaf_, near)); q.a *= mix(1., .60 + .5 * r_, near); q.n = normalize(vec3(q.n.xy + wd * (fr_ < .5 ? -.7 : .7) * near, 1.)); }
        else { float sw = abs(fract(uw.y / 6.4) - .5) * 2.; q = tint(flatS(p, 1.7, 2.), 2., mix(cHay, cTurf * 1.15, .30 + .3 * nm.g) * tone * (.86 + .24 * fine), .45); q.a *= mix(.90, 1.08, smoothstep(.45, .55, sw)); }
        s = mixS(s, q, fk * in_); float hg = step(F_.z, ${HEDGED.toFixed(2)}) * (1. - smoothstep(.9, 1.7 + px, F_.y)); s.a = mix(s.a, cHedge * (.7 + .5 * fine), hg * fk * smoothstep(90., 150., far) * .9); } }`;

/** What stands in a field, for under.js: which crop is at c, how far in; and the grass that must not grow there. c.crop, c.ok, c.turf, c.wild changed. */
/** 0–1: how far in the bluebells' wood or another place kept clear (x, z) lies: nothing is sown there        pure */
export const bellAt = (x, z, f) => { let k = 0; for (const [bx, bz, br] of [...(f.bells || []), ...(f.clear || [])]) k = Math.max(k, ss(1, .8, Math.hypot(x - bx, z - bz) / br)); return k; };
export function readField(c, f, plot) {
  const q = parcelAt(c.x, c.z, f, plot), k = (f.amount ?? 1) * (1 - bellAt(c.x, c.z, f)) * (1 - c.built) * (1 - ss(.24, .30, c.wood)) * ss((f.maxSlope ?? .34) + .10, f.maxSlope ?? .34, c.sl) * ss(f.nearM ?? 6.4, (f.nearM ?? 6.4) + 1.1, c.road) * ss(1, .8, c.wet) * (c.hard ? 0 : 1); c.field = q; c.fk = k * ss(.7, 1.3, q.ed); c.fe = k;
  if (c.fk > .02) { const g = [1, 0, 0, 0, 0, .8][q.crop], o = 1 - c.fk * (1 - g); c.turf *= o; c.wild *= 1 - c.fk; c.crop = Math.max(c.crop, c.fk); } return c;
}

const rapeseed = (r, heads, stems) => { const B = new Build(), UP = new THREE.Vector3(0, 1, 0); for (let k = 0; k < stems; k++) { const a = k * 2.39996 + r(), d = .30 * Math.sqrt((k + .5) / stems), h = .74 + .34 * r(), o = new THREE.Vector3(Math.cos(a) * d, 0, Math.sin(a) * d), c = r(), n = new THREE.Vector3(Math.cos(a) * .5, .8, Math.sin(a) * .5).normalize();
  for (let j = 0; j < 3; j++) { const b = j * 2.1 + a, dir = new THREE.Vector3(Math.cos(b), .5, Math.sin(b)).normalize(); leaf(B, o.clone().setY(h * (.16 + .2 * j)), dir, new THREE.Vector3(-Math.sin(b), 0, Math.cos(b)), .24, .045, .5, c, n); }
  for (let j = 0; j < heads; j++) { const b = j * 2.39996 + a, y = h * (.72 + .28 * j / heads), dir = new THREE.Vector3(Math.cos(b), .30, Math.sin(b)).normalize(); leaf(B, o.clone().setY(y), dir, new THREE.Vector3(-Math.sin(b), 0, Math.cos(b)), .125, .048, 2, c, new THREE.Vector3(dir.x * .45, .85, dir.z * .45).normalize()); } } return B; };
const bluebell = (r, n) => { const B = new Build(), UP = new THREE.Vector3(0, 1, 0); for (let k = 0; k < n; k++) { const a = k * 2.39996 + r(), d = .24 * Math.sqrt((k + .5) / n), h = .26 + .12 * r(), o = new THREE.Vector3(Math.cos(a) * d, 0, Math.sin(a) * d), f = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), c = r(); for (let j = 0; j < 2; j++) { const b = a + 2 + j * 2.2, q = new THREE.Vector3(Math.cos(b), .9, Math.sin(b)).normalize(); leaf(B, o, q, new THREE.Vector3(-Math.sin(b), 0, Math.cos(b)), .20, .012, .5, c, UP); }
  for (let j = 0; j < 5; j++) { const t = .5 + .5 * j / 4, p = o.clone().addScaledVector(f, .07 * t * t).setY(h * t), b = a + (j - 2) * .8, q = new THREE.Vector3(Math.cos(b), -.25, Math.sin(b)).normalize(); leaf(B, p, q, new THREE.Vector3(-Math.sin(b), 0, Math.cos(b)), .058, .021, 2, c, new THREE.Vector3(q.x * .4, .85, q.z * .4).normalize()); } } return B; };
const beet = (r, n) => { const B = new Build(); for (let k = 0; k < n; k++) { const a = k * 2.39996 + r() * .5, e = .5 + .5 * r(), dir = new THREE.Vector3(Math.cos(a), e, Math.sin(a)).normalize(); leaf(B, new THREE.Vector3(dir.x * .03, .02, dir.z * .03), dir, new THREE.Vector3(-Math.sin(a), 0, Math.cos(a)), .22 + .08 * r(), .055, .4 + .6 * r(), r(), new THREE.Vector3(dir.x * .3, 1, dir.z * .3).normalize()); } return B; };
/** moves a plant into its row (m apart), across the field        pure */
const toRow = (c, m, land) => { const q = c.field, w = (Math.floor(q.w / m) + .5) * m - q.w; c.x += -q.s * w; c.z += q.c * w; c.h = land.linAt(c.x, c.z); };
export const MORE_FIELDS = {
  fieldcrops: (x, r) => {
    const f = x.place.fields; if (!f) return []; const W = x.C(f.wheatC || '#4f7a34'), R = x.C(f.rapeC || '#d8c02c'), H = x.C(f.hedgeC || '#31481f');
    return [
      { name: 'fc1', title: 'Engine young wheat near', build: tuft(11, 2, .13, .020, r), far: { build: tuft(11, 1, .13, .024, r), from: 12 }, count: 17000, span: 60, seed: 61, wind: .40, where: (c) => { x.read(c); if (c.field?.crop !== 1) return 0; const k = c.fk; toRow(c, .26, x.land); c.s = .34 + .10 * c.r; return k; }, surface: `alb = mix(${W} * .5, ${W} * vec3(1.65, 1.6, 1.05), smoothstep(0., .9, vT.x)) * (.78 + .44 * vI.y); nW = normalize(mix(nW, vec3(0., 1., 0.), .55)); rough = .6; ao = mix(.4, 1., smoothstep(0., .7, vT.x)); thru = alb * vec3(1.1, 1.2, .5) * ao * .6; bfGloss = .3;` },
      { name: 'fc2', title: 'Engine rapeseed', build: rapeseed(r, 11, 5), far: { build: rapeseed(r, 6, 3), from: 24 }, count: 15000, span: 110, seed: 62, wind: .12, where: (c) => { x.read(c); if (c.field?.crop !== 3) return 0; c.s = .86 + .30 * c.r; return c.fk; }, surface: `alb = vT.x > 1.5 ? ${R} * (.86 + .5 * vT.z) : mix(${W} * .7, ${W} * 1.3, vT.x); nW = normalize(mix(nW, vec3(0., 1., 0.), .55)); rough = .75; ao = vT.x > 1.5 ? 1. : .35 + .5 * vT.x; thru = alb * (vT.x > 1.5 ? .28 : .4); bfGloss = .12;` },
      { name: 'fc3', title: 'Engine beet', build: beet(r, 9), far: { build: beet(r, 5), from: 18 }, count: 11000, span: 70, seed: 63, wind: .04, where: (c) => { x.read(c); if (c.field?.crop !== 4) return 0; const k = c.fk; toRow(c, .75, x.land); c.s = .8 + .4 * c.r; return k * .9; }, surface: `alb = mix(${W} * .7, ${W} * vec3(1.5, 1.6, 1.1), vT.x * .7 + vT.z * .3); rough = .45; ao = .4 + .6 * vT.x; thru = alb * .5 * vT.x; bfGloss = .4;` },
      ...(f.bells ? [{ name: 'fc5', title: 'Engine bluebells', build: bluebell(r, 7), far: { build: bluebell(r, 3), from: 16 }, count: 34000, span: 84, seed: 65, wind: .08, where: (c) => { x.read(c); if (c.fk > .08) return 0; let k = 0; for (const [bx, bz, br] of f.bells) k = Math.max(k, 1 - Math.hypot(c.x - bx, c.z - bz) / br); c.s = 1.15 + .5 * c.r; return ss(0, .25, k) * ss(4.9, 6.2, c.road) * (c.hard ? 0 : 1) * (1 - c.built) * ss(.12, .32, c.nz[1] * .6 + c.nz[3] * .4 + .08); }, surface: `alb = vT.x > 1.5 ? mix(vec3(.13, .11, .56), vec3(.26, .20, .78), vT.z) : mix(cTurf, vec3(.05, .10, .03), .5); nW = normalize(mix(nW, vec3(0., 1., 0.), .55)); rough = .8; ao = vT.x > 1.5 ? 1. : .6; thru = alb * .35; bfGloss = .12;`, uniforms: x.uni, pars: x.pars }] : []),
      { name: 'fc4', title: 'Engine hedges', shadow: true, thinShade: .5, build: shrub(r, 120), far: { build: shrub(r, 64, 1.45), from: 46 }, count: 6400, span: 300, seed: 64, wind: .03, where: (c) => { x.read(c); const q = c.field; if (!q || q.hedge > HEDGED || q.ed > 13 || c.fe < .5) return 0; const u = q.dirU * q.ed, w = q.dirW * q.ed; c.x += q.c * u - q.s * w; c.z += q.s * u + q.c * w; const d = x.land.roadDist(c.x, c.z); if (d < (f.nearM ?? 6.4) + 1.5) return 0; c.h = x.land.linAt(c.x, c.z); c.s = 1.7 + .5 * c.r; c.gx = c.gz = 0; return 1; }, surface: `alb = mix(${H} * .8, ${H} * vec3(2.1, 2.0, 1.25), clamp(vI.y * .55 + vT.z * .5, 0., 1.)) * (.42 + .72 * vT.x); rough = .5; ao = .25 + .75 * vT.x; thru = alb * vec3(1.1, 1.2, .5) * vT.x * .6; bfGloss = .3;` }];
  },
};
