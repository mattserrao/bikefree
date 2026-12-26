// Two more kinds of land (new regions 2, 22 Dec 2026), asked for in ENGINE_ROUTES like those of land-kinds.js:
//   ground: { strata: { amount, colors: [grey, ochre, brown, pale], bedM, dip: [x, z], scree } }   Jebel Jais: limestone in level beds, clean bands at every distance; scree: the loose ground between them in a colour of its own (Chicamocha: red), else the rock's grey
//   ground: { tundra: { amount, poly: [x, z, r] } }                                         Denali: autumn's crimson, orange and gold in patches; poly: coloured volcanic slopes round a place (m from the start)
//   under: { more: ['tundra'] }                                                             the dwarf birch, willow and blueberry that grow there, on the same patches
// A route that asks for neither gets the ground's shader as before, to the letter.
import * as THREE from '../../vendor/three.js';
import { Build, leaf, shrub, ss } from './plants.js';
import { fieldUniforms, FIELD_PARS, FIELD_GLSL, softPlough, fieldsPast, MORE_FIELDS } from './land-fields.js';

const col = (h) => new THREE.Color(h);
export const w2cUniforms = (p) => ({
  ...fieldUniforms(p),
  ...(p.strata ? { uStrata: { value: new THREE.Vector4(p.strata.amount ?? 1, p.strata.bedM ?? 26, ...(p.strata.dip || [.03, -.045])) }, ...(p.strata.scree ? { cBedScree: { value: col(p.strata.scree) } } : {}), cBed: { value: (p.strata.colors || ['#8f8b84', '#a58a66', '#7a685a', '#b9ab95']).map(col) } } : {}),
  ...(p.tundra ? { uTundra: { value: p.tundra.amount ?? 1 }, uPoly: { value: new THREE.Vector3(...(p.tundra.poly || [0, 0, 0])) } } : {}),
});

const STRATA_PARS = /* glsl */`uniform vec4 uStrata; uniform vec3 cBed[4];
  /** Height among the beds: the dip, a slow swell, and beds of uneven thickness. */
  float bedH(vec3 w){ float y = w.y + dot(w.xz, uStrata.zw) + (textureLod(uNoise, w.xz / 2900., 5.5).r - .5) * 60., q = y / uStrata.y; return y + uStrata.y * (.34 * sin(q * .83 + 1.) + .16 * sin(q * 2.27)); }
  float bed1(float y, float m, float seed, float px){ float q = y / m + seed, i = floor(q), f = q - i; return mix(mix(hash12(vec2(i, seed)), hash12(vec2(i + 1., seed)), smoothstep(.93 - px / m, 1., f)), .5, smoothstep(.35, .9, px / m)); }
  /** The shaded undercut at a bed's foot. */
  float joint(float y, float m, float seed, float px, float wide){ float f = fract(y / m + seed), w = wide + px / m; return (1. - smoothstep(w * .4, w, f)) * (1. - smoothstep(.25, .6, px / m)); }`;
