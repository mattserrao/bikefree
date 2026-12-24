// The high plain's bunch grass (ichu): stiff straw-coloured tussocks standing apart on bare earth, thinner where the ground turns to salt. Put on by a route's under.more: ['ichu']. [uyuni treatment, 24 Dec 2026]
import { tuft, ss } from './plants.js';

const STRAW = `alb = mix(vec3(.17, .125, .062), vec3(.50, .405, .235), clamp(vT.x * .85 + (vT.z - .5) * .4, 0., 1.)) * (.45 + .55 * smoothstep(0., .8, vT.x)) * (.78 + .44 * vI.y); nW = normalize(mix(nW, vec3(0., 1., 0.), .45)); rough = .7; ao = mix(.30, 1., smoothstep(0., .6, vT.x)); thru = alb * .55 * ao; bfGloss = .22;`;
const grow = (x, k) => (c) => { x.read(c); c.s = (.42 + .62 * c.r * c.r) * (.7 + .5 * ss(5, 12, c.road)) * k; return ss(4.9, 7.2, c.road) * c.ok * (1 - c.crop) * (.38 + .62 * ss(.38, .58, c.nz[1] * .62 + c.nb[1] * .38)); };
export const ichu = (x, r) => [{ name: 'ichu1', title: 'Engine ichu near', build: tuft(34, 3, .17, .016, r), count: 2100, span: 74, seed: 41, wind: .30, uniforms: x.uni, pars: x.pars, where: grow(x, 1), surface: STRAW },
  { name: 'ichu2', title: 'Engine ichu', build: tuft(15, 2, .19, .034, r), count: 7000, span: 270, seed: 42, wind: .26, uniforms: x.uni, pars: x.pars, where: grow(x, 1.05), surface: STRAW }];
