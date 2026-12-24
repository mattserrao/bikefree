// [peru-bolivia, 15 Dec 2026] A salt flat ridden on (first used by the Salar de Uyuni; owner: "Dry out, mirror back"): one
// plane at the salt's level from the rider to the horizon, drawn over the route's own road.
//
//   dry   white salt crust in hexagon-like plates (a jittered cell pattern, in world metres), their edges raised and lit by
//         the sun, two polished wheel tracks along the route, all of it fading to plain white before it could shimmer
//   wet   a few millimetres of still water: the scene drawn a second time from under the surface (a planar reflection,
//         Lengyel's oblique near plane, as three's Reflector does it), the plates faint beneath; only while there is any
//
//   ridges   [route polish 2, 17 Dec] (owner: "a 3D model of the salt formations") near the rider the plates' raised edges are
//         real geometry (salt-ridges.js): lumps of crust 2–13 cm high that throw their shadow on the plates, sinking into the
//         drawn pattern with distance and into the water where it comes up. Low along the wheel track.
//
//   "effects": { "saltFlat": { "levelM": 3657.1, "wet": [fromM, toM], "depthTint", "reachM": 16000, "trackFromM": 5000 } }
//   wet: the stretch of the ride (metres ridden, out and back counted on) over which the water comes up; after it, a mirror.
//
// The reflection is drawn just before the frame (installEffects.beforeDraw, from world._draw), once, at half the canvas or
// less: the flat has next to nothing on it, so a second pass is cheap there. Not for a busy map.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { anchor } from '../core/shader-patch.js';
import { SaltRidges, SALT_GLSL, PLATE_M, saltTable } from './salt-ridges.js';

const SIZE = { low: 384, balanced: 768, high: 1280, ultra: 1600 };
const MAX_TRACK = 24;

const PATTERN = /* glsl */`
  uniform sampler2D uSaltMirror; uniform mat4 uSaltMat; uniform float uSaltWet; uniform vec2 uSaltTrack[${MAX_TRACK}]; uniform int uSaltTrackN; uniform vec3 uSaltSun; uniform vec4 uSaltNear;
  varying vec3 vSaltP;
  float saltTrackD(vec2 p) {   // metres from the route's line
    float d = 1e4;
    for (int i = 0; i < ${MAX_TRACK - 1}; i++) { if (i >= uSaltTrackN - 1) break; vec2 a = uSaltTrack[i], e = uSaltTrack[i + 1] - a, w = p - a; d = min(d, distance(w, e * clamp(dot(w, e) / dot(e, e), 0., 1.))); }
    return d;
  }
  ${SALT_GLSL}
  float saltEdge, saltK, saltTrackK; vec2 saltN2;
`;

/** The corners that matter of the route's line on the salt, thinned to MAX_TRACK points (Douglas–Peucker by halves). */
export function thin(pts, max) {
  let tol = .4, out = pts;
  const dp = (a, b, keep) => {
    const [A, B] = [pts[a], pts[b]], L = Math.hypot(B.x - A.x, B.y - A.y) || 1; let m = 0, k = -1;
    for (let i = a + 1; i < b; i++) { const d = Math.abs((pts[i].x - A.x) * (B.y - A.y) - (pts[i].y - A.y) * (B.x - A.x)) / L; if (d > m) { m = d; k = i; } }
    if (m > tol) { dp(a, k, keep); keep.push(k); dp(k, b, keep); }
  };
  for (let t = 0; t < 14; t++, tol *= 1.6) { const keep = [0]; dp(0, pts.length - 1, keep); keep.push(pts.length - 1); out = keep.map((i) => pts[i]); if (out.length <= max) break; }
  return out.slice(0, max);
}

