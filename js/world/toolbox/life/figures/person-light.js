// One light for a person, however they are drawn. [crowd light, 18 Dec 2026] (owner: "biking up to the crowd they very jarringly light up … need a universal fix")
//
// A spectator is a flat card beyond ~12 m and a 3D figure nearer. Each used to work out its light in its own way (the card as a board turned to the camera
// over a painted shade, the figure by its real shape), so how much they differed hung on the sun, the road's heading and the shade of the place: tuned for one
// route, wrong on the next. Now the figure at the hand-off takes the card's own light — the same normal, the same painted shade, the same spot in the shadow,
// the same clothes without their pattern — and eases into its full 3D light as it comes near. Whatever the sun, both are the same picture where they meet.
//
//   EASE = [4, 10]                     metres from the camera: full 3D light at the first, the card's light from the second on (race-day.js moves both with the real switch, every frame)
//   PERSON_GLSL                        bfPersonShade (the atlas's painted shade), bfPersonNormal, bfShirtFar (a shirt with its pattern averaged in), bfCardShare and bfDoor (the dissolve)
//   easeToCard(shader, { near, ease }) patches a lit, instanced material (the front row's figures, their flags): its instance origin is the person's foot;
//                                      the vertex shader must set `bfFigN`, the normal in the person's own frame, before <beginnormal_vertex> is done
// test: test/person-light.test.mjs; measured on routes: tools/polish/people_light.mjs
import { anchor } from '../../core/shader-patch.js';
import { BLUE_T } from '../../vegetation/blue-noise.js';

export const EASE = [4, 10], CLOSE = .82, SWAP_M = 1.4, LIFT = 1.32, STRIP = .68;   // (CLOSE: the share of the card's light a figure keeps at your elbow; SWAP_M: half the width of the dissolve; LIFT: the painted shade darkens a card that is then lit again: given back, to the average of ten routes; STRIP: the far strip has no painted shade, so its colours take the cards' average)

export const PERSON_GLSL = `
  // light from above and in front, in the person's own frame: what the card atlas has painted in (impostors.js)
  float bfPersonShade(vec3 n) { return .26 + .56 * max(dot(n, normalize(vec3(.3, .85, .45))), 0.) + .06 * n.y; }
  // a card's normal in the world: turned to the viewer and tipped up
  vec3 bfPersonNormal(vec3 toCam) { vec2 h = toCam.xz / max(length(toCam.xz), 1e-3); return normalize(vec3(h.x, .55, h.y)); }
  // a shirt as it looks from afar: figures/people.js CLOTH_F's stripes, checks and folds, averaged (fr: the person's own number)
  vec3 bfShirtFar(vec3 c, float fr) {
    float sn = fract(fr * 7.31), hue = fract(fr * 13.7); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, .84);
    vec3 other = hue < .4 ? vec3(.86, .84, .78) : hue < .7 ? vec3(.05, .07, .13) : mix(vec3(.6, .08, .06), vec3(.75, .5, .08), step(.85, hue));
    c = sn < .2 ? mix(c, other, .42) : sn < .32 ? mix(c, other, .12) : sn > .44 && sn < .56 ? c * .86 : c; return c * .95; }
  vec3 bfTrousersFar(vec3 c) { return mix(vec3(dot(c, vec3(.3, .59, .11))), c, .88) * .96; }
  // the dissolve at the hand-off: the card's share of the pixels at distance d from the camera, the figures' radius r
  float bfCardShare(float d, float r) { return r < .5 ? 1. : smoothstep(r - ${SWAP_M.toFixed(1)}, r + ${SWAP_M.toFixed(1)}, d); }
  uniform float uBfT;
  float bfDoor(vec2 p) { return fract(52.9829189 * fract(dot(floor(p), vec2(.06711056, .00583715))) + uBfT); }`;   // (uBfT: another pattern every frame where the picture is averaged over frames, so no dots stand still)
export const PERSON_UNIFORMS = { uBfT: BLUE_T };

/** The figures' side of it. near: the { value: Vector4(camera, radius) } the cards are dropped within; ease: { value: Vector2 }. */
export function easeToCard(shader, { near, ease, cloth = false, ao = false }) {
  Object.assign(shader.uniforms, PERSON_UNIFORMS); shader.uniforms.uPersonNear = near; shader.uniforms.uPersonEase = ease;
  shader.vertexShader = shader.vertexShader
    .replace(anchor('#include <common>'), `#include <common>\n${PERSON_GLSL}\n  uniform vec2 uPersonEase; uniform vec4 uPersonNear; flat varying vec2 vPerson; varying vec3 vPersonN; vec3 bfFigN; vec3 bfToCam;`)
    .replace(anchor('#include <defaultnormal_vertex>'), `
      { mat4 bfM = modelMatrix * instanceMatrix; bfToCam = cameraPosition - bfM[3].xyz; float d = length(bfToCam);
        vPerson = vec2(mix(${CLOSE}, 1., smoothstep(uPersonEase.x, uPersonEase.y, d)), bfCardShare(d, uPersonNear.w)); vPersonN = bfFigN;
        objectNormal = normalize(mix(normalize(objectNormal), normalize(transpose(mat3(bfM)) * bfPersonNormal(bfToCam)), vPerson.x));${typeof ao === 'string' ? ao : ao ? ' vColor.rgb /= mix(1., max(aAO, .2), vPerson.x);' : ''} }   // (the atlas has no painted corners)
      #include <defaultnormal_vertex>`)
    // (in the shadow of others as its card would be, not in its own: the spot looked up is the card's, moved out of the body)
    .replace(anchor('#include <worldpos_vertex>'), `#include <worldpos_vertex>
      #ifdef USE_SHADOWMAP
        { vec3 bfO = (modelMatrix * instanceMatrix)[3].xyz, bfS = vec3(bfO.x, worldPosition.y, bfO.z);
          #if NUM_DIR_LIGHT_SHADOWS > 0
            mat4 bfD = directionalShadowMatrix[0]; vec3 bfL = normalize(vec3(bfD[0].z, bfD[1].z, bfD[2].z)); bfS += bfL * (bfL.y < 0. ? -2. : 2.);   // (up the sun's ray, whichever way depth runs: the same shade of everything else, none of the person's own)
          #endif
          worldPosition.xyz = mix(worldPosition.xyz, bfS, vPerson.x); }
      #endif`);
  let fs = shader.fragmentShader
    .replace(anchor('#include <common>'), `#include <common>\n${PERSON_GLSL}\n  flat varying vec2 vPerson; varying vec3 vPersonN;`)
    .replace(anchor('#include <color_fragment>'), `
      if (bfDoor(gl_FragCoord.xy) < vPerson.y) discard;
      #include <color_fragment>
      vec3 bfRaw = diffuseColor.rgb;`)
    .replace(anchor('#include <roughnessmap_fragment>'), `${cloth ? 'if (vFm.x > .5) bfRaw = bfShirtFar(bfRaw, vFr); else if (vFm.y > .5) bfRaw = bfTrousersFar(bfRaw);' : ''}
      diffuseColor.rgb = mix(diffuseColor.rgb, bfRaw * ${LIFT} * bfPersonShade(normalize(vPersonN) * (gl_FrontFacing ? 1. : -1.)), vPerson.x);
      #include <roughnessmap_fragment>
      roughnessFactor = mix(roughnessFactor, .9, vPerson.x);`)
    .replace(anchor('#include <lights_physical_fragment>'), `#include <lights_physical_fragment>
      #ifdef USE_SHEEN
        material.sheenColor *= 1. - vPerson.x;
      #endif`);
  shader.fragmentShader = fs;
}
