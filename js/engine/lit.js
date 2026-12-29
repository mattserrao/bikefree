// The engine's one light (first built for Isla Ceniza): every solid thing here is a MeshStandardMaterial dressed by lit(). It adds, to three's own sun
// and sky light: the land's far shadow and open sky (baked, or worked out by js/engine/land-worker.js), drifting cloud shadow, light through
// leaves, and the air between the eye and the thing. surface(): GLSL that fills in the material before the light.
import * as THREE from '../../vendor/three.js';

export const FIELD = 4096, HALF = 2048, CELL = 2;
export const SUN = new THREE.Vector3(.7236, 0, .5557).normalize().multiplyScalar(Math.cos((24 * Math.PI) / 180)).setY(Math.sin((24 * Math.PI) / 180));
/** Uniforms every material shares (one object each: set once, seen everywhere). */
export const G = {
  uTime: { value: 0 }, uHeight: { value: null }, uSlope: { value: null }, uLight: { value: null }, uShore: { value: null },
  uAlb: { value: null }, uMeanA: { value: Array.from({ length: 10 }, () => new THREE.Vector3(.18, .18, .18)) }, uNrm: { value: null }, uNoise: { value: null }, uSky: { value: null }, uSunDir: { value: SUN }, uSunCol: { value: new THREE.Color() },
  uCam: { value: new THREE.Vector3() }, uCentre: { value: new THREE.Vector2() }, uRider: { value: new THREE.Vector3() }, uClouds: { value: null }, uSkyAmb: { value: new THREE.Color() },
  uWin: { value: new THREE.Vector4() }, uFarN: { value: new THREE.Vector4(0, 0, 1, 0) }, uFarH: { value: null }, uFarI: { value: null }, uFarO: { value: new THREE.Vector4(0, 0, 1, 0) }, uCover: { value: null }, uSea: { value: 0 }, uAirM: { value: -1e4 }, uLandMid: { value: new THREE.Vector2() }, uHere: { value: new Float32Array(256) },   // (the box round the rider where the fine land is whole; its middle and the weights at its tiles' corners, land.js _melt; the far land, and its finer middle: corner, cell, size; ground cover; the sea's level)
  uSkyTurn: { value: 0 }, uLamp: { value: new THREE.Vector4(0, 1, 0, 0) },   // (w: more light on what is underground, bore-light.js)
  uNight: { value: 0 }, uCloudK: { value: 1 }, uHalo: { value: 1 }, uAurora: { value: new THREE.Vector2(1, 0) }, uDusk: { value: 0 }, uMist: { value: new THREE.Vector4(0, 0, 0, 34) }, uShade: { value: 0 }, uRun: { value: new THREE.Vector3(1, 120, .30) }, uWaterC: { value: new THREE.Color(.0045, .030, .038) }, uShoal: { value: new THREE.Color(.004, .050, .046) }, uBed: { value: new THREE.Color(.05, .048, .046) },   // (uShade: how far the shade's blue is taken back, as the eye does; uRun: the cloud shadows on the land: how fast they run, how far off they begin (m), how much sun is left under them: routes.js ground.cloudRun [hardknott treatment])
  uVeg: { value: new THREE.Vector3(1, 1, 1) }, uLook: { value: new THREE.Vector4(0, 0, 1, 0) },   // (the look's: clean, wet, haze, storm)
};

