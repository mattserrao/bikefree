// Desert sand in the engine, the same on the dunes' skin (js/world/toolbox/landscape/dune-field.js, the mesh "Dune field") and on the painted ground round them (scene landPaint.sand: the picture's blue says how much): rose and gold in drifts, fine ripples under
// the wheels that lie across the wind, broad ones further off, smooth tongues where a steep side has slid. [merzouga treatment, 26 Dec 2026]
import { SURF } from './lit.js';

/** sandAt(p, h, n, far): p the place (x, z), n the way the surface faces, far how far off → its colour; t: how its ripples lean, in x and z */
export const SAND_GLSL = /* glsl */`
  float sandWave(float q){ q = fract(q); return q < .68 ? q / .68 : (1. - q) / .32; }      // (long into the wind, short in its lee)
  vec3 sandAt(vec2 p, float h, vec3 n, float far, out vec2 t){ vec2 w = vec2(.883, .469); vec4 a = texture2D(uNoise, p / 910.), b = texture2D(uNoise, p / 173.), c = texture2D(uNoise, p / 31.), e = texture2D(uNoise, p / 5.7); float steep = 1. - n.y, slid = smoothstep(.115, .165, steep);
    vec3 s = mix(vec3(.515, .282, .182), vec3(.450, .212, .122), smoothstep(.34, .66, a.g * .6 + b.r * .4)); s = mix(s, vec3(.590, .372, .262), .55 * (1. - .6 * smoothstep(500., 1600., far)) * smoothstep(.52, .74, a.r * .55 + b.g * .45)); s *= .93 + .14 * c.r; s *= mix(1., .90 + .20 * e.g, smoothstep(60., 10., far));
    t = vec2(0.); float q0 = dot(p, w), px = max(fwidth(q0), 1e-4), lie = (1. - slid) * (.35 + .65 * smoothstep(.30, .55, c.g));
    { float L = .19, k = smoothstep(.45, .12, px / L) * lie; if (k > .01) { float f = q0 + (e.r - .5) * .22 + (c.r - .5) * 1.1, d = .02, u = sandWave(f / L), v = sandWave((f + d) / L); t += w * (u - v) / d * .011 * k; s *= 1. - .10 * k * (1. - u); } }
    { float L = 2.6, k = smoothstep(.40, .10, px / L) * lie * smoothstep(.38, .60, b.b * .5 + c.r * .5) * .8; if (k > .01) { float f = q0 + (c.g - .5) * 3.2 + (b.r - .5) * 16., d = .25, u = sandWave(f / L), v = sandWave((f + d) / L); t += w * (u - v) / d * .070 * k; s *= 1. - .06 * k * (1. - u); } }
    if (slid > .01) { vec2 dn = normalize(n.xz + 1e-5), ac = vec2(-dn.y, dn.x); float st = texture2D(uNoise, vec2(dot(p, ac) / 9., dot(p, dn) / 170.)).g; s *= mix(1., .90 + .20 * st, slid * smoothstep(900., 200., far)); }
    return s; }`;
const SKIN = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); vec2 rp; float far = distance(vW, uCam); diffuseColor.rgb = sandAt(vW.xz, vW.y, nG, far, rp); bfGn = -vec3(rp.x, 0., rp.y); bfGloss = .12;
  { vec3 V = normalize(uCam - vW), L = normalize(uSunDir); float back = max(0., dot(-V, L)) * smoothstep(.34, .16, L.y), graze = 1. - max(0., dot(nG, V)); diffuseColor.rgb *= 1. + vec3(.95, .62, .38) * smoothstep(.35, .95, back) + vec3(3., 1.9, .9) * smoothstep(.55, 1., back) * graze * graze * graze; }      // (sand against a low sun lets the light through at its crests)
}`;
export const duneSkin = (U) => ({ key: 'ad-dune', uniforms: U, pars: `vec3 bfGn = vec3(0.); ${SURF}${SAND_GLSL}`, after: SKIN, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' });
/** On the painted ground (land-paint.js), after the paint itself: p, h, far, road, nz, nm, n, nW, s, rock as there. */
export const SAND_LATE = /* glsl */`
      { vec2 pw = p + (nz.rg - .5) * 26. + (texture2D(uNoise, p / 6.7).ba - .5) * 7., pq = (pw - uPaintO.xy) * uPaintO.zw; if (pq.x > 0. && pq.y > 0. && pq.x < 1. && pq.y < 1.) { float sk = texture2D(uPaintM, pq).b; sk = smoothstep(.34, .66, sk + (nz.g - .5) * .55 + (nm.r - .5) * .35 * (1. - sk)) * smoothstep(SAND_A, SAND_B, road + (nz.r - .5) * 1.6);
        if (sk > .01) { vec2 rp; vec3 c = sandAt(p, h, nW, far, rp); s.a = mix(s.a, c, sk); s.r = mix(s.r, .97, sk); s.o = mix(s.o, 1., sk); n = normalize(mix(n, normalize(nW - vec3(rp.x, 0., rp.y)), sk)); bfGloss = mix(bfGloss, .12, sk); bfRock *= 1. - sk; rock *= 1. - sk; } } }`;
/** Sand that the wind has carried over the road's edge, in tongues that reach in from both sides and are swept off the wheels' line. */
export const SAND_VERGE = /* glsl */` { vec2 pq = (p + (nz.rg - .5) * 24. - uPaintO.xy) * uPaintO.zw; if (pq.x > 0. && pq.y > 0. && pq.x < 1. && pq.y < 1.) { float sk = texture2D(uPaintM, pq).b, k = smoothstep(.34, .66, sk + (nz.g - .5) * .5) * smoothstep(2.5, 3.2, e + (nz.g - .5) * .6); vec2 rp; vec3 c = sandAt(p, vW.y, vec3(0., 1., 0.), far, rp); Surf q; q.a = c; q.h = .5; q.n = normalize(vec3(-rp, 1.)); q.r = .97; q.o = 1.; g = mixS(g, q, k);
      float tn = texture2D(uNoise, vec2(s / 23., d / 9.)).g * .6 + texture2D(uNoise, vec2(s / 5.1, d / 2.3)).r * .4, on = sk * smoothstep(.46, .60, tn + .085 * (abs(d) - 2.6)) * smoothstep(1.5, 3.1, abs(d) + (nf.r - .5)); a = mixS(a, q, on * .92); } }`;
