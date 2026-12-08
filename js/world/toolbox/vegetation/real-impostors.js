// Toolbox vegetation: the realistic trees' far version (tree-lab-test, 8 Dec 2026): each species' shapes photographed
// from an N × N grid of directions over the upper hemisphere (hemi-octahedral impostors — Brucks' method, as the tree
// engine's experiment branch), into two atlases: ALBEDO (the cards' and bark's own colour, unlit, alpha the coverage)
// and NORMAL (object-space normal, alpha the crown's ambient occlusion). A far tree is one camera-facing quad that blends
// the three frames nearest the view and is LIT LIVE with the same light model as the near foliage (sun with wrap, sky,
// translucency, crown occlusion) — so the swap from near to far is a change of detail, not of colour.
//
//   const imp = bakeRealImpostors(renderer, kit, { N: 5, cell: 112 })
//   const mesh = imp.mesh(capacity)          an instanced mesh: mesh.setTree(i, entry, x, y, z, rot, s); mesh.count = n
//   imp.light(sunDir, sunColor, skyColor, groundColor)   each frame (or when the light changes)
import * as THREE from '../../../../vendor/three.js';
import { REAL_FOLIAGE, realTreeTextures } from './real-trees.js';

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

/** Bake every species' shapes. Returns { entries: Map('name:v' → row), mesh(capacity), light(…), dispose() }. */
export function bakeRealImpostors(renderer, kit, { N = 5, cell = 112 } = {}) {
  const list = [];
  for (const [name, sp] of Object.entries(kit.species)) sp.variants.forEach((t, v) => {
    const box = new THREE.Box3(); for (const g of [t.wood, t.leaves]) { g.computeBoundingBox(); box.union(g.boundingBox); }
    list.push({ key: `${name}:${v}`, t, bark: sp.bark, half: Math.max(-box.min.x, box.max.x, -box.min.z, box.max.z) * 1.02, top: box.max.y * 1.01 });
  });
  const cols = Math.ceil(Math.sqrt(list.length)), rows = Math.ceil(list.length / cols), BW = N * cell;
  const W = cols * BW, H = rows * BW;
  const mk = () => { const t = new THREE.WebGLRenderTarget(W, H, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, samples: 4 }); return t; };
  const albedo = mk(), normal = mk();
  albedo.texture.colorSpace = THREE.SRGBColorSpace;
  // the bake materials: albedo (the textures and vertex colour, unlit) and object-space normal + the crown's occlusion
  const TX = realTreeTextures(), leafMap = TX.foliage, leafN = TX.foliageN, T = null;
  const VS = 'attribute vec3 color; varying vec3 vC; varying vec2 vUv; varying vec3 vN; void main() { vC = color; vUv = uv; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }';
  const albedoMat = (map, cut) => new THREE.ShaderMaterial({ uniforms: { map: { value: map }, aoMap: { value: leafN } }, side: THREE.DoubleSide, vertexShader: VS,
    fragmentShader: `uniform sampler2D map, aoMap; varying vec3 vC; varying vec2 vUv; varying vec3 vN;
      void main() { vec4 c = texture2D(map, vUv); ${cut ? 'if (c.a < .42) discard; float ao = texture2D(aoMap, vUv).a;' : 'float ao = 1.;'}
        gl_FragColor = vec4(c.rgb * vC * mix(.55, 1., ao), 1.); }` });
  const normalMat = (map, cut) => new THREE.ShaderMaterial({ uniforms: { map: { value: map }, aoMap: { value: leafN } }, side: THREE.DoubleSide, vertexShader: VS,
    fragmentShader: `uniform sampler2D map, aoMap; varying vec3 vC; varying vec2 vUv; varying vec3 vN;
      void main() { ${cut ? 'vec4 c = texture2D(map, vUv); if (c.a < .42) discard;' : ''} vec3 n = normalize(vN) * (gl_FrontFacing ? 1. : -1.);
        // (alpha: how dark the vertex colour says this spot is — the crown's own occlusion, carried to the far light)
        gl_FragColor = vec4(n * .5 + .5, clamp(dot(vC, vec3(.33)) * 1.15, 0., 1.)); }` });
  const r = renderer, prev = { t: r.getRenderTarget(), ac: r.autoClear, cc: r.getClearColor(new THREE.Color()), ca: r.getClearAlpha(), sc: r.getScissorTest() };
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 500);
  r.autoClear = false;
  const pass = (target, matOf, clear) => {
    r.setRenderTarget(target); r.setScissorTest(false); r.setClearColor(clear[0], clear[1]); r.clear(); r.setScissorTest(true);
    list.forEach((e, k) => {
      const bx = (k % cols) * BW, by = Math.floor(k / cols) * BW;
      const meshes = [new THREE.Mesh(e.t.wood, matOf(TX.bark[e.bark].map, false)), new THREE.Mesh(e.t.leaves, matOf(leafMap, true))];
      for (const m of meshes) scene.add(m);
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        const d = octDir(i, j, N), se = d.y, ce = Math.sqrt(Math.max(0, 1 - se * se));
        cam.left = -e.half * PAD[0]; cam.right = e.half * PAD[0]; cam.bottom = -e.half * se - e.top * PAD[1]; cam.top = e.top * ce + e.half * se + e.top * PAD[1];
        cam.position.copy(d).multiplyScalar(200); cam.up.set(0, d.y > .999 ? 0 : 1, d.y > .999 ? -1 : 0); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix();
        r.setViewport(bx + i * cell, by + j * cell, cell, cell); r.setScissor(bx + i * cell, by + j * cell, cell, cell);
        r.render(scene, cam);
      }
      for (const m of meshes) { scene.remove(m); m.material.dispose(); }
      e.rect = [bx / W, by / H, cell / W, cell / H];
    });
  };
  pass(albedo, albedoMat, [0x000000, 0]); pass(normal, normalMat, [0x8080ff, 0]);
  r.setScissorTest(prev.sc); r.autoClear = prev.ac; r.setClearColor(prev.cc, prev.ca); r.setRenderTarget(prev.t);
  const sz = new THREE.Vector2(); r.getSize(sz); r.setViewport(0, 0, sz.x, sz.y);
  void T;
  // the per-row table: [x, y, cell w, cell h] of each entry's block
  const rect = new THREE.DataTexture(new Float32Array(list.length * 4), 1, list.length, THREE.RGBAFormat, THREE.FloatType);
  list.forEach((e, k) => rect.image.data.set(e.rect, k * 4)); rect.needsUpdate = true; rect.minFilter = rect.magFilter = THREE.NearestFilter;
  const U = {
    uAlb: { value: albedo.texture }, uNor: { value: normal.texture }, uRect: { value: rect }, uAtlas: { value: new THREE.Vector2(W, H) },
    uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color(1, 1, 1) }, uSky: { value: new THREE.Color(.6, .7, .9) }, uGnd: { value: new THREE.Color(.3, .3, .2) },
    uTrans: REAL_FOLIAGE.uTrans, uLeafK: REAL_FOLIAGE.uLeafK,
  };
  const material = new THREE.ShaderMaterial({
    fog: true, uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, U]),
    vertexShader: /* glsl */`
      attribute vec4 iA; attribute vec3 iB;   // iA: x, y, z, rotation; iB: half width, height, row (scaled)
      uniform sampler2D uRect;
      varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW; varying vec2 vRot; varying vec3 vWP;
      ${OCT(N)}
      #include <fog_pars_vertex>
      void main() {
        vec3 o = iA.xyz; float hs = iB.x, ts = iB.y;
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
      uniform sampler2D uAlb, uNor; uniform vec2 uAtlas; uniform vec3 uSun, uSunC, uSky, uGnd; uniform float uTrans, uLeafK;
      varying vec4 vF0; varying vec4 vF1; varying vec4 vF2; varying vec2 vCell; varying vec3 vW; varying vec2 vRot; varying vec3 vWP;
      #include <common>
      #include <fog_pars_fragment>
      vec2 cuv(vec4 F) { vec2 h = .5 / uAtlas / vCell; return F.xy + clamp(F.zw, h, 1. - h) * vCell; }
      float cin(vec4 F) { return step(0., F.z) * step(F.z, 1.) * step(0., F.w) * step(F.w, 1.); }
      void main() {
        vec3 w = vW * vec3(cin(vF0), cin(vF1), cin(vF2)); float ws = max(w.x + w.y + w.z, 1e-4); w /= ws;
        vec2 u0 = cuv(vF0), u1 = cuv(vF1), u2 = cuv(vF2), gx = dFdx(vF0.zw) * vCell, gy = dFdy(vF0.zw) * vCell;
        vec4 c = textureGrad(uAlb, u0, gx, gy) * w.x + (w.y > .03 ? textureGrad(uAlb, u1, gx, gy) * w.y : vec4(0.)) + (w.z > .03 ? textureGrad(uAlb, u2, gx, gy) * w.z : vec4(0.));
        float cov = clamp((c.a - .5) / max(fwidth(c.a) * 1.5, 1e-4) + .5, 0., 1.);
        if (cov <= .02) discard;
        vec3 alb = c.rgb / max(c.a, .3);
        vec4 nn = textureGrad(uNor, w.x >= w.y && w.x >= w.z ? u0 : w.y >= w.z ? u1 : u2, gx, gy);
        vec3 n = normalize(nn.xyz * 2. - 1.);
        n = vec3(n.x * vRot.x + n.z * vRot.y, n.y, -n.x * vRot.y + n.z * vRot.x);   // (the tree's turn)
        // the near foliage's light (real-trees.js foliageMaterial): the sun with a soft wrap, the sky above and the
        // ground below, the sun through the leaves when it's behind them, the crown's occlusion
        vec3 V = normalize(cameraPosition - vWP);
        float ndl = dot(n, uSun), wrap = max(0., (ndl + .35) / 1.35);
        vec3 amb = mix(uGnd, uSky, n.y * .5 + .5);
        float back = (max(-ndl, 0.) * .6 + pow(max(dot(-V, uSun), 0.), 4.) * .9) * uTrans;
        vec3 col = alb * (uSunC * wrap * RECIPROCAL_PI * 1.35 + amb * .72 + uSunC * vec3(.85, 1., .75) * back * RECIPROCAL_PI);
        col *= mix(.55, 1., nn.a) * uLeafK;
        gl_FragColor = vec4(col, cov);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  });
  material.uniforms.uAlb.value = albedo.texture; material.uniforms.uNor.value = normal.texture; material.uniforms.uRect.value = rect;
  material.uniforms.uTrans = REAL_FOLIAGE.uTrans; material.uniforms.uLeafK = REAL_FOLIAGE.uLeafK;
  material.alphaToCoverage = true;
  const rows2 = new Map(list.map((e, k) => [e.key, { row: k, half: e.half, top: e.top }]));
  return {
    entries: rows2, material, atlasMB: Math.round(W * H * 8 * 1.33 / 1e5) / 10,
    mesh(capacity) {
      const g = new THREE.InstancedBufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
      const A = new Float32Array(capacity * 4), B = new Float32Array(capacity * 3);
      g.setAttribute('iA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('iB', new THREE.InstancedBufferAttribute(B, 3));
      g.instanceCount = 0;
      const m = new THREE.Mesh(g, material); m.frustumCulled = false; m.name = 'Real tree impostors';
      m.setTree = (i, key, x, y, z, rot, s) => { const e = rows2.get(key); A.set([x, y, z, rot], i * 4); B.set([e.half * s, e.top * s, e.row], i * 3); };
      m.commit = (n) => { g.instanceCount = n; g.attributes.iA.needsUpdate = true; g.attributes.iB.needsUpdate = true; };
      return m;
    },
    light(sunDir, sunC, sky, gnd) { const u = material.uniforms; u.uSun.value.copy(sunDir); u.uSunC.value.copy(sunC); u.uSky.value.copy(sky); u.uGnd.value.copy(gnd); },
    dispose() { albedo.dispose(); normal.dispose(); rect.dispose(); material.dispose(); },
  };
}
