// Two more kinds of land (new regions 2, 22 Dec 2026), asked for in ENGINE_ROUTES like those of land-kinds.js:
//   ground: { strata: { amount, colors: [grey, ochre, brown, pale], bedM, dip: [x, z] } }   Jebel Jais: limestone in level beds, clean bands at every distance
//   ground: { tundra: { amount, poly: [x, z, r] } }                                         Denali: autumn's crimson, orange and gold in patches; poly: coloured volcanic slopes round a place (m from the start)
//   under: { more: ['tundra'] }                                                             the dwarf birch, willow and blueberry that grow there, on the same patches
// A route that asks for neither gets the ground's shader as before, to the letter.
import * as THREE from '../../vendor/three.js';
import { shrub, ss } from './plants.js';

const col = (h) => new THREE.Color(h);
export const w2cUniforms = (p) => ({
  ...(p.strata ? { uStrata: { value: new THREE.Vector4(p.strata.amount ?? 1, p.strata.bedM ?? 26, ...(p.strata.dip || [.03, -.045])) }, cBed: { value: (p.strata.colors || ['#8f8b84', '#a58a66', '#7a685a', '#b9ab95']).map(col) } } : {}),
  ...(p.tundra ? { uTundra: { value: p.tundra.amount ?? 1 }, uPoly: { value: new THREE.Vector3(...(p.tundra.poly || [0, 0, 0])) } } : {}),
});

const STRATA_PARS = /* glsl */`uniform vec4 uStrata; uniform vec3 cBed[4];
  /** One set of beds m thick: its colour (weights of the four), how light, and the dark line under each bed, all kept clean by the size of a pixel. */
  float bedH(vec3 w){ return w.y + dot(w.xz, uStrata.zw) + (textureLod(uNoise, w.xz / 2300., 3.).r - .5) * 46. + (textureLod(uNoise, w.xz / 420., 2.).g - .5) * 7.; }
  vec2 beds(float y, float m, float seed, float px){ float q = y / m + seed, i = floor(q), f = q - i, a = clamp(px / m, .002, .5); float h0 = hash12(vec2(i, seed)), h1 = hash12(vec2(i + 1., seed)); float v = mix(h0, h1, smoothstep(1. - a * 1.5 - .03, 1., f)); return vec2(mix(v, .5, smoothstep(.35, .9, px / m)), 0.); }
  float joint(float y, float m, float seed, float px){ float q = y / m + seed, f = fract(q), w = .10 + px / m; return (1. - smoothstep(0., w, min(f, 1. - f))) * (1. - smoothstep(.18, .5, px / m)); }`;
const STRATA_LATE = /* glsl */`
      { float y = bedH(vW), px = max(fwidth(y), .002), k = uStrata.x * smoothstep(.20, .52, slm + (nz.r - .5) * .16) * (1. - built) * smoothstep(4.6, 6.5, road); if (k > .01) {
        float B = uStrata.y, a = beds(y, B * 2.3, 3.7, px).x, b = beds(y, B, 11.3, px).x, c = beds(y, B * .27, 5.1, px).x, d = beds(y, B * .062, 8.9, px).x;
        vec3 bc = a < .5 ? mix(cBed[0], cBed[1], smoothstep(.22, .30, a)) : mix(cBed[2], cBed[3], smoothstep(.70, .78, a)); bc = mix(bc, b < .42 ? cBed[2] : b < .74 ? cBed[0] : cBed[3], .52);
        float lum = (.70 + .60 * b) * (.80 + .40 * c) * mix(1., .86 + .28 * d, 1. - smoothstep(120., 420., far)), steep = smoothstep(.45, 1.0, slm);
        float jn = max(joint(y, B, 11.3, px) * .60, max(joint(y, B * .27, 5.1, px) * .42, joint(y, B * .062, 8.9, px) * .30)) * mix(.35, 1., steep);
        vec3 base = s.a; float g = dot(base, vec3(.333)) / max(dot(mix(cRock, cRock2, .5), vec3(.333)), .01); s.a = mix(s.a, bc * lum * mix(1., clamp(g, .55, 1.5), .75) * (1. - jn), k); s.o *= 1. - .35 * jn * k; } }`;

const TUNDRA_PARS = /* glsl */`uniform float uTundra; uniform vec3 uPoly;
  /** Autumn on the open ground, by the same noise the plants are set down with (land-w2c.js tundraAt). */
  vec3 fall(vec4 nm, vec4 nz, vec4 nb, float wet){ float r = nm.b * .55 + nz.g * .45, g = nm.g * .5 + nz.b * .5 + wet * .22, o = nb.g * .4 + nz.r * .6; vec3 c = mix(vec3(.120, .115, .038), vec3(.275, .155, .040), smoothstep(.40, .58, o)); c = mix(c, mix(vec3(.300, .040, .024), vec3(.360, .100, .026), smoothstep(.45, .70, o)), smoothstep(.43, .53, r)); c = mix(c, vec3(.460, .300, .040), smoothstep(.565, .635, g)); return c; }`;
