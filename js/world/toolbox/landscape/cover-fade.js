// The ground cover's fade toward the edge of its reach, in the vertex shader (ground-cover.js sets uCoverFade).
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';   // (T8: a missing anchor throws)

/** [7 Dec] Every frame in the vertex shader (materials with BF_COVER_FADE: grass-cards.js, grass-blades.js): a plant
 *  scaled to nothing between uCoverFade.x and .y m from the camera, and past .z the field thinned to 45 % by .w. */
export const COVER_FADE_GLSL = `
  #if defined(BF_COVER_FADE) && defined(USE_INSTANCING)
  { vec3 bfIp = (modelMatrix * vec4(instanceMatrix[3].xyz, 1.)).xyz; float bfD = distance(bfIp.xz, cameraPosition.xz);
    vec3 bfQ = fract(vec3(bfIp.xzx) * .1031); bfQ += dot(bfQ, bfQ.yzx + 33.33); float bfH = fract((bfQ.x + bfQ.y) * bfQ.z);   // (the shared sin-free hash, hw21, inline)
    float bfKeep = 1. - smoothstep(uCoverFade.z, uCoverFade.w, bfD) * .55;
    transformed *= (1. - smoothstep(uCoverFade.x, uCoverFade.y, bfD)) * smoothstep(0., .08, bfKeep - bfH); }
  #endif`;
export const COVER_FADE_DECL = '#ifdef BF_COVER_FADE\nuniform vec4 uCoverFade;\n#endif';

/** Hooks a cover material's shader: the uniform (the GroundCover's, once it owns the material; far away until then). */
export function coverFade(shader, material) {
  shader.uniforms.uCoverFade = material.userData.coverFade || { value: new THREE.Vector4(1e9, 1e9, 1e9, 1e9) };
  shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\n' + COVER_FADE_DECL)
    .replace(anchor('#include <project_vertex>'), COVER_FADE_GLSL + '\n#include <project_vertex>');
}
