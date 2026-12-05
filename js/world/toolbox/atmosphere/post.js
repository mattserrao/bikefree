// The frame pipeline for the stylized scenery: the scene renders into an HDR target with its own
// multisampling and a 32-bit float depth buffer (so the renderer can use a reversed depth buffer
// instead of the logarithmic one, which stopped the GPU skipping hidden pixels). The final pass
// tone-maps to the screen. Hero scenery adds a soft bloom on the brightest light (sun glint on the
// sea, the low sun, lamps at night), a gentle grade and a vignette; off on Light detail.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';   // [review 27 Nov] the shared sin-free hash (the contact shading's tap rotation)

// Cartoon ink outlines (lean cartoon look): darken pixels where the depth jumps, near the rider only.
// Read in the final pass from the scene target's depth, so outlines add no full-screen pass of their own.
const inkChunk = /* glsl */`
  uniform sampler2D tDepth; uniform vec2 uInkTexel; uniform vec4 uInk;   // px, strength, threshold, fade (m)
  uniform vec3 uInkFar;   // vista kit ridge ink: strength, threshold, start (m)
  uniform vec2 uNearFar;
  float inkZ(vec2 uv) {
    float d = texture2D(tDepth, uv).x;
    #ifdef USE_LOGARITHMIC_DEPTH_BUFFER
      return exp2(d * log2(uNearFar.y + 1.)) - 1.;
    #else
      return -perspectiveDepthToViewZ(d, uNearFar.x, uNearFar.y);
    #endif
  }
  vec3 applyInk(vec3 col, vec2 uv) {
    if (uInk.y <= 0. && uInkFar.x <= 0.) return col;
    vec2 o = uInkTexel * uInk.x;
    float z = inkZ(uv), zl = inkZ(uv - vec2(o.x, 0.)), zr = inkZ(uv + vec2(o.x, 0.)), zd = inkZ(uv - vec2(0., o.y)), zu = inkZ(uv + vec2(0., o.y));
    float zMin = min(z, min(min(zl, zr), min(zd, zu)));
    // a silhouette: a neighbour at a very different distance, relative to the nearer one (both sides of the edge)
    float jump = max(max(abs(z - zl), abs(z - zr)), max(abs(z - zd), abs(z - zu))) / max(zMin, .5);
    float edge = smoothstep(uInk.z, uInk.z * 2.2, jump) * (1. - smoothstep(uInk.w * .55, uInk.w, zMin));
    vec3 ink = mix(vec3(.035, .04, .06), col * .3, .4);
    col = mix(col, ink, edge * max(uInk.y, 0.));
    // far ridges: a soft line in the ridge's own colour, darker, where one ridge stands in front of another
    float ridge = smoothstep(uInkFar.y, uInkFar.y * 1.8, jump) * smoothstep(uInkFar.z * .6, uInkFar.z, zMin);
    return mix(col, col * .62, ridge * uInkFar.x);
  }`;
// Contact shading (graph worlds, High on laptops and desktops: user, 24 Nov — Zwift parity): a screen-space ambient
// occlusion from the depth alone — 8 taps in a ring sized to ~0.7 m in the world, a neighbour that stands nearer by
// 0.1–2 m shades the pixel. Read in the final pass (no extra pass); fades out by 160 m.
const aoChunk = /* glsl */`${HASH_GLSL}
  // ([render wave 2, V5] a crease must be 10 cm+ deep to shade, up from 4: with the wider 1.3 m ring a road's gentle
  //  sags and the small kinks between its pieces had read as dark bands across it)
  #define AO_DZ0 .1
  #define AO_DZ1 .4
  uniform vec2 uAO;   // strength, world radius (m)
  uniform float uFocal;   // the projection's y scale (px per unit at 1 m: × half the target height)
  float contactAO(vec2 uv, float z) {
    if (uAO.x <= 0. || z > 220.) return 1.;
    float r = uAO.y * uFocal / max(z, 1.);   // the radius in uv
    // pairs of opposite taps: 1/z is linear across a plane on screen, so a flat surface (the road seen low) has the
    // centre on the line between them and shades nothing; a crease (the ground meeting a wall, a car, a kerb) has the
    // centre farther than that line: shaded by how much (0.05–1.5 m)
    float occ = 0., rot = hw21(floor(uv / uInkTexel)) * .785;   // [review 27 Nov] the shared sin-free hash, per texel
    for (int i = 0; i < 6; i++) {   // (12 taps in two rings: user 26 Nov — the contact shading was faint)
      float a = float(i) * .523599 + rot;
      for (int j = 1; j <= 2; j++) {
        vec2 o = vec2(cos(a), sin(a) * uInkTexel.x / uInkTexel.y) * r * float(j) * .5;
        float wa = 1. / max(inkZ(uv + o), .1), wb = 1. / max(inkZ(uv - o), .1);
        float dz = z - 1. / max((wa + wb) * .5, 1e-4);
        occ += smoothstep(AO_DZ0, AO_DZ1, dz) * (1. - smoothstep(.8, 1.6, dz));
      }
    }
    return 1. - uAO.x * min(1., occ / 12. * 1.25) * (1. - smoothstep(120., 220., z));
  }`;
// [render wave 2, S3] the contact shading at half resolution: its own pass (aoMat) writes (shade, view z) to a half-size
// target, and the final pass reads it back through a 4-tap depth-aware upsample — the 2×2 half-size texels round the
// pixel, bilinear weights times how close each texel's depth is to the pixel's, so a shade never bleeds across a
// silhouette. A quarter of the pixels run the 24 depth reads; the final pass makes 4 reads (was 24 at full size).
const aoUpChunk = /* glsl */`
  uniform sampler2D tAO; uniform vec2 uAOTexel; uniform float uAOOn;
  float aoUp(vec2 uv, float z) {
    if (uAOOn <= 0. || z > 220.) return 1.;
    // ([pixel reads, High/Ultra 4 Dec] one bilinear read where the four texels' depths agree with the pixel's — all but
    //  the silhouettes, which take the depth-aware 4-tap below)
    vec2 t1 = texture2D(tAO, uv).rg;
    if (abs(t1.y - z) < .01 * z + .03) return t1.x;
    vec2 p = uv / uAOTexel - .5, f = fract(p), b = (floor(p) + .5) * uAOTexel;
    float s = 0., ws = 0.;
    for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) {
      vec2 t = texture2D(tAO, b + vec2(float(i), float(j)) * uAOTexel).rg;
      float wb = (i == 0 ? 1. - f.x : f.x) * (j == 0 ? 1. - f.y : f.y);
      float wz = 1. / (1. + abs(t.y - z) / (.02 * z + .05));
      float w = wb * wz * wz + 1e-4;
      s += t.x * w; ws += w;
    }
    return s / ws;
  }`;