const STRATA_LATE = /* glsl */`
      { float y = bedH(vW), px = max(fwidth(y), .002), B = uStrata.y, open_ = (1. - built) * smoothstep(4.6, 6.5, road), apron = smoothstep(.46, .60, texture2D(uNoise, p / 143.).a * .6 + nm.r * .4), k = uStrata.x * smoothstep(.25 + apron * .34, .44 + apron * .38, slm + (nz.r - .5) * .22) * open_;
        if (open_ > .01) s.a = mix(s.a, vec3(dot(s.a, vec3(.36, .36, .28))) * vec3(1.10, 1.0, .87), .62 * open_ * smoothstep(.10, .34, slm));   // (scree: the rock's own grey)
        if (k > .01) {
        float a = bed1(y, B * 2.6, 3.7, px), b = bed1(y, B, 11.3, px), c = bed1(y, B * .23, 5.1, px), d = bed1(y, B * .055, 8.9, px), steep = smoothstep(.48, .90, slm), near = 1. - smoothstep(160., 520., far);
        vec3 bc = a < .5 ? mix(cBed[0], cBed[1], smoothstep(.30, .40, a)) : mix(cBed[2], cBed[3], smoothstep(.66, .76, a)); bc = mix(bc, b < .40 ? cBed[2] : b < .78 ? cBed[0] : cBed[3], .45);
        float lum = .62 * (.74 + .52 * b) * mix(1., .72 + .56 * c, steep) * mix(1., .84 + .32 * d, steep * near);
        float u = abs(nW.x) > abs(nW.z) ? p.y : p.x, row = floor(y / (B * .46) + 5.1), wv = 4.5 + 6. * hash12(vec2(row, 2.)), q = u / wv + hash12(vec2(row, 7.)) * 9. + (nz.g - .5) * .12, fu2 = abs(fract(q) - .5), pu = max(fwidth(u), .002) / wv, vj = smoothstep(.5 - .035 - pu, .5, fu2) * (1. - smoothstep(.12, .4, pu)) * step(.42, hash12(vec2(floor(q + .5), row))) * steep, block = hash12(vec2(floor(q), row));
        float jn = max(joint(y, B, 11.3, px, .10) * .58, max(joint(y, B * .23, 5.1, px, .13) * .46 * mix(.6, 1., near), joint(y, B * .055, 8.9, px, .16) * .34 * near) * steep) * mix(.35, 1., steep);
        float g = dot(s.a, vec3(.333)) / max(dot(mix(cRock, cRock2, .5), vec3(.333)), .01); s.a = mix(s.a, bc * lum * mix(1., clamp(g, .5, 1.6), mix(.55, .85, smoothstep(30., 200., far))) * (1. - jn) * (1. - .30 * vj) * mix(1., .92 + .16 * block, steep * near), k); s.o *= 1. - .35 * max(jn, vj) * k; n = normalize(mix(n, nW, .5 * k * (1. - smoothstep(60., 260., far)))); } }`;

const TUNDRA_PARS = /* glsl */`uniform float uTundra; uniform vec3 uPoly;
  /** Autumn on the open ground, by the same noise the plants are set down with (land-w2c.js tundraAt). */
  vec3 fall(vec2 p, vec4 nm, vec4 nz, vec4 nb, float wet){ float big = texture2D(uNoise, vec2(p.x * .8 + p.y * .6, p.y * .8 - p.x * .6) / 890.).g - .5, fr_ = texture2D(uNoise, p / 19.).g - .5, r = nm.a * .6 + texture2D(uNoise, p / 97.).r * .4 + fr_ * .10 + (nz.r - .5) * .06 + big * .34, g = nm.r * .6 + texture2D(uNoise, p / 83. + .3).a * .4 + wet * .10 - fr_ * .10 + (nz.g - .5) * .06 - big * .26, o = nb.r * .5 + nz.a * .5; vec3 c = mix(vec3(.128, .112, .040), vec3(.250, .135, .042), smoothstep(.36, .64, o)); c = mix(c, mix(vec3(.275, .040, .026), vec3(.330, .098, .028), smoothstep(.40, .66, o)), smoothstep(.490, .600, r)); c = mix(c, vec3(.385, .250, .050), smoothstep(.54, .645, g) * .96); return c; }`;
const TUNDRA_OPEN = /* glsl */`
      { float hi = smoothstep(uSnow.x, uSnow.x - 260., h + (nm.a - .5) * 200.), k = uTundra * (1. - built) * (1. - crop) * hi * smoothstep(4.7, 6.8, road + (nz.r - .5) * 2.) * smoothstep(1.1, .7, sl) * (1. - .45 * smoothstep(.3, .7, wood)) * (1. - .75 * mix(.3, 1., kw) * smoothstep(.45, .8, bareR + (nz.a - .5) * .4)); if (k > .01) { vec3 c = fall(p, nm, nz, nb, wet); float tex = dot(t.a, vec3(.333)) / max(dot(mix(cTurf, cDry, .5), vec3(.333)), .01), fine = texture2D(uNoise, p / 7.7).g; s.a = mix(s.a, c * clamp(tex, .55, 1.6) * (.72 + .56 * fine), k * (.62 + .38 * smoothstep(.35, .55, texture2D(uNoise, p / 17.).r + smoothstep(120., 500., far) * .3))); s.r = mix(s.r, .92, k); } }`;