export const COMMON = /* glsl */`
#define PI2x 6.28318530718
uniform float uTime; uniform sampler2D uSlope, uLight, uShore, uNoise, uSky, uFarI, uCover; uniform highp sampler2D uHeight, uFarH; uniform vec4 uFarO, uFarN, uWin; uniform float uSea, uAirM; uniform vec2 uLandMid; uniform vec4 uHere[64]; uniform highp sampler2DArray uAlb, uNrm;
uniform vec3 uSunDir, uSunCol, uCam, uRider, uSkyAmb; uniform vec2 uCentre; uniform vec3 uVeg; uniform vec4 uLook; uniform float uShade; uniform vec4 uLamp, uMist; uniform vec3 uRun;
vec2 fieldUV(vec2 p){ return (p + ${HALF}. + 1.) / ${FIELD}.; }
float hash12(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hash22(vec2 p){ vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float cornerW(ivec2 i){ i &= 15; int k = i.y * 16 + i.x; return uHere[k >> 2][k & 3]; }
/** How much of the fine land is there (0: only the far land), whichever tiles have come in. */
float here(vec2 p){ vec4 q = vec4(p - uWin.xy, uWin.zw - p); if (min(min(q.x, q.y), min(q.z, q.w)) >= 0.) return 1.; vec2 m = abs(p - uLandMid); if (max(m.x, m.y) >= 2048.) return 0.;
  vec2 g = (p + 2048.) / 256., f = fract(g); ivec2 i = ivec2(floor(g)); return mix(mix(cornerW(i), cornerW(i + ivec2(1, 0)), f.x), mix(cornerW(i + ivec2(0, 1)), cornerW(i + ivec2(1)), f.x), f.y); }
bool offWin(vec2 p){ return here(p) <= 0.; }
float inWin(vec2 p){ return smoothstep(0., .35, here(p)); }
float hAt(ivec2 i){ return texelFetch(uHeight, i & 2047, 0).r; }
// the far land (its middle part has finer cells), each cell two flat halves as the ground's mesh has them: what keeps the one clear of the road keeps the other
float farLand(vec2 p){ vec4 o = uFarN; vec2 g = (p - o.xy) / o.z; int k = 1024; if (min(g.x, g.y) < 0. || max(g.x, g.y) >= o.w - 1.) { o = uFarO; g = (p - o.xy) / o.z; k = 0; } g = clamp(g, vec2(0.), vec2(o.w - 1.001)); vec2 f = fract(g); ivec2 i = ivec2(floor(g)) + ivec2(k, 0);
#define FH(a, b) texelFetch(uFarH, i + ivec2(a, b), 0).r
  float b = FH(1, 0), c = FH(0, 1); return f.x + f.y < 1. ? FH(0, 0) * (1. - f.x - f.y) + b * f.x + c * f.y : FH(1, 1) * (f.x + f.y - 1.) + c * (1. - f.x) + b * (1. - f.y); }
vec2 farUV(vec2 p){ return ((p - uFarO.xy) / uFarO.z + .5) / uFarO.w; }
float landLin(vec2 p){ if (offWin(p)) return farLand(p); vec2 g = (p + ${HALF}.) / 2., f = fract(g); ivec2 i = ivec2(floor(g)); return mix(mix(hAt(i), hAt(i + ivec2(1, 0)), f.x), mix(hAt(i + ivec2(0, 1)), hAt(i + ivec2(1)), f.x), f.y); }
vec4 cub(float t){ return .5 * vec4(-t + 2. * t * t - t * t * t, 2. - 5. * t * t + 3. * t * t * t, t + 4. * t * t - 3. * t * t * t, -t * t + t * t * t); }
float land(vec2 p){ float kw = inWin(p); if (kw <= 0.) return farLand(p); vec2 g = (p + ${HALF}.) / 2., f = fract(g); ivec2 i = ivec2(floor(g)); vec4 a = cub(f.x), b = cub(f.y); float r = 0.;
  for (int j = 0; j < 4; j++) r += b[j] * dot(a, vec4(hAt(i + ivec2(-1, j - 1)), hAt(i + ivec2(0, j - 1)), hAt(i + ivec2(1, j - 1)), hAt(i + ivec2(2, j - 1)))); float h0 = hAt(i), h1 = hAt(i + ivec2(1, 0)), h2 = hAt(i + ivec2(0, 1)), h3 = hAt(i + ivec2(1)); r = clamp(r, min(min(h0, h1), min(h2, h3)) - .12, max(max(h0, h1), max(h2, h3)) + .05); return kw < 1. ? mix(farLand(p), r, kw) : r; }
float shoreAt(vec2 p){ return offWin(p) ? (farLand(p) < uSea ? -300. : 300.) : textureLod(uShore, fieldUV(p), 0.).r; }
vec4 lightAt(vec2 p){ vec4 f = texture2D(uFarI, farUV(p)), n = texture2D(uLight, fieldUV(p)); float k = inWin(p); return vec4(mix(f.rg, n.rg, k), n.ba * k + vec2(0., 1.) * (1. - k)); }
float cloudShade(vec2 p){ vec2 q = p / 2600. + uTime * uRun.x * vec2(-.0011, .0006); float n = texture2D(uNoise, q).r * .65 + texture2D(uNoise, q * 3.1 + .37).r * .35; float near = smoothstep(uRun.y, uRun.y + 580., distance(p, uCam.xz)); return mix(1., uRun.z, smoothstep(.53, .66, n) * near); }
vec3 skyLut(vec3 d){ float e = sqrt(clamp(d.y, 0., 1.)); return texture2D(uSky, vec2(atan(d.z, d.x) / PI2x, .5 / 64. + e * 63. / 64.)).rgb * (1. - uLook.w * smoothstep(-.35, .75, -dot(normalize(d.xz + 1e-5), normalize(uSunDir.xz))) * smoothstep(1., .35, d.y)); }
vec3 air(vec3 c, vec3 w){
  vec3 v = w - uCam; float L = length(v);
  if (uCam.y < uSea - 1.5) { vec3 Tw = exp(-L * vec3(.085, .026, .021)); return c * Tw + vec3(.006, .085, .115) * uSkyAmb.g * 1.6 * (1. - Tw); }                 // under the reef
  vec3 d = v / max(L, 1e-3);
  float k1 = .00115, k2 = .012, y0 = uCam.y - max(uSea, uAirM), dy = v.y;                                        // clean air, and the sea's haze low down
  float a = exp(-k1 * max(y0, 0.)) * (abs(dy) > .5 ? (1. - exp(-k1 * dy)) / (k1 * dy) : 1.), b = exp(-k2 * max(y0, 0.)) * (abs(dy) > .5 ? (1. - exp(-k2 * dy)) / (k2 * dy) : 1.);
  vec3 od = uLook.z * L * (vec3(.000040, .000062, .000112) * a + vec3(.000085) * b); vec3 T = exp(-od);
  vec3 s = skyLut(normalize(vec3(d.x, max(d.y, .012) , d.z)));
  c = c * T + s * (1. - T);
  // mist (uMist): a bank's thickness; the valley layer's thickness, its floor and its height
  if (uMist.x + uMist.y > 0.) { float Hm = uMist.w, m0 = uCam.y - uMist.z, m = uMist.x * L; if (uMist.y > 0.) { float e0 = exp(-max(m0, 0.) / Hm), e1 = exp(-max(w.y - uMist.z, 0.) / Hm), wisp = .45 + 1.1 * texture2D(uNoise, w.xz / 1900. + uTime * .0006).r; m += uMist.y * wisp * L * (abs(dy) > 1. ? Hm * abs(e0 - e1) / abs(dy) : e0); }
    float f = 1. - exp(-m); vec3 fog = uSkyAmb * 1.05 + uSunCol * (.030 + .10 * pow(max(dot(d, uSunDir), 0.), 6.)); c = mix(c, mix(vec3(dot(fog, vec3(.3, .59, .11))), fog, .6), f); }
  return c;
}`;