// Aerial perspective (fidelity plan, step 8): the air between the camera and every pixel, from the depth — thicker
// low down (height fog: valleys, water, the canyon floor), lit by the sun when you look toward it (in-scatter: the
// glow round a low sun, hills going pale and warm against it, cool and blue away from it). Replaces the scenes' linear
// fog on the tiers with the frame pipeline; the sky (depth at the far plane) is left to the sky dome.
const atmoChunk = /* glsl */`
  uniform vec4 uAtmo;        // density (1/m), height falloff (1/m), base height (m), strength (0: off)
  uniform vec3 uSunDirW, uSunCol, uHaze, uCamPos;
  uniform vec2 uAtmoFar;     // [5 Dec] the air thins out from x to y metres (0: off) — a map whose sky dome and horizon ring carry the far haze themselves
  uniform mat4 uInvProj, uCamWorld;
  vec3 atmoWorldDir(vec2 uv) {
    vec4 v = uInvProj * vec4(uv * 2. - 1., 1., 1.); v /= v.w;
    return normalize((uCamWorld * vec4(v.xyz, 0.)).xyz);
  }
  vec3 applyAtmo(vec3 col, vec2 uv, float z) {
    if (uAtmo.w <= 0.) return col;
    vec3 dir = atmoWorldDir(uv);
    float dist = z / max(dot(dir, -normalize(uCamWorld[2].xyz)), .05);   // (z is view depth: the ray is longer off-centre)
    // height fog integrated along the ray: exp(-k (y - base)) from the camera's height to the pixel's
    float k = uAtmo.y, y0 = uCamPos.y - uAtmo.z, dy = dir.y * dist;
    float h = abs(dy) > .01 ? (exp(-k * y0) - exp(-k * (y0 + dy))) / (k * dy) : exp(-k * y0);
    float tau = uAtmo.x * dist * clamp(h, 0., 4.);
    float f = (1. - exp(-tau)) * uAtmo.w;
    if (uAtmoFar.y > 0.) f *= 1. - smoothstep(uAtmoFar.x, uAtmoFar.y, dist);
    float mu = max(dot(dir, uSunDirW), 0.);
    vec3 inscatter = uHaze + uSunCol * (pow(mu, 8.) * .55 + pow(mu, 48.) * .9);
    return mix(col, inscatter, f);
  }`;
// [render wave 1, V4] contrast-adaptive sharpening (after AMD FidelityFX CAS): a 5-tap cross whose negative lobe is
// scaled by how much headroom the neighbourhood's contrast leaves, so flat areas and hard edges are left alone and
// textures in between read crisper. Weights from a tone-mapped luminance proxy (x / (1 + x)), so HDR input works;
// uSharp.x: strength 0–1 (0 = off), uSharp.yz: one texel.
// [render wave 1, V1] bfDither: ±1/255 triangular noise (interleaved-gradient, two offsets) added to the 8-bit
// output: breaks the steps in long smooth gradients (sky, fog, aerial perspective) for no visible noise.
const sharpChunk = /* glsl */`
  uniform vec3 uSharp;
  float bfLumP(vec3 c) { float l = dot(c, vec3(.2126, .7152, .0722)); return l / (1. + l); }
  vec3 casSharpen(sampler2D t, vec2 uv, vec3 e) {
    if (uSharp.x <= 0.) return e;
    vec3 a = texture2D(t, uv - vec2(0., uSharp.z)).rgb, b = texture2D(t, uv - vec2(uSharp.y, 0.)).rgb;
    vec3 d = texture2D(t, uv + vec2(uSharp.y, 0.)).rgb, f = texture2D(t, uv + vec2(0., uSharp.z)).rgb;
    float la = bfLumP(a), lb = bfLumP(b), ld = bfLumP(d), lf = bfLumP(f), le = bfLumP(e);
    float mn = min(le, min(min(la, lb), min(ld, lf))), mx = max(le, max(max(la, lb), max(ld, lf)));
    float amp = sqrt(clamp(min(mn, 1. - mx) / max(mx, 1e-4), 0., 1.));
    float w = -amp / mix(8., 5., uSharp.x);
    return max((e + w * (a + b + d + f)) / (1. + 4. * w), 0.);
  }
  float bfIgn(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
  vec3 bfDither() { return vec3((bfIgn(gl_FragCoord.xy) + bfIgn(gl_FragCoord.xy + vec2(5.588, 9.231)) - 1.) / 255.); }`;

/** [render wave 1, V4] the default sharpening strength (opts.sharpen) for a world's final pass. */
export const SHARPEN = .3;
/** [render wave 2, V7] the bloom chain's levels (a quarter size, then halved each). */
const BLOOM_LEVELS = 5;

// [render wave 4] a pixel's world position from its view depth (z, metres in front of the camera): along the ray through
// it (uInvProj, uCamWorld — set whenever the reprojecting passes are on); shared by the TAA, the motion blur and the capture
const worldAtChunk = /* glsl */`
  vec3 worldAt(vec2 uv, float z) {
    vec4 v = uInvProj * vec4(uv * 2. - 1., 1., 1.); v.xyz /= v.w;
    return (uCamWorld * vec4(v.xyz * (z / max(-v.z, 1e-6)), 1.)).xyz;
  }`;
// [render wave 4] camera motion blur (user, 29 Nov: "subtle, speed-based"): where a pixel was on the screen a frame ago
// (its world position through last frame's view-projection, uPrevVP) gives its motion; the picture averaged along a
// fraction of it (uMB.x: 0 standing still or under ~11 m/s, up to 0.5 — a half-open shutter — by ~20 m/s, scaled to a
// 60 fps frame), at most uMB.y of the screen. Riding straight ahead the motion is ~0 at the centre and grows to the
// edges, so the road ahead stays sharp and the verges streak. The rider and anything within ~6 m (moving with the
// camera, so a camera-only motion is wrong for them) neither blur nor bleed into their neighbours' blur.
const mblurChunk = /* glsl */`
  uniform mat4 uPrevVP; uniform vec2 uMB;
  vec3 mblur(sampler2D t, vec2 uv, vec3 c0) {
    float z = inkZ(uv);
    if (uMB.x <= 0. || z < 6.) return c0;
    vec4 pc = uPrevVP * vec4(worldAt(uv, min(z, 4000.)), 1.);
    if (pc.w <= 0.) return c0;
    vec2 v = (uv - (pc.xy / pc.w * .5 + .5)) * uMB.x * smoothstep(6., 14., z);
    float L = length(v); if (L > uMB.y) v *= uMB.y / L;
    if (length(v / uSharp.yz) < 1.) return c0;   // (under a pixel: none)
    vec3 acc = c0; float n = 1.;
    for (int i = 0; i < 6; i++) {
      vec2 q = uv + v * ((float(i) + .5) / 6. - .5);
      if (inkZ(q) < 6.) continue;
      acc += texture2D(t, q).rgb; n += 1.;
    }
    return acc / n;
  }`;
/**
 * [render wave 4] Screen-space reflections from the last frame (user, 29 Nov: water, and wet roads after rain): a
 * material includes SSR_GLSL with PREV's uniforms and calls bfSSR(world position, reflected direction): the ray marched
 * in the world (24 steps, each 1.4× the last, out to ~1.4 km), each point placed on last frame's screen (bfPrevVP) and tested
 * against its view depth there (PostFX's capture: colour, and the depth in alpha); a hit returns (colour, weight),
 * faded at the screen's edges and the march's end; a miss (0) leaves the material's own sky or planar reflection.
 * Last frame's picture: a frame late, which the eye doesn't see on water, and free of a second render of the scene.
 */