const TUNDRA_OPEN = /* glsl */`
      { float hi = smoothstep(uSnow.x, uSnow.x - 260., h + (nm.a - .5) * 200.), k = uTundra * (1. - built) * (1. - crop) * hi * smoothstep(4.7, 6.8, road + (nz.r - .5) * 2.) * smoothstep(1.35, .75, sl) * (1. - .45 * smoothstep(.3, .7, wood)) * (1. - .75 * smoothstep(.45, .8, bareR + (nz.a - .5) * .4)); if (k > .01) { vec3 c = fall(nm, nz, nb, wet); float tex = dot(t.a, vec3(.333)) / max(dot(mix(cTurf, cDry, .5), vec3(.333)), .01), fine = texture2D(uNoise, p / 7.7).g; s.a = mix(s.a, c * clamp(tex, .55, 1.6) * (.72 + .56 * fine), k * (.62 + .38 * smoothstep(.35, .55, texture2D(uNoise, p / 17.).r + smoothstep(120., 500., far) * .3))); s.r = mix(s.r, .92, k); } }`;
const TUNDRA_LATE = /* glsl */`
      if (uPoly.z > 0.) { float q = distance(p + (nm.rg - .5) * 700., uPoly.xy) / uPoly.z, k = smoothstep(1.05, .75, q) * smoothstep(.34, .62, slm + bareR * .25 + (nz.r - .5) * .2) * smoothstep(4.6, 6.5, road); if (k > .01) {   // (the volcanic slopes of Polychrome)
        float y = h / 74. + nm.r * 2.6 + nb.b * 3.4 + dot(p, vec2(.0011, .0016)), i = floor(y), f = smoothstep(.62, 1., fract(y)), a = mix(hash12(vec2(i, 4.)), hash12(vec2(i + 1., 4.)), f); vec3 rust = vec3(.300, .125, .062), och = vec3(.400, .265, .120), cream = vec3(.520, .440, .330), pur = vec3(.190, .140, .160), gry = vec3(.215, .205, .195); vec3 c = a < .5 ? mix(mix(rust, och, smoothstep(.12, .26, a)), cream, smoothstep(.36, .46, a)) : mix(mix(cream, pur, smoothstep(.52, .62, a)), gry, smoothstep(.80, .92, a)); float l = dot(s.a, vec3(.333)) / .13; s.a = mix(s.a, c * clamp(l, .55, 1.35), k * .88); } }`;

/** What makeGround adds for these uniforms: its key, declarations, what goes in before the rock and what after it. All empty for every other route. */
export const w2cGround = (U) => ({ key: `${U.uStrata ? '-strata' : ''}${U.uTundra ? '-tundra' : ''}`, pars: `${U.uStrata ? STRATA_PARS : ''}${U.uTundra ? TUNDRA_PARS : ''}`, open: U.uTundra ? TUNDRA_OPEN : '', late: `${U.uStrata ? STRATA_LATE : ''}${U.uTundra ? TUNDRA_LATE : ''}` });

/** The same patches as the shader's fall(): [crimson, gold], 0–1. */
function tundraAt(c, x) { x.noise211(c); const r = x.nm[2] * .55 + c.nz[1] * .45, g = x.nm[1] * .5 + c.nz[2] * .5 + c.wet * .22; const gold = ss(.565, .635, g); return [ss(.43, .53, r) * (1 - gold), gold]; }
const LEAF = (a, b) => `float t = vI.y; alb = mix(${a}, ${b}, clamp(t * .75 + (vT.z - .5) * .7, 0., 1.)) * (.40 + .80 * vT.x); rough = .6; ao = .28 + .72 * vT.x; thru = alb * .6 * vT.x; bfGloss = .22;`;
export const MORE_W2C = {
  tundra: (x, r) => {
    const open = (c) => c.wild * (1 - c.crop) * (1 - c.wood * .35), far = () => ({ build: shrub(r, 44, 1.6), from: 30 });
    return [
      { name: 'tn1', title: 'Engine dwarf birch', build: shrub(r, 96), far: far(), count: 15000, span: 210, seed: 51, wind: .05, where: (c) => { x.read(c); c.s = (.34 + .62 * c.r * c.r) * (.6 + .4 * ss(6, 13, c.road)); return ss(4.9, 7, c.road) * open(c) * tundraAt(c, x)[0] * .95; }, surface: LEAF('vec3(.260, .030, .020)', 'vec3(.430, .115, .028)') },
      { name: 'tn2', title: 'Engine golden willow', build: shrub(r, 110), far: { build: shrub(r, 50, 1.6), from: 34 }, count: 6500, span: 250, seed: 52, wind: .09, where: (c) => { x.read(c); c.s = (.60 + 1.35 * c.r * c.r) * (.55 + .45 * ss(7, 18, c.road)); return ss(5.8, 9, c.road) * open(c) * tundraAt(c, x)[1]; }, surface: LEAF('vec3(.360, .215, .028)', 'vec3(.600, .430, .075)') },
      { name: 'tn3', title: 'Engine blueberry', build: shrub(r, 60), far: { build: shrub(r, 26, 1.7), from: 18 }, count: 13000, span: 90, seed: 53, wind: .02, where: (c) => { x.read(c); c.s = .17 + .20 * c.r; const [a, g] = tundraAt(c, x); return ss(4.5, 5.6, c.road) * open(c) * (.35 + .65 * a) * (1 - g * .7); }, surface: LEAF('vec3(.230, .036, .024)', 'vec3(.390, .165, .035)') }];
  },
};
