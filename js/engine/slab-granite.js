// Clean granite as ice leaves it: broad smooth slabs and domes, long dark streaks where water runs down them, a few great curved cracks where a shell has come away, fine grain close up, wet where it rains. In place of the rock tile, whose blocks
// read as cracked mud on walls of this size. A route's ENGINE_ROUTES entry: ground: { slab: { streak: .6 (how strong the dark runs), patch: 0 (0–1: how far they keep to some parts of a wall and leave others bare), shellM: 46 (metres of height from one shell to the next), wet: .5 (how much they shine), pale: '#hex' (freshly bared rock; else its rock colour), low: metres above the sea
// up to which the water has washed it pale }, rock, rock2: its two greys }. Off unless given: a route that does not ask has the ground's shader as before, to the letter. [hetch hetchy treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';

export const slabUniforms = (p) => (p.slab ? { uSlab: { value: new THREE.Vector4(p.slab.streak ?? .6, p.slab.shellM ?? 46, p.slab.wet ?? .5, p.slab.low ?? -1e4) }, uSlabP: { value: p.slab.patch ?? 0 }, cSlab: { value: new THREE.Color(p.slab.pale || p.rock) } } : {});
const PARS = /* glsl */`uniform vec4 uSlab; uniform vec3 cSlab; uniform float uSlabP;
  // (the noise's blue is a lace of cells: not for this)
  float runs(float u, float h){ return texture2D(uNoise, vec2(u / 23., h / 520.)).g * .42 + texture2D(uNoise, vec2(u / 7.3 + .4, h / 210.)).r * .34 + texture2D(uNoise, vec2(u / 71. + .7, h / 1900.)).a * .24; }
  // down the fall line whichever way the wall faces: along the nearest two of four directions
  float runsAt(vec2 q, float h, vec2 g){ float a = atan(g.y, g.x) / .7853982 + 8., i = floor(a), k = smoothstep(.30, .70, a - i); vec2 t0 = vec2(-sin(i * .7853982), cos(i * .7853982)), t1 = vec2(-sin((i + 1.) * .7853982), cos((i + 1.) * .7853982)); return mix(runs(dot(q, t0) + mod(i, 4.) * 97., h), runs(dot(q, t1) + mod(i + 1., 4.) * 97., h), k); }
  // the great curved cracks: a few long level lines bent by slow noise, each with the shadow of the shell above it; gone before they get thinner than a pixel or two
  float shell(vec2 q, float h){ float w = (texture2D(uNoise, q / 1700.).r - .5) * 3.2 + (texture2D(uNoise, q / 430.).a - .5) * .5, t = h / uSlab.y + w, f = fract(t), aw = fwidth(t); return smoothstep(.0, .012 + aw, f) * smoothstep(.085, .02, f) * smoothstep(.52, .60, texture2D(uNoise, q / 610. + floor(t) * .37).g) * (1. - smoothstep(.015, .045, aw)); }`;
/** After the ground's rock: s the surface, n its normal; rock, rw, bareR, road, sl, g, h, p, fu, kw, far, nz, nb, nm, nW as there. */
const LATE = /* glsl */`
      rock = max(rock, max(smoothstep(.30, .62, rw), smoothstep(.40, .66, mix(bareR, texture2D(uCover, fieldUV(p + (nz.rg - .5) * 17. + (texture2D(uNoise, p / 11.).rg - .5) * 5.)).b, kw) + (nz.r - .5) * .35 + (nz.a - .5) * .2) * smoothstep(3.6, 5.4, road + (nz.g - .5) * 1.4)));   // (no soil in the cracks of a tile that isn't drawn)
      if (rock > .01) { float hang = smoothstep(.35, 1.1, sl), run = runsAt(p, h, mix(g, textureLod(uSlope, fu, 3.5).rg, kw)); float some = mix(1., smoothstep(.44, .58, nb.a * .55 + nm.g * .45), uSlabP), dark = uSlab.x * hang * some * smoothstep(.52, .60 + .10 * uSlabP, run + (nz.a - .5) * .05), film = hang * smoothstep(.56, .66, run);
        float tone = nb.g * .5 + nm.r * .35 + nz.g * .15; vec3 c = mix(cRock, cRock2, smoothstep(.36, .64, tone)) * (.90 + .20 * nz.r); c = mix(c, cSlab, smoothstep(.56, .70, nm.a * .6 + nb.r * .4) * .55); c = mix(c, cSlab * 1.06, smoothstep(uSlab.w + 3., uSlab.w - 3., h + (nz.r - .5) * 2.));
        c = mix(c, c * vec3(.40, .41, .43), dark); c *= 1. - .10 * hang * smoothstep(.40, .30, run);
        float near = 1. - smoothstep(14., 90., far); if (near > .01) { vec4 q = texture2D(uNoise, vW.xz / .83 + vW.y / 1.1), q2 = texture2D(uNoise, vW.xz / 3.7 + vW.y / 2.9); c *= 1. + near * ((q.r - .5) * .34 + (q2.g - .5) * .26); }
        float cr = shell(p, h) * smoothstep(.12, .5, sl); c *= 1. - .40 * cr;
        c = mix(c, mix(c, vec3(.150, .165, .085), .45), (1. - hang) * smoothstep(.58, .74, nz.a) * .6);   // (lichen where it lies flat)
        s.a = mix(s.a, c, rock * .94); s.r = mix(s.r, mix(.84, .50, clamp(film + uLook.y * .35, 0., 1.) * uSlab.z), rock); s.o = mix(s.o, 1. - .5 * cr, rock * .85);
        vec3 sn = normalize(nW + vec3(nz.r - .5, 0., nz.g - .5) * .16 * (1. - smoothstep(60., 400., far)) + (n - nW) * .28); n = normalize(mix(n, sn, rock * .92)); bfGloss = mix(bfGloss, .30 + .45 * film * uSlab.z, rock); }`;
export const slabGround = (U) => (U.uSlab ? { key: '-slab', pars: PARS, late: LATE } : { key: '', pars: '', late: '' });
