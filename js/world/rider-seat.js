// The rider's seat, seen from behind for the whole ride: narrower hips that sit on the saddle, two halves with a soft fold between them, matt shorts with a centre seam and two panel lines.
// [rider seat, 31 Dec 2026; riders: "the butt cheeks in this game are wild"] The model's own corners are moved once, as it loads (models/rider.json stays as it is), so the light model, every body, kit and pose follow.
const S = (a, b, t) => { const q = Math.max(0, Math.min(1, (t - a) / (b - a))); return q * q * (3 - 2 * q); };
const AY = .54, AZ = .842, HY = 1.03, HZ = -.165;      // the torso's way from the hips (y, z), and the hips' middle in the resting model
/** Where a corner of the resting model goes. trunk: the body, else a leg.        pure */
export function seatPoint(x, y, z, trunk) {
  const s = x < 0 ? -1 : 1, ax = Math.abs(x);
  if (!trunk) { const w = S(.70, .96, y); return [x - s * w * (.010 + (ax - .092) * .12), y, z]; }
  let u = (y - HY) * AY + (z - HZ) * AZ, d = (y - HY) * AZ - (z - HZ) * AY; const w = 1 - S(.06, .24, u); if (w <= 0) return [x, y, z];      // u: up the back; d: out of the back
  const rear = Math.max(S(.03, .10, d), S(.05, .13, -u)) * (1 - S(-.03, .06, u)), fold = .007 * rear * Math.exp(-((x / .017) ** 2)), r = Math.hypot(u, d) || 1;
  if (d > 0) d *= 1 - .09 * w; if (u < 0) u *= 1 - .07 * w; u -= u / r * fold; d -= d / r * fold;
  return [x * (1 - .13 * w), HY + u * AY + d * AZ, HZ + u * AZ - d * AY];
}
/** Moves a loaded rider's corners and turns their normals with them. ids: { trunk, legR, legL } as in aPart. */
export function fitSeat(g, ids) {
  const P = g.attributes.position.array, N = g.attributes.normal.array, part = g.attributes.aPart.array, h = 1e-3;
  for (let i = 0; i < part.length; i++) {
    const id = part[i] % 64, trunk = id === ids.trunk; if (!trunk && id !== ids.legR && id !== ids.legL) continue;
    const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], q = seatPoint(x, y, z, trunk); if (Math.hypot(q[0] - x, q[1] - y, q[2] - z) < 1e-6) continue;
    const c = [[h, 0, 0], [0, h, 0], [0, 0, h]].map(([a, b, e]) => { const m = seatPoint(x + a, y + b, z + e, trunk), n = seatPoint(x - a, y - b, z - e, trunk); return [m[0] - n[0], m[1] - n[1], m[2] - n[2]]; });
    const X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], [k0, k1, k2] = [X(c[1], c[2]), X(c[2], c[0]), X(c[0], c[1])], n = [N[i * 3], N[i * 3 + 1], N[i * 3 + 2]];
    const o = [0, 1, 2].map((a) => k0[a] * n[0] + k1[a] * n[1] + k2[a] * n[2]), l = Math.hypot(...o) || 1; for (let a = 0; a < 3; a++) { P[i * 3 + a] = q[a]; N[i * 3 + a] = Math.round(o[a] / l * 127); }
  }
  g.computeBoundingSphere(); return g;
}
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
