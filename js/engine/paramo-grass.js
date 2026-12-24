// The high moor's own ground cover for the engine: straw tussocks as high as a knee, tawny below and silver at the tips, and low grey rosettes and cushions between them (23 Dec 2026, Alto de Letras).
// A route's ENGINE_ROUTES entry: under: { more: ['pajonal'] }. It starts where the route's ground turns to the grass of the heights (ground.high.m, metres above the sea) and thickens to the upper of the two.
import { tuft, shrub, ss } from './plants.js';

const BLADE = (lo, hi) => `float tp = clamp(vT.x, 0., 1.); alb = mix(${lo}, ${hi}, clamp(tp * .85 + (vT.z - .5) * .45, 0., 1.)); alb = mix(alb, vec3(.60, .57, .44), smoothstep(.72, 1., tp) * .5); alb *= (.42 + .62 * smoothstep(0., .7, tp)) * (.80 + .42 * vI.y); nW = normalize(mix(nW, vec3(0., 1., 0.), .55)); rough = .58; ao = mix(.30, 1., smoothstep(0., .6, tp)); thru = alb * .55 * ao; bfGloss = .35;`;
/** how much of the moor there is at height h        pure */
export const moorAt = (h, [from, to], n = .5) => ss(from, to, h + (n - .5) * 90);
export const MORE_PARAMO = {
  pajonal: (x, r) => {
    const m = x.uni.uHigh.value, on = (c) => moorAt(c.h, [m.x, m.y], c.nz[0]) * c.wild * (1 - c.crop) * (1 - c.built) * ss(1.5, 1.1, c.sl), clump = (c) => ss(.30, .50, c.nz[1] * .55 + c.nz[2] * .45);
    return [
      { name: 'paj1', title: 'Engine moor tussocks near', build: tuft(34, 3, .17, .020, r), far: { build: tuft(15, 2, .20, .040, r), from: 16 }, shadow: false, count: 17000, span: 80, seed: 61, wind: .34, where: (c) => { x.read(c); c.s = (.72 + .62 * c.r) * (.50 + .50 * ss(5, 10, c.road)); return ss(4.7, 6.2, c.road) * on(c) * (.25 + .75 * clump(c)); }, surface: BLADE('vec3(.225, .160, .062)', 'vec3(.500, .400, .185)') },
      { name: 'paj2', title: 'Engine moor tussocks', build: tuft(12, 2, .34, .085, r), far: { build: tuft(8, 1, .40, .13, r), from: 95 }, count: 30000, span: 320, seed: 62, wind: .26, where: (c) => { x.read(c); c.s = (.85 + .75 * c.r) * (.50 + .50 * ss(5, 12, c.road)); return ss(5, 7, c.road) * on(c) * (.15 + .85 * clump(c)); }, surface: BLADE('vec3(.215, .155, .062)', 'vec3(.470, .380, .180)') },
      { name: 'paj3', title: 'Engine moor cushions', build: shrub(r, 60), far: { build: shrub(r, 26, 1.7), from: 22 }, count: 5200, span: 130, seed: 63, wind: .01, where: (c) => { x.read(c); c.s = .16 + .30 * c.r * c.r; return ss(4.5, 5.6, c.road) * on(c) * (1 - .7 * clump(c)); }, surface: 'alb = mix(vec3(.085, .105, .052), vec3(.330, .350, .250), clamp(vT.x * .55 + vT.z * .35 + (vI.y - .5) * .5, 0., 1.)); alb = mix(alb, vec3(.62, .47, .07), step(.93, vT.z) * step(.45, vI.y)); alb *= .45 + .65 * vT.x; rough = .75; ao = .3 + .7 * vT.x; thru = alb * .3 * vT.x; bfGloss = .25;' }];
  },
};
