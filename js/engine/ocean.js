// The engine's sea: three bands of waves worked out on the graphics card every frame (an FFT ocean), swell that stands up
// and breaks on the beaches, foam that lives where the water folds, and colour from the depth of water under it.
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';
import { SKY_GLSL } from './sky.js';
import { ringGeometry, inSlices, RING } from './rings.js';
import { STILL_PARS, stillVertex, stillFragment } from './still-water.js';

const N = 256, SIZE = [257, 61, 14.3], CUT = [[0, 6.2831 / 61 * 4], [6.2831 / 61 * 4, 6.2831 / 14.3 * 4], [6.2831 / 14.3 * 4, 1e9]], WIND = Math.atan2(-.62, -.78);
function spectrum() {
  const d = new Float32Array(N * 3 * N * 4); let seed = 5; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.28318 * rnd());
  let e = 0; const V = 9.5, Lp = (V * V) / 9.81;
  for (let c = 0; c < 3; c++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const n = i < N / 2 ? i : i - N, m = j < N / 2 ? j : j - N, kx = (6.28318 * n) / SIZE[c], kz = (6.28318 * m) / SIZE[c], k = Math.hypot(kx, kz), q = (j * N * 3 + c * N + i) * 4; if (k < 1e-6 || k < CUT[c][0] || k >= CUT[c][1] || Math.abs(n) > N / 2 - 2 || Math.abs(m) > N / 2 - 2) continue;
    const a = Math.atan2(kz, kx) - WIND, w = Math.cos(a), sp = w > 0 ? w ** 2 + .04 : .04 * w * w, P = (Math.exp(-1 / (k * Lp) ** 2) / k ** 4) * sp * Math.exp(-k * k * .0004), A = Math.sqrt(P) * (6.28318 / SIZE[c]);
    d[q] = gauss() * A; d[q + 1] = gauss() * A; e += (d[q] ** 2 + d[q + 1] ** 2) * 2;
  }
  const s = .30 / Math.sqrt(e / 1); for (let i = 0; i < d.length; i++) d[i] *= s;   // (a rise and fall of about a metre and a quarter)
  for (let c = 0; c < 3; c++) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const q = (j * N * 3 + c * N + i) * 4, r = (((N - j) % N) * N * 3 + c * N + ((N - i) % N)) * 4; d[q + 2] = d[r]; d[q + 3] = d[r + 1]; }
  const t = new THREE.DataTexture(d, N * 3, N, THREE.RGBAFormat, THREE.FloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
}
const HEAD = `precision highp float; precision highp sampler2D; uniform float uT; const float SZ[3] = float[3](${SIZE.map((s) => s.toFixed(3)).join(', ')}); vec2 cm(vec2 a, vec2 b){ return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }`;
const EVOLVE = `${HEAD} uniform sampler2D uS; void main(){ ivec2 I = ivec2(gl_FragCoord.xy); int c = I.x / ${N}; ivec2 i = ivec2(I.x % ${N}, I.y); vec2 n = vec2(i) - ${N}. * step(vec2(${N / 2}.), vec2(i)); vec2 k = 6.2831853 * n / SZ[c]; float K = max(length(k), 1e-6);
  float w = sqrt(9.81 * K), p = w * uT; vec4 s = texelFetch(uS, I, 0); vec2 e = vec2(cos(p), sin(p)); vec2 h = cm(s.xy, e) + cm(vec2(s.z, -s.w), vec2(e.x, -e.y)); vec2 ih = vec2(-h.y, h.x), dx = -ih * k.x / K, dz = -ih * k.y / K;
  gl_FragColor = vec4(h.x - dx.y, h.y + dx.x, dz); }`;   // (height + i · east shift; south shift)
const STAGE = `${HEAD} uniform sampler2D uS; uniform float uNs; uniform int uV; void main(){ ivec2 I = ivec2(gl_FragCoord.xy); int c = I.x / ${N}; ivec2 i = ivec2(I.x % ${N}, I.y); float x = float(uV == 1 ? i.y : i.x), Ns = uNs, b = floor(x / Ns) * Ns * .5 + mod(x, Ns * .5);
  int e = int(b), o = int(b) + ${N / 2}; ivec2 E = uV == 1 ? ivec2(I.x, e) : ivec2(e + c * ${N}, I.y), O = uV == 1 ? ivec2(I.x, o) : ivec2(o + c * ${N}, I.y); vec4 a = texelFetch(uS, E, 0), d = texelFetch(uS, O, 0); float t = 6.2831853 * x / Ns; vec2 w = vec2(cos(t), sin(t)); gl_FragColor = vec4(a.xy + cm(w, d.xy), a.zw + cm(w, d.zw)); }`;
