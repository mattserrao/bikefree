// The rider's seat, seen from behind for the whole ride: matt shorts with a centre seam and two panel lines.
// [rider seat, 31 Dec 2026; riders: "the butt cheeks in this game are wild"] That round also moved the model's corners as it loaded, to narrow the hips of the body made of blobs.
// [riders and fans, 1 Jan 2027] The body is MakeHuman's now and sits as it should: nothing is moved here any more (moving trunk and legs by two rules parted them at the hip).
/** The shorts' cloth: bfShorts is 1 on them (told by the atlas's own black, before any kit colours it), and their seams. */
export const SEAT_GLSL = {
  pars: 'float bfShorts = 0., bfBlack = 0., bfLoose = 0.;',
  mask: `{ vec3 c = bfToSRGB(clamp(diffuseColor.rgb, 0., 1.)); float mx = max(c.r, max(c.g, c.b)), p = floor(vPart + .5); if (p == 4. || p == 7. || p == 8.) bfShorts = 1. - smoothstep(.12, .18, mx); bfBlack = bfShorts; bfLoose = p == 4. ? bfClothAt() : (p == 7. || p == 8.) && uLg.w > .5 && vRest.y > .13 ? 2. : 0.; if (bfLoose > .5) bfShorts = 1.; }`,
  seams: `float bfSeamW = clamp(fwidth(vRest.x), 1e-5, .05);      /* (outside the branch: a derivative inside one is anybody's guess) */
          if (bfShorts > .01 && bfLoose < .5 && floor(vPart + .5) == 4. && vRest.z < -.02) { float ax = abs(vRest.x), w = bfSeamW, a = 1. - smoothstep(.0014, .0014 + w, ax), b = abs(ax - .062 - .30 * max(0., 1.09 - vRest.y)), e = 1. - smoothstep(.0011, .0011 + w, b), near = 1. - smoothstep(.002, .012, w);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * .6, a * near * bfShorts); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 1.5 + .012, e * near * bfShorts * .8); }`,
  rough: 'roughnessFactor = mix(roughnessFactor, .92, bfShorts);',
  dull: 'material.specularColor *= 1. - .6 * bfShorts;',
};