const TUNDRA_LATE = /* glsl */`
      if (uPoly.z > 0.) { float q = distance(p + (nm.rg - .5) * 700., uPoly.xy) / uPoly.z, bare_ = slm + bareR * .3 + (nz.r - .5) * .34 + (texture2D(uNoise, p / 23.).g - .5) * .22 - (nm.a - .5) * .5, k = smoothstep(1.05, .75, q) * smoothstep(.36, .78, bare_) * smoothstep(4.6, 6.5, road); if (k > .01) {   // (the volcanic slopes of Polychrome)
        // [denali treatment, 24 Dec 2026] no more bands with an edge: a few colours that lie over one another as loose stone does, each run out down the slope by the rain, so that one fades into the next over tens of metres
        float wash = texture2D(uNoise, vec2(p.x * .8 + p.y * .6, h * .45) / 118.).g * .6 + texture2D(uNoise, vec2(p.y * .8 - p.x * .6, h * .5) / 43.).r * .4; vec2 wq = p + (nm.ga - .5) * 110.;
        float ha = h / 74. + (wash - .5) * .8, c1 = texture2D(uNoise, wq / 610. + vec2(0., ha * .16)).r, c2 = texture2D(uNoise, wq / 390. + .37 + vec2(ha * .13, 0.)).g, c3 = texture2D(uNoise, wq / 270. + .71).g; float grit = (nz.g - .5) * .05 + (texture2D(uNoise, p / 5.3).r - .5) * .10 * (1. - smoothstep(60., 260., far)); c1 = c1 * .86 + wash * .14 + grit; c2 = c2 * .86 + wash * .14 - grit; c3 = c3 * .86 + wash * .14 + grit;
        vec3 rust = vec3(.285, .092, .046), och = vec3(.350, .200, .066), cream = vec3(.400, .325, .225), pur = vec3(.190, .138, .146), gry = vec3(.215, .200, .186);
        vec3 c = mix(gry, och, smoothstep(.38, .58, c1)); c = mix(c, rust, smoothstep(.45, .59, c2) * .95); c = mix(c, pur, smoothstep(.49, .61, c3) * .88); c = mix(c, cream, smoothstep(.55, .66, c1 * .55 + (1. - c3) * .45) * .6);
        c *= .84 + .34 * smoothstep(.30, .66, wash); float l = dot(s.a, vec3(.333)) / .13; s.a = mix(s.a, c * clamp(l, .55, 1.4), k * .90); } }`;

/** What makeGround adds for these uniforms: its key, declarations, what goes in before the rock and what after it. All empty for every other route. */
export const w2cGround = (U) => ({ key: `${U.uStrata ? '-strata' : ''}${U.cBedScree ? '-scree' : ''}${U.uTundra ? '-tundra' : ''}${U.uFieldA ? '-fields' : ''}${U.uFieldPast ? `-past${U.uFieldPast.value}` : ''}${U.uClods ? '-clods' : ''}`, pars: `${U.uStrata ? STRATA_PARS : ''}${U.cBedScree ? 'uniform vec3 cBedScree;' : ''}${U.uTundra ? TUNDRA_PARS : ''}${U.uFieldA ? FIELD_PARS : ''}`, open: `${U.uTundra ? TUNDRA_OPEN : ''}${U.uFieldA ? fieldsPast(U.uClods ? softPlough(U.uClods.value) : FIELD_GLSL, U.uFieldPast?.value) : ''}`, late: `${U.uStrata ? (U.cBedScree ? STRATA_LATE.replace('vec3(1.10, 1.0, .87)', 'cBedScree / max(dot(cBedScree, vec3(.36, .36, .28)), .02)') : STRATA_LATE) : ''}${U.uTundra ? TUNDRA_LATE : ''}` });

