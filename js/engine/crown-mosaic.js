// Woods seen from across a valley: past the last planted trees the ground itself wears their crowns, each with its own colour, round and lit from its side, dark
// gaps between, in stands that lean to one colour or another; further off they melt into a speckled cloth. For slopes that keep their forest to the horizon, October's above all. [linncove, 24 Dec 2026]
// A route's ENGINE_ROUTES entry: ground: { mosaic: { colors: ['#…' four of them: the last one is the evergreens'], dark: 0–1 share of those (.14), sizeM: how wide a crown is (10), fromM: where they take over from the planted trees ([620, 1150]) } }. Off unless given.
import * as THREE from '../../vendor/three.js';

export const mosaicUniforms = (p) => { const q = p.mosaic; if (!q) return {}; const c = [...q.colors]; while (c.length < 4) c.push(c.at(-1)); return { uMosC: { value: c.slice(0, 4).map((h) => new THREE.Color(h)) }, uMosaic: { value: new THREE.Vector4(q.dark ?? .14, q.sizeM ?? 10, ...(q.fromM || [620, 1150])) } }; };
const PARS = /* glsl */`uniform vec3 uMosC[4]; uniform vec4 uMosaic;`;
/** s the surface, n its normal; wood, rock, scree, built, far, p, nm, nb, nz as in ground.js        */
const LATE = /* glsl */`
      { float ck = smoothstep(.18, .5, wood + (nz.r - .5) * .25) * smoothstep(uMosaic.z, uMosaic.w, far + (nz.g - .5) * 160.) * (1. - rock * .9) * (1. - built) * (1. - crop); if (ck > .01) {
          vec2 q = p / uMosaic.y + (nz.rg - .5) * .5, id = floor(q), f = fract(q); float d1 = 9., w = max(fwidth(q.x), fwidth(q.y)), near = smoothstep(.9, .28, w); vec2 v1 = vec2(0.), i1 = id;
          for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) { vec2 o = vec2(a, b), h2 = hash22(id + o), v = o + .22 + .56 * h2 - f; float dd = dot(v, v) * (.75 + .6 * h2.y); if (dd < d1) { d1 = dd; v1 = v; i1 = id + o; } }
          vec2 hh = hash22(i1 + 17.3); float stand = nm.g * .6 + nb.r * .4 + (hh.x - .5) * .62; vec3 c = mix(uMosC[0], uMosC[1], smoothstep(.40, .47, stand)); c = mix(c, uMosC[2], smoothstep(.55, .62, stand)); c = mix(c, uMosC[3], step(1. - uMosaic.x, hh.y + (nm.b - .5) * .45));
          vec3 mean = mix(mix(uMosC[0], uMosC[1], smoothstep(.36, .52, nm.g * .6 + nb.r * .4)), uMosC[2], smoothstep(.50, .66, nm.g * .6 + nb.r * .4)); mean = mix(mean, uMosC[3], uMosaic.x);
          float dome = 1. - smoothstep(.05, .62, d1), tone = .42 + .74 * dome + (hh.x - .5) * .3; s.a = mix(s.a, mix(mean * .84 * (.8 + .4 * nz.b), c * tone, near), ck); n = normalize(mix(n, normalize(nW + vec3(-v1.x, 0., -v1.y) * 1.5 * near), ck * .85)); s.r = mix(s.r, .92, ck); s.o = mix(s.o, .55 + .45 * dome, ck * near); } }`;
export const mosaicGround = (U) => (U.uMosaic ? { key: '-mosaic', pars: PARS, late: LATE } : { key: '', pars: '', late: '' });
