// The stone of columnar rock (js/world/toolbox/landscape/column-rock.js) in the engine: its own painted reds, the grain of the ground's rock, long streaks and hairline cracks that run up and down with the columns, never across. [hellsgate treatment, 25 Dec 2026]
// Used for a mesh named "Column rock …" only (adopt.js): no other route's shaders change.
import { SURF } from './lit.js';

export const COLUMN_SKIN = /* glsl */`{ bfRock = 1.; vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float fr = distance(vW, uCam), wx = smoothstep(.30, .70, nG.x * nG.x / max(dot(nG.xz, nG.xz), 1e-4)), flat_ = smoothstep(.45, .75, abs(nG.y));
  vec3 own = diffuseColor.rgb; Surf q = triS(vW * vec3(1., .72, 1.), nG, 3.7, 0.), b = triS(vW * vec3(1., .6, 1.) + 5.3, nG, 15., 0.); vec3 m = max(meanA(0.), vec3(.02)); float l = dot(q.a / m, vec3(.3, .59, .11)), lb = dot(b.a / m, vec3(.3, .59, .11)), k = smoothstep(40., 190., fr);
  float along = mix(vW.x, vW.z, wx); vec4 st = texture2D(uNoise, vec2(along / 3.1, vW.y / 47.)), th = texture2D(uNoise, vec2(along / .83, vW.y / 19.)), bg = texture2D(uNoise, vec2(along / 41., vW.y / 33.));
  float up = 1. - flat_, grain = mix(clamp(mix(1., l, .55), .55, 1.4), 1., k) * mix(1., clamp(lb, .5, 1.6), .55); own *= grain; own *= 1. + up * ((st.r - .5) * .62 + (th.g - .5) * .40 * (1. - k)); own *= .84 + .34 * bg.g;
  float crack = up * (1. - smoothstep(30., 130., fr)) * smoothstep(.055, .0, abs(th.b - .5)) * smoothstep(.45, .6, st.g); own *= 1. - .55 * crack;
  diffuseColor.rgb = own; ao *= mix(q.o, 1., k) * (1. - .35 * crack); bfGn = (q.n - nG) * mix(.85, .15, k); bfGloss = .5; }`;
/** the material's dress for lit() */
export const columnSkin = (U, tint) => ({ key: 'ad-column', uniforms: U, pars: `vec3 bfGn = vec3(0.); ${SURF}${tint}`, after: COLUMN_SKIN, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' });
