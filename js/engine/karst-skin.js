// The stone of limestone towers (js/world/toolbox/landscape/karst-towers.js) in the engine: pale grey rock washed by rain, black and rust-coloured streaks that run down from every ledge, leaves on whatever lies flat; and the trees on them. [ninhbinh treatment, 25 Dec 2026]
// Used for meshes named "Karst …" only (adopt.js): no other route's shaders change.
import { SURF } from './lit.js';

const ROCK = /* glsl */`{ bfRock = 1.; vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float fr = distance(vW, uCam), k = smoothstep(60., 420., fr), wx = smoothstep(.30, .70, nG.x * nG.x / max(dot(nG.xz, nG.xz), 1e-4)), along = mix(vW.x, vW.z, wx); vec3 own = diffuseColor.rgb;
  Surf q = stone(vW, nG, fr); vec3 stC = mix(cRock, cRock2, .5); float l = dot(q.a, vec3(.3, .59, .11)) / max(dot(stC, vec3(.3, .59, .11)), .01);
  vec4 z = texture2D(uNoise, vec2(along / 21., vW.y / 150.)), y = texture2D(uNoise, vec2(along / 6.3, vW.y / 61.)), w = texture2D(uNoise, vW.xz / 19. + vW.y / 23.), b = texture2D(uNoise, vec2(along / 57., vW.y / 39.));
  float leaf = smoothstep(1.02, 1.30, own.g / max(own.r, .004)), steep = 1. - smoothstep(.25, .65, abs(nG.y)); float g = smoothstep(.30, .62, leaf + (w.r - .5) * .9 + (y.g - .5) * .5 - .12 * steep);
  vec3 rockC = mix(vec3(.30, .295, .27), vec3(.47, .455, .41), smoothstep(.25, .75, b.r)) * mix(1., clamp(l, .45, 1.7), .82); rockC = mix(rockC, vec3(.40, .29, .17), .34 * smoothstep(.62, .80, b.b) * steep);
  float dark = smoothstep(.50, .70, z.g * .62 + y.r * .38) * steep; rockC *= mix(vec3(1.), vec3(.40, .40, .41), dark * .78); rockC = mix(rockC, vec3(.60, .585, .54), .5 * smoothstep(.64, .78, z.b * .6 + y.b * .4) * steep * (1. - dark));
  rockC *= mix(vec3(.62, .66, .55), vec3(1.), smoothstep(uWaterY - .2, uWaterY + 3.2, vW.y + (y.r - .5) * 1.6));
  vec3 leafC = mix(cWood * 1.15, cTurf * 1.15, w.g * .8) * (.50 + .85 * w.b); diffuseColor.rgb = mix(rockC, leafC, g); bfGn = mix((q.n - nG) * mix(1., .55, k), (w.rgb - .5) * 1.3, g * .8); ao *= mix(q.o, 1., k * .5) * mix(1., .82, g); bfGloss = mix(.35, .1, g); }`;
const TREE = /* glsl */`{ vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float fr = distance(vW, uCam), k = smoothstep(90., 420., fr); vec4 w = texture2D(uNoise, vW.xz / 13. + vW.y / 9.), v = texture2D(uNoise, vec2(vW.x + vW.z * .7, vW.y * 1.3) / 3.1); vec3 own = diffuseColor.rgb; Surf lf = triS(vW, nG, .9, 5.); vec3 m = max(meanA(5.), vec3(.02)); float l = clamp(dot(lf.a / m, vec3(.333)), .35, 1.9);
  diffuseColor.rgb = own * mix(l, 1., k * .8) * (.66 + .68 * v.g) * mix(vec3(.86, 1.02, .82), vec3(1.16, 1.04, .84), w.r); thru = diffuseColor.rgb * .55; ao *= mix(lf.o, 1., k); bfGn = (lf.n - nG) * mix(1.2, .3, k) + (v.rgb - .5) * .7; bfGloss = .15; }`;
const N_ = 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);';
/** the materials' dress for lit(): name as the mesh has it, U the ground's uniforms, tint: ground.js' GLSL, waterY: the water they stand in */
export const karstSkin = (name, U, tint, waterY = -99) => (/trees/.test(name) ? { key: 'ad-karst-tree', twoSided: true, uniforms: U, pars: `vec3 bfGn = vec3(0.); ${SURF}${tint}`, after: TREE, normal: N_ } : { key: `ad-karst${waterY.toFixed(1)}`, uniforms: U, pars: `vec3 bfGn = vec3(0.); const float uWaterY = ${waterY.toFixed(2)}; ${SURF}${tint}`, after: ROCK, normal: N_ });