const RESOLVE = `${HEAD} uniform sampler2D uS; uniform int uC; layout(location = 1) out vec4 oB; vec3 D(ivec2 i){ i = (i + ${N}) % ${N}; vec4 v = texelFetch(uS, i + ivec2(uC * ${N}, 0), 0); return vec3(v.y, v.x, v.z); }
  void main(){ ivec2 i = ivec2(gl_FragCoord.xy); float e = 2. * SZ[uC] / ${N}.; vec3 d = D(i), l = D(i - ivec2(1, 0)), r = D(i + ivec2(1, 0)), u = D(i - ivec2(0, 1)), v = D(i + ivec2(0, 1)); vec3 a = (r - l) / e, b = (v - u) / e; const float C = 1.15;
    float J = (1. + C * a.x) * (1. + C * b.z) - C * C * a.z * b.x; pc_fragColor = vec4(d.x * C, d.y, d.z * C, 1.); vec2 s = vec2(a.y / max(.4, 1. + C * a.x), b.y / max(.4, 1. + C * b.z)); oB = vec4(s, J, dot(s, s)); }`;

/** bay.deck: storm-deck.js, whose clouds it then mirrors. bay.swell: the open sea's waves that many times as high (1), its surf with them; bay.surf (1): the surf alone, lower where the road runs close above it [atlantic, second round]. */
/** bay.mirrorU, bay.mirrorIn: what still water between houses mirrors besides the sky (sea-mirror.js). */
/** bay.calm (0–1): a landlocked bay's water: that much of the open sea's waves, and no surf. bay.water, bay.shoal: its colours (hex). */
export function makeOcean(renderer, bay = {}) {
  const big = bay.swell ? bay.swell.toFixed(2) : null, high = (g) => (big ? g.replace('float calm = mix(', `float calm = ${big} * mix(`).replace('float A = 2.1 * set', `float A = ${(2.1 * Math.min(1.7, bay.swell ** .7) * (bay.surf ?? 1)).toFixed(2)} * set`) : g), quiet = (g) => high(bay.calm == null ? g : g.replace(/float calm = mix\(/, `float calm = ${bay.calm.toFixed(3)} * mix(`).replace(/vec4 (b|br) = roller\(([^;]*)\);/, 'vec4 $1 = vec4(0.);').replace('vec3(.42, .39, .30)', 'vec3(.07, .10, .115)'));   // (and a dark bottom: no pale reef)
  const S = spectrum(), scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; scene.add(quad);
  const m = (fragmentShader, uniforms) => new THREE.ShaderMaterial({ vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader, uniforms, depthTest: false, depthWrite: false });
  const o = { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false }, rt = [0, 1].map(() => new THREE.WebGLRenderTarget(N * 3, N, o));
  const out = SIZE.map(() => { const t = new THREE.WebGLRenderTarget(N, N, { count: 2, type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); t.textures.forEach((x) => { x.anisotropy = 8; }); return t; });
  const uT = { value: 0 }, me = m(EVOLVE, { uT, uS: { value: S } }), ms = m(STAGE, { uT, uS: { value: null }, uNs: { value: 2 }, uV: { value: 0 } }), mr = m(RESOLVE, { uT, uS: { value: null }, uC: { value: 0 } });
  const draw = (x, t) => { quad.material = x; renderer.setRenderTarget(t); renderer.render(scene, cam); };
  const update = (t) => {
    const keep = renderer.getRenderTarget(), auto = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; uT.value = t; draw(me, rt[0]); let a = 0;
    for (const v of [0, 1]) for (let n = 2; n <= N; n *= 2) { ms.uniforms.uS.value = rt[a].texture; ms.uniforms.uNs.value = n; ms.uniforms.uV.value = v; draw(ms, rt[1 - a]); a = 1 - a; }
    for (let c = 0; c < 3; c++) { mr.uniforms.uS.value = rt[a].texture; mr.uniforms.uC.value = c; draw(mr, out[c]); }
    renderer.setRenderTarget(keep); renderer.shadowMap.autoUpdate = auto;
  };
  const U = { ...G, ...(bay.still || {}), ...(bay.deck ? { uDeck: bay.deck.DECK } : {}), ...(bay.water ? { uWaterC: { value: new THREE.Color(bay.water) } } : {}), ...(bay.shoal ? { uShoal: { value: new THREE.Color(bay.shoal) } } : {}), ...(bay.mirrorU || {}), uW: { value: out.map((t) => t.textures[0]) }, uD: { value: out.map((t) => t.textures[1]) } };
  // the surf: rollers that travel up the beach, lean, break and run out as foam. x: rise, y: push to the shore, z: foam, w: how far through the break
  const SURF = /* glsl */`
  vec4 roller(vec2 p, float sd, float t){ float w = texture2D(uNoise, p / 330.).r, along = texture2D(uNoise, p / 120. + .3).r; float L = 26., ph = (-sd + (w - .5) * 46.) / L + t / 8.2; float f = fract(ph), id = floor(ph);
    float set = .55 + .45 * sin(id * 1.7 + along * 9.); float grow = smoothstep(-88., -34., sd) * smoothstep(-1.5, -17., sd), brk = smoothstep(-37., -22., sd + (along - .5) * 26.);
    float x = f < .74 ? f / .74 : (1. - f) / .26; float crest = pow(smoothstep(0., 1., x), mix(1.5, 4.2, grow)); float A = 2.1 * set * grow * (1. - .55 * brk);
    float behind = exp(-(.74 - f) * 3.4) * step(f, .74) + step(.74, f) * smoothstep(1., .80, f); float foam = brk * behind * smoothstep(-2., -14., sd) * smoothstep(.30, .62, set) + smoothstep(-13., -3., sd) * .42 * (.4 + .6 * behind);
    return vec4(A * crest, A * crest * crest * 1.35 * (1. - .8 * brk), foam, brk); }`;
  const mat = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: (bay.still ? stillVertex : String)(quiet(`${COMMON}${RING}${bay.still ? STILL_PARS : ''} uniform sampler2D uW[3]; ${SURF} varying vec3 vW; varying vec2 vP; varying float vUp;
      void main(){ vec2 p = ringAt(position); vP = p; float r = distance(p, uCam.xz), sd = shoreAt(p); float dep = max(0., uSea - landLin(p));
        float calm = mix(.10, 1., smoothstep(.6, 11., dep)); vec3 d = textureLod(uW[0], p / ${SIZE[0].toFixed(2)}, 0.).xyz * calm * smoothstep(3200., 900., r) + textureLod(uW[1], p / ${SIZE[1].toFixed(2)}, 0.).xyz * calm * smoothstep(420., 120., r) + textureLod(uW[2], p / ${SIZE[2].toFixed(2)}, 0.).xyz * smoothstep(70., 20., r) * calm;
        vec4 b = roller(p, sd, uTime); vec2 g = vec2(shoreAt(p + vec2(9., 0.)) - shoreAt(p - vec2(9., 0.)), shoreAt(p + vec2(0., 9.)) - shoreAt(p - vec2(0., 9.))); g = sd < -299. ? vec2(0.) : normalize(g + 1e-5);
        float run = .20 + .30 * sin(uTime * .766 + texture2D(uNoise, p / 170.).g * 11.) ; vec3 q = vec3(p.x, uSea, p.y) + d; q.y += b.x + run * smoothstep(-26., -4., sd); q.xz += g * b.y; vUp = d.y + b.x; vW = q; gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.); }`)),
    fragmentShader: (bay.mirrorIn || String)((bay.still ? stillFragment : String)(quiet(`${COMMON}${bay.still ? STILL_PARS : ''}${bay.deck ? bay.deck.decked(SKY_GLSL) : SKY_GLSL} uniform vec3 uWaterC, uShoal, uBed; uniform sampler2D uW[3], uD[3]; ${SURF} varying vec3 vW; varying vec2 vP; varying float vUp;
      float D(float nh, float a){ float x = nh * nh * (a - 1.) + 1.; return a / (3.14159 * x * x); }
      void main(){ vec3 V = uCam - vW; float R = length(V); V /= R; float ground = landLin(vW.xz), dep = max(0., vW.y - ground), still = max(0., uSea - ground), sd = shoreAt(vP);
        float calm = mix(.16, 1., smoothstep(.4, 9., still)); vec4 a = texture2D(uD[0], vP / ${SIZE[0].toFixed(2)}), b = texture2D(uD[1], vP / ${SIZE[1].toFixed(2)}), c = texture2D(uD[2], vP / ${SIZE[2].toFixed(2)}); vec4 c2 = texture2D(uD[2], mat2(.8, .6, -.6, .8) * vP / 5.3 + uTime * .01);
        vec2 s = a.xy * calm + b.xy * calm + (c.xy + c2.xy * .5) * mix(.45, 1., calm); vec3 geo = normalize(cross(dFdy(vW), dFdx(vW))); if (geo.y < 0.) geo = -geo; vec4 br = roller(vP, sd, uTime);
        float surf = smoothstep(-95., -60., sd) * smoothstep(400., 120., R); vec3 n = normalize(vec3(-s.x, 1., -s.y)); n = normalize(mix(n, normalize(geo + vec3(-b.x - c.x, 0., -b.y - c.y) * .5), surf * .85)); if (dot(n, V) < .02) n = normalize(n + V * (.03 - dot(n, V)));
        float var = max(0., a.w - dot(a.xy, a.xy)) + max(0., b.w - dot(b.xy, b.xy)) + max(0., c.w - dot(c.xy, c.xy)) + .0012; float alpha2 = clamp(var * 1.6, .0012, .09);
        float nv = max(dot(n, V), .02), F = .02 + .98 * pow(1. - nv, 5.) / (1. + 9. * sqrt(alpha2)); vec3 r = reflect(-V, n); r.y = abs(r.y); r = normalize(r + vec3(0., sqrt(alpha2) * .35, 0.)); vec3 refl = skyFull(r, 2.5 + sqrt(alpha2) * 14.);
        float sun = cloudShade(vW.xz) * lightAt(vW.xz).r; vec3 Hh = normalize(V + uSunDir); float nl = max(dot(n, uSunDir), 0.); vec3 glint = uSunCol * sun * D(max(dot(n, Hh), 0.), alpha2) * F * nl / (4. * max(nv * .8 + .12, .15)); glint = min(glint, vec3(60.));
        // what is under it: black sand in the shallows, pale reef further out, then blue
        float path = dep / max(.30, nv * .7 + .28); vec3 ab = vec3(.38, .075, .050), T = exp(-ab * path); vec4 nb = texture2D(uNoise, vW.xz / 210.); vec3 bed = mix(uBed, vec3(.42, .39, .30), smoothstep(26., 75., -sd + nb.r * 50. - 25.)); bed = mix(bed, vec3(.06, .065, .035), smoothstep(.50, .62, nb.g) * smoothstep(20., 60., -sd));
        float caust = smoothstep(.2, .9, texture2D(uNoise, vW.xz / 9. + uTime * vec2(.013, .008)).b + texture2D(uNoise, vW.xz / 7. - uTime * vec2(.011, .006)).b); vec3 Ld = uSunCol * uSunDir.y * sun * .318 + uSkyAmb; bed *= Ld * (1. + caust * 1.1 * smoothstep(12., 1., dep)) * exp(-ab * dep * 1.2);
        vec3 inwater = uWaterC * Ld * 1.6 * (1. - T); inwater += uShoal * Ld * (1. - exp(-dep * .22)) * smoothstep(26., 2., still);
        float lift = max(0., vUp - .05); vec3 glow = vec3(.02, .26, .20) * uSunCol * sun * lift * .22 * (pow(max(dot(-V, normalize(vec3(uSunDir.x, 0., uSunDir.z))), 0.), 2.) * 1.6 + .12) * (1. - F) * (.3 + .7 * smoothstep(.1, .55, 1. - n.y));
        // foam: folds at sea, the rollers, the wash's edge
        vec2 fp = vP; float l1 = texture2D(uNoise, fp / 13. + s * .02).b, l2 = texture2D(uNoise, fp / 4.7 - s * .03).b, lace = clamp(l1 * .75 + l2 * .6, 0., 1.), fold = smoothstep(.62, .12, a.z * .55 + b.z * .45) * calm; float wash = smoothstep(.42, .0, dep) * smoothstep(-34., -6., sd);
        float want = clamp(br.z * .98 + fold * .9 + wash * .75, 0., 1.25); float foam = smoothstep(1. - want, 1.32 - want, lace * .85 + texture2D(uNoise, fp / 2.1).a * .3) * smoothstep(0., .12, want); foam = max(foam * (.72 + .28 * l2), smoothstep(.72, 1.0, br.z) * (.62 + .38 * smoothstep(.15, .6, texture2D(uNoise, fp / 3.3 + s * .05).a)));
        float al = (1. - dot(T, vec3(.34, .5, .16))); al = max(al, smoothstep(.4, 2.4, dep)); vec3 body = bed * T * al + inwater + glow; vec3 col = body * (1. - F) + refl * F; float A = mix(al, 1., F);
        vec3 fc = vec3(.80, .82, .82) * (.70 + .45 * texture2D(uNoise, fp / 1.7).a) * (uSunCol * sun * (max(dot(normalize(n + vec3(0., .4, 0.)), uSunDir), 0.) * .8 + .16) * .318 + uSkyAmb * .95); foam *= smoothstep(0., .05, dep); col = mix(col, fc, foam); A = mix(A, 1., foam); col += glint * (1. - foam);
        float edge = smoothstep(0., .06, dep); col *= edge; A *= edge; if (A < .004) discard; vec3 aired = air(col / max(A, .01), vW); gl_FragColor = vec4(aired * A, A); }`))) });
  const mesh = inSlices(ringGeometry(11, .5), mat); mesh.name = 'Sea'; mesh.renderOrder = mesh.children[0].renderOrder = 5;
  return { mesh, update, dispose() { for (const x of [me, ms, mr, mat]) x.dispose(); for (const t of [...rt, ...out]) t.dispose(); S.dispose(); mesh.geometry.dispose(); quad.geometry.dispose(); } };
}