export const PREV = { bfPrevTex: { value: null }, bfPrevVP: { value: new THREE.Matrix4() }, bfPrevV: { value: new THREE.Matrix4() }, bfPrevOn: { value: 0 } };
export const SSR_GLSL = /* glsl */`
  uniform sampler2D bfPrevTex; uniform mat4 bfPrevVP, bfPrevV; uniform float bfPrevOn;
  vec4 bfSSR(vec3 P, vec3 R) {
    if (bfPrevOn < .5) return vec4(0.);
    float t = .6;
    for (int i = 0; i < 24; i++) {
      vec3 q = P + R * t;
      vec4 c = bfPrevVP * vec4(q, 1.);
      if (c.w <= 0.) break;
      vec2 uv = c.xy / c.w * .5 + .5;
      if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) break;
      vec4 s = texture2D(bfPrevTex, uv);
      float dz = -(bfPrevV * vec4(q, 1.)).z - s.a;
      if (dz > 0. && dz < max(1., t * .4)) {
        vec2 e = min(uv, 1. - uv);
        return vec4(s.rgb, smoothstep(0., .08, min(e.x, e.y)) * (1. - smoothstep(18., 23., float(i))));
      }
      t *= 1.4;
    }
    return vec4(0.);
  }
  // ([hh water] a mountain lake mirrors cliffs kilometres off: the same march, longer strides — 26 steps out to ~4 km)
  vec4 bfSSRFar(vec3 P, vec3 R) {
    if (bfPrevOn < .5) return vec4(0.);
    float t = 1.;
    for (int i = 0; i < 26; i++) {
      vec3 q = P + R * t;
      vec4 c = bfPrevVP * vec4(q, 1.);
      if (c.w <= 0.) break;
      vec2 uv = c.xy / c.w * .5 + .5;
      if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) break;
      vec4 s = texture2D(bfPrevTex, uv);
      float dz = -(bfPrevV * vec4(q, 1.)).z - s.a;
      if (dz > 0. && dz < max(1.5, t * .45)) {
        vec2 e = min(uv, 1. - uv);
        return vec4(s.rgb, smoothstep(0., .06, min(e.x, e.y)) * (1. - smoothstep(22., 25., float(i))));
      }
      t *= 1.4;
    }
    return vec4(0.);
  }`;

const inkUniforms = () => ({ uAtmo: { value: new THREE.Vector4() }, uAtmoFar: { value: new THREE.Vector2() }, uSunDirW: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color() }, uHaze: { value: new THREE.Color() }, uCamPos: { value: new THREE.Vector3() }, uInvProj: { value: new THREE.Matrix4() }, uCamWorld: { value: new THREE.Matrix4() }, tShaft: { value: null }, uShaft: { value: 0 }, uAO: { value: new THREE.Vector2() }, uFocal: { value: 1 }, tDepth: { value: null }, uInkTexel: { value: new THREE.Vector2() }, uInk: { value: new THREE.Vector4() }, uInkFar: { value: new THREE.Vector3() }, uNearFar: { value: new THREE.Vector2() }, uSharp: { value: new THREE.Vector3() }, uDither: { value: 1 }, tAO: { value: null }, uAOTexel: { value: new THREE.Vector2() }, uAOOn: { value: 0 }, uPrevVP: { value: new THREE.Matrix4() }, uMB: { value: new THREE.Vector2() } });

const quadVertex = /* glsl */`
  varying vec2 vUv;
  void main() { vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`;

