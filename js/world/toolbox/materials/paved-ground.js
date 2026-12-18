// [route polish, 18 Dec 2026] Worn paving (owner, pilot review: "ground texture issues such as Ōsawa"): car parks, sidewalks, forecourts and side
// roads were one flat colour beside a road full of grain. pavedGround(material) lays on any vertex-coloured lit material, in world metres:
// broad fading (8 m), patches (1.5 m), damp and oil stains, hairline cracks near the camera, and the asphalt tile's grit. Walls keep their colour.
// No textures of its own and no draw calls; on Light the grit tile isn't loaded and the rest still shows.
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from './glsl-noise.js';
import { SURFACE_GLSL, surfaceUniforms } from './surface-detail.js';

/** k: how worn (0–1.5). */
export function pavedGround(m, k = 1) {
  const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey?.() || '';
  m.onBeforeCompile = (shader, r) => {
    prev?.call(m, shader, r);
    Object.assign(shader.uniforms, surfaceUniforms());
    shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vPgW; varying float vPgUp;')
      .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
        { vec4 pgP = vec4(transformed, 1.); vec3 pgN = objectNormal;
          #ifdef USE_INSTANCING
            pgP = instanceMatrix * pgP; pgN = mat3(instanceMatrix) * pgN;
          #endif
          vPgW = (modelMatrix * pgP).xyz; vPgUp = abs(normalize(mat3(modelMatrix) * pgN).y); }`);
    shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vPgW; varying float vPgUp;\n${HASH_GLSL}\n${SURFACE_GLSL}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        if (vPgUp > .6) {
          vec2 q = vPgW.xz; float d = length(vPgW - cameraPosition), near = 1. - smoothstep(25., 70., d), K = ${k.toFixed(2)};
          float broad = vn2(q * .12) * .6 + vn2(q * .31 + 7.) * .4, patchy = vn2(q * .68 + 19.) * .6 + vn2(q * 1.9 + 3.) * .4;
          diffuseColor.rgb *= 1. + K * ((broad - .5) * .5 + (patchy - .5) * .24);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.62, .6, .6), K * .75 * smoothstep(.66, .84, vn2(q * .43 + 41.) * .75 + patchy * .25));
          float ridge = abs(vn2(q * .37 + 3.) * .62 + vn2(q * 1.15 + 11.) * .38 - .5);
          diffuseColor.rgb *= 1. - .34 * K * near * (1. - smoothstep(.004, .011, ridge)) * smoothstep(.45, .6, broad);
          diffuseColor.rgb *= 1. + (vn2(q * 9.) * .5 + vn2(q * 23.) * .5 - .5) * .34 * near;
          diffuseColor.rgb *= surfaceDetail(q, 0, 2.2, d, .8);
        }`);
  };
  m.customProgramCacheKey = () => `${prevKey}|paved-ground1-${k}`;
  return m;
}
