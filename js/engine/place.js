// What a route looks like, read from the scene it already has: its light (the same time of day, made richer), its sky from
// the library, its ground colours, its rock, how green it is, and its race. A route's own touches: js/engine/routes.js.
import * as THREE from '../../vendor/three.js';

const C = (h) => new THREE.Color(h), hex = (c) => `#${c.getHexString()}`, mix = (a, b, k) => hex(C(a).lerp(C(b), k));
/** The routes' palettes were mixed for a flatter light: deeper and a little fuller for this one. */
const deep = (h, k = .62, sat = 1.12) => { const c = C(h), l = { h: 0, s: 0, l: 0 }; c.getHSL(l); c.setHSL(l.h, Math.min(Math.max(.50, l.s * .72), l.s * sat), l.l); c.multiplyScalar(k); return hex(c); };
const ROCK = { bedded: 1, granite: 2, schist: 3, gneiss: 3, karst: 4, volcanic: 0 };
export const SKIES = { 'low-fair': 9, 'low-clear': 14, 'mid-fair': 20, 'mid-broken': 20, 'morning-fair': 28, 'morning-high': 28, 'high-fair': 40, 'high-clear': 48, 'high-broken': 40 };
const skyFor = (el, mood) => { if (mood === 'broken') return el < 30 ? 'mid-broken' : 'high-broken'; if (mood === 'clear') return el < 17 ? 'low-clear' : el < 34 ? 'morning-high' : 'high-clear'; return el < 12 ? 'low-fair' : el < 24 ? 'mid-fair' : el < 34 ? 'morning-fair' : 'high-fair'; };