export const saltFlat = {
  install(world, opts) {
    const L = opts.levelM, reach = opts.reachM || 16000, route = world.route, index = world.index, wetS = opts.wet || null;
    const u = {
      uSaltMirror: { value: null }, uSaltMat: { value: new THREE.Matrix4() }, uSaltWet: { value: 0 }, uSaltTrackN: { value: 0 },
      uSaltTrack: { value: Array.from({ length: MAX_TRACK }, () => new THREE.Vector2()) }, uSaltSun: { value: new THREE.Vector3(0, 1, 0) }, uSaltTab: { value: saltTable().texture }, uSaltNear: { value: new THREE.Vector4(0, 0, -2, -1) },   // (uSaltNear: x, z, where the ridges begin to sink, where they are gone)
    };
    const end = route.turnIdx || route.dist.length - 1, line = [];
    for (let i = 0; i <= end; i++) if (route.dist[i] >= (opts.trackFromM || 0)) line.push(new THREE.Vector2(index.xs[i], index.zs[i]));
    const track = line.length > 1 ? thin(line, MAX_TRACK) : [];
    track.forEach((p, i) => u.uSaltTrack.value[i].copy(p)); u.uSaltTrackN.value = track.length;

    // rings widening to the horizon, so the near ones are small enough for exact depth against what stands on the salt
    const pos = [], idx = [], seg = 64, radii = [0]; for (let r = 6; r < reach; r *= 1.7) radii.push(r); radii.push(reach);
    for (const r of radii) for (let k = 0; k < seg; k++) pos.push(Math.cos(k / seg * 6.28318) * r, 0, Math.sin(k / seg * 6.28318) * r);
    for (let a = 0; a + 1 < radii.length; a++) for (let k = 0; k < seg; k++) { const p = a * seg + k, q = a * seg + (k + 1) % seg; idx.push(p, q, p + seg, q, q + seg, p + seg); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setIndex(idx);

    const makeMat = (ridge) => {
    const mat = new THREE.MeshStandardMaterial({ color: opts.color || '#f4f3f0', roughness: .92, metalness: 0 });   // (no polygon offset: at a grazing angle it pulled the flat over the far hills' feet)
    mat.name = 'salt'; mat.customProgramCacheKey = () => `bf-salt-flat-2${ridge ? 'r' : ''}`;
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vSaltP;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvSaltP = (modelMatrix * vec4(position, 1.)).xyz;');
      if (ridge) s.vertexShader = s.vertexShader.replace('varying vec3 vSaltP;', 'varying vec3 vSaltP; varying float vSaltY; uniform vec4 uSaltNear; uniform float uSaltWet;')
        .replace(anchor('#include <beginnormal_vertex>'), `#include <beginnormal_vertex>
          vec2 rP = (modelMatrix * vec4(position, 1.)).xz; float rK = (1. - smoothstep(uSaltNear.z, uSaltNear.w, distance(rP, uSaltNear.xy))) * (1. - smoothstep(.05, .7, uSaltWet));
          objectNormal.xz *= rK; objectNormal = normalize(objectNormal);`)
        .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvSaltY = position.y; transformed.y = (position.y + .004) * rK - .004;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${HASH_GLSL}\n${PATTERN}${ridge ? 'varying float vSaltY;' : ''}`)
        .replace(anchor('#include <map_fragment>'), `#include <map_fragment>
          {
            float dist = distance(vSaltP, cameraPosition), near1 = 1. - smoothstep(22., 90., dist), far1 = 1. - smoothstep(120., 900., dist);
            vec2 P = vSaltP.xz; vec4 c = dist < 92. ? saltCells(P) : vec4(1., 0., 0., 0.);   // (past there nothing of a plate shows)
            float px = max(fwidth(vSaltP.x), fwidth(vSaltP.z));
            saltEdge = (1. - smoothstep(.015, .075 + px * .6, c.x)) * near1; saltN2 = -c.yz * saltEdge;
            float big = vn2(P * .021) * .6 + vn2(P * .087) * .4, grain = vn2(P * 23.) * near1;
            float td = uSaltTrackN > 1 ? saltTrackD(P) : 1e4;
            saltTrackK = (exp(-pow((abs(td) - .85) / .34, 2.)) * .8 + (1. - smoothstep(2.2, 4.2, td)) * .35) * (1. - smoothstep(500., 1800., dist));
            saltK = near1;
            vec3 col = diffuseColor.rgb * (.95 + .05 * big) * (.965 + .05 * grain) * (.985 + .03 * (c.w - .5) * near1);
            // near the rider the ridges are real: the drawn ones make way for them, and the plates take their shadow
            float kR = (1. - smoothstep(uSaltNear.z, uSaltNear.w, distance(P, uSaltNear.xy))) * (1. - smoothstep(.05, .7, uSaltWet));
            ${ridge ? `saltEdge = 0.; col = mix(col * vec3(.93, .93, .935), vec3(1.), smoothstep(.004, .045, vSaltY) * .85);` : `
            saltEdge *= 1. - kR; saltN2 *= 1. - kR;
            col = mix(col, vec3(1.), saltEdge * .42 * (1. - saltTrackK * .7)); col = mix(col, col * vec3(.56, .57, .6), smoothstep(.9, 1., 1. - smoothstep(0., .022 + px * .35, c.x)) * near1 * .75 * (1. - kR));
            if (kR > .01 && c.x < .45) {
              float h = saltH(P, td), m = c.x * ${PLATE_M}, run = dot(uSaltSun.xz, c.yz) * m;   // the way to the edge, and the sun's height over it there
              float up = m * uSaltSun.y / max(1e-3, dot(uSaltSun.xz, c.yz));
              float sh = run > 0. ? 1. - smoothstep(h * .55, h * 1.15 + px, up) : 0.;
              col *= mix(vec3(1.), vec3(.66, .72, .84), sh * kR); col *= 1. - exp(-m / .11) * min(1., h * 11.) * .2 * kR;
            }`}
            col = mix(col, col * vec3(.86, .855, .835), saltTrackK * .75);
            col *= 1. - uSaltWet * .3;
            diffuseColor.rgb = col;
          }`)
        .replace(anchor('#include <normal_fragment_maps>'), `#include <normal_fragment_maps>
          { float gd = distance(vSaltP, cameraPosition), gk = (1. - smoothstep(7., 26., gd)) * (1. - uSaltWet);
            vec2 gr = vec2(0.); if (gk > .01) gr = ((saltNoise(vSaltP.xz * 26.) - .5) * .46 + (saltNoise(vSaltP.xz * 9.1) - .5) * .2 + (saltNoise(vSaltP.xz * 1.1) - .5) * .05) * gk;   // pitted crust, close by
            ${ridge ? 'normal = normalize(normal + (viewMatrix * vec4(gr.x, 0., gr.y, 0.)).xyz * 1.3);' : `vec3 wn = normalize(vec3(saltN2.x * .55 * (1. - uSaltWet) + gr.x * (1. - saltTrackK * .6), 1., saltN2.y * .55 * (1. - uSaltWet) + gr.y * (1. - saltTrackK * .6))); normal = normalize((viewMatrix * vec4(wn, 0.)).xyz);`} }`)
        .replace(anchor('#include <opaque_fragment>'), `
          if (uSaltWet > .001) {
            vec3 V = normalize(cameraPosition - vSaltP); float dist = distance(vSaltP, cameraPosition);
            // the film comes up in pools first, then covers everything; the faintest breath of wind on it
            float pool = vn2(vSaltP.xz * .035) * .65 + vn2(vSaltP.xz * .16) * .35, film = smoothstep(1. - uSaltWet * 1.25, 1.12 - uSaltWet * 1.25, pool + uSaltWet * .12);
            vec4 q = uSaltMat * vec4(vSaltP, 1.); vec2 rip = (vec2(vn2(vSaltP.xz * 1.9), vn2(vSaltP.xz * 1.9 + 31.)) - .5) * .0035 * (1. - smoothstep(10., 160., dist));
            vec3 mir = texture2D(uSaltMirror, clamp(q.xy / q.w + rip, .001, .999)).rgb;
            float F = mix(.42, 1., pow(1. - max(V.y, 0.), 2.4));
            outgoingLight = mix(outgoingLight, mix(outgoingLight * .55 + mir * .1, mir * .97, F), film * (1. - saltEdge * .18));
          }
          #include <opaque_fragment>`);
    };
    return mat; };
    const mat = makeMat(false);
    const mesh = new THREE.Mesh(g, mat); mesh.name = 'Salt flat'; mesh.receiveShadow = true; mesh.castShadow = false; mesh.frustumCulled = false; mesh.renderOrder = 2; mesh.userData.bake = false;
    mesh.position.y = L; world.scene.add(mesh);
    const ridges = new SaltRidges(world, { levelM: L, quality: world.qualityKey, track, material: makeMat(true), near: u.uSaltNear.value });

    const cam = new THREE.PerspectiveCamera(), rt = { target: null };
    const n = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), look = new THREE.Vector3(), tgt = new THREE.Vector3(), rot = new THREE.Matrix4(), plane = new THREE.Plane(), clip = new THREE.Vector4(), q = new THREE.Vector4();
    const reflect = () => {
      const r = world.renderer, c = world.camera, w = u.uSaltWet.value;
      if (w <= .001 || c.position.y < L) return;
      const W = Math.min(SIZE[world.qualityKey] || 768, r.domElement.width), H = Math.max(64, Math.round(W * r.domElement.height / Math.max(1, r.domElement.width)));
      if (!rt.target || rt.target.width !== W || rt.target.height !== H) { rt.target?.dispose(); rt.target = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 0 }); u.uSaltMirror.value = rt.target.texture; }
      c.updateMatrixWorld(); rot.extractRotation(c.matrixWorld);
      cam.position.copy(c.position); cam.position.y = 2 * L - c.position.y;
      look.set(0, 0, -1).applyMatrix4(rot).add(c.position); tgt.copy(look); tgt.y = 2 * L - look.y;
      cam.layers.mask = c.layers.mask; cam.up.set(0, 1, 0).applyMatrix4(rot).reflect(n); cam.lookAt(tgt); cam.far = c.far; cam.near = c.near; cam.updateMatrixWorld(); cam.projectionMatrix.copy(c.projectionMatrix);
      u.uSaltMat.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse);
      plane.setFromNormalAndCoplanarPoint(n, v.set(0, L - .02, 0)).applyMatrix4(cam.matrixWorldInverse); clip.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant);
      const e = cam.projectionMatrix.elements;
      if (c.reversedDepth) {
        // a reversed depth buffer (near 1, far 0): the near condition is z <= w, so z = w - k (C . v), k just small enough that
        // nothing in the view has a negative z; three keeps its hands off a camera already marked as reversed
        cam._reversedDepth = true;
        let m = 1e-6; for (const a of [-1, 1]) for (const b of [-1, 1]) m = Math.max(m, clip.x * (a + e[8]) / e[0] + clip.y * (b + e[9]) / e[5] - clip.z);
        const k = .999 / m; e[2] = -k * clip.x; e[6] = -k * clip.y; e[10] = -1 - k * clip.z; e[14] = -k * clip.w;
      } else {
        q.set((Math.sign(clip.x) + e[8]) / e[0], (Math.sign(clip.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); clip.multiplyScalar(2 / clip.dot(q));
        e[2] = clip.x; e[6] = clip.y; e[10] = clip.z + 1; e[14] = clip.w;
      }
      const was = r.getRenderTarget(), tone = r.toneMapping, auto = r.shadowMap.autoUpdate;
      const far = world.farLand?.mesh, farOn = far?.visible; if (far) far.visible = false;   // (it lies 80 m down close by: its underside showed as a shore)
      mesh.visible = false; const rOn = ridges.group.visible; ridges.group.visible = false; r.toneMapping = THREE.NoToneMapping; r.shadowMap.autoUpdate = false;
      r.setRenderTarget(rt.target); r.clear(); r.render(world.scene, cam); r.setRenderTarget(was);
      if (far) far.visible = farOn;
      mesh.visible = true; ridges.group.visible = rOn; r.toneMapping = tone; r.shadowMap.autoUpdate = auto;
    };
    // the road's own ribbon, marks and fades where the salt lies over them: those triangles go (pulled toward the eye so that they
    // don't flicker on the ground, they came through the salt a few metres off)
    const seen = new WeakSet(), v3 = new THREE.Vector3(); let wait = 0;
    const clearRoad = () => {
      for (const road of [world.road, world.shoulder]) road?.traverse?.((o) => {
        if (!o.isMesh || seen.has(o)) return;
        seen.add(o); const geo = o.geometry, P = geo.attributes.position; if (!P || !geo.index) return;
        o.updateWorldMatrix(true, false); const low = new Uint8Array(P.count); for (let i = 0; i < P.count; i++) low[i] = v3.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).y < L ? 1 : 0;
        const A = geo.index.array, out = []; for (let t = 0; t < A.length; t += 3) if (!(low[A[t]] && low[A[t + 1]] && low[A[t + 2]])) out.push(A[t], A[t + 1], A[t + 2]);
        if (out.length < A.length) geo.setIndex(out);
      });
    };
    return {
      tick() {
        if (wait-- <= 0) { clearRoad(); wait = 60; }
        const c = world.camera.position; mesh.position.x = Math.round(c.x / 4) * 4; mesh.position.z = Math.round(c.z / 4) * 4;
        if (wetS) { const k = Math.max(0, Math.min(1, ((world.s || 0) - wetS[0]) / (wetS[1] - wetS[0]))); u.uSaltWet.value = k * k * (3 - 2 * k); }
        ridges.tick(c, u.uSaltWet.value < .7);
        if (world.sunDir) u.uSaltSun.value.copy(world.sunDir);
      },
      beforeDraw: reflect,
      get wet() { return u.uSaltWet.value; }, get target() { return rt.target; },
      get ridges() { return ridges; }, setVisible(on) { mesh.visible = on; ridges.on = on; },
      dispose() { ridges.dispose(); mesh.removeFromParent(); g.dispose(); mat.dispose(); rt.target?.dispose(); },
    };
  },
};
