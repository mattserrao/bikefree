// Snowfields near the road: what a summer snowfield looks like from the saddle. [visual review, round 3, 21 Dec 2026]
// (owner: "Stelvio's snow: still plain" → "textured snowfields … create two new shaders for this specific application")
//
// Over the snow line the ground shader paints one flat white; near the camera (within NEAR_M) this chunk gives it:
//   ripples    wind ripples along the slope's contour (a stretched noise across the fall line)
//   sun cups   a shallow cellular dimpling, a little darker in each cup
//   melt       thin grey streaks down the fall line where melt water runs
//   edges      a dirty grey-brown rim where the snow thins against rock, scree and the road's verge
//   rock       stones and rock showing through on steep or thin snow
// Off unless the scene asks:  "snowfield": { "amount": 0–1, "dirt": "#…" }. Cost: snowy pixels within NEAR_M only —
// one cellular lookup (3 × 3) and three value noises. Draws unchanged; one program variant per scene that asks.

import { HASH_GLSL } from './glsl-noise.js';   // (hw22/vn2, guarded: the ground shader has it already)
export const NEAR_M = 220;

/** GLSL functions (once, beside the ground shader's own). */
export const SNOWFIELD_PARS = /* glsl */`
  ${HASH_GLSL}
  uniform float bfSnowfield; uniform vec3 bfSnowDirt;
  float sfCups(vec2 p) {
    vec2 c = floor(p), u = fract(p); float d1 = 8.;   // (cellular, not value noise)
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)), r = g + hw22(c + g) - u; d1 = min(d1, dot(r, r)); }
    return sqrt(d1);
  }`;

/** GLSL: the colour step, after the snow is laid (bfSnow, and the vista's snow if there is one). */
export const MID_M = 1400;
export const snowfieldColor = (snowK) => /* glsl */`
        {
          float sfS = ${snowK};
          if (bfSnowfield > 0. && sfS > .02 && bfDistance < ${MID_M.toFixed(1)}) {
            float sfNear = 1. - smoothstep(${(NEAR_M * .55).toFixed(1)}, ${NEAR_M.toFixed(1)}, bfDistance), sfMid = 1. - smoothstep(${(MID_M * .65).toFixed(1)}, ${MID_M.toFixed(1)}, bfDistance);
            vec3 sfN = normalize(vBfGroundNormal); vec2 sfD = length(sfN.xz) > .02 ? normalize(sfN.xz) : vec2(1., 0.);   // (the fall line)
            float sfFall = dot(bp.xz, sfD), sfAcross = dot(bp.xz, vec2(-sfD.y, sfD.x)), sfSteep = smoothstep(.25, .75, length(sfN.xz));
            // the mountain's scale (to MID_M): drifts and wind-scoured hollows, rock ribs breaking through, couloir streaks down the fall line
            float sfBig = vn2(bp.xz * .012) * .55 + vn2(bp.xz * .035) * .3 + vn2(bp.xz * .1) * .15;
            float sfRib = smoothstep(.58, .74, vn2(vec2(sfAcross * .03, sfFall * .006) + 2.) * .7 + sfSteep * .35 + (1. - sfS) * .3);
            float sfGully = smoothstep(.6, .9, vn2(vec2(sfAcross * .05, sfFall * .004) + 9.)) * sfSteep;
            vec3 sfCol = diffuseColor.rgb * (.82 + sfBig * .24) * (1. - sfGully * .12);
            sfCol = mix(sfCol, bfRock * (.55 + .35 * vn2(bp.xz * .2)), sfRib * .75);
            // near the road (to NEAR_M): wind ripples, sun cups, melt streaks, the dirty rim, stones through
            if (sfNear > 0.) {
              float sfRip = sin(sfFall * 1.4 + vn2(vec2(sfAcross * .08, sfFall * .2)) * 5.) * .5 + .5;
              float sfCup = smoothstep(.15, .6, sfCups(bp.xz * .8));
              float sfMelt = smoothstep(.72, .95, vn2(vec2(sfAcross * .9, sfFall * .03) + 3.)) * sfSteep;
              float sfThin = 1. - smoothstep(.35, .85, sfS);
              float sfStone = smoothstep(.66, .8, vn2(bp.xz * .45 + 7.) + sfThin * .35 + bfCliff * .4);
              vec3 sfFine = sfCol * (.9 + sfRip * .1) * (.86 + sfCup * .14) * (1. - sfMelt * .25);
              sfFine = mix(sfFine, bfSnowDirt * (.9 + .2 * vn2(bp.xz * 2.3)), sfThin * .6 + sfMelt * .3);
              sfFine = mix(sfFine, bfRock * (.6 + .3 * vn2(bp.xz * 3.1)), sfStone * .7);
              sfCol = mix(sfCol, sfFine, sfNear);
            }
            diffuseColor.rgb = mix(diffuseColor.rgb, sfCol, bfSnowfield * sfMid * sfS);
          }
        }`;
