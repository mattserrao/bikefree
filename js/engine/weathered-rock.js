// Towers of old conglomerate worn round by the weather: no cracks, no courses and no picture of stones on them, only what water and wind leave. Dark runs of water down from every top, a few long level beds,
// rows of small hollows, a pebbled skin close by, dry turf where a head is flat. A placed model asks by its name: "…_vrachos", with letters after it (the towers of Meteora: tools/meteora/rock_kit.py). [meteora treatment, 25 Dec 2026]
// Its colours are the model's own, so the version phones use shows the same rock without the grain.
export const WEATHERED = /_vrachos[a-z]*( |$)/i;

/** one look at the noise on an upright face, stretched as asked: x across (m), y up (m)        (r and g only: the noise's blue is a lace of cells) */
const PARS = /* glsl */`vec4 wrN(vec3 w, vec2 wx, float x, float y){ return texture2D(uNoise, vec2(w.z / x, w.y / y)) * wx.x + texture2D(uNoise, vec2(w.x / x + .37, w.y / y)) * wx.y; }`;
const SKIN = /* glsl */`{ bfRock = 1.; vec3 nG = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)); float far = distance(vW, uCam); vec2 wx = nG.xz * nG.xz; wx = wx * wx; wx /= max(wx.x + wx.y, 1e-4); float up = smoothstep(.45, .80, nG.y), side = 1. - up; vec3 own = diffuseColor.rgb; float leaf = smoothstep(1.08, 1.25, own.g / max(own.r, .004));
  vec4 big = wrN(vW, wx, 140., 190.), mid = wrN(vW, wx, 37., 83.), run = wrN(vW, wx, 13., 410.), thin = wrN(vW, wx, 4.1, 230.), bed = wrN(vW, wx, 520., 23.);
  // water: broad dark curtains that start at the head and at the lips of the beds, thin ones among them
  float wet = smoothstep(.50, .74, run.r * .62 + mid.g * .38), fine = smoothstep(.54, .78, thin.g * .7 + run.g * .3); vec3 c = own * .52 * (.80 + .40 * big.r) * (.93 + .16 * mid.r); c = mix(c, c * vec3(1.10, 1.0, .84), smoothstep(.50, .72, big.g) * .55);
  c *= mix(vec3(1.), vec3(.42, .43, .46), side * (wet * .66 + fine * .30)); c *= mix(1., .86 + .24 * bed.r, side * .8);
  // near: a skin of pebbles set in sand, and hollows in rows along the beds
  float n1 = 1. - smoothstep(26., 120., far), n0 = 1. - smoothstep(6., 34., far); vec4 peb = wrN(vW, wx, 1.9, 1.7), gr = wrN(vW, wx, .47, .45), hol = wrN(vW, wx, 15., 13.); if (up > .01) { peb = mix(peb, texture2D(uNoise, vW.xz / 1.9), up); gr = mix(gr, texture2D(uNoise, vW.xz / .47), up); }
  float pit = smoothstep(.70, .90, hol.g) * smoothstep(.44, .66, bed.g) * side * (1. - smoothstep(160., 420., far)); c *= 1. - .34 * pit; ao *= 1. - .45 * pit; c *= mix(1., .80 + .40 * peb.r, n1 * .75) * mix(1., .84 + .32 * gr.g, n0 * .7);
  vec3 tU = normalize(cross(vec3(0., 1., 0.), nG) + vec3(1e-4, 0., 0.)), tV = cross(nG, tU); const float E = .22; vec4 pa = wrN(vW + tU * E, wx, 1.9, 1.7), pb = wrN(vW + tV * E, wx, 1.9, 1.7), ma = wrN(vW + tU * 1.6, wx, 13., 410.), mb = wrN(vW + tV * 1.2, wx, 520., 23.);
  bfGn = ((peb.r - pa.r) * tU + (peb.r - pb.r) * tV) * 1.5 * n1 * side + ((run.r - ma.r) * tU * 1.5 + (bed.r - mb.r) * tV * 1.9) * side * (1. - smoothstep(300., 1200., far));
  c = mix(c, mix(cDry, cTurf, .4) * (.7 + .6 * peb.r), up * smoothstep(.35, .62, mid.r + (nG.y - .8)) * .8);
  if (leaf > .01) { vec4 l0 = texture2D(uNoise, (vW.xz + vW.y * .7) / 3.1), l1 = texture2D(uNoise, (vW.zx - vW.y) / .83); c = mix(c, own * (.45 + 1.0 * l0.r) * mix(1., .5 + l1.g, n1), leaf); bfGn = mix(bfGn, vec3(l0.g - .5, l1.r - .5, l0.r - .5) * 1.6, leaf); ao = mix(ao, .7 + .3 * l0.r, leaf); }
  diffuseColor.rgb = c; bfGloss = .25; }`;
/** what lit.js dresses the towers' material with (u: the ground's own colours and textures; pars: its helpers) */
export const weathered = (uniforms, pars) => ({ key: 'ad-weathered', uniforms, pars: `vec3 bfGn = vec3(0.); ${pars}${PARS}`, after: SKIN, normal: 'normal = normalize(normal + (viewMatrix * vec4(bfGn, 0.)).xyz);' });
