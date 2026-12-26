// Glacier ice, one skin for all of it: a tongue's crevassed back, the inside of an ice cave, bergs and the clear blocks on a beach (landscape/ice-tongues.js, landscape/ice-cave.js, effects/icebergs.js). [jokulsarlon treatment, 25 Dec 2026]
// iceMaterial({ kind: 'berg' | 'tongue' | 'cave', gain, uTime }) → a standard material, so either renderer lights it. What its geometry brings: attribute aIce (vec4): how clear and blue the ice is (0 white and full of air, 1 deep blue), how much ash lies in it, how much light comes through it, a number of its own;
// 'tongue' also aFlow (vec2): metres along the flow and across it. The patterns are worked out in the model's own space, so a berg that turns over takes them along.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from './glsl-noise.js';

const VPARS = (k) => `attribute vec4 aIce; ${k === 'tongue' ? 'attribute vec2 aFlow; varying vec2 vFlow;' : ''} varying vec4 vIce; varying vec3 vIceP, vIceN;`;
const VERT = (k) => `vIce = aIce; ${k === 'tongue' ? 'vFlow = aFlow;' : ''} { vec3 sc = vec3(length(modelMatrix[0].xyz), length(modelMatrix[1].xyz), length(modelMatrix[2].xyz));
#ifdef USE_INSTANCING
  sc = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz)); vIce.w = fract(vIce.w + instanceMatrix[3].x * .371 + sc.x * 7.13);
#endif
  vIceP = position * sc + vIce.w * vec3(37., 11., 53.); vIceN = normal; }`;
const PARS = (k) => `varying vec4 vIce; varying vec3 vIceP, vIceN; uniform float uIceGlow, uIceT; ${k === 'tongue' ? 'varying vec2 vFlow;' : ''} ${HASH_GLSL}
  float iceH = 0., iceClear = 0., iceAsh = 0., iceThru = 0.; vec3 iceGlowC = vec3(0.);
  vec3 iceBump(vec3 q, vec3 n, float h){ vec3 a = dFdx(q), b = dFdy(q), r1 = cross(b, n), r2 = cross(n, a); float d = dot(a, r1); vec3 g = sign(d) * (dFdx(h) * r1 + dFdy(h) * r2); return normalize(abs(d) * n - g); }`;
