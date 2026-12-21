// Cut-face rock: what a road cut looks like from the saddle. [visual review, round 3, 21 Dec 2026]
// (owner: "Chapman's stepped cliffs and the smeared cut faces … create two new shaders for this specific application")
//
// The ground is a height field: a road cut is a few tall, thin triangles, and every plan-view or bedding term
// stretches across them as long streaks (Amalfi km 20.2, Angliru km 11.5). Near the camera this chunk gives the
// face its own structure in the face's plane (the ground shader's bfFd: across the face, and up):
//   blocks    a fracture network (cellular), each block its own shade, the joints between them dark
//   bedding   the beds broken where the joints cross them, so they read as courses of stone, not lines
//   pitting   a fine weathering, darker in the hollows
//   stains    dark water runs down from the top of the face, lichen on the upper, drier blocks
// Off unless the scene asks:  "rocks": { …, "cutFace": 0–1 }  (how strong; Amalfi, Angliru, Sa Calobra, Tremola, Chapman's).
// Cost: on steep pixels within FAR_M only — two cellular lookups (3 × 3) and two value noises. Draws unchanged.

import { HASH_GLSL } from './glsl-noise.js';   // (hw21/hw22/vn2: the ground shader includes HASH_GLSL before this chunk; included again here, guarded)
export const FAR_M = 140;

/** GLSL: the functions (once, with the ground shader's other functions). */
export const CLIFF_FACE_PARS = /* glsl */`
  ${HASH_GLSL}
  uniform float bfCutFace;
  // cellular: (distance to the nearest centre, to the second, the nearest cell's id)
  vec3 cfCells(vec2 p) {
    vec2 i = floor(p), f = fract(p); float d1 = 8., d2 = 8., id = 0.;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 g = vec2(float(x), float(y)), o = hw22(i + g), r = g + o * .9 - f; float d = dot(r, r);
      if (d < d1) { d2 = d1; d1 = d; id = hw21(i + g + 41.); } else if (d < d2) d2 = d;
    }
    return vec3(sqrt(d1), sqrt(d2), id);
  }
  // the face's shade (a multiplier round 1) at q (metres: across, up), and how much of a joint is here (0–1)
  vec2 cfFace(vec2 q, float bedded) {
    vec2 s = q * vec2(.42, .62);                                              // blocks ~2.4 m wide, ~1.6 m tall
    s.y += floor(s.x) * .37 * bedded;                                         // (courses offset where the beds are)
    vec3 c = cfCells(s), c2 = cfCells(q * vec2(1.3, 1.9) + 17.);
    float joint = 1. - smoothstep(.0, .09, c.y - c.x), crack = (1. - smoothstep(.0, .05, c2.y - c2.x)) * .5;
    float block = .86 + c.z * .28;                                            // each block its own shade
    float pit = vn2(q * 3.1) * .6 + vn2(q * 7.7) * .4;
    float stain = smoothstep(.55, .9, vn2(vec2(q.x * .35, q.y * .02) + 5.)) * .22;
    float shade = block * (.9 + pit * .2) * (1. - stain) * (1. - max(joint, crack) * .45);
    return vec2(shade, max(joint, crack));
  }`;

/** GLSL: the colour step, after the ground shader's own cliff colour (bfStone mixed in by bfCliff). */
export const cliffFaceColor = (lichen = '#8f9a72') => /* glsl */`
        if (bfCutFace > 0. && bfCliff > .2 && bfDistance < ${FAR_M.toFixed(1)}) {
          float cfK = bfCutFace * smoothstep(.2, .5, bfCliff) * (1. - smoothstep(${(FAR_M * .6).toFixed(1)}, ${FAR_M.toFixed(1)}, bfDistance));
          vec2 cf = bfBoth ? mix(cfFace(bfFx, 1.), cfFace(bfFz, 1.), bfWz) : cfFace(bfFd, 1.);
          vec3 cfCol = diffuseColor.rgb * cf.x;
          float cfLichen = smoothstep(.62, .8, vn2(bfFd * .5 + 3.)) * (1. - cf.y) * .35;
          cfCol = mix(cfCol, vec3(${hexVec(lichen)}) * dot(diffuseColor.rgb, vec3(.33)) * 1.6, cfLichen);
          diffuseColor.rgb = mix(diffuseColor.rgb, cfCol, cfK);
        }`;

function hexVec(h) { const n = parseInt(h.slice(1), 16); return [(n >> 16) / 255, (n >> 8 & 255) / 255, (n & 255) / 255].map((v) => v.toFixed(3)).join(', '); }
