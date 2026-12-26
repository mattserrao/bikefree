// Poured concrete that has stood in the rain for forty years: the lines of its lifts, dark runs of water under the coping, moss where the wet stays. [rastro treatment, 26 Dec 2026]
// A route's ENGINE_ROUTES entry: castWalls: true — for its walls named "Terrace walls …" (js/world/toolbox/roadside/terrace-walls.js); without it they are the engine's laid stone.
const CAST = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float fc = distance(vW, uCam), up = 1. - smoothstep(.45, .7, abs(nG.y)); vec2 t = normalize(vec2(-nG.z, nG.x) + 1e-4);
  float n1 = 1. - smoothstep(26., 110., fc), n2 = 1. - smoothstep(9., 30., fc); vec4 big = texture2D(uNoise, vW.xz / 41. + vW.y / 57.), run = texture2D(uNoise, vec2((vW.x + vW.z) / 5.3, vW.y / 71.)), thin = texture2D(uNoise, vec2((vW.x - vW.z) / 1.7, vW.y / 23.)), fine = texture2D(uNoise, vW.xz / 2.3 + vW.y / 1.9);
  float lift = abs(fract(vW.y / 1.3) - .5) * 1.3, line = up * (1. - smoothstep(.012, .05, lift)) * n1, tone = floor(vW.y / 1.3 + .5), shade = fract(sin(tone * 12.99) * 43.7);
  vec3 c = diffuseColor.rgb; c *= .84 + .28 * big.r + .07 * (shade - .5) * up; c *= 1. - .34 * line; c *= mix(1., .86 + .28 * fine.g, .35 + .65 * n2);
  float wet = up * smoothstep(.50, .74, run.r * .62 + thin.g * .40 + (big.g - .5) * .35); c = mix(c, c * vec3(.46, .47, .46), wet * .72);
  float moss = up * smoothstep(.52, .70, run.g * .62 + thin.b * .42); c = mix(c, vec3(.060, .098, .030) * (.7 + .8 * fine.g), moss * .62); diffuseColor.rgb = c; }`;
export const castSkin = (U, pars) => ({ key: 'ad-cast', uniforms: U, pars: `vec3 bfGn = vec3(0.); ${pars}`, after: CAST });