const BLUE = `vec3 deep = mix(vec3(.30, .60, .76), vec3(.030, .235, .46), smoothstep(.15, .95, iceClear)), white = vec3(.80, .87, .92);`;
const COLOR = {
  berg: `{ vec3 p = vIceP; float n3 = vn3(p / 7.3), n1 = vn3(p / 2.1 + 9.), n2 = vn3(p * vec3(1.9, .8, 1.9)); iceClear = clamp(vIce.x * mix(1., .52 + .6 * fract(vIce.w * 13.7), smoothstep(.75, .85, vIce.x) * smoothstep(.3, .5, vIce.z)) + (n3 - .5) * .8 * (1. - abs(vIce.x * 2. - 1.)), 0., 1.); ${BLUE}
    float up = smoothstep(.30, .78, vIceN.y + (n1 - .5) * .5) * (1. - smoothstep(.45, .8, iceClear)), airy = max(up, .62 * (1. - iceClear) * smoothstep(.30, .62, n1 * .6 + n2 * .4)); vec3 c = mix(deep, white, airy); float split = smoothstep(.024, .004, abs(vn3(p * vec3(.21, .09, .21) + 61.) - .5)) + .6 * smoothstep(.03, .006, abs(vn3(p * vec3(.55, .2, .55) + 81.) - .5)) * step(.5, n3); c = mix(c, vec3(.16, .46, .62), clamp(split, 0., 1.) * .62 * (1. - iceClear));
    float vein = smoothstep(.030, .004, abs(vn3(p / 3.7 + 21.) - .5)) + .7 * smoothstep(.022, .004, abs(vn3(p / 1.6 + 41.) - .5)); c = mix(c, vec3(.74, .88, .94), clamp(vein, 0., 1.) * mix(.13, .42, smoothstep(.3, .5, vIce.z)) * smoothstep(.35, .8, iceClear)); c *= 1. - .28 * smoothstep(.7, 1., iceClear) * smoothstep(.4, .25, vIce.z);
    // (on the great ones: broad flutes and blue hollows, so that a wall of white is never one flat white)
    float big = vn3(p * vec3(.115, .045, .115) + 71.), mid = vn3(p * vec3(.34, .10, .34) + 83.), hollow = smoothstep(.40, .72, big * .6 + mid * .4) * (1. - iceClear); c = mix(c, vec3(.36, .60, .73), hollow * .62); c *= mix(1., .84 + .3 * mid, 1. - iceClear);
    // (in clear ice: clouds of old air, a frosted top, cracks that catch the light)
    float glassy = smoothstep(.42, .72, iceClear) * mix(.12, 1., smoothstep(.3, .5, vIce.z)), cloud = smoothstep(.42, .68, vn3(p * vec3(1.1, .8, 1.1) + 5.) * .62 + vn3(p * 3.9) * .38), frost = smoothstep(.45, .9, vIceN.y + (n2 - .5) * .7), snap = smoothstep(.05, .005, abs(vn3(p * 1.45 + 31.) - .5)); c = mix(c, vec3(.52, .74, .83), glassy * clamp(cloud * .62 + frost * .55 + snap * .5, 0., .85));
    iceAsh = vIce.y * smoothstep(.40, .62, fract(vIce.w * 7.7)) * smoothstep(.62, .70, vn2(vec2(p.y * .85 + vn2(p.xz / 9.) * 3.2 + p.x * .10, 3.7 + vIce.w * 9.))) * (.55 + .45 * n2); c = mix(c, vec3(.050, .053, .058), iceAsh * .82); c *= mix(.86, 1.06, n2);
    diffuseColor.rgb *= c; iceThru = vIce.z * (1. - iceAsh) * mix(.35, 1., iceClear) * (.7 + .6 * n3) * (1. - .45 * glassy * frost); iceGlowC = mix(mix(vec3(.10, .42, .58), vec3(.015, .20, .44), iceClear), vec3(.13, .36, .46), glassy * cloud * .8); iceH = (n1 * .34 + n2 * .10 + big * 2.6 + mid * 1.1) * mix(1., .30, iceClear); }`,
  tongue: `{ vec2 f = vFlow; float w0 = vn2(f / vec2(85., 60.)), w1 = vn2(f / 23. + 7.), n2 = vn2(f / 5.1 + 3.), far = smoothstep(1.1, .30, max(length(dFdx(f)), length(dFdy(f))) / 9.);
    float q = f.x + f.y * f.y * .0011 + (w0 - .5) * 46. + (w1 - .5) * 9., k = abs(fract(q / 17.) - .5) * 2., on = smoothstep(.34, .60, vn2(f / vec2(120., 55.) + 13.) + vIce.z * .35), crack = smoothstep(.30 + .22 * w1, .06, k) * on;
    float q2 = f.y + (w0 - .5) * 40. + (w1 - .5) * 10., k2 = abs(fract(q2 / 13.) - .5) * 2., crack2 = smoothstep(.24, .05, k2) * smoothstep(.25, .85, vIce.z) * smoothstep(.35, .6, w1 + .2); float cr = max(crack, crack2) * far, steep = 1. - smoothstep(.50, .86, vIceN.y);
    // where it breaks off: upright pillars, clefts of deep blue between them, thin lines of ash
    float along = f.x * .8 + f.y * .6 + (vn2(vec2((f.x - f.y) / 9., vIceP.y / 7.)) - .5) * 5., c1 = smoothstep(.13, .02, abs(vn2(vec2(along / 7.5, vIceP.y / 46.)) - .5)), c2 = smoothstep(.09, .015, abs(vn2(vec2(along / 2.9 + 40., vIceP.y / 15.)) - .5)) * .7, wall = steep * mix(.35, 1., far), cleft = max(c1, c2) * wall, face = vn2(vec2(along / 5.2, vIceP.y / 9.) + 9.);
    iceClear = clamp(vIce.x * .5 + cr * .85 + wall * (.18 + .55 * face) + cleft * .5, 0., 1.); ${BLUE} vec3 c = mix(white * mix(.88, 1.06, w1 * .5 + n2 * .5), deep, iceClear * .90); float ly = vIceP.y + (w1 - .5) * 5. + (vn2(vec2(along / 11., 3.)) - .5) * 3., band = wall * smoothstep(.10, .02, abs(fract(ly / 5.3) - .5) * (1. + 2.4 * vn2(vec2(floor(ly / 5.3), 7.)))) * (.45 + .55 * n2);
    iceAsh = clamp(vIce.y * (1. - wall * .55) * smoothstep(.30, .85, vn2(f / vec2(46., 7.)) * .6 + n2 * .3 + vIce.y * .45) + band * .62, 0., 1.); c = mix(c, vec3(.066, .066, .068) * (.7 + .7 * n2), iceAsh * .86); c *= mix(1., .52, max(cr * .75, cleft * .8));
    diffuseColor.rgb *= c; iceThru = (.25 + .75 * iceClear) * (1. - iceAsh) * mix(.55, .8, wall) * (1. - .6 * cleft); iceGlowC = mix(vec3(.10, .36, .50), vec3(.02, .20, .40), iceClear); iceH = (-cr * 5.2 + n2 * .7 + w1 * 1.2 - cleft * 1.6 + face * wall * 1.4) * mix(.25, 1., far); }`,
  cave: `{ vec3 p = vIceP; float n3 = vn3(p / 6.1), n1 = vn3(p / 1.7 + 9.), n2 = vn3(p / .52); iceClear = clamp(vIce.x + (n3 - .5) * .55, 0., 1.); ${BLUE} vec3 c = mix(mix(white, deep, .55), deep, iceClear);
    float vein = smoothstep(.012, .002, abs(vn3(p / 4.3 + 21.) - .5)) * smoothstep(.5, .7, vn3(p / 5.5 + 3.)) , pearls = smoothstep(.80, .90, vn3(p * 5.)) * smoothstep(.45, .65, n3); c = mix(c, vec3(.80, .92, .97), max(vein * .30, pearls * .28)); iceAsh = vIce.y * smoothstep(.54, .62, vn2(vec2(p.y * .9 + n3 * 2.6, p.z * .05 + 3.))); c = mix(c, vec3(.045, .05, .056), iceAsh * .8);
    diffuseColor.rgb *= c; iceThru = vIce.z * (.62 + .76 * n3) * (1. - iceAsh * .85) * (1. + vein * .6); iceGlowC = mix(vec3(.26, .62, .74), vec3(.020, .24, .50), iceClear); iceH = n1 * .10 + n2 * .03; }`,
};
/** what the light is worth in each renderer (the engine's sun is several times as strong): glow for the engine 1        pure */
export const glowFor = (engine) => (engine ? 1 : .34);
export function iceMaterial({ kind = 'berg', gain = 1, glow = 1, bands = 1, uTime = { value: 0 } } = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: .5, metalness: 0, side: kind === 'cave' ? THREE.DoubleSide : THREE.FrontSide }), U = { uIceGlow: { value: glow }, uIceT: uTime }; m.color.setScalar(gain); m.userData.uIceGlow = U.uIceGlow; if (kind === 'cave') m.forceSinglePass = true;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U); sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${VPARS(kind)}`).replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>\n${VERT(kind)}`);
    sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${PARS(kind)}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>\n${bands === 1 ? COLOR[kind] : COLOR[kind].replace('band * .62', `band * ${(.62 * bands).toFixed(3)}`).replace('iceAsh = vIce.y * smoothstep(.40', `iceAsh = ${bands.toFixed(3)} * vIce.y * smoothstep(.40`)}`)
      .replace(anchor('#include <roughnessmap_fragment>'), `#include <roughnessmap_fragment>\n roughnessFactor = mix(${kind === 'cave' ? '.42, .16' : '.74, .13'}, iceClear * (1. - iceAsh));`)
      .replace(anchor('#include <normal_fragment_maps>'), '#include <normal_fragment_maps>\n normal = iceBump(-vViewPosition, normal, iceH);')
      .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\n totalEmissiveRadiance += iceGlowC * iceThru * uIceGlow;');
  };
  m.customProgramCacheKey = () => `ice-${kind}${bands === 1 ? '' : `-b${bands}`}`; return m;
}
