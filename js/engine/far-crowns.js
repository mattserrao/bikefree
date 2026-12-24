// Woods seen from afar, where no tree is drawn any more: crown beside crown in the season's colours, instead of one flat tint. (24 Dec 2026, Ghisallo: the far shore of a lake)
// A route's ENGINE_ROUTES entry: ground.crowns: { colors: four colours (each patch of wood leans to two of them), fromM: where the drawn trees give way (900), sizeM: a crown's width (11), steep: how far a wood hides the rock it grows on, 0–1 (.8) }
// Off unless a route asks; the ground's own shader (ground.js) then gets PARS and SURFACE after its woods and ROCK where it weighs the bare rock.
import * as THREE from '../../vendor/three.js';

const col = (c) => new THREE.Color(c);
/** its uniforms, or none        pure */
export const crownUniforms = (p) => { const q = p.crowns; if (!q) return {}; const c = q.colors || ['#4d5a26', '#8a6a22', '#a4531c', '#6b6a2a']; return { uCrownC: { value: [0, 1, 2, 3].map((i) => col(c[i % c.length])) }, uCrown: { value: new THREE.Vector3(q.fromM ?? 900, q.sizeM ?? 11, q.steep ?? .8) } }; };
export const crownGround = (U) => (U.uCrown ? { key: '-crowns', pars: 'uniform vec3 uCrownC[4]; uniform vec3 uCrown;', surface: SURFACE, rock: ROCK } : { key: '', pars: '', surface: '', rock: '' });

// The crowns: the nearest of the round tops on a jittered grid, its slope as the normal; they melt into their mean before they grow smaller than a pixel.
const SURFACE = /* glsl */`{ float ck = smoothstep(.22, .5, wood + (nz.g - .5) * .3) * smoothstep(uCrown.x * .7, uCrown.x * 1.25, far);
        if (ck > .01) { float fine = 1. - smoothstep(110., 340., far / uCrown.y); vec2 q = p / uCrown.y, id = floor(q), best = vec2(0.); float d1 = 9., d2 = 9., hh = .5;
          if (fine > .01) for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) { vec2 o = id + vec2(a, b), r = o + .5 + (hash22(o) - .5) * .7 - q; float dd = dot(r, r); if (dd < d1) { d2 = d1; d1 = dd; best = r; hh = hash12(o + 7.); } else if (dd < d2) d2 = dd; }
          float gap = smoothstep(.0, .30, sqrt(d2) - sqrt(d1)), lean = smoothstep(.30, .70, nb.r * .6 + nm.b * .4), tone = mix(clamp(.5 + (nm.a - .5) * 1.5 + (nb.a - .5) * .8, 0., 1.), hh, fine * .75);
          vec3 A = mix(uCrownC[0], uCrownC[1], smoothstep(.25, .65, tone)), B = mix(uCrownC[2], uCrownC[3], smoothstep(.35, .75, fract(tone * 1.7 + nm.g * .4))), cc = mix(A, B, lean * .75 + .25 * step(.8, tone)) * (.72 + .5 * nz.r);
          cc *= mix(1., mix(.38, 1.12, gap), fine); Surf w = s; w.a = cc; w.n = normalize(vec3(mix(vec2(0.), -best * 1.5, fine), 1.)); w.r = .95; s = mixS(s, w, ck); t.a = mix(t.a, cc, ck); } }`;
// A wood hides the rock it stands on, but for the sheerest faces.
const ROCK = 'rw *= 1. - uCrown.z * smoothstep(.25, .6, wood) * smoothstep(uCrown.x * .5, uCrown.x, far) * (1. - smoothstep(1.7, 2.6, slm));';
