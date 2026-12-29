// Masonry on a street kit's walls, drawn by the surface itself: rubble as a river bed's vault is built of, or cut stone in courses. [guanajuato, 28 Dec 2026]
//
//   scene "street": { …, "stone": true }      the kit's faces say which they are by their gloss: about .05 cut stone in courses, about .10 rubble, about .16 paving in slabs; anything else stays as it is.
//                                      On those three the "glow" is no lamp but the light that falls there, worked out beforehand from every candle and lantern (tools/guanajuato/light.py): 3.2 glow², and nothing else of the street's lamps is added
//                                      [second round] faces that take the scene's paint get lime plaster: brushed, faded, a little stained
//   stoneKit(material, uTime)      once for a StreetKit's material, before its first picture
// No texture and no more triangles: every stone has its own tone, joints are darker, and it all fades to the face's plain colour before a stone is smaller than a pixel. By the place in the world, so pieces laid end to end go over into each other.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from './glsl-noise.js';
import { anchor } from '../core/shader-patch.js';

/** how far candles have caught beyond a place (effects/candle-wake.js): its x and z, the way on (an angle), metres; far away from the start: all of them burn */
export const WAKE = { value: new THREE.Vector4(0, 0, 0, 1e5) };
const MARK = 'diffuseColor.rgb *= vC4.rgb * vC4.a;', HEAD = 'varying vec3 vKw;', OUT = '#include <opaque_fragment>';
const GLSL = /* glsl */`
float ktB = -1.;
if (vK4.g > .5 && vK4.r < .004 && vK4.b < .02) {      // lime plaster: broad clouds where the sun and the rain have been, the brush across it, streaks under what sticks out
  float d = length(vKw - cameraPosition), f1 = 1. - smoothstep(18., 55., d), u = vKw.x + vKw.z; float a = vn3(vKw * .42), b = .5, s = .5, h = .5; if (d < 90.) { s = vn3(vec3(vKw.x * 2.3, vKw.y * .22, vKw.z * 2.3) + 3.); if (d < 45.) { b = mix(.5, vn3(vKw * 1.7 + 7.), f1); if (d < 24.) h = vn3(vec3(vKw.x * 5., vKw.y * 19., vKw.z * 5.)); } }
  float w = (a - .5) * .26 + (b - .5) * .13 * f1 + (h - .5) * .10 * f1 * f1 - .20 * smoothstep(.60, .86, s) * (1. - smoothstep(45., 90., d)); vec3 pale = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(.34, .45, .21))) * vec3(1.08, 1.0, .90), .30 * smoothstep(.58, .82, a * .6 + b * .4)); diffuseColor.rgb = pale * (1. + w);
}
if (vK4.b > .030 && vK4.b < .20) {
  diffuseColor.rgb = diffuse * vC4.rgb * vC4.a; ktB = 4.4 * vK4.r * vK4.r;
  float px = max(length(dFdx(vKw)), length(dFdy(vKw))), fine = 1. - smoothstep(.05, .20, px);
  if (fine > .01) {
    vec3 wn = abs(normalize((vec4(vNormal, 0.) * viewMatrix).xyz)), q = vKw; float tone, joint;
    if (vK4.b > .125) { float t = floor(q.x / .62 + q.z * .13), v = q.z / .88 + hw21(vec2(t, 5.)) * 3., c = floor(v); vec2 f = vec2(fract(q.x / .62 + q.z * .13), fract(v)), e = min(f, 1. - f) * vec2(.62, .88); tone = hw21(vec2(t, c) + 11.); joint = smoothstep(.002, .013 + px, min(e.x, e.y)); if (wn.y < .6) joint = 1.; }
    else if (vK4.b < .075) { float u = wn.x > wn.z ? q.z : q.x, v = wn.y > .8 ? (wn.x > wn.z ? q.x : q.z) : q.y, r = floor(v / .46), f = fract(v / .46), o = hw21(vec2(r, 3.)) * 7.3, w = .82 + .3 * hw21(vec2(r, 9.)), g = u / w + o, c = floor(g), e = fract(g);
      tone = hw21(vec2(c, r)); joint = min(min(f, 1. - f) * .46, min(e, 1. - e) * w); joint = smoothstep(.006, .022 + px, joint); }
    else { vec3 p = q * vec3(1.75, 2.7, 1.75), i = floor(p - .5); float a = 9., b = 9.; tone = 0.;
      for (int k = 0; k < 8; k++) { vec3 c = i + vec3(float(k & 1), float((k >> 1) & 1), float((k >> 2) & 1)); float h = hw31(c); vec3 d = c + .5 + (vec3(h, fract(h * 17.3), fract(h * 91.7)) - .5) * .62 - p; float l = dot(d, d); if (l < a) { b = a; a = l; tone = fract(h * 7.7); } else if (l < b) b = l; }
      joint = smoothstep(.03, .16 + px, sqrt(b) - sqrt(a)); }
    vec3 s = mix(vec3(.74, .72, .70), vec3(1.24, 1.17, 1.08), tone) * (.90 + .2 * vn3(q * 5.1)); s = mix(s * vec3(.50, .47, .45), s, joint); diffuseColor.rgb *= mix(vec3(1.), s, fine);
  }
}`;
/** what lies in the stones' own light: only that, with the flames' slow breath. All of it before the last step: an anchor among the lights is sometimes taken already by the engine's own light */
const OWN = (t) => `float ktW = 1.; bool ktOwn = ktB > .004; if (uStW.w < 9e4) { vec2 q = vKw.xz - uStW.xy; float d = length(q); ktW = dot(q, vec2(cos(uStW.z), sin(uStW.z))) < 0. ? 1. : 1. - smoothstep(-7., 2., d - uStW.w); ktB *= mix(.03, 1., ktW); }
  if (ktB < 0. && vK4.r > .92) outgoingLight *= mix(.05, 1., ktW);
  if (ktB >= 0.) { outgoingLight += diffuseColor.rgb * vec3(1., .74, .44) * ktB * ${t ? '(.93 + .14 * vn3(vec3(vKw.xz * .45, uStT * 1.9)))' : '1.'} - totalEmissiveRadiance; if (ktOwn) diffuseColor.rgb = vec3(0.); }\n${OUT}`;
/** the kit's shader with the masonry in it; null when the shader is not the one it knows        pure */
export function withStone(src, time = false) { if (!src.includes(MARK) || !src.includes(HEAD)) return null; return src.replace(HEAD, `${HEAD}\n${time ? 'uniform float uStT;\n' : ''}uniform vec4 uStW;
${HASH_GLSL}`).replace(MARK, `${MARK}\n${GLSL}`).replace(anchor(OUT), OWN(time)); }
export function stoneKit(m, uTime = null) {
  if (!m || m.userData.stone) return; m.userData.stone = 1; const prev = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = (s, r) => { prev.call(m, s, r); const f = withStone(s.fragmentShader, !!uTime); if (uTime) s.uniforms.uStT = uTime; s.uniforms.uStW = WAKE; if (f) s.fragmentShader = f; else console.warn('street kit: its walls did not take the masonry'); };
  m.customProgramCacheKey = () => `${key.call(m)}|stone5`; m.needsUpdate = true;
}
