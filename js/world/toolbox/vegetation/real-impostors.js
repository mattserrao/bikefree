// Toolbox vegetation: the realistic trees' far version (tree-lab-test, 8 Dec 2026): each species' shapes photographed
// from an N × N grid of directions over the upper hemisphere (hemi-octahedral impostors — Brucks' method, as the tree
// engine's experiment branch), into two atlases: ALBEDO (the cards' and bark's own colour, unlit, alpha the coverage)
// and NORMAL (object-space normal, alpha the crown's ambient occlusion). A far tree is one camera-facing quad that blends
// the three frames nearest the view and is LIT LIVE with the same light model as the near foliage (sun with wrap, sky,
// translucency, crown occlusion) — so the swap from near to far is a change of detail, not of colour.
//
//   const imp = bakeRealImpostors(renderer, kit, { tier: 'balanced' })   tiers: TIERS below (cell size, frames, shapes)
//   const mesh = imp.mesh(capacity)          an instanced mesh: mesh.setTree(i, entry, x, y, z, rot, s); mesh.count = n
//   imp.light(sunDir, sunColor, skyColor, groundColor)   each frame (or when the light changes)
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { REAL_FOLIAGE, REAL_LOD, LOD_GLSL, DITHER_GLSL, ditherUniforms, realTreeTextures, realTreeMesh } from './real-trees.js';

const K = 2, PAD = [1.04, .03];   // (elevations crowded toward the horizon; the frames' padding)
function octDir(i, j, N) {
  const u = i / (N - 1) * 2 - 1, v = j / (N - 1) * 2 - 1, px = (u + v) / 2, pz = (u - v) / 2, y = Math.max(0, 1 - Math.abs(px) - Math.abs(pz));
  const d = new THREE.Vector3(px, y, pz).normalize(); d.y /= K; return d.normalize();
}
const OCT = (N) => /* glsl */`
  const float ON = ${N}.;
  vec3 octDir(vec2 f) { vec2 u = f / (ON - 1.) * 2. - 1.; vec2 p = vec2(u.x + u.y, u.x - u.y) * .5; float y = max(0., 1. - abs(p.x) - abs(p.y)); vec3 d = normalize(vec3(p.x, y, p.y)); return normalize(vec3(d.x, d.y / ${K.toFixed(1)}, d.z)); }
  vec2 octGrid(vec3 v) { vec3 w = vec3(v.x, max(v.y, 0.) * ${K.toFixed(1)}, v.z); w /= max(abs(w.x) + abs(w.y) + abs(w.z), 1e-5); return clamp((vec2(w.x + w.z, w.x - w.z) * .5 + .5) * (ON - 1.), 0., ON - 1.); }
  void octBasis(vec3 d, out vec3 r, out vec3 u) { r = d.y > .999 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), d)); u = cross(d, r); }
  vec2 octV(vec3 d, float hs, float ts) { float se = d.y, ce = sqrt(max(0., 1. - se * se)); return vec2(-hs * se - ts * ${PAD[1].toFixed(3)}, ts * ce + hs * se + ts * ${PAD[1].toFixed(3)}); }
  vec4 octFrame(vec2 f, vec3 P, float hs, float ts) { vec3 d = octDir(f), r, u; octBasis(d, r, u); vec2 vv = octV(d, hs, ts); return vec4(f, dot(P, r) / (2. * hs * ${PAD[0].toFixed(3)}) + .5, (dot(P, u) - vv.x) / (vv.y - vv.x)); }`;

/** [LV ride] the clock the far trees' fade-in reads (s; real-forest.js steps it). */
export const REAL_NOW = { value: 0 };

/** Bake every species' shapes. Returns { entries: Map('name:v' → row), mesh(capacity), light(…), dispose() }. */
/**
 * [tree-lab] Per quality tier: N (frames N × N), the cell (px), and how many of each species' shapes get their own far
 * version (the rest borrow the first's). Memory: the colour atlas at full size and the normals at half, both mipmapped,
 * no multisampled copies kept (each tree is photographed through a small multisampled target and copied in).
 */
