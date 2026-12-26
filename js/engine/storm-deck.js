// A gale's sky: a low torn cloud deck driven across from the wind, its underside dark, with a bright strip left open over the horizon and curtains of rain hanging under it far off. The sea mirrors it, it hides the sun's disc, and it is in the light the sky casts. [atlantic treatment, 23 Dec 2026]
//
//   a route's ENGINE_ROUTES entry: deck: { looks: { rain: [cover, gap, dark, rain], … } } and in its look (and any rideLight key): deck: [cover, gap, dark, rain]
//     cover 0–1: how closed the deck is · gap: how high the open strip over the horizon reaches (0.04 a slit, 0.4 half the sky, on the sun's side twice that) · dark 0–1: its underside · rain 0–1: curtains under it (over 1 they are as dense but stand wider along the horizon: 1.5 half as many gaps [roubaix treatment])
//   Off unless a route has "deck": then sky.js and ocean.js draw with decked(their sky), and world.js hands each look on to setDeck. No draw call of its own.
import * as THREE from '../../vendor/three.js';

export const DECK = { value: new THREE.Vector4(0, .1, .5, 0) };
/** A look's deck into the shaders; none: open sky */
export function setDeck(v) { DECK.value.fromArray(v || [0, .1, .5, 0]); }

/** The engine's sky text with the deck over it: skyFull goes on as it was, seen past the deck. deckAt(d, lod) → colour and cover        pure */
export const decked = (glsl) => { const head = 'vec3 skyFull(vec3 d, float lod){'; if (!glsl.includes(head)) throw new Error('storm-deck: the sky has changed its name'); return `uniform vec4 uDeck; ${glsl.replace(head, 'vec3 skyOpen(vec3 d, float lod){')}
vec4 deckAt(vec3 d, float lod){
  float toSun = dot(normalize(d.xz + 1e-5), normalize(uSunDir.xz)), side = smoothstep(-.4, 1., toSun), y = max(d.y, 0.); vec2 p = d.xz / (y + .10), w = uTime * vec2(-.0046, .0027); float soft = min(lod * .12, .8);
  vec2 warp = (texture2D(uNoise, p * .021 - w * .3).rg - .5) * 1.1; float a = texture2D(uNoise, p * .034 + warp * .16 + w * .6).r, b = texture2D(uNoise, p * vec2(.105, .080) + warp * .35 + w).r, c = texture2D(uNoise, p * .27 + warp * .6 + w * 1.7).r, n = a * .56 + b * .29 + c * .15;
  float lip = uDeck.y * mix(.62, 1.7, side * side) + (n - .5) * .22 * smoothstep(0., .3, uDeck.y), open = smoothstep(lip - .035 - soft * .05, lip + .10 + soft * .05, y);      // (its ragged lip over the horizon)
  float k = open * smoothstep(1.02 - uDeck.x * 1.02, 1.34 - uDeck.x * 1.02, n + .34) ; float body = smoothstep(.36, .62, n);
  vec3 grey = vec3(dot(uSkyAmb, vec3(.3, .59, .11))) * vec3(.93, 1., 1.10), under = grey * mix(1.35, .40, uDeck.z * (.35 + .65 * body)); under += uSunCol * (.012 + .055 * side * side * (1. - body * .7)) * (1. - uDeck.z * .45) * smoothstep(.75, .1, y - lip);      // (lit from below where the strip is open)
  float fall = texture2D(uNoise, vec2(atan(d.z, d.x) * .52 + w.x * .5, .37)).r, streak = texture2D(uNoise, vec2(atan(d.z, d.x) * 3.1 + y * .5, y * .16 - uTime * .004)).g, low = max(uDeck.w - 1., 0.) * .3, veil = min(uDeck.w, 1.) * smoothstep(.46 - low, .66 - low, fall) * (.65 + .5 * streak) * smoothstep(lip + .16, lip - .02, y) * (1. - side * .75) * uDeck.x;      // (rain, away from the sun)
  under = mix(under, grey * mix(.62, .36, min(low * 5., 1.)), veil * (1. - k)); return vec4(under, 1. - (1. - k * .985) * (1. - clamp(veil, 0., .92))); }
vec3 skyFull(vec3 d, float lod){ vec3 s = skyOpen(d, lod); if (d.y < 0. || uDeck.x <= 0.) return s; vec4 k = deckAt(d, lod); return mix(s, k.rgb, k.a); }`; };
/** the sun's disc goes out behind it        pure */
export const hideDisc = (src) => src.replace('* pow(1. - cov * .98, 3.);', '* pow(1. - cov * .98, 3.) * (uDeck.x > 0. ? pow(1. - deckAt(d, 0.).a, 2.) : 1.);');