const LIGHTS = THREE.ShaderChunk.lights_fragment_begin.replace('getSunLightInfo( sunLight, directLight );', 'getSunLightInfo( sunLight, directLight ); directLight.color *= bfSun; bfRaw = directLight.color;')
  .replace(/(getSunShadow\([^;]*;\s*#endif)/, '$1\n bfLit = directLight.color;');
/** [central park, second round, 24 Dec 2026] Sun flecks: light that comes through the crowns onto the road and its verges, a route's own (routes.js `flecks`: 0–1; 0: none, and nothing in any shader). Long under a low sun, thick here and
 *  thin there; none in the rider's own shadow. Without them a single gap between two crowns lay on the shaded road as one pale smudge. For routes whose shade is all trees': houses' shadows would get them too. */
export const flecks = { k: 0 };
const FLECKS = () => LIGHTS.replace('bfLit = directLight.color;', `bfLit = directLight.color; { float s0 = dot(bfLit, vec3(1.)) / max(dot(bfRaw, vec3(1.)), 1e-5); if (s0 < .97) { vec2 sd = normalize(uSunDir.xz + 1e-5), p = vW.xz, r = p - uRider.xz; vec2 q = vec2(dot(p, sd) * max(uSunDir.y, .22) * 1.15, dot(p, vec2(-sd.y, sd.x)));
          float n = texture2D(uNoise, q / 7.3).r * .62 + texture2D(uNoise, q / 3.1 + .37).g * .38, m = texture2D(uNoise, p / 61.).b, far = distance(vW, uCam), w = .02 + .05 * smoothstep(10., 60., far), f = smoothstep(.60 - w - .10 * m, .60 + w - .10 * m, n);
          float al = -dot(r, sd), ac = abs(dot(r, vec2(-sd.y, sd.x))); f *= 1. - (1. - smoothstep(.5, 1.1, ac)) * smoothstep(-1.4, -.6, al) * (1. - smoothstep(6., 8., al)); f = mix(f, .14, smoothstep(45., 130., far));
          directLight.color = bfRaw * max(s0, f * ${flecks.k.toFixed(2)}); bfLit = directLight.color; } }`);
if (!LIGHTS.includes('bfLit =')) console.warn('showcase: the sun patch did not take');

/**
 * Dress a standard material. o: { surface (GLSL: may set alb, nW (world normal), rough, metal, ao, thru (light through it), sunK),
 * vlight: true: the light the land lets through (the hills' shadow, the open sky, the clouds) is worked out at the corners, not for every pixel: for things of small triangles alone, with vcommon; [performance, 29 Dec 2026]
 * pars, vpars, vertex (GLSL after begin_vertex: may change transformed / vNw), uniforms, key }
 */
export function lit(mat, o = {}) {
  const prev = mat.onBeforeCompile, baked0 = () => /* glsl */`float bfSun = 1., bfOpen = 1.; { vec4 L = lightAt(vW.xz); float up = ${o.ground ? '0.' : 'vW.y - landLin(vW.xz)'}, k = clamp(up / 14., 0., 1.);
          bfSun = mix(L.r, max(L.r, smoothstep(0., .35, L.r)), k); bfOpen = mix(L.g, 1., k * .6); ${o.ground || mat.userData.overLand ? '' : 'if (up < -3. && vW.y > uSea + 20.) { bfSun = 0.; bfOpen = .16 + uLamp.w; }'} bfSun *= cloudShade(vW.xz); }`, dap = () => flecks.k > 0 && (o.ground || o.flecks);
  mat.onBeforeCompile = (sh, r) => {
    prev?.call(mat, sh, r); const baked = baked0(), vLt = o.vlight ? ' varying vec2 vLt;' : '';
    Object.assign(sh.uniforms, G, o.uniforms || {});
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${o.vcommon ? COMMON : ''}\nvarying vec3 vW;${vLt}\n${o.vpars || ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${o.vnormal || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n${o.vertex || ''}`)
      .replace('#include <fog_vertex>', '#include <fog_vertex>\n{ vec4 q = vec4(transformed, 1.);\n#ifdef USE_BATCHING\nq = batchingMatrix * q;\n#endif\n#ifdef USE_INSTANCING\nq = instanceMatrix * q;\n#endif\nvW = (modelMatrix * q).xyz; }' + (o.vlight ? `\n${baked} vLt = vec2(bfSun, bfOpen);` : ''));
    let f = sh.fragmentShader.replace('#include <common>', `#include <common>\n${COMMON}\nvarying vec3 vW;${vLt} vec3 bfLit = vec3(0.), bfRaw = vec3(0.); float bfGloss = 1., bfRock = 0.;\n${o.pars || ''}`)
      .replace('#include <lights_fragment_begin>', `${o.vlight ? 'float bfSun = vLt.x, bfOpen = vLt.y;' : baked}
        ${dap() ? (/^route-road|^ad-avenue/.test(o.key) ? 'bfGloss *= .42;      // (against a low sun the dry road glows, it does not burn out)\n' : '') + (/^route-ground/.test(o.key) ? 'bfGloss = min(bfGloss, .15);      // (cut grass has no shine: towards a low sun a lawn lay there like sand)\n' : '') + FLECKS() : LIGHTS}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        { float occ = ao * bfOpen;
          // rock in the shade (bfRock 0–1): more of the open sky and of the sunlit land opposite reaches it, so its shape reads; none where the sun is on it
          float shK = bfRock > 0. ? bfRock * (1. - smoothstep(.1, 1., dot(reflectedLight.directDiffuse, vec3(.3, .59, .11)) / max(dot(reflectedLight.indirectDiffuse, vec3(.3, .59, .11)) * occ, 1e-4))) * (uLamp.z > 0. ? .3 : 1.) : 0.; shK *= mix(.42, 1.1, smoothstep(.34, .10, dot(material.diffuseColor, vec3(.3, .59, .11)))); occ = mix(occ, sqrt(occ), min(shK * .75, 1.));   // (dark rock needs it, pale rock hardly)
          reflectedLight.indirectDiffuse = mix(reflectedLight.indirectDiffuse, vec3(dot(reflectedLight.indirectDiffuse, vec3(.3, .59, .11))) * (material.diffuseColor / max(dot(material.diffuseColor, vec3(.3, .59, .11)), 1e-3)) * vec3(.96, 1., 1.10), uShade); reflectedLight.indirectDiffuse *= occ * (1. + .95 * shK); reflectedLight.indirectDiffuse += material.diffuseColor * uSunCol * .013 * shK * occ; reflectedLight.indirectSpecular = mix(reflectedLight.indirectSpecular, vec3(dot(reflectedLight.indirectSpecular, vec3(.3, .59, .11))) * vec3(.97, 1., 1.06), uShade * .8); reflectedLight.directSpecular *= bfGloss; reflectedLight.indirectSpecular *= bfGloss * clamp(pow(occ + .15, 1. + 2. * (1. - material.roughness)), 0., 1.);
          vec3 Lv = normalize((viewMatrix * vec4(uSunDir, 0.)).xyz); float back = max(dot(-normal, Lv), 0.) * .7 + .3 * pow(max(dot(normalize(vViewPosition), -Lv), 0.), 4.);
          reflectedLight.directDiffuse += mix(bfLit, bfRaw, uShade * .28) * thru * back * RECIPROCAL_PI;
          // the bike's lamp after dark (uLamp: heading x, z, strength)
          if (uLamp.z > 0.) { vec3 q = vW - uRider - vec3(uLamp.x, 0., uLamp.y) * .7 - vec3(0., 1., 0.); float a = dot(q.xz, uLamp.xy), s = abs(q.x * uLamp.y - q.z * uLamp.x), L2 = max(dot(q, q), 6.); float cone = smoothstep(1.4, 5., a) * smoothstep(34., 9., a) * smoothstep(.36, .10, s / max(a, .5)); reflectedLight.directDiffuse += material.diffuseColor * vec3(1., .90, .72) * uLamp.z * cone * (26. / (L2 + 26.)) * ao; }
          // the sunlit ground's light coming back up under things
          reflectedLight.indirectDiffuse += material.diffuseColor * uSunCol * bfSun * .018 * max(0., .55 - .45 * inverseTransformDirection(normal, viewMatrix).y) * ao; }`)
      .replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb = air(gl_FragColor.rgb, vW);');
    if (o.surface) f = f.replace('#include <map_fragment>', `vec3 alb = diffuseColor.rgb, nW = normalize(inverseTransformDirection(normalize(vNormal), viewMatrix)), thru = vec3(0.); float rough = roughness, metal = metalness, ao = 1.;
        ${o.twoSided === 'plant' ? 'if (!gl_FrontFacing && nW.y < .985) nW = -nW;' : o.twoSided ? 'if (!gl_FrontFacing) nW = -nW;' : ''}\n${o.surface}\ndiffuseColor.rgb = alb;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(nW, 0.)).xyz);');
    else { f = f.replace('float bfGloss = 1., bfRock = 0.;', 'float bfGloss = 1., bfRock = 0.; vec3 thru = vec3(0.); float ao = 1.;'); if (o.after) f = f.replace('#include <color_fragment>', `#include <color_fragment>\n${o.after}`); if (o.late) f = f.replace('#include <alphatest_fragment>', `${o.late}\n#include <alphatest_fragment>`); if (o.normal) f = f.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${o.normal}`); }
    // a model whose own shader already names one of the shared things keeps one of them
    if (prev) { const seen = new Set(); f = f.replace(/\buniform\s+(?:highp |mediump |lowp )?(\w+)\s+([\w, ]+);/g, (all, t, names) => { const keep = names.split(',').map((q) => q.trim()).filter((q) => { if (!(q in G)) return true; if (seen.has(q)) return false; seen.add(q); return true; }); return keep.length ? `uniform ${/sampler2DArray|uHeight|uFarH/.test(all) ? 'highp ' : ''}${t} ${keep.join(', ')};` : ''; }); }
    sh.fragmentShader = f;
  };
  const k0 = mat.customProgramCacheKey?.bind(mat);
  mat.customProgramCacheKey = () => `sc${dap() ? 'f' + flecks.k : ''}:${o.key || ''}${mat.userData.overLand ? '-over' : ''}:${prev && k0 ? k0() : ''}`;
  return mat;
}

/** Texture layers (js/showcase/textures.js) and the reads that use them. */
export const LAYER = { rock: 0, sand: 1, turf: 2, gravel: 3, asphalt: 4, canopy: 5, cobble: 6, soil: 7, plaster: 8, masonry: 9 };
export const SURF = /* glsl */`
struct Surf { vec3 a; float h; vec3 n; float r; float o; };
Surf readS(vec2 uv, float l){ vec4 a = texture(uAlb, vec3(uv, l)), b = texture(uNrm, vec3(uv, l)); Surf s; s.a = a.rgb * a.rgb; s.h = a.a; vec2 q = (b.xy * 2. - 1.) * (1. - .55 * uLook.x); s.n = vec3(q, sqrt(max(.05, 1. - dot(q, q)))); s.r = b.z; s.o = b.w; return s; }
Surf mixS(Surf x, Surf y, float t){ x.a = mix(x.a, y.a, t); x.h = mix(x.h, y.h, t); x.n = mix(x.n, y.n, t); x.r = mix(x.r, y.r, t); x.o = mix(x.o, y.o, t); return x; }
// flat ground: n is (x, z, up); two turned copies so the tile never shows. [performance test, 28 Dec 2026] The second is read only where it shows:
// not where the noise gives it no weight, and not so far off that both are their own mean (a tile of m metres is a few pixels by 40–90 times that)
Surf flatS(vec2 p, float m, float l){ Surf a = readS(p / m, l); vec2 q = mat2(.8, .6, -.6, .8) * p / (m * 2.7) + .37; float t = smoothstep(.35, .65, texture2D(uNoise, p / 37.).g) * smoothstep(90. * m, 40. * m, distance(vW, uCam)); if (t <= .004) return a;
  Surf b = readS(q, l); b.n.xy = mat2(.8, -.6, .6, .8) * b.n.xy; return mixS(a, b, t * .75); }
vec3 bend(vec3 nW, vec3 t){ return normalize(vec3(nW.x + t.x * nW.y, nW.y * t.z, nW.z + t.y * nW.y)); }
// steep rock: the two best of three projections; returns the world normal in .n
Surf triS(vec3 p, vec3 nW, float m, float l){ vec3 w = pow(abs(nW), vec3(5.)); w /= w.x + w.y + w.z; Surf s; s.a = vec3(0.); s.h = 0.; s.n = vec3(0.); s.r = 0.; s.o = 0.;
  if (w.x > .06) { Surf q = readS(p.zy / m, l); vec3 n = vec3(nW.x, nW.y + q.n.y, nW.z + q.n.x); s.a += q.a * w.x; s.h += q.h * w.x; s.n += normalize(n) * w.x; s.r += q.r * w.x; s.o += q.o * w.x; }
  if (w.y > .06) { Surf q = readS(p.xz / m, l); vec3 n = vec3(nW.x + q.n.x, nW.y, nW.z + q.n.y); s.a += q.a * w.y; s.h += q.h * w.y; s.n += normalize(n) * w.y; s.r += q.r * w.y; s.o += q.o * w.y; }
  if (w.z > .06) { Surf q = readS(p.xy / m, l); vec3 n = vec3(nW.x + q.n.x, nW.y + q.n.y, nW.z); s.a += q.a * w.z; s.h += q.h * w.z; s.n += normalize(n) * w.z; s.r += q.r * w.z; s.o += q.o * w.z; }
  float t = 1. / max(.2, (w.x > .06 ? w.x : 0.) + (w.y > .06 ? w.y : 0.) + (w.z > .06 ? w.z : 0.)); s.a *= t; s.h *= t; s.r *= t; s.o *= t; s.n = normalize(s.n); return s; }
Surf rockS(vec3 p, vec3 nW, float far){ Surf a = triS(p, nW, 2.6, 0.), b = triS(p + 3.1, nW, 13., 0.); float k = clamp(far / 70., 0., 1.); a.a = mix(a.a * (.55 + b.h * .9), b.a, k); a.n = normalize(mix(a.n + (b.n - nW) * .8, b.n, k)); a.o *= mix(.55 + .45 * b.o, 1., k * .5); a.r = mix(a.r, b.r, k); return a; }
`;
