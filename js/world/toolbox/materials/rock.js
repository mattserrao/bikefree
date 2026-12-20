// The shared rock: what steep ground, road cuts and the crags standing on them are made of. [shared rocks, 19 Dec 2026]
// (owner: "develop the shared rocks"; natural, slightly stylised; every mountain route)
//
//   "rocks": { "kind": "karst" | "bedded" | "granite" | "gneiss" | "schist" | "volcanic", "amount": 0–1.5, "sizeM": 9, "veg": 0–1 (grass on its ledges), "color": "#…", "crags": 0–1.5 (the stones standing out of it; 0: none) }
//
// One picture a kind (tools/rock_textures.py → models/rocks/): its relief's slope in red and green, light and dark in blue. Laid on three times, at sizeM, nearly five times as large and nearly five times as small, on the plane
// the face looks along, so a cliff has cracks at ten metres and beds at a kilometre. The ground's shader (surfaces.js) and the crags (landscape/crags.js) use the same, at the same place: a crag grows out of its hill.
import * as THREE from '../../../../vendor/three.js';

export const ROCK_KINDS = { karst: 'bed', bedded: 'bed', granite: 'mass', gneiss: 'mass', schist: 'blade', volcanic: 'blade' };   // and the family of stones each has (models/rocks/rocks.json)
/** The uniforms a material needs; the picture is neutral until it has come. */
export function rockUniforms(cfg = {}, low = false) {
  const kind = ROCK_KINDS[cfg.kind] ? cfg.kind : 'granite', flat = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); flat.needsUpdate = true;
  const u = { rkTex: { value: flat }, rkP: { value: new THREE.Vector4(0, 1 / (cfg.sizeM || 9), cfg.veg ?? .5, cfg.amount ?? 1) } };
  if (typeof Image !== 'undefined') new THREE.TextureLoader().load(new URL(`../../../../models/rocks/rock-${kind}.webp`, import.meta.url).href, (t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = low ? 1 : 4; t.colorSpace = THREE.NoColorSpace; u.rkTex.value = t; u.rkP.value.x = 1; flat.dispose(); });
  return u;
}
export const ROCK_PARS = /* glsl */`
  uniform sampler2D rkTex; uniform vec4 rkP;   // on, 1 / size, grass on the ledges, amount
  /** q: the place on the face (m); gx, gy: its change a pixel. → the slope of its relief (xy), light and dark (z), a ledge's top (w) */
  vec4 rkFace(vec2 q, vec2 gx, vec2 gy) {
    float s = rkP.y, c = s * .213; q += (textureLod(rkTex, q * .0113, 6.).rg - .5) * 22.;   // (wandering: no bed runs dead level, no tile shows)
    vec3 a = textureGrad(rkTex, q * s, gx * s, gy * s).rgb, b = textureGrad(rkTex, q * c + vec2(.37, .11), gx * c, gy * c).rgb;
    vec3 d = textureGrad(rkTex, q.yx * s * 4.7 + .23, gx.yx * s * 4.7, gy.yx * s * 4.7).rgb;      // (the grain of it, near by)
    return vec4((a.rg - .5) * 1.5 + (b.rg - .5) * 2.2 + (d.gr - .5) * .9, a.b * 2. * mix(1., d.b * 2., .45) * mix(1., b.b * 2., .6), a.g * .45 + b.g * .55); }`;
/** In the ground's shader, at the end of its colours. Reads bp, bfFd, bfWz, bfSl2, bfCliff, bfStone, bfGrassCol, bfDistance, bfSnow; sets rkN and rkK for its normal. */
export const rockGround = (vk) => /* glsl */`
        { vec3 rkX = dFdx(bp), rkY = dFdy(bp); vec2 rkGx = bfWz > .5 ? rkX.zy : rkX.xy, rkGy = bfWz > .5 ? rkY.zy : rkY.xy;
          if (rkP.x > 0. && bfSl2 > .07 && bfDistance < 7000.) {
            vec4 r = rkFace(bfFd, rkGx, rkGy); float far = 1. - smoothstep(4500., 7000., bfDistance);
            float is = ${vk ? 'max(vkRock * (1. - vkScreeMask), bfCliff) * (1. - vkSnowAll)' : 'bfCliff'} * (1. - smoothstep(.5, .8, bfSnow));
            // where the slope is only steep the rock breaks through the turf, in ribs along its beds
            float out_ = smoothstep(.07, .2, bfSl2) * smoothstep(.5, .62, r.z * .34 + bfPatches * .42 + bfSl2 * .55) * (1. - is) * min(1., rkP.w) * (1. - smoothstep(.5, .8, bfSnow))${vk ? ' * (1. - vkSnowAll)' : ''}; diffuseColor.rgb = mix(diffuseColor.rgb, bfStone, out_ * .9); is = max(is, out_);
            float k = is * min(1.2, rkP.w) * far; diffuseColor.rgb *= mix(1., clamp(r.z, .28, 1.75), min(1., k));
            float ledge = smoothstep(.60, .72, r.w) * rkP.z * is * (1. - smoothstep(.62, .85, bfSlope)) * (1. - smoothstep(bfSnowLine - 400., bfSnowLine, bp.y)); diffuseColor.rgb = mix(diffuseColor.rgb, bfGrassCol * (.55 + .5 * r.z), ledge * .75);
            rkN = r.xy * k * (1. - ledge * .6); rkK = k; }
        }`;
export const ROCK_GROUND_NORMAL = /* glsl */`
      if (rkK > .01) { vec3 h = bfWz > .5 ? vec3(0., 0., 1.) : vec3(1., 0., 0.); normal = normalize(normal + (viewMatrix * vec4(h * rkN.x + vec3(0., rkN.y, 0.), 0.)).xyz * (gl_FrontFacing ? 1. : -1.) * .85); }`;