export const TIERS = { light: { N: 4, cell: 64, shapes: 1 }, balanced: { N: 5, cell: 104, shapes: 3 }, high: { N: 5, cell: 128, shapes: 3 } };
export function bakeRealImpostors(renderer, kit, { tier = 'balanced' } = {}) {
  const { N, cell, shapes } = TIERS[tier] || TIERS.balanced;
  const list = [];
  for (const [name, sp] of Object.entries(kit.species)) sp.variants.forEach((t, v) => {
    if (v >= shapes) return;
    const box = new THREE.Box3(); for (const g of [t.wood, t.leaves]) { g.computeBoundingBox(); box.union(g.boundingBox); }
    list.push({ key: `${name}:${v}`, t, bark: sp.bark, half: Math.max(-box.min.x, box.max.x, -box.min.z, box.max.z) * 1.02, top: box.max.y * 1.01 });
  });
  const cols = Math.ceil(Math.sqrt(list.length)), rows = Math.ceil(list.length / cols), BW = N * cell;
  const W = cols * BW, H = rows * BW;
  const mk = (w, h, srgb) => { const t = new THREE.WebGLRenderTarget(w, h, { generateMipmaps: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); if (srgb) t.texture.colorSpace = THREE.SRGBColorSpace; return t; };
  const albedo = mk(W, H, true), normal = mk(W >> 1, H >> 1, false);
  // (one block at a time through a small multisampled target — smooth leaf edges — then copied into the atlas)
  const blockRT = (srgb) => { const t = new THREE.WebGLRenderTarget(BW, BW, { samples: 4 }); if (srgb) t.texture.colorSpace = THREE.SRGBColorSpace; return t; };
  const copyMat = new THREE.ShaderMaterial({ uniforms: { t: { value: null } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending,
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'uniform sampler2D t; varying vec2 vUv; void main() { gl_FragColor = texture2D(t, vUv); }' });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), copyMat); quad.frustumCulled = false; const qScene = new THREE.Scene(); qScene.add(quad); const qCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  // the bake materials: albedo (the textures and vertex colour, unlit) and object-space normal + the crown's occlusion
  const TX = realTreeTextures(), leafMap = TX.foliage, leafN = TX.foliageN, T = null;
  const VS = 'attribute vec3 color; attribute float aOcc; varying float vO; varying vec3 vC; varying vec2 vUv; varying vec3 vN; void main() { vO = aOcc; vC = color; vUv = uv; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
  const albedoMat = (map, cut) => new THREE.ShaderMaterial({ uniforms: { map: { value: map }, aoMap: { value: leafN } }, side: THREE.DoubleSide, vertexShader: VS,
    fragmentShader: `uniform sampler2D map, aoMap; varying vec3 vC; varying vec2 vUv; varying vec3 vN;
      void main() { vec4 c = texture2D(map, vUv); ${cut ? 'if (c.a < .42) discard; float ao = texture2D(aoMap, vUv).a;' : 'float ao = 1.;'}
        gl_FragColor = vec4(c.rgb * vC * mix(.55, 1., ao), 1.); }` });
  const normalMat = (map, cut) => new THREE.ShaderMaterial({ uniforms: { map: { value: map }, aoMap: { value: leafN } }, side: THREE.DoubleSide, vertexShader: VS,
    fragmentShader: `uniform sampler2D map, aoMap; varying vec3 vC; varying vec2 vUv; varying vec3 vN;
      varying float vO;
      void main() { ${cut ? 'vec4 c = texture2D(map, vUv); if (c.a < .42) discard;' : ''} vec3 n = normalize(vN) * (gl_FrontFacing ? 1. : -1.);
        // (alpha: the crown's occlusion, aOcc — the bark 1 — carried to the far light; [photo look])
        gl_FragColor = vec4(n * .5 + .5, ${cut ? 'vO' : '1.'}); }` });
  const r = renderer, prev = { t: r.getRenderTarget(), ac: r.autoClear, cc: r.getClearColor(new THREE.Color()), ca: r.getClearAlpha(), sc: r.getScissorTest() };
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 500);
  r.autoClear = false;
  const pass = (target, matOf, clear, srgb) => {
    const rt = blockRT(srgb), sc = target.width / W;
    list.forEach((e, k) => {
      const bx = (k % cols) * BW, by = Math.floor(k / cols) * BW;
      r.setRenderTarget(rt); r.setScissorTest(false); r.setViewport(0, 0, BW, BW); r.setClearColor(clear[0], clear[1]); r.clear(); r.setScissorTest(true);
      const meshes = [new THREE.Mesh(e.t.wood, matOf(TX.bark[e.bark].map, false)), new THREE.Mesh(e.t.leaves, matOf(leafMap, true))];
      for (const m of meshes) scene.add(m);
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        const d = octDir(i, j, N), se = d.y, ce = Math.sqrt(Math.max(0, 1 - se * se));
        cam.left = -e.half * PAD[0]; cam.right = e.half * PAD[0]; cam.bottom = -e.half * se - e.top * PAD[1]; cam.top = e.top * ce + e.half * se + e.top * PAD[1];
        cam.position.copy(d).multiplyScalar(200); cam.up.set(0, d.y > .999 ? 0 : 1, d.y > .999 ? -1 : 0); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix();
        r.setViewport(i * cell, j * cell, cell, cell); r.setScissor(i * cell, j * cell, cell, cell);
        r.render(scene, cam);
      }
      for (const m of meshes) { scene.remove(m); m.material.dispose(); }
      // the block into its place in the atlas (resolved, scaled for the half-size normal atlas)
      copyMat.uniforms.t.value = rt.texture;
      // (the atlas's storage made with its mip levels on the first copy; the mips built after the last)
      target.texture.generateMipmaps = k === 0 || k === list.length - 1;
      r.setRenderTarget(target); r.setScissorTest(true);
      r.setViewport(bx * sc, by * sc, BW * sc, BW * sc); r.setScissor(bx * sc, by * sc, BW * sc, BW * sc); r.render(qScene, qCam);
      e.rect = [bx / W, by / H, cell / W, cell / H];
    });
    rt.dispose();
  };
  pass(albedo, albedoMat, [0x000000, 0], true); pass(normal, normalMat, [0x8080ff, 0], false);
  quad.geometry.dispose(); copyMat.dispose();
  r.setScissorTest(prev.sc); r.autoClear = prev.ac; r.setClearColor(prev.cc, prev.ca); r.setRenderTarget(prev.t);
  const sz = new THREE.Vector2(); r.getSize(sz); r.setViewport(0, 0, sz.x, sz.y);
  void T;
  // the per-row table: [x, y, cell w, cell h] of each entry's block
  const rect = new THREE.DataTexture(new Float32Array(list.length * 4), 1, list.length, THREE.RGBAFormat, THREE.FloatType);
  list.forEach((e, k) => rect.image.data.set(e.rect, k * 4)); rect.needsUpdate = true; rect.minFilter = rect.magFilter = THREE.NearestFilter;
  const U = {
    uAlb: { value: albedo.texture }, uNor: { value: normal.texture }, uRect: { value: rect }, uAtlas: { value: new THREE.Vector2(W, H) },
    uGain: { value: null },
    uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color(1, 1, 1) }, uSky: { value: new THREE.Color(.6, .7, .9) }, uGnd: { value: new THREE.Color(.3, .3, .2) },
    uTrans: REAL_FOLIAGE.uTrans, uLeafK: REAL_FOLIAGE.uLeafK, ...REAL_LOD,
  };
  const material = new THREE.ShaderMaterial({
    fog: true, uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, U]),
    vertexShader: /* glsl */`
      attribute vec4 iA; attribute vec3 iB;   // iA: x, y, z, rotation; iB: half width, height, row (scaled)
      attribute float iC; attribute vec3 iD; varying vec3 vTint;   // (iD: the tree's own shade)   // ([LV ride] when its tile came, s: it dissolves in over 1.5 s — no pop at the far edge)
      uniform float uNow; varying float vBorn;
      varying float vRow;
      uniform sampler2D uRect;
      varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW; varying vec2 vRot; varying vec3 vWP; varying float vRtFade;
      ${OCT(N)}
      ${LOD_GLSL}
      #include <fog_pars_vertex>
      void main() {
        vec3 o = iA.xyz; float hs = iB.x, ts = iB.y; vRow = iB.z; vBorn = clamp((uNow - iC) / 1.5, 0., 1.); vTint = iD;
        vRtFade = uSwap > 0. ? rtFade(o) : 1.;   // ([tree-lab] the dissolve from the full model: 0 inside its band's start, 1 past it)
        if (vRtFade <= 0.) { gl_Position = vec4(0., 0., 2., 1.); return; }   // (still the full model's: off screen, no fragments)
        vec3 tc = cameraPosition - (o + vec3(0., ts * .5, 0.)); tc /= max(length(tc), 1e-3);
        float cr = cos(iA.w), sr = sin(iA.w); vRot = vec2(cr, sr);
        vec3 vl = normalize(vec3(tc.x * cr - tc.z * sr, max(tc.y, 0.) + 1e-4, tc.x * sr + tc.z * cr));
        vec3 cR, cU; octBasis(vl, cR, cU); vec2 cv = octV(vl, hs, ts); float pad = .05 * (cv.y - cv.x);
        vec3 P = cR * (position.x * 2. * hs * ${PAD[0].toFixed(3)} * 1.08) + cU * mix(cv.x - pad, cv.y + pad, position.y);
        vec2 g = octGrid(vl), b = min(floor(g), vec2(ON - 2.)), f = g - b;
        vW = vec3(min(1. - f.x, 1. - f.y), abs(f.x - f.y), min(f.x, f.y)); vW = vW * vW * vW;
        vec4 rc = texelFetch(uRect, ivec2(0, int(iB.z + .5)), 0);
        vec4 q0 = octFrame(b, P, hs, ts), q1 = octFrame(b + (f.x > f.y ? vec2(1., 0.) : vec2(0., 1.)), P, hs, ts), q2 = octFrame(b + 1., P, hs, ts);
        vF0 = vec4(rc.xy + q0.xy * rc.zw, q0.zw); vF1 = vec4(rc.xy + q1.xy * rc.zw, q1.zw); vF2 = vec4(rc.xy + q2.xy * rc.zw, q2.zw); vCell = rc.zw;
        vec3 p = o + vec3(P.x * cr + P.z * sr, P.y, -P.x * sr + P.z * cr); vWP = p;
        vec4 mvPosition = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform sampler2D uAlb, uNor, uGain; uniform vec2 uAtlas; varying float vRow; uniform vec3 uSun, uSunC, uSky, uGnd; uniform float uTrans, uLeafK;
      varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW; varying vec2 vRot; varying vec3 vWP; varying float vRtFade; varying float vBorn; varying vec3 vTint;
      ${DITHER_GLSL}
      #include <common>
      #include <fog_pars_fragment>
      vec2 cuv(vec4 F) { vec2 h = .5 / uAtlas / vCell; return F.xy + clamp(F.zw, h, 1. - h) * vCell; }
      float cin(vec4 F) { return step(0., F.z) * step(F.z, 1.) * step(0., F.w) * step(F.w, 1.); }
      void main() {
        vec3 w = vW * vec3(cin(vF0), cin(vF1), cin(vF2)); float ws = max(w.x + w.y + w.z, 1e-4); w /= ws;
        vec2 u0 = cuv(vF0), u1 = cuv(vF1), u2 = cuv(vF2), gx = dFdx(vF0.zw) * vCell, gy = dFdy(vF0.zw) * vCell;
        vec4 c = textureGrad(uAlb, u0, gx, gy) * w.x + (w.y > .03 ? textureGrad(uAlb, u1, gx, gy) * w.y : vec4(0.)) + (w.z > .03 ? textureGrad(uAlb, u2, gx, gy) * w.z : vec4(0.));
        float cov = clamp((c.a - .5) / max(fwidth(c.a) * 1.5, 1e-4) + .5, 0., 1.);
        // ([LV ride, 8 Dec] "distant mountain scenery flashing": every pixel with any coverage was drawn solid, so a far
        //  tree's 1–2 px edge came and went as the camera moved. Now cut at a blue-noise threshold that moves every frame,
        //  as the game's own tree cards do under the TAA (impostor-material.js), which averages it to a soft edge)
        if (cov < ${renderer?.bfTAA ? 'rtDither()' : '.5'}) discard;   // (no TAA — phones, Low: a plain cut at half)
        if (vBorn < 1. && vBorn <= teBN(.5)) discard;
        if (vRtFade <= rtDither()) discard;   // (the complement of the full model's dissolve: real-trees.js windPatch)
        vec3 alb = c.rgb / max(c.a, .3) * vTint;
        vec4 nn = textureGrad(uNor, w.x >= w.y && w.x >= w.z ? u0 : w.y >= w.z ? u1 : u2, gx, gy);
        vec3 n = normalize(nn.xyz * 2. - 1.);
        n = vec3(n.x * vRot.x + n.z * vRot.y, n.y, -n.x * vRot.y + n.z * vRot.x);   // (the tree's turn)
        // the near foliage's light (real-trees.js foliageMaterial): the sun with a soft wrap, the sky above and the
        // ground below, the sun through the leaves when it's behind them, the crown's occlusion
        vec3 V = normalize(cameraPosition - vWP);
        float ndl = dot(n, uSun), wrap = max(0., (ndl + .35) / 1.35);
        vec3 amb = mix(uGnd, uSky, n.y * .5 + .5);
        float back = (max(-ndl, 0.) * .6 + pow(max(dot(-V, uSun), 0.), 4.) * .9) * uTrans;
        // ([photo look] the occlusion as the near leaves take it: the sky light by all of it, the sun by half)
        float oc = nn.a;
        vec3 col = alb * (uSunC * wrap * RECIPROCAL_PI * 1.35 * mix(1., oc, .45) + amb * .72 * oc + uSunC * vec3(.85, 1., .75) * back * RECIPROCAL_PI * mix(.35, 1., oc));
        col += alb * uSunC * RECIPROCAL_PI * .45 * pow(max(ndl, 0.), 1.5) * oc * oc * vec3(1.08, 1., .62);   // (the sunlit caps: as the near leaves')
        col *= uLeafK;
        col *= texelFetch(uGain, ivec2(0, int(vRow + .5)), 0).rgb;   // ([tree-lab round 2] matched to the full model: calibrate)
        gl_FragColor = vec4(col, cov);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  material.uniforms.uAlb.value = albedo.texture; material.uniforms.uNor.value = normal.texture; material.uniforms.uRect.value = rect;
  material.uniforms.uTrans = REAL_FOLIAGE.uTrans; material.uniforms.uLeafK = REAL_FOLIAGE.uLeafK; Object.assign(material.uniforms, REAL_LOD); ditherUniforms(material.uniforms); material.uniforms.uNow = REAL_NOW;
  // [tree-lab] the far trees' shadows: the same card, turned to the light in the shadow pass (cameraPosition is the
  // light's there, so the frames chosen are the ones seen from the sun: the crown's shape from above), cut by the
  // frames' coverage; cast once the tree is past half its dissolve (the full model casts before that)
  const depthMaterial = new THREE.ShaderMaterial({
    uniforms: material.uniforms,
    vertexShader: material.vertexShader.replace(anchor('#include <fog_pars_vertex>'), '').replace(anchor('#include <fog_vertex>'), '')
      // ([LV ride] uShadow: the impostor casts for every tree past uShadow m, where the full model stops casting)
      .replace(anchor('vRtFade = uSwap > 0. ? rtFade(o) : 1.;'), 'vRtFade = uShadow > 0. ? step(uShadow, length(o.xz - uView.xz)) : uSwap > 0. ? rtFade(o) : 1.;'),
    fragmentShader: `#include <packing>
      uniform sampler2D uAlb; uniform vec2 uAtlas;
      varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW; varying float vRtFade;
      vec2 cuv(vec4 F) { vec2 h = .5 / uAtlas / vCell; return F.xy + clamp(F.zw, h, 1. - h) * vCell; }
      float cin(vec4 F) { return step(0., F.z) * step(F.z, 1.) * step(0., F.w) * step(F.w, 1.); }
      void main() {
        if (vRtFade < .5) discard;
        vec3 w = vW * vec3(cin(vF0), cin(vF1), cin(vF2)); w /= max(w.x + w.y + w.z, 1e-4);
        float a = texture2D(uAlb, cuv(vF0)).a * w.x + texture2D(uAlb, cuv(vF1)).a * w.y + texture2D(uAlb, cuv(vF2)).a * w.z;
        if (a < .5) discard;
        gl_FragColor = packDepthToRGBA(gl_FragCoord.z);
      }`,
  });
  const gain = new THREE.DataTexture(new Float32Array(list.length * 4).fill(1), 1, list.length, THREE.RGBAFormat, THREE.FloatType);
  gain.minFilter = gain.magFilter = THREE.NearestFilter; gain.needsUpdate = true; material.uniforms.uGain.value = gain;
  material.alphaToCoverage = true;
  const rows2 = new Map(list.map((e, k) => [e.key, { row: k, half: e.half, top: e.top }]));
  return {
    entries: rows2, material, depthMaterial, atlasMB: Math.round((W * H * 4 + W * H) * 1.33 / 1e5) / 10, tier, N, cell,
    mesh(capacity) {
      const g = new THREE.InstancedBufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
      const A = new Float32Array(capacity * 4), B = new Float32Array(capacity * 3);
      const C = new Float32Array(capacity).fill(-99), D = new Float32Array(capacity * 3).fill(1);
      g.setAttribute('iA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(B, 3)); g.setAttribute('iC', new THREE.InstancedBufferAttribute(C, 1)); g.setAttribute('iD', new THREE.InstancedBufferAttribute(D, 3));
      g.instanceCount = 0;
      const m = new THREE.Mesh(g, material); m.frustumCulled = false; m.name = 'Real tree impostors'; m.customDepthMaterial = depthMaterial; m.castShadow = true;
      m.setTree = (i, key, x, y, z, rot, s, born = -99, tint = null) => { const e = rows2.get(key) || rows2.get(key.replace(/:\d+$/, ':0')); const a = i * 4, b = i * 3; A[a] = x; A[a + 1] = y; A[a + 2] = z; A[a + 3] = rot; B[b] = e.half * s; B[b + 1] = e.top * s; B[b + 2] = e.row; C[i] = born; if (tint) { D[b] = tint[0]; D[b + 1] = tint[1]; D[b + 2] = tint[2]; } else D[b] = D[b + 1] = D[b + 2] = 1; };
      m.commit = (n) => { g.instanceCount = n; g.attributes.iA.needsUpdate = true; g.attributes.iB.needsUpdate = true; g.attributes.iC.needsUpdate = true; g.attributes.iD.needsUpdate = true; };
      return m;
    },
    /**
     * [tree-lab round 2] Measure each far version against its full model, under the scene's own lights (`scene`), seen
     * from `dist` m (where they swap) from four sides round the sun; set a per-entry colour gain so the two match.
     * Returns [{ key, before, after }] — each the far ÷ full luminance ratio. Re-run when the light changes.
     */
    calibrate(r, scene, dist = 70) {
      const CELL = 64, SIDES = 4, rt = new THREE.WebGLRenderTarget(CELL * SIDES * 2, CELL, { type: THREE.HalfFloatType });
      const cam = new THREE.PerspectiveCamera(30, 1, 1, 2000), far = this.mesh(1), sun = this.material.uniforms.uSun.value;
      const lit = []; scene.traverse((o) => { if (o.isLight) { lit.push(o); o.layers.enable(31); } }); cam.layers.set(31);
      const AT = new THREE.Vector3(30000, 0, 30000), prevT = r.getRenderTarget(), prevS = REAL_LOD.uSwap.value, bg = scene.background, fog = scene.fog;
      scene.background = null; scene.fog = null; REAL_LOD.uSwap.value = 0; far.layers.set(31); scene.add(far);
      const lum = (c) => c[0] * .2126 + c[1] * .7152 + c[2] * .0722, out = [];
      const read = () => { const px = new Uint16Array(rt.width * rt.height * 4); r.readRenderTargetPixels(rt, 0, 0, rt.width, rt.height, px); return px; };
      const H16 = (v) => THREE.DataUtils.fromHalfFloat(v);
      for (const [key, e] of rows2) {
        const [name, v] = key.split(':'), g = realTreeMesh(kit, name, +v, { shadows: false });
        g.position.copy(AT); g.traverse((o) => o.layers.set(31)); scene.add(g);
        far.setTree(0, key, AT.x, AT.y, AT.z, 0, 1); far.commit(1); far.material.uniforms.uView = REAL_LOD.uView;
        r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.setScissorTest(true);
        const size = Math.max(e.top, e.half * 2), D = Math.max(dist, size * 2.2), az = Math.atan2(sun.x, sun.z);
        cam.fov = THREE.MathUtils.radToDeg(2 * Math.atan(size * .55 / D)); cam.updateProjectionMatrix();
        for (let k = 0; k < SIDES; k++) {
          const a = az + k * Math.PI / 2;
          cam.position.set(AT.x + Math.sin(a) * D, AT.y + e.top * .45, AT.z + Math.cos(a) * D); cam.lookAt(AT.x, AT.y + e.top * .45, AT.z); cam.updateMatrixWorld();
          for (const [x, show] of [[0, 'g'], [1, 'f']]) {
            g.visible = show === 'g'; far.visible = show === 'f';
            r.setViewport((k * 2 + x) * CELL, 0, CELL, CELL); r.setScissor((k * 2 + x) * CELL, 0, CELL, CELL); r.render(scene, cam);
          }
        }
        r.setScissorTest(false);
        const px = read(), m = [[0, 0, 0, 0], [0, 0, 0, 0]];
        for (let y = 0; y < CELL; y++) for (let x = 0; x < CELL * SIDES * 2; x++) {
          const i = (y * rt.width + x) * 4, a = H16(px[i + 3]); if (a < .5) continue;
          const which = Math.floor(x / CELL) % 2; m[which][0] += H16(px[i]); m[which][1] += H16(px[i + 1]); m[which][2] += H16(px[i + 2]); m[which][3]++;
        }
        scene.remove(g);
        const full = m[0].slice(0, 3).map((c) => c / Math.max(1, m[0][3])), fr = m[1].slice(0, 3).map((c) => c / Math.max(1, m[1][3]));
        const cur = gain.image.data.slice(e.row * 4, e.row * 4 + 3), before = lum(fr) / Math.max(1e-4, lum(full));
        // the gain that brings the far's mean to the full's (luminance within ×0.6–1.6, the hue within ±15 %)
        const gl = Math.min(1.6, Math.max(.6, lum(full) / Math.max(1e-4, lum(fr))));
        const gk = [0, 1, 2].map((c) => cur[c] * gl * Math.min(1.15, Math.max(.87, (full[c] / Math.max(1e-4, fr[c])) / gl)));
        if (m[0][3] > 30 && m[1][3] > 30) gain.image.data.set([...gk, 1], e.row * 4);
        out.push({ key, before: +before.toFixed(3), gain: gk.map((x) => +x.toFixed(3)) });
      }
      gain.needsUpdate = true;
      scene.remove(far); for (const o of lit) o.layers.disable(31);
      scene.background = bg; scene.fog = fog; REAL_LOD.uSwap.value = prevS; r.setRenderTarget(prevT); rt.dispose();
      const sz = new THREE.Vector2(); r.getSize(sz); r.setViewport(0, 0, sz.x, sz.y);
      return out;
    },
    light(sunDir, sunC, sky, gnd) { const u = material.uniforms; u.uSun.value.copy(sunDir); u.uSunC.value.copy(sunC); u.uSky.value.copy(sky); u.uGnd.value.copy(gnd); },
    dispose() { albedo.dispose(); normal.dispose(); rect.dispose(); material.dispose(); depthMaterial.dispose(); },
  };
}