/** A look: { label, sun [elevation, compass], sky, exp, sat, con, lo, hi, veg, clean, wet, haze, storm } */
export function looksFor(scene, own = {}) {
  const S = scene.lighting?.sun || {}, el = S.elev ?? { morning: 27, midday: 46, afternoon: 30, golden: 16 }[scene.timeOfDay] ?? 32, az = S.az ?? { morning: 110, midday: 200, afternoon: 240, golden: 262 }[scene.timeOfDay] ?? 200;
  const low = Math.max(0, Math.min(1, (24 - el) / 15)), dry = scene.biome === 'desert', base = { label: 'The route’s own light', sun: [el, az], sky: skyFor(el, own.sky || (dry ? 'clear' : 'fair')), exp: .36 + .16 * low, key: .19 - .02 * low, sat: 1.10, con: 1.03, lo: [.965 - .025 * low, .995 - .02 * low, 1.05 + .05 * low], hi: [1.02 + .03 * low, 1, .97 - .03 * low], veg: [1, 1, 1], clean: .55, wet: 0, haze: .8 + .5 * low, storm: 0, mist: scene.timeOfDay === 'morning' && !dry ? 1 : low * .5, ...own.look };
  if (scene.timeOfDay === 'night') Object.assign(base, { label: 'Moonlight and aurora', sun: [24, own.look?.sun?.[1] ?? az], sky: 'mid-fair', night: 1, exp: 1.6, key: .062, sat: 1.12, haze: .5, fill: 1.5, lo: [.96, 1, 1.06], hi: [1, 1, 1.02] }, own.look);
  const alt = (o) => ({ ...base, mist: 0, night: 0, dusk: 0, fill: undefined, clean: .55, storm: 0, wet: 0, ...o });
  /* [shared faults, 27 Dec 2026] the rain falls at the route's own hour: a low sun stays low, dusk and night keep their dark and their lamps (it was a sun 21° up for all: evening turned to day) */
  const K = own.rideLight?.keys, hour = K ? K.slice(0, 1 + (K.length >> 1)).reduce((l, q) => ({ ...l, ...q.look }), base) : base;      // (a ride through the hours: the light of its middle)
  const late = hour.night || hour.dusk > .25, sunLow = !late && hour.sun[0] < 17, wetHour = late ? { ...hour, dusk: hour.night ? hour.dusk : 1, label: hour.night ? 'Rain in the night' : 'Rain at dusk', storm: Math.max(hour.storm, .42), wet: .8, clean: .55, haze: Math.max(hour.haze, 1.1), mist: .5, exp: hour.exp * 1.25, fill: Math.max(hour.fill || 0, 1.5), lamps: 1 }
    : sunLow ? { ...hour, dusk: 0, label: 'After the rain', sky: 'low-fair', storm: Math.max(hour.storm, .6), wet: .8, clean: .55, exp: Math.min(1.1, Math.max(hour.exp, .5) * 1.35), haze: 1.4, mist: .5, fill: Math.max(hour.fill || 0, 1.7), lamps: Math.max(hour.lamps || 0, .5), lo: [.96, .99, 1.05], hi: [1.05, 1, .94] } : null;
  if (own.only) return { own: base };      // (a scene made for one light: nothing else to choose)
  return { own: base, bright: alt({ label: 'Bright day', sun: [46, az > 180 ? 225 : 135], sky: skyFor(46, own.sky === 'broken' ? 'fair' : dry ? 'clear' : 'fair'), exp: .37, key: .20, sat: 1.12, haze: .6, lo: [.97, 1, 1.04], hi: [1.01, 1, .98] }),
    golden: alt({ label: 'Golden hour', sun: [10, az > 180 ? 262 : 82], sky: 'low-fair', exp: .54, key: .165, sat: 1.12, haze: 1.4, mist: .7, lo: [.93, .97, 1.12], hi: [1.06, 1, .93] }), rain: wetHour && !own.rainLook ? wetHour : alt({ label: 'After the rain', sun: [21, az], sky: 'mid-broken', exp: .5, key: .17, storm: .72, wet: 1, mist: 1.3, haze: 1.05, sat: 1.06, lo: [.95, .99, 1.06], hi: [1.03, 1, .96], ...own.rainLook }) };      // (rainLook: what a route's own hour makes of the rain: an evening stays an evening [tokyo treatment])
}
const UNDER = {
  coast: { grass: .8, tall: 1, shrub: .9, sage: .8, fern: .1, flower: .9, stones: .8, shrubC: ['#2c4420', '#5d6e34'], sageC: ['#5c6844', '#8d9468'] }, alpine: { grass: 1, tall: .85, shrub: .35, sage: .15, fern: .4, flower: 1.1, stones: 1, shrubC: ['#2c4a20', '#54702e'], flowerC: ['#e8c62e', '#8a62b8', '#f2efe6'] },
  forest: { grass: 1, tall: 1.05, shrub: .6, sage: .1, fern: .8, flower: .7, stones: .35, shrubC: ['#2d4c1e', '#587634'] }, tropical: { grass: 1.1, tall: 1.5, shrub: 1.3, sage: 0, fern: 1.5, flower: .5, stones: .3, shrubC: ['#24501a', '#5b8a2c'], flowerC: ['#e88a2a', '#c23a5e', '#f0e6d2'] }, desert: { grass: .5, tall: .8, shrub: .12, sage: 1.2, fern: 0, flower: .1, stones: 1.5, sageC: ['#6b6a4a', '#a09a70'], shrubC: ['#4c5a30', '#7d8048'] },
};
export const underFor = (scene, own = {}) => ({ ...(UNDER[scene.biome] || UNDER.forest), ...(own.under || {}) });
export function groundFor(scene, own = {}) {
  const u = underFor(scene, own);
  const p = scene.palette || {}, biome = scene.biome, kind = own.rockKind ?? scene.rocks?.kind ?? (biome === 'desert' ? 'bedded' : biome === 'alpine' ? 'granite' : 'bedded'), green = own.green ?? { desert: .12, coast: .68, alpine: .88, tropical: .95, forest: .9 }[biome] ?? .75;
  return { rockTex: ROCK[kind] ?? 1, rockM: { granite: 7, bedded: 6, karst: 6, schist: 5, gneiss: 5.5, volcanic: 4 }[kind] || 6, turf: deep(p.grass || '#6f8a45', .60, 1.2), dry: deep(p.meadow || p.grass || '#98965a', .62), wood: deep(p.forest || '#3d5430', .55), soil: deep(p.soil || p.dirt || p.sand || mix(p.meadow || '#98965a', '#a08a6a', .6), .55), rock: deep(p.rock || '#8c8a84', .60, .9), rock2: deep(p.cliff || p.rock || '#8c8a84', .60, .95), sand: deep(p.beach || p.sand || '#cbb893', .72), green, wall: mix(p.rock || '#8c8a84', '#b5ac9b', .45), bare: .5, town: biome === 'desert' ? [.03, .12] : biome === 'coast' ? [.44, .04] : [.62, 0], beach: scene.sea ? 1 : 0, snow: scene.snowLineM && scene.snowLineM < 8000 ? [scene.snowLineM - 120, scene.snowLineM + 160] : [9000, 9100], wear: { alpine: 1.15, desert: 1, coast: .9, forest: .7, tropical: .85 }[biome] ?? .8, rough: 1, ledge: { bedded: .55, karst: .35, granite: .1, schist: .2, gneiss: .15, volcanic: .4 }[kind] ?? .2, ledgeM: 15, scrub: Math.min(1, (u.shrub || 0) * .55 + (u.sage || 0) * .5), scrubC: u.sage > (u.shrub || 0) ? mix((u.sageC || ['#6d7250'])[0], (u.shrubC || ['#2f4a1c'])[0], .5) : (u.shrubC || ['#2f4a1c'])[0], ...own.ground };
}
