// The bark of the great redwoods (js/world/toolbox/vegetation/grand-trees.js) in the engine: long soft cords that run up the bole and part round each other, dark furrows between them, a little relief of their own, all measured in metres along the wood, so a fallen tree wears it lying down. [giants treatment, 25 Dec 2026]
// Used for a mesh named "Grand bole" only (adopt.js): no other route's shaders change.
import { SURF } from './lit.js';

const BARK = /* glsl */`{ float fr = distance(vW, uCam), n1 = 1. - smoothstep(9., 34., fr), n2 = 1. - smoothstep(40., 170., fr); vec2 p = vBark; float wob = texture2D(uNoise, p / vec2(5.3, 23.)).g - .5; p.x += wob * .45;
  float a = texture2D(uNoise, p / vec2(1.9, 31.)).r, b = texture2D(uNoise, p / vec2(.62, 12.) + .3).g, c = texture2D(uNoise, p / vec2(.21, 3.1) + .7).b; float cord = a * .5 + b * .5, h = mix(a, cord, n2) + (c - .5) * .30 * n1;
  vec3 own = diffuseColor.rgb; own *= mix(1., .52 + .98 * smoothstep(.24, .74, h), .35 + .65 * n2); own = mix(own, own * vec3(1.14, .96, .84), smoothstep(.5, .75, texture2D(uNoise, p / vec2(7., 9.)).b) * .6); diffuseColor.rgb = own; ao *= mix(1., .45 + .55 * smoothstep(.22, .6, h), n2);
  vec3 dx = dFdx(vW), dy = dFdy(vW), nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); if (!gl_FrontFacing) nG = -nG; float hx = dFdx(h), hy = dFdy(h); vec3 r1 = cross(dy, nG), r2 = cross(nG, dx); float det = dot(dx, r1); vec3 g = sign(det) * (hx * r1 + hy * r2); bfGn = -clamp(g / max(abs(det), 1e-6) * .055, vec3(-.55), vec3(.55)) * max(n1, n2 * .4); bfGloss = .25; }`;
/** the material's dress for lit() */
export const barkSkin = (U, tint) => ({ key: 'ad-bark', uniforms: U, vpars: 'attribute vec2 aBark; varying vec2 vBark;', vertex: 'vBark = aBark;', pars: `varying vec2 vBark; vec3 bfGn = vec3(0.); ${SURF}${tint}`, after: BARK, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz * (gl_FrontFacing ? 1. : -1.));' });
