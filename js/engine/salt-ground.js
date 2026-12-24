// What the engine's ground and road know of a salt flat (salt-pan.js): where it begins, the salt blown onto the plain before it, and the flat's own ground put away under the sheet. [uyuni treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';

/** What the ground and the road's end need of it: where the salt is (0 the plain, 1 the flat), and how low the flat's own ground is put. */
export const panUniforms = (p) => (p.pan ? { uPan: { value: new THREE.Vector4(0, 0, 1, 0) }, uPanY: { value: new THREE.Vector2(-1e5, 0) } } : {});
export const PAN_PARS = /* glsl */`uniform vec4 uPan; uniform vec2 uPanY; float panM(vec2 p){ return dot(p - uPan.xy, uPan.zw); }
/** m past the shore, the shore itself in tongues and bays */ float panShore(vec2 p){ float m = panM(p); if (abs(m) > 900.) return m; float k = smoothstep(5., 70., abs(dot(p - uPan.xy, vec2(-uPan.w, uPan.z)))); return m + k * ((texture2D(uNoise, p / 460.).r - .5) * 190. + (texture2D(uNoise, p / 97.).g - .5) * 46. + (texture2D(uNoise, p / 17.).r - .5) * 9.); }
const vec3 SALTC = vec3(.82, .82, .81);`;
export const PAN_SINK = /* glsl */`{ float pm = dot(transformed.xz - uPan.xy, uPan.zw); transformed.y -= 3.2 * smoothstep(60., 150., pm) * smoothstep(uPanY.x + 1.1, uPanY.x + .35, transformed.y); }`;
/** The plain before it: salt blown and dried in the hollows, more of it toward the shore. */
export const PAN_GROUND = /* glsl */`{ float ps = panShore(p), lo = smoothstep(uPanY.x + 1.6, uPanY.x + .1, h), k = smoothstep(-1500., 60., ps) * .52 + lo * smoothstep(-2600., -600., ps) * .20 + smoothstep(-110., 6., ps) * .6; k *= smoothstep(uPanY.x + 9., uPanY.x + 2.5, h); k = smoothstep(.56, .74, k + (nm.g - .5) * .55 + (nz.r - .5) * .42 + (texture2D(uNoise, p / 7.7).g - .5) * .16);
        if (k > .003) { Surf q = s; q.a = SALTC * (.74 + .18 * nz.g + .16 * texture2D(uNoise, p / 2.9).r) * (1. - .16 * smoothstep(.52, .60, texture2D(uNoise, p / 5.1).g)) * mix(vec3(1.), vec3(.93, .86, .76), .8 * (1. - k)); q.n = vec3(0., 0., 1.); q.r = .7; q.o = 1.; s = mixS(s, q, k * .94); } }`;
export const PAN_ROAD = /* glsl */`a.a = mix(a.a, mix(cSoil, uGravel, .4) * 1.05 * (.80 + .40 * nf.r), gw * .8); { float ru = exp(-pow((abs(d) - .92) / .34, 2.)), berm = exp(-pow((abs(d) - 3.25 - (nf.r - .5) * .8) / .55, 2.)), mid = exp(-pow(d / .42, 2.)); a.a *= (1. - .24 * ru * (.6 + .8 * nl.r)) * (1. + .16 * berm + .10 * mid); a.n.xy *= 1. - .6 * ru; a.r -= .10 * ru; } { float ps = panShore(p), k = smoothstep(.40, .74, smoothstep(-900., 40., ps) * .74 + (nz.r - .5) * .5 + (nf.g - .5) * .3 + .10 * exp(-pow(abs(d) / .5, 2.))); k = max(k, smoothstep(-60., 20., ps)); a.a = mix(a.a, SALTC * (.86 + .12 * nf.r), k * .92); a.n.xy *= 1. - .6 * k; }`;

