// A wet street that mirrors what shines over it: the signs in their own colours, the shop fronts, the lamps and the machines at the wall. [tokyo treatment, 24 Dec 2026]
//
//   cityBlocks: { mirror: { signs: 1, shops: .5, lamps: 1, things: .5 } }      how strongly each shows in the road (0 or left out: not at all); it needs "road": { "one": 1, "damp": … } (js/engine/one-road.js: how wet, where)
//
//   signSource(light, k, [ground, letters], x, y, z, h)      one sign: its brighter hue, mirrored in the road and thrown on the pavement at its foot
//   shopSource(light, k, wall, y, hue)                        a shop front: a light every seven metres, at the height of its window
//   streetSources(light, cfg, { list, kit })                  the street kit's own lamps, lanterns and machines
// The road mirrors the nearest of them one by one (street-light.js: source, follow); this only says where they hang. No draw call and no picture of its own.
import * as THREE from '../../../../vendor/three.js';

const C = new THREE.Color(), D = new THREE.Color(), HSL = {};
/** the hue a lit sign throws: the more colourful of its two, bright */
export function signHue([ground, letters]) { C.set(ground); D.set(letters); const s = (c) => { c.getHSL(HSL); return HSL.s * (1 - Math.abs(2 * HSL.l - 1)); }, q = s(C) >= s(D) ? C : D; q.getHSL(HSL); return `#${q.setHSL(HSL.h, Math.min(1, HSL.s * 1.15), Math.max(.52, Math.min(.72, HSL.l))).getHexString()}`; }

export function signSource(light, k, pair, x, y, z, h) { if (!k) return; const hue = signHue(pair); light.source(x, y, z, hue, Math.min(1.3, .5 + h * .08) * k); light.spot(x, z, 8, hue, .5 * k); }

export function shopSource(light, k, w, y, hue) { if (!k || w.L < 3) return; const n = Math.max(1, Math.round(w.L / 7)); for (let i = 0; i < n; i++) { const t = (i + .5) / n; light.source(w.x + (w.u - w.x) * t + w.nx * .4, y + 2.6, w.z + (w.w - w.z) * t + w.nz * .4, hue, .55 * k); } }

// what shines by itself in a street kit: [its colour, its power, how far under its top the light hangs (m)]
const LAMP = { lamp: ['#fff0d8', 1, .4], gaslamp: ['#ffd69a', .9, .5], bonbori: ['#ffc2b0', .6, .3], toro: ['#ffbe7a', .4, .6], uplight: null };
const THING = { jihans: ['#cfe4ff', .7, .8], koban: ['#ff6a54', .8, .5], busstop: ['#e8f1ff', .5, .6], chika: ['#dcecff', .6, .5], chochins: ['#ff9a5a', .8, .4], izaka: ['#ffa860', .8, .8] };
export function streetSources(light, cfg, { list = [], kit = null, live = false }) {
  let n = 0; for (const [table, k] of [[LAMP, cfg.lamps], [THING, cfg.things]]) if (k) for (const q of list) { const g = table[q.asset]; if (!g) continue; const top = kit?.get?.(q.asset)?.geos?.[0]?.boundingBox?.max.y ?? 4; light.source(q.x, q.y + (top - g[2]) * (q.scale || 1), q.z, g[0], g[1] * k); n++; }
  // (and whatever a further kit says of its own things: glow [reach m, colour, power, height of its lamp])
  if (cfg.things && !live && kit?.glow) for (const q of list) { const g = kit.glow[q.asset]; if (!g) continue; const k = q.scale || 1; light.spot(q.x, q.z, g[0] * k, g[1], g[2]); if (g[3]) light.source(q.x, q.y + g[3] * k, q.z, g[1], Math.min(1.2, g[2]) * cfg.things); n++; }
  return n;
}
