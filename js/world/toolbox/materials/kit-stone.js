// Masonry on a street kit's walls, drawn by the surface itself: rubble as a river bed's vault is built of, or cut stone in courses. [guanajuato, 28 Dec 2026]
//
//   scene "street": { …, "stone": true }      the kit's faces say which they are by their gloss: about .05 cut stone in courses, about .10 rubble; anything else stays as it is
//   stoneKit(material)      once for a StreetKit's material, before its first picture
// No texture and no more triangles: every stone has its own tone, joints are darker, and it all fades to the face's plain colour before a stone is smaller than a pixel. By the place in the world, so pieces laid end to end go over into each other.
import { HASH_GLSL } from './glsl-noise.js';

const MARK = 'diffuseColor.rgb *= vC4.rgb * vC4.a;', HEAD = 'varying vec3 vKw;';
const GLSL = /* glsl */`
if (vK4.b > .030 && vK4.b < .125) {
  float px = max(length(dFdx(vKw)), length(dFdy(vKw))), fine = 1. - smoothstep(.05, .20, px);
  if (fine > .01) {
    vec3 wn = abs(normalize((vec4(vNormal, 0.) * viewMatrix).xyz)), q = vKw; float tone, joint;
    if (vK4.b < .075) { float u = wn.x > wn.z ? q.z : q.x, v = wn.y > .8 ? (wn.x > wn.z ? q.x : q.z) : q.y, r = floor(v / .46), f = fract(v / .46), o = hw21(vec2(r, 3.)) * 7.3, w = .82 + .3 * hw21(vec2(r, 9.)), g = u / w + o, c = floor(g), e = fract(g);
      tone = hw21(vec2(c, r)); joint = min(min(f, 1. - f) * .46, min(e, 1. - e) * w); joint = smoothstep(.006, .022 + px, joint); }
    else { vec3 p = q * vec3(1.75, 2.7, 1.75), i = floor(p - .5); float a = 9., b = 9.; tone = 0.;
      for (int k = 0; k < 8; k++) { vec3 c = i + vec3(float(k & 1), float((k >> 1) & 1), float((k >> 2) & 1)); float h = hw31(c); vec3 d = c + .5 + (vec3(h, fract(h * 17.3), fract(h * 91.7)) - .5) * .62 - p; float l = dot(d, d); if (l < a) { b = a; a = l; tone = fract(h * 7.7); } else if (l < b) b = l; }
      joint = smoothstep(.03, .16 + px, sqrt(b) - sqrt(a)); }
    vec3 s = mix(vec3(.74, .72, .70), vec3(1.24, 1.17, 1.08), tone) * (.90 + .2 * vn3(q * 5.1)); s = mix(s * vec3(.50, .47, .45), s, joint); diffuseColor.rgb *= mix(vec3(1.), s, fine);
  }
}`;
/** the kit's shader with the masonry in it; null when the shader is not the one it knows        pure */
export function withStone(src) { if (!src.includes(MARK) || !src.includes(HEAD)) return null; return src.replace(HEAD, `${HEAD}\n${HASH_GLSL}`).replace(MARK, `${MARK}\n${GLSL}`); }
export function stoneKit(m) {
  if (!m || m.userData.stone) return; m.userData.stone = 1; const prev = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = (s, r) => { prev.call(m, s, r); const f = withStone(s.fragmentShader); if (f) s.fragmentShader = f; else console.warn('street kit: its walls did not take the masonry'); };
  m.customProgramCacheKey = () => `${key.call(m)}|stone`; m.needsUpdate = true;
}