export class PostFX {
  constructor(renderer, { samples = 4 } = {}) {
    this.renderer = renderer;
    this.samples = samples;
    // hero scenery: linear HDR, tone-mapped by the composite pass
    this.scene = null;
    // everything else (and Light detail): 8-bit, with the materials tone-mapping and encoding sRGB
    // themselves exactly as they would drawing straight to the canvas (three does that for an XR target),
    // so the look is unchanged and the copy to the screen is a plain blit
    this.plain = null;
    this._size = [2, 2];
    // [review 27 Nov] the quarter-size half-float targets (a, b: bloom; c, d: sun shafts) made on first use (_q): the
    // plain path never draws into them; and only the path in use keeps its full-size target (_target drops the other)
    this.a = this.b = this.c = this.d = null;
    this._w = this._h = 2;
    const tri = new THREE.BufferGeometry();
    tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.geometry = tri;
    this.camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.bright = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null }, uThreshold: { value: 1.1 }, uTexel: { value: new THREE.Vector2() } },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        uniform sampler2D tSrc; uniform float uThreshold; uniform vec2 uTexel; varying vec2 vUv;
        void main() {
          // 4-tap downsample, keep only what is brighter than the threshold (soft knee)
          vec3 c = (texture2D(tSrc, vUv + uTexel * vec2(-1., -1.)).rgb + texture2D(tSrc, vUv + uTexel * vec2(1., -1.)).rgb
                  + texture2D(tSrc, vUv + uTexel * vec2(-1., 1.)).rgb + texture2D(tSrc, vUv + uTexel * vec2(1., 1.)).rgb) * .25;
          float l = max(c.r, max(c.g, c.b));
          float k = smoothstep(uThreshold * .7, uThreshold * 1.4, l);
          gl_FragColor = vec4(min(c * k, vec3(8.)), 1.);
        }`,
      depthTest: false, depthWrite: false,
    });
    this.blur = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null }, uDir: { value: new THREE.Vector2() } },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        uniform sampler2D tSrc; uniform vec2 uDir; varying vec2 vUv;
        void main() {
          vec3 c = texture2D(tSrc, vUv).rgb * .227;
          c += (texture2D(tSrc, vUv + uDir * 1.385).rgb + texture2D(tSrc, vUv - uDir * 1.385).rgb) * .316;
          c += (texture2D(tSrc, vUv + uDir * 3.231).rgb + texture2D(tSrc, vUv - uDir * 3.231).rgb) * .07;
          gl_FragColor = vec4(c, 1.);
        }`,
      depthTest: false, depthWrite: false,
    });
    this.composite = new THREE.ShaderMaterial({
      uniforms: { tScene: { value: null }, tBloom: { value: null }, uBloom: { value: .32 }, uVignette: { value: .22 }, uWarm: { value: 0 }, tExpo: { value: null }, uExpoOn: { value: 0 }, uFlare: { value: new THREE.Vector4() }, ...inkUniforms() },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        #include <packing>
        uniform sampler2D tScene; uniform sampler2D tBloom; uniform float uBloom; uniform float uVignette; uniform float uWarm; varying vec2 vUv;
        ${inkChunk}
        ${aoUpChunk}
        ${atmoChunk}
        ${sharpChunk}
        ${worldAtChunk}
        ${mblurChunk}
        uniform sampler2D tShaft; uniform float uShaft; uniform float uDither;
        uniform sampler2D tExpo; uniform float uExpoOn;
        uniform vec4 uFlare;   // [vivid] the sun on screen (uv), strength, aspect
        // [vivid, 29 Nov] riding into the sun (the Zwift reference): a warm halo round it and a few faint ghosts along the
        // line through the centre — analytic, in this pass (no texture, no extra pass)
        vec3 bfFlare(vec2 uv) {
          vec2 sp = uFlare.xy, toC = vec2(.5) - sp, A = vec2(uFlare.w, 1.);
          // (how much of the sun is showing: sky depth at five taps round it — none behind a hill or a crown)
          float vis = 0.;
          for (int k = 0; k < 5; k++) { vec2 o = k == 0 ? vec2(0.) : vec2(k == 1 ? .012 : k == 2 ? -.012 : 0., k == 3 ? .012 : k == 4 ? -.012 : 0.); vis += step(.99999, texture2D(tDepth, clamp(sp + o, .001, .999)).x); }
          vis /= 5.; if (vis <= 0.) return vec3(0.);
          float dd = length((uv - sp) * A);
          vec3 f = vec3(1., .82, .55) * (exp(-dd * 9.) * .1 + exp(-dd * 30.) * .45);
          float g1 = smoothstep(.07, .03, length((uv - (sp + toC * .7)) * A)), g2 = smoothstep(.04, .015, length((uv - (sp + toC * 1.3)) * A));
          float g3 = smoothstep(.12, .09, length((uv - (sp + toC * 1.75)) * A)) - smoothstep(.09, .06, length((uv - (sp + toC * 1.75)) * A));
          f += vec3(.55, .75, 1.) * g1 * .05 + vec3(1., .7, .45) * g2 * .07 + vec3(.6, 1., .7) * max(g3, 0.) * .04;
          return f * uFlare.z * vis;
        }
        void main() {
          vec3 c0 = texture2D(tScene, vUv).rgb, c = uMB.x > 0. ? mblur(tScene, vUv, c0) : c0;
          c = casSharpen(tScene, vUv, c);
          if (uAOOn > 0.) c *= aoUp(vUv, inkZ(vUv));
          if (uAtmo.w > 0. && texture2D(tDepth, vUv).x < .99999) c = applyAtmo(c, vUv, inkZ(vUv));
          if (uShaft > 0.) c += texture2D(tShaft, vUv).rgb * uShaft;
          if (uFlare.z > 0.) c += bfFlare(vUv) * uSunCol;
          c = applyInk(c, vUv) + texture2D(tBloom, vUv).rgb * uBloom;
          // [render wave 3, V8] the eye's adaptation: the quick mean against the slow one, ×0.7, within ±0.5 stop
          if (uExpoOn > 0.) { vec2 e = texelFetch(tExpo, ivec2(0), 0).rg; c *= exp2(clamp((e.y - e.x) * .7, -.5, .5)); }
          // grade: a touch more contrast and colour, warm highlights in low sun
          float l = dot(c, vec3(.2126, .7152, .0722));
          c = mix(vec3(l), c, 1.08);
          c *= mix(vec3(1.), vec3(1.04, 1., .95), uWarm * smoothstep(.2, 1.2, l));
          vec2 d = vUv - .5;
          c *= 1. - uVignette * smoothstep(.25, .85, dot(d, d) * 2.2);
          gl_FragColor = vec4(c, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          gl_FragColor.rgb += bfDither() * uDither;
        }`,
      depthTest: false, depthWrite: false, toneMapped: true,
    });
    this.copy = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null }, uFxaa: { value: 0 }, ...inkUniforms() },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        #include <packing>
        uniform sampler2D tSrc; uniform float uFxaa; varying vec2 vUv;
        ${inkChunk}
        ${aoUpChunk}
        ${sharpChunk}
        uniform mat4 uInvProj, uCamWorld;
        ${worldAtChunk}
        ${mblurChunk}
        // [render wave 3, V6] FXAA (the classic console pass: an edge's direction from four corner taps, a short blur
        // along it, kept only where it stays inside the neighbourhood's range) — phones on Light, which draw no MSAA
        vec3 fxaa(vec2 uv) {
          vec2 px = uSharp.yz; vec3 W = vec3(.299, .587, .114);
          vec3 nw = texture2D(tSrc, uv + vec2(-1., -1.) * px).rgb, ne = texture2D(tSrc, uv + vec2(1., -1.) * px).rgb;
          vec3 sw = texture2D(tSrc, uv + vec2(-1., 1.) * px).rgb, se = texture2D(tSrc, uv + vec2(1., 1.) * px).rgb, m = texture2D(tSrc, uv).rgb;
          float lNW = dot(nw, W), lNE = dot(ne, W), lSW = dot(sw, W), lSE = dot(se, W), lM = dot(m, W);
          float lMin = min(lM, min(min(lNW, lNE), min(lSW, lSE))), lMax = max(lM, max(max(lNW, lNE), max(lSW, lSE)));
          if (lMax - lMin < max(.0312, lMax * .125)) return m;
          vec2 dir = vec2(-((lNW + lNE) - (lSW + lSE)), (lNW + lSW) - (lNE + lSE));
          float red = max((lNW + lNE + lSW + lSE) * .03125, 1. / 128.);
          dir = clamp(dir / (min(abs(dir.x), abs(dir.y)) + red), -8., 8.) * px;
          vec3 a = .5 * (texture2D(tSrc, uv + dir * (1. / 3. - .5)).rgb + texture2D(tSrc, uv + dir * (2. / 3. - .5)).rgb);
          vec3 b = a * .5 + .25 * (texture2D(tSrc, uv - dir * .5).rgb + texture2D(tSrc, uv + dir * .5).rgb);
          float lB = dot(b, W);
          return lB < lMin || lB > lMax ? a : b;
        }
        void main() { vec4 c = texture2D(tSrc, vUv); vec3 o = uFxaa > .5 ? fxaa(vUv) : applyInk(casSharpen(tSrc, vUv, uMB.x > 0. ? mblur(tSrc, vUv, c.rgb) : c.rgb), vUv); if (uAOOn > 0.) o *= aoUp(vUv, inkZ(vUv)); gl_FragColor = vec4(o, c.a); }`,   // (Balanced's lite pass: the contact shading on the plain picture; [V4] sharpened)
      depthTest: false, depthWrite: false, toneMapped: false,
    });
    // sun shafts (step 8): the sky's bright pixels near the sun, smeared toward it (radial blur at a quarter size)
    this.shaftMat = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null }, tDepth: { value: null }, uSun: { value: new THREE.Vector2(.5, .5) }, uSunCol: { value: new THREE.Color() }, uFirst: { value: 1 } },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        uniform sampler2D tSrc, tDepth; uniform vec2 uSun; uniform vec3 uSunCol; uniform float uFirst; varying vec2 vUv;
        float src(vec2 uv) {
          if (uFirst < .5) return texture2D(tSrc, uv).r;
          float sky = step(.99999, texture2D(tDepth, uv).x);
          return sky * max(0., 1. - distance(uv, uSun) * 2.2);
        }
        void main() {
          vec2 d = (vUv - uSun) * (uFirst > .5 ? .55 : .3) / 16.;
          float acc = 0., w = 1.;
          vec2 uv = vUv;
          for (int i = 0; i < 16; i++) { acc += src(uv) * w; w *= .94; uv -= d; }
          acc /= 9.;
          gl_FragColor = uFirst > .5 ? vec4(vec3(acc), 1.) : vec4(uSunCol * acc, 1.);
        }`,
      depthTest: false, depthWrite: false,
    });
    // [render wave 2, S3] the contact shading's own half-size pass: (shade, view z)
    this.aoMat = new THREE.ShaderMaterial({
      uniforms: { ...inkUniforms(), uFullTexel: { value: new THREE.Vector2() } },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        #include <packing>
        varying vec2 vUv;
        ${inkChunk}
        ${aoChunk}
        uniform vec2 uFullTexel;
        // (at one full-size texel's centre — the top-left of the 2×2 block — not the block's middle: the depth is read
        //  nearest, and a sample on the texel boundary picked either row, so the stored depth and the shade disagreed by
        //  a row at a grazing angle: bands across the road in the upsample)
        void main() { vec2 uv = (floor(vUv / uFullTexel - .5) + .5) * uFullTexel; float z = inkZ(uv); gl_FragColor = vec4(contactAO(uv, z), z, 0., 1.); }`,
      depthTest: false, depthWrite: false,
    });
    // [render wave 2, V7] the bloom as a mip chain (dual filter): the bright pass at a quarter size, halved four more
    // times (5 taps each), then added back up the chain (8 taps each, each level mixed with the one below), so the
    // glow has a wide, soft falloff. Fewer quarter-size passes than the four blurs it replaces.
    this.bloomDown = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() } },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        uniform sampler2D tSrc; uniform vec2 uTexel; varying vec2 vUv;
        void main() {
          vec2 h = uTexel * .5;
          vec3 c = texture2D(tSrc, vUv).rgb * 4.;
          c += texture2D(tSrc, vUv - h).rgb + texture2D(tSrc, vUv + h).rgb;
          c += texture2D(tSrc, vUv + vec2(h.x, -h.y)).rgb + texture2D(tSrc, vUv - vec2(h.x, -h.y)).rgb;
          gl_FragColor = vec4(c / 8., 1.);
        }`,
      depthTest: false, depthWrite: false,
    });
    this.bloomUp = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null }, tBase: { value: null }, uTexel: { value: new THREE.Vector2() }, uMix: { value: .65 } },
      vertexShader: quadVertex,
      fragmentShader: /* glsl */`
        uniform sampler2D tSrc, tBase; uniform vec2 uTexel; uniform float uMix; varying vec2 vUv;
        void main() {
          vec2 h = uTexel * .5;
          vec3 c = texture2D(tSrc, vUv + vec2(-h.x * 2., 0.)).rgb + texture2D(tSrc, vUv + vec2(h.x * 2., 0.)).rgb
                 + texture2D(tSrc, vUv + vec2(0., -h.y * 2.)).rgb + texture2D(tSrc, vUv + vec2(0., h.y * 2.)).rgb;
          c += (texture2D(tSrc, vUv + h).rgb + texture2D(tSrc, vUv - h).rgb
              + texture2D(tSrc, vUv + vec2(h.x, -h.y)).rgb + texture2D(tSrc, vUv - vec2(h.x, -h.y)).rgb) * 2.;
          gl_FragColor = vec4(mix(texture2D(tBase, vUv).rgb, c / 12., uMix), 1.);
        }`,
      depthTest: false, depthWrite: false,
    });
    this.atmo = null;
    // [render wave 3, V8] auto-exposure (user, 29 Nov: "Subtle, ±0.5 stop"): the frame's mean log luminance (a 32 × 32
    // sample of the scene), then two running means in a 1 × 1 target — a quick one (~1.5 s: the eye adapting) and a slow
    // one (~40 s: what this map and this light look like) — and the composite scales the picture by how far the quick
    // one is from the slow one, partly (×0.7) and at most half a stop either way: a tunnel or the woods' shade a little
    // brighter, riding into the low sun a little darker, the map's own tuned exposure kept on average
    this.lumMat = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null } }, vertexShader: quadVertex, depthTest: false, depthWrite: false,
      fragmentShader: /* glsl */`
        uniform sampler2D tSrc; varying vec2 vUv;
        void main() {
          float s = 0.;
          for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) {
            vec3 c = texture2D(tSrc, vUv + (vec2(float(i), float(j)) - .5) / 64.).rgb;
            s += log2(max(dot(c, vec3(.2126, .7152, .0722)), 1e-4));
          }
          gl_FragColor = vec4(s * .25, 0., 0., 1.);
        }` });
    this.adaptMat = new THREE.ShaderMaterial({
      uniforms: { tLum: { value: null }, tPrev: { value: null }, uK: { value: new THREE.Vector3(1, 1, 1) } }, vertexShader: quadVertex, depthTest: false, depthWrite: false,
      fragmentShader: /* glsl */`
        uniform sampler2D tLum, tPrev; uniform vec3 uK;   // quick blend, slow blend, 1: start afresh
        void main() {
          float m = 0.;
          for (int i = 0; i < 32; i++) for (int j = 0; j < 32; j++) m += texelFetch(tLum, ivec2(i, j), 0).r;
          m /= 1024.;
          vec2 p = texelFetch(tPrev, ivec2(0), 0).rg;
          if (uK.z > .5) p = vec2(m);
          gl_FragColor = vec4(mix(p.x, m, uK.x), mix(p.y, m, uK.y), 0., 1.);
        }` });
    // [render wave 4] temporal anti-aliasing (user, 29 Nov: an optional toggle, More graphics, off by default): the camera
    // jittered by a sub-pixel each frame (Halton 2, 3: 8 places), and this frame's picture blended into the history
    // reprojected to where each pixel was last frame (90 % history) — the history first clamped to this frame's 3 × 3
    // neighbourhood, so what moved or appeared doesn't ghost; a pixel off last frame's screen, or within ~8 m (the rider,
    // who moves with the camera), takes more of this frame
    this.taaMat = new THREE.ShaderMaterial({
      uniforms: { tCur: { value: null }, tHist: { value: null }, uReset: { value: 1 }, ...inkUniforms() }, vertexShader: quadVertex, depthTest: false, depthWrite: false,
      fragmentShader: /* glsl */`
        #include <packing>
        uniform sampler2D tCur, tHist; uniform float uReset; uniform mat4 uInvProj, uCamWorld, uPrevVP; varying vec2 vUv;
        ${inkChunk}
        ${worldAtChunk}
        vec3 tm(vec3 c) { return c / (1. + max(c.r, max(c.g, c.b))); }   // (blended in a tone-mapped space: no fireflies)
        vec3 itm(vec3 c) { return c / max(1. - max(c.r, max(c.g, c.b)), 1e-3); }
        // (the history read through a Catmull-Rom filter in 5 bilinear taps — a plain bilinear read blurs it a little more
        //  every frame it's carried)
        vec3 histAt(vec2 uv) {
          vec2 sz = 1. / uInkTexel, p = uv * sz, c = floor(p - .5) + .5, f = p - c;
          vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f);
          vec2 w12 = w1 + w2, t0 = (c - 1.) * uInkTexel, t3 = (c + 2.) * uInkTexel, t12 = (c + w2 / w12) * uInkTexel;
          vec3 r = texture2D(tHist, vec2(t12.x, t0.y)).rgb * w12.x * w0.y + texture2D(tHist, vec2(t0.x, t12.y)).rgb * w0.x * w12.y
                 + texture2D(tHist, t12).rgb * w12.x * w12.y + texture2D(tHist, vec2(t3.x, t12.y)).rgb * w3.x * w12.y + texture2D(tHist, vec2(t12.x, t3.y)).rgb * w12.x * w3.y;
          return max(r / (w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y), 0.);
        }
        void main() {
          vec2 px = uInkTexel;
          vec3 c = tm(texture2D(tCur, vUv).rgb), mn = c, mx = c;
          for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) {
            if (i == 0 && j == 0) continue;
            vec3 n = tm(texture2D(tCur, vUv + vec2(float(i), float(j)) * px).rgb); mn = min(mn, n); mx = max(mx, n);
          }
          float z = inkZ(vUv);
          vec4 pc = uPrevVP * vec4(worldAt(vUv, min(z, 4000.)), 1.);
          vec2 puv = pc.xy / pc.w * .5 + .5;
          float w = uReset > .5 || pc.w <= 0. || puv.x < 0. || puv.y < 0. || puv.x > 1. || puv.y > 1. ? 1. : mix(.35, .1, smoothstep(5., 9., z));
          vec3 h = clamp(tm(histAt(puv)), mn, mx);
          gl_FragColor = vec4(itm(mix(h, c, w)), 1.);
        }` });
    // [render wave 4] the reflections' capture: last frame's picture at half size (a quarter on phones) with each pixel's
    // view depth in alpha — linear colour (the plain path's encoded picture decoded), for SSR_GLSL
    this.capMat = new THREE.ShaderMaterial({
      uniforms: { tSrc: { value: null }, uDecode: { value: 0 }, ...inkUniforms() }, vertexShader: quadVertex, depthTest: false, depthWrite: false,
      fragmentShader: /* glsl */`
        #include <packing>
        uniform sampler2D tSrc; uniform float uDecode; varying vec2 vUv;
        ${inkChunk}
        void main() {
          vec3 c = texture2D(tSrc, vUv).rgb;
          if (uDecode > .5) c = mix(c * .0773993808, pow(c * .9478672986 + .0521327014, vec3(2.4)), step(.04045, c));
          gl_FragColor = vec4(min(c, vec3(16.)), inkZ(vUv));
        }` });
    this.taa = false; this.reflect = false; this._frame = 0;
    this._prevVP = new THREE.Matrix4(); this._vp = new THREE.Matrix4(); this._prevPos = new THREE.Vector3(); this._hasPrev = false;
    this.quad = new THREE.Mesh(tri, this.bright);
    this.quad.frustumCulled = false;
    this.quadScene = new THREE.Scene(); this.quadScene.add(this.quad);
  }

  /** A quarter-size half-float target (a–d), made the first time it's drawn into. */
  _q(key) { return (this[key] ||= new THREE.WebGLRenderTarget(this._w, this._h, { type: THREE.HalfFloatType, depthBuffer: false })); }
  /** [render wave 2, S3] the half-size (shade, view z) target of the contact shading. */
  _aoT() {
    const w = Math.max(2, Math.ceil(this._size[0] / 2)), h = Math.max(2, Math.ceil(this._size[1] / 2));
    if (this.aoT && (this.aoT.width !== w || this.aoT.height !== h)) this.aoT.setSize(w, h);
    return (this.aoT ||= new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, format: THREE.RGFormat, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }));
  }
  /** [render wave 2, V7] the bloom chain's level k (0: a quarter size), down ('d') or up ('u'). */
  _bl(k, kind) {
    const key = `bl${kind}${k}`, w = Math.max(2, Math.floor(this._w / 2 ** k)), h = Math.max(2, Math.floor(this._h / 2 ** k));
    if (this[key] && (this[key].width !== w || this[key].height !== h)) this[key].setSize(w, h);
    return (this[key] ||= new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false }));
  }
  _blKeys() { const out = []; for (let k = 0; k < BLOOM_LEVELS; k++) out.push(`bld${k}`, `blu${k}`); return out; }
  _drop(keys) { for (const key of keys) if (this[key]) { this[key].depthTexture?.dispose(); this[key].dispose(); this[key] = null; } }

  /** [render wave 3, S10] The scene targets' MSAA samples (2 on a Retina screen: render-core msaaFor); the targets are
   *  made again at the next frame when it changes. */
  setSamples(n) { if (n === this.samples) return; this.samples = n; this._drop(['scene', 'plain']); }

  _target(hdr) {
    const key = hdr ? 'scene' : 'plain';
    if (!this[key]) {
      // [review 27 Nov] the path changed (a detail level, a hero scene): the other path's target (full size, MSAA,
      // float depth) freed, and the quarter-size ones with the graded path
      this._drop([hdr ? 'plain' : 'scene']); if (!hdr) { this._drop(['a', 'b', 'c', 'd', ...this._blKeys()]); this.composite.uniforms.tShaft.value = null; }
      const t = new THREE.WebGLRenderTarget(this._size[0], this._size[1], {
        type: hdr ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: true, samples: this.samples,
        // 32-bit float depth: what makes the reversed depth buffer precise out to the horizon
        depthTexture: new THREE.DepthTexture(this._size[0], this._size[1], THREE.FloatType) });
      t.resolveDepthBuffer = !!this.ink || !!this.ao || !!this.atmo || this.taa || this.reflect || this._mbOn;   // read back only for the cartoon outlines and the contact shading
      if (!hdr) {
        t.isXRRenderTarget = true; t.texture.colorSpace = THREE.SRGBColorSpace;
        t.texture.internalFormat = 'RGBA8';   // holds the already-encoded values as they are: no decode on the blit
      }
      this[key] = t;
    }
    return this[key];
  }

  /**
   * Cartoon ink outlines: { px, strength, thresh, fadeM }, or null for none. Drawn in the final pass from
   * the scene's depth (which is then resolved from the multisampled target, the only extra cost).
   */
  setInk(ink) {
    if (!!ink !== !!this.ink) this._drop(['scene', 'plain']);
    this.ink = ink || null;
  }

  /** Aerial perspective and sun shafts: { density, falloff, baseY, strength, haze, shafts }, or null (off). The world's
   *  scene fog should stand back when this is on (the post pass is the air then). Needs the scene's depth (resolved). */
  setAtmosphere(a) {
    if (!!a !== !!this.atmo) this._drop(['scene', 'plain']);
    this.atmo = a || null;
  }

  /** Contact shading: { strength, radiusM }, or null. */
  setAO(ao) {
    if (!!ao !== !!this.ao) this._drop(['scene', 'plain', 'aoT']);
    this.ao = ao || null;
  }

  /** [render wave 4] Temporal anti-aliasing on or off (More graphics' TAA). */
  setTAA(on) { on = !!on; if (on === this.taa) return; this.taa = on; this._drop(['scene', 'plain', 'taaA', 'taaB']); this._taaReset = true; }
  /** [render wave 4] The reflections' capture of each frame (PREV) on or off: a world with water or a wet road on screen. */
  setReflect(on) {
    on = !!on; if (on === this.reflect) return; this.reflect = on;
    if (!on) { this._drop(['capT']); PREV.bfPrevOn.value = 0; PREV.bfPrevTex.value = null; }
    this._drop(['scene', 'plain']);
  }
  /** (the depth read back, and the camera's matrices, for the passes that reproject) */
  _camUniforms(u, target, camera) {
    u.tDepth.value = target.depthTexture; u.uNearFar.value.set(camera.near, camera.far);
    u.uInkTexel.value.set(1 / this._size[0], 1 / this._size[1]);
    u.uInvProj.value.copy(camera.projectionMatrixInverse); u.uCamWorld.value.copy(camera.matrixWorld);
    u.uPrevVP.value.copy(this._prevVP);
  }
  _histT(key) {
    if (this[key] && (this[key].width !== this._size[0] || this[key].height !== this._size[1])) this[key].setSize(this._size[0], this._size[1]);
    return (this[key] ||= new THREE.WebGLRenderTarget(this._size[0], this._size[1], { type: THREE.HalfFloatType, depthBuffer: false }));
  }

  _inkUniforms(material, target, camera) {
    const u = material.uniforms, ink = this.ink;
    if (this.atmo && u.uAtmo) {
      const a = this.atmo;
      u.tDepth.value = target.depthTexture; u.uNearFar.value.set(camera.near, camera.far);
      u.uAtmo.value.set(a.density, a.falloff, a.baseY, a.strength ?? 1);
      if (u.uAtmoFar) { if (a.farM > 0) u.uAtmoFar.value.set(a.farM * .75, a.farM); else u.uAtmoFar.value.set(0, 0); }
      u.uSunDirW.value.copy(a.sunDir); u.uSunCol.value.copy(a.sunColor); u.uHaze.value.copy(a.haze); u.uCamPos.value.copy(camera.position);
      u.uInvProj.value.copy(camera.projectionMatrixInverse); u.uCamWorld.value.copy(camera.matrixWorld);
    } else if (u.uAtmo) u.uAtmo.value.set(0, 0, 0, 0);
    if (this.ao) {
      u.tDepth.value = target.depthTexture; u.uInkTexel.value.set(1 / this._size[0], 1 / this._size[1]); u.uNearFar.value.set(camera.near, camera.far);
      u.uAO.value.set(this.ao.strength, this.ao.radiusM); u.uFocal.value = camera.projectionMatrix.elements[5] * .5;
      if (u.tAO && this.aoT) { u.tAO.value = this.aoT.texture; u.uAOTexel.value.set(1 / this.aoT.width, 1 / this.aoT.height); u.uAOOn.value = 1; }
    } else { u.uAO.value.set(0, 1); if (u.uAOOn) u.uAOOn.value = 0; }
    if (!ink) { u.uInk.value.set(0, 0, 1, 1); u.uInkFar.value.set(0, 1, 1); return; }
    const ratio = this.renderer.getPixelRatio();
    u.tDepth.value = target.depthTexture;
    u.uInkTexel.value.set(1 / this._size[0], 1 / this._size[1]);
    u.uInk.value.set(ink.px * ratio, ink.strength, ink.thresh, ink.fadeM);
    if (ink.ridge) u.uInkFar.value.set(ink.ridge.strength, ink.ridge.thresh, ink.ridge.startM); else u.uInkFar.value.set(0, 1, 1);
    u.uNearFar.value.set(camera.near, camera.far);
  }

  /** MSAA samples for the scene pass (by detail level). */
  setSamples(samples) {
    if (this.samples === samples) return;
    this.samples = samples;
    this._drop(['scene', 'plain']);
  }

  setSize(width, height) {
    width = Math.max(2, Math.floor(width)); height = Math.max(2, Math.floor(height));
    this._size = [width, height]; this._taaReset = true;
    this.scene?.setSize(width, height); this.plain?.setSize(width, height);
    const w = Math.max(2, Math.floor(width / 4)), h = Math.max(2, Math.floor(height / 4));
    for (const t of [this.a, this.b, this.c, this.d]) t?.setSize(w, h);
    for (let k = 0; k < BLOOM_LEVELS; k++) for (const kind of ['d', 'u']) this[`bl${kind}${k}`]?.setSize(Math.max(2, Math.floor(w / 2 ** k)), Math.max(2, Math.floor(h / 2 ** k)));   // ([render wave 2, V7])
    this.bright.uniforms.uTexel.value.set(1 / width, 1 / height);
    this._w = w; this._h = h;
  }

  _pass(material, target) {
    this.quad.material = material;
    this.renderer.setRenderTarget(target);
    this.renderer.render(this.quadScene, this.camera);
  }

  /** opts.grade false: just the scene, exactly as drawn to the canvas (no bloom, grade or vignette). */
  render(scene, camera, opts = {}) {
    const r = this.renderer, plain = opts.grade === false;
    // [render wave 4] the motion blur's strength from opts.speed (m/s): none under ~11 m/s (25 mph), half a frame by ~20;
    // per 60 fps frame (a slower frame moves further, so it takes a shorter part of it)
    const now = performance.now(), dt = this._t ? Math.min(.25, Math.max(.004, (now - this._t) / 1000)) : 1 / 60; this._t = now;
    camera.updateMatrixWorld();
    const jump = !this._hasPrev || this._prevPos.distanceTo(camera.position) > 30;   // (a new place: nothing to reproject)
    const sp = opts.speed ?? 0, mb = opts.motionBlur === false || jump ? 0 : .5 * Math.min(1, Math.max(0, (sp - 11) / 9)) * Math.min(1, (1 / 60) / dt);
    if (mb > 0 && !this._mbOn) { this._mbOn = true; this._drop(['scene', 'plain']); }   // (its depth read back from then on)
    const target = this._target(!plain);
    // [render wave 4] TAA: this frame's sub-pixel jitter, on the projection only while the scene draws
    const H = [[.5, .333], [.25, .667], [.75, .111], [.125, .444], [.625, .778], [.375, .222], [.875, .556], [.0625, .889]];
    const e = camera.projectionMatrix.elements, e8 = e[8], e9 = e[9];
    if (this.taa) { const [hx, hy] = H[this._frame++ % 8]; e[8] += (hx - .5) * 2 / this._size[0]; e[9] += (hy - .5) * 2 / this._size[1]; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert(); }
    r.setRenderTarget(target);
    r.render(scene, camera);
    let src = target.texture;
    if (this.taa) {
      const out = this._histT(this._taaPing ? 'taaA' : 'taaB'), hist = this._histT(this._taaPing ? 'taaB' : 'taaA');
      // ([taa shake, 4 Dec] user: "Temporal anti aliasing introduces a shaking" — the reprojection was built from the
      //  jittered projection: each pixel's history was looked up a sub-pixel off by this frame's jitter (an 8-step
      //  Halton walk of ±½ px), so the whole picture wobbled frame to frame. The jitter belongs to the scene's draw only:
      //  the projection is put back before the reprojection's uniforms, so a still pixel reads its history in place)
      e[8] = e8; e[9] = e9; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
      const u = this.taaMat.uniforms; this._camUniforms(u, target, camera);
      u.tCur.value = target.texture; u.tHist.value = hist.texture; u.uReset.value = jump || this._taaReset ? 1 : 0;
      this._pass(this.taaMat, out); this._taaPing = !this._taaPing; this._taaReset = false; src = out.texture;
    }
    this._src = src;
    if (this.reflect) {   // [render wave 4] last frame's picture for the next frame's reflections (PREV)
      const mobile = /iPhone|iPad|iPod|Android|Mobile/.test(globalThis.navigator?.userAgent || ''), k = mobile ? 4 : 2;
      const w = Math.max(2, Math.ceil(this._size[0] / k)), h = Math.max(2, Math.ceil(this._size[1] / k));
      if (this.capT && (this.capT.width !== w || this.capT.height !== h)) this.capT.setSize(w, h);
      this.capT ||= new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false });
      const u = this.capMat.uniforms; this._camUniforms(u, target, camera);
      u.tSrc.value = src; u.uDecode.value = plain ? 1 : 0;
      this._pass(this.capMat, this.capT);
    }
    // (motion blur uniforms on the final pass, either path)
    {
      const u = (plain ? this.copy : this.composite).uniforms;
      if (mb > 0) { this._camUniforms(u, target, camera); u.uMB.value.set(mb, .012); } else u.uMB.value.set(0, 0);
    }
    // this frame's view-projection: last frame's for the next (TAA, motion blur) and the reflections' (PREV)
    this._vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this._prevVP.copy(this._vp); this._prevPos.copy(camera.position); this._hasPrev = true;
    if (this.reflect) { PREV.bfPrevTex.value = this.capT.texture; PREV.bfPrevVP.value.copy(this._vp); PREV.bfPrevV.value.copy(camera.matrixWorldInverse); PREV.bfPrevOn.value = 1; }
    if (this.ao) {   // [render wave 2, S3] the contact shading's half-size pass
      const T = this._aoT();
      this.aoT = T; this._inkUniforms(this.aoMat, target, camera);
      this.aoMat.uniforms.uAOOn.value = 0;
      // (the tap rotation's hash per half-size texel: per full-size texel, every other one was sampled and the
      //  pattern lined up in rows — dark bands across the road)
      this.aoMat.uniforms.uInkTexel.value.set(1 / T.width, 1 / T.height);
      this.aoMat.uniforms.uFullTexel.value.set(1 / this._size[0], 1 / this._size[1]);
      this._pass(this.aoMat, T);
    }
    // [render wave 1, V4] sharpening: opts.sharpen (0–1; default 0, off), one texel of the scene target
    const sh = (plain ? this.copy : this.composite).uniforms.uSharp.value;
    sh.set(Math.max(0, Math.min(1, (opts.sharpen ?? 0) + (this.taa ? .25 : 0))), 1 / this._size[0], 1 / this._size[1]);   // ([render wave 4] a little more after TAA's softening)
    if (plain) {
      this.copy.uniforms.tSrc.value = src;
      this.copy.uniforms.uFxaa.value = opts.fxaa ? 1 : 0;
      this._inkUniforms(this.copy, target, camera);
      this._pass(this.copy, null);
      return;
    }
    this.bright.uniforms.tSrc.value = src;
    this.bright.uniforms.uThreshold.value = opts.threshold ?? 1.1;
    // [render wave 2, V7] the mip-chain bloom (was: the bright pass, then two rounds of a separable blur at a quarter size)
    const D0 = this._bl(0, 'd');
    this._pass(this.bright, D0);
    const dn = this.bloomDown.uniforms, upU = this.bloomUp.uniforms;
    for (let k = 1; k < BLOOM_LEVELS; k++) {
      const src = this._bl(k - 1, 'd');
      dn.tSrc.value = src.texture; dn.uTexel.value.set(1 / src.width, 1 / src.height); this._pass(this.bloomDown, this._bl(k, 'd'));
    }
    let top = this._bl(BLOOM_LEVELS - 1, 'd');
    for (let k = BLOOM_LEVELS - 2; k >= 0; k--) {
      const out = this._bl(k, 'u');
      upU.tSrc.value = top.texture; upU.tBase.value = this._bl(k, 'd').texture; upU.uTexel.value.set(1 / top.width, 1 / top.height);
      this._pass(this.bloomUp, out); top = out;
    }
    const A = top;
    const cu = this.composite.uniforms;
    cu.uShaft.value = 0; cu.uFlare.value.z = 0;
    if (this.atmo?.shafts > 0) {
      // the sun on screen (only when it's in front of the camera and near the frame)
      const sp = this._sunScreen ||= new THREE.Vector3();
      sp.copy(this.atmo.sunDir).multiplyScalar(10000).add(camera.position).project(camera);
      const inFront = this.atmo.sunDir.dot(camera.getWorldDirection(this._fwd ||= new THREE.Vector3())) > 0;
      if (inFront && Math.abs(sp.x) < 1.6 && Math.abs(sp.y) < 1.6) {
        const S = this.shaftMat.uniforms;
        S.uSun.value.set(sp.x * .5 + .5, sp.y * .5 + .5); S.uSunCol.value.copy(this.atmo.sunColor); S.tDepth.value = target.depthTexture;
        const C = this._q('c'), D = this._q('d');
        S.uFirst.value = 1; this._pass(this.shaftMat, C);
        S.uFirst.value = 0; S.tSrc.value = C.texture; this._pass(this.shaftMat, D);
        const edge = 1 - Math.min(1, Math.max(0, Math.hypot(sp.x, sp.y) - .6) / 1);
        cu.tShaft.value = D.texture; cu.uShaft.value = this.atmo.shafts * edge;
        // ([vivid] the halo and ghosts: the sun on screen, fading as it leaves the frame; not behind a hill or a crown —
        // the shader checks the sky's depth round it)
        if (Math.abs(sp.x) < 1.1 && Math.abs(sp.y) < 1.1) cu.uFlare.value.set(sp.x * .5 + .5, sp.y * .5 + .5, 1.6 * edge * (this.atmo.flare ?? 1), this._size[0] / this._size[1]);
      }
    }
    this._adapt(target, opts.autoExposure !== false);
    this.composite.uniforms.tScene.value = src;
    this.composite.uniforms.tBloom.value = A.texture;
    this.composite.uniforms.uBloom.value = opts.bloom ?? .32;
    this.composite.uniforms.uWarm.value = opts.warm ?? 0;
    this._inkUniforms(this.composite, target, camera);
    this._pass(this.composite, null);
  }

  /** [render wave 3, V8] the frame's luminance and the two running means (composite: tExpo, uExpoOn). */
  _adapt(target, on) {
    const cu = this.composite.uniforms;
    cu.uExpoOn.value = on ? 1 : 0;
    if (!on) { this._expoT = 0; return; }
    const mk = (n) => new THREE.WebGLRenderTarget(n, n, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.lumT ||= mk(32); this.exA ||= mk(1); this.exB ||= mk(1);
    const now = performance.now(), dt = this._expoT ? Math.min(.5, (now - this._expoT) / 1000) : 0;
    this.lumMat.uniforms.tSrc.value = this._src || target.texture; this._pass(this.lumMat, this.lumT);
    const A = this.adaptMat.uniforms;
    A.tLum.value = this.lumT.texture; A.tPrev.value = this.exA.texture;
    A.uK.value.set(1 - Math.exp(-dt / 1.5), 1 - Math.exp(-dt / 40), this._expoT ? 0 : 1);
    this._pass(this.adaptMat, this.exB);
    [this.exA, this.exB] = [this.exB, this.exA];
    cu.tExpo.value = this.exA.texture;
    this._expoT = now;
  }

  dispose() {
    this._drop(['scene', 'plain', 'a', 'b', 'c', 'd', 'aoT', 'lumT', 'exA', 'exB', 'taaA', 'taaB', 'capT', ...this._blKeys()]);
    if (this.reflect) { PREV.bfPrevOn.value = 0; PREV.bfPrevTex.value = null; }
    for (const m of [this.bright, this.blur, this.composite, this.copy, this.shaftMat, this.aoMat, this.bloomDown, this.bloomUp, this.lumMat, this.adaptMat, this.taaMat, this.capMat]) m.dispose();
    this.geometry.dispose();
  }
}