/** The same patches as the shader's fall(): [crimson, gold], 0–1. */
const n1 = [0, 0, 0, 0], n2 = [0, 0, 0, 0], n3 = [0, 0, 0, 0];
function tundraAt(c, x) { x.noise211(c); x.noise(c.x / 97, c.z / 97, n1); x.noise(c.x / 83 + .3, c.z / 83 + .3, n2); x.noise((c.x * .8 + c.z * .6) / 890, (c.z * .8 - c.x * .6) / 890, n3); const big = n3[1] - .5, gold = ss(.55, .635, x.nm[0] * .6 + n2[3] * .4 + c.wet * .10 - big * .26); return [ss(.505, .59, x.nm[3] * .6 + n1[0] * .4 + big * .34) * (1 - gold), gold]; }
/** A willow: many stems from one foot, bending out, narrow leaves up them, no round crown. */
function willow(r, stems = 19, per = 15, big = 1) { const B = new Build(), UP = new THREE.Vector3(0, 1, 0); for (let k = 0; k < stems; k++) { const a = k * 2.39996 + r() * .6, h = .55 + .55 * r(), out = .06 + .40 * r() * r() + .10 * (k % 3), f = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), at = (t) => f.clone().multiplyScalar(out * t ** 1.4).setY(h * t * (1 - .12 * t)); const c = r(); leaf(B, at(0), at(1).normalize(), new THREE.Vector3(-f.z, 0, f.x), at(1).length(), .010 * big, .15, c, f.clone().lerp(UP, .5).normalize());
  for (let j = 0; j < per; j++) { const t = .10 + .90 * (j + r()) / per, b = j * 2.4 + a, d = new THREE.Vector3(Math.cos(b), .35, Math.sin(b)).normalize(); leaf(B, at(t), d, new THREE.Vector3(-Math.sin(b), 0, Math.cos(b)), (.15 + .08 * r()) * big, (.030 + .014 * r()) * big, .50 + .50 * t, r(), d.clone().lerp(UP, .4).normalize()); } } return B; }
const LEAF = (a, b) => `float t = vI.y; alb = mix(${a}, ${b}, clamp(t * .75 + (vT.z - .5) * .7, 0., 1.)) * (.40 + .80 * vT.x); rough = .6; ao = .28 + .72 * vT.x; thru = alb * .6 * vT.x; bfGloss = .22;`;
export const MORE_W2C = {
  ...MORE_FIELDS,
  tundra: (x, r) => {
    const open = (c) => (c.hard ? 0 : 1) * c.wild * (1 - c.crop) * (1 - c.wood * .35), far = () => ({ build: shrub(r, 44, 1.6), from: 30 });
    return [
      { name: 'tn1', title: 'Engine dwarf birch', build: shrub(r, 96), far: far(), count: 15000, span: 210, seed: 51, wind: .05, where: (c) => { x.read(c); c.s = (.34 + .62 * c.r * c.r) * (.6 + .4 * ss(6, 13, c.road)); return ss(5.6, 7.2, c.road) * open(c) * tundraAt(c, x)[0] * .95; }, surface: LEAF('vec3(.260, .030, .020)', 'vec3(.430, .115, .028)') },
      { name: 'tn2', title: 'Engine golden willow', build: willow(r), far: { build: willow(r, 10, 9, 1.75), from: 32 }, count: 9000, span: 250, seed: 52, wind: .09, where: (c) => { x.read(c); c.s = (.80 + 1.7 * c.r * c.r) * (.55 + .45 * ss(7, 18, c.road)); return ss(5.8, 9, c.road) * open(c) * tundraAt(c, x)[1]; }, surface: LEAF('vec3(.360, .215, .028)', 'vec3(.600, .430, .075)') },
      { name: 'tn3', title: 'Engine blueberry', build: shrub(r, 60), far: { build: shrub(r, 26, 1.7), from: 18 }, count: 13000, span: 90, seed: 53, wind: .02, where: (c) => { x.read(c); c.s = .17 + .20 * c.r; const [a, g] = tundraAt(c, x); return ss(5.4, 6.6, c.road) * open(c) * (.35 + .65 * a) * (1 - g * .7); }, surface: LEAF('vec3(.230, .036, .024)', 'vec3(.390, .165, .035)') }];
  },
};
