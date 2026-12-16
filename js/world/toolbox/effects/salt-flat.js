// [peru-bolivia, 15 Dec 2026] A salt flat ridden on (first used by the Salar de Uyuni; owner: "Dry out, mirror back"): one
// plane at the salt's level from the rider to the horizon, drawn over the route's own road.
//
//   dry   white salt crust in hexagon-like plates (a jittered cell pattern, in world metres), their edges raised and lit by
//         the sun, two polished wheel tracks along the route, all of it fading to plain white before it could shimmer
//   wet   a few millimetres of still water: the scene drawn a second time from under the surface (a planar reflection,
//         Lengyel's oblique near plane, as three's Reflector does it), the plates faint beneath; only while there is any
//
//   "effects": { "saltFlat": { "levelM": 3657.1, "wet": [fromM, toM], "depthTint", "reachM": 16000, "trackFromM": 5000 } }
//   wet: the stretch of the ride (metres ridden, out and back counted on) over which the water comes up; after it, a mirror.
//
// The reflection is drawn just before the frame (installEffects.beforeDraw, from world._draw), once, at half the canvas or
// less: the flat has next to nothing on it, so a second pass is cheap there. Not for a busy map.
import * as THREE from '../../../../vendor/three.js';

const SIZE = { low: 384, balanced: 768, high: 1280, ultra: 1600 };
const MAX_TRACK = 24;

const PATTERN = /* glsl */`
  uniform sampler2D uSaltMirror; uniform mat4 uSaltMat; uniform float uSaltWet; uniform vec2 uSaltTrack[${MAX_TRACK}]; uniform int uSaltTrackN; uniform vec3 uSaltSun;
  varying vec3 vSaltP;
  vec2 saltHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
  // the crust's plates: distance to the nearest plate edge (m-ish) and the direction across it, jittered hexagon centres
  vec4 saltCells(vec2 p) {
    vec2 g = vec2(p.x + floor(p.y / .866) * .5, p.y / .866); vec2 b = floor(g); float d1 = 9., d2 = 9.; vec2 c1 = vec2(0.), c2 = vec2(0.);
    for (int j = -1; j <= 1; j++) for (int i = -2; i <= 2; i++) {
      vec2 k = vec2(floor(p.x - (b.y + float(j)) * .5 + .5) + float(i), b.y + float(j));
      vec2 c = vec2(k.x + k.y * .5, k.y * .866) + (saltHash(k) - .5) * .34; float d = distance(p, c);
      if (d < d1) { d2 = d1; c2 = c1; d1 = d; c1 = c; } else if (d < d2) { d2 = d; c2 = c; }
    }
    vec2 n = normalize(c2 - c1 + 1e-5);
    return vec4(abs(dot(p - (c1 + c2) * .5, n)), n, saltHash(c1 * 7.13).x);
  }
  float saltNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(saltHash(i).x, saltHash(i + vec2(1, 0)).x, f.x), mix(saltHash(i + vec2(0, 1)).x, saltHash(i + vec2(1, 1)).x, f.x), f.y); }
  float saltTrackD(vec2 p) {   // metres from the route's line
    float d = 1e4;
    for (int i = 0; i < ${MAX_TRACK - 1}; i++) { if (i >= uSaltTrackN - 1) break; vec2 a = uSaltTrack[i], e = uSaltTrack[i + 1] - a, w = p - a; d = min(d, distance(w, e * clamp(dot(w, e) / dot(e, e), 0., 1.))); }
    return d;
  }
  float saltEdge, saltK, saltTrackK; vec2 saltN2;
`;

/** The corners that matter of the route's line on the salt, thinned to MAX_TRACK points (Douglas–Peucker by halves). */
function thin(pts, max) {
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
      uSaltTrack: { value: Array.from({ length: MAX_TRACK }, () => new THREE.Vector2()) }, uSaltSun: { value: new THREE.Vector3(0, 1, 0) },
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

    const mat = new THREE.MeshStandardMaterial({ color: opts.color || '#f4f3f0', roughness: .92, metalness: 0 });   // (no polygon offset: at a grazing angle it pulled the flat over the far hills' feet)
    mat.name = 'salt'; mat.customProgramCacheKey = () => 'bf-salt-flat-1';
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSaltP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvSaltP = (modelMatrix * vec4(position, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${PATTERN}`)
        .replace('#include <map_fragment>', `#include <map_fragment>
          {
            float dist = distance(vSaltP, cameraPosition), near1 = 1. - smoothstep(22., 90., dist), far1 = 1. - smoothstep(120., 900., dist);
            vec2 P = vSaltP.xz; vec2 warp = vec2(saltNoise(P * .9), saltNoise(P * .9 + 17.)) - .5;
            vec4 c = saltCells(P / 1.35 + warp * .16); float px = max(fwidth(vSaltP.x), fwidth(vSaltP.z));
            saltEdge = (1. - smoothstep(.015, .075 + px * .6, c.x)) * near1; saltN2 = c.yz * sign(dot(P / 1.35 - c.yz * c.x, c.yz) + .001) * saltEdge;
            float big = saltNoise(P * .021) * .6 + saltNoise(P * .087) * .4, grain = saltNoise(P * 23.) * near1;
            float td = uSaltTrackN > 1 ? saltTrackD(P) : 1e4;
            saltTrackK = (exp(-pow((abs(td) - .85) / .34, 2.)) * .8 + (1. - smoothstep(2.2, 4.2, td)) * .35) * (1. - smoothstep(500., 1800., dist));
            saltK = near1;
            vec3 col = diffuseColor.rgb * (.95 + .05 * big) * (.965 + .05 * grain) * (.97 + .03 * c.w * far1);
            // the crack itself, a thin grey line between the raised lips
            col = mix(col, vec3(1.), saltEdge * .42 * (1. - saltTrackK * .7)); col = mix(col, col * vec3(.56, .57, .6), smoothstep(.9, 1., 1. - smoothstep(0., .022 + px * .35, c.x)) * near1 * .75);
            col = mix(col, col * vec3(.86, .855, .835), saltTrackK * .75);
            col *= 1. - uSaltWet * .3;
            diffuseColor.rgb = col;
          }`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          { vec3 wn = normalize(vec3(saltN2.x * -.55 * (1. - uSaltWet), 1., saltN2.y * -.55 * (1. - uSaltWet))); normal = normalize((viewMatrix * vec4(wn, 0.)).xyz); }`)
        .replace('#include <opaque_fragment>', `
          if (uSaltWet > .001) {
            vec3 V = normalize(cameraPosition - vSaltP); float dist = distance(vSaltP, cameraPosition);
            // the film comes up in pools first, then covers everything; the faintest breath of wind on it
            float pool = saltNoise(vSaltP.xz * .035) * .65 + saltNoise(vSaltP.xz * .16) * .35, film = smoothstep(1. - uSaltWet * 1.25, 1.12 - uSaltWet * 1.25, pool + uSaltWet * .12);
            vec4 q = uSaltMat * vec4(vSaltP, 1.); vec2 rip = (vec2(saltNoise(vSaltP.xz * 1.9), saltNoise(vSaltP.xz * 1.9 + 31.)) - .5) * .0035 * (1. - smoothstep(10., 160., dist));
            vec3 mir = texture2D(uSaltMirror, clamp(q.xy / q.w + rip, .001, .999)).rgb;
            float F = mix(.42, 1., pow(1. - max(V.y, 0.), 2.4));
            outgoingLight = mix(outgoingLight, mix(outgoingLight * .55 + mir * .1, mir * .97, F), film * (1. - saltEdge * .18));
          }
          #include <opaque_fragment>`);
    };
    const mesh = new THREE.Mesh(g, mat); mesh.name = 'Salt flat'; mesh.receiveShadow = true; mesh.castShadow = false; mesh.frustumCulled = false; mesh.renderOrder = 2; mesh.userData.bake = false;
    mesh.position.y = L; world.scene.add(mesh);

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
      mesh.visible = false; r.toneMapping = THREE.NoToneMapping; r.shadowMap.autoUpdate = false;
      r.setRenderTarget(rt.target); r.clear(); r.render(world.scene, cam); r.setRenderTarget(was);
      if (far) far.visible = farOn;
      mesh.visible = true; r.toneMapping = tone; r.shadowMap.autoUpdate = auto;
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
        if (world.sunDir) u.uSaltSun.value.copy(world.sunDir);
      },
      beforeDraw: reflect,
      get wet() { return u.uSaltWet.value; }, get target() { return rt.target; },
      setVisible(on) { mesh.visible = on; },
      dispose() { mesh.removeFromParent(); g.dispose(); mat.dispose(); rt.target?.dispose(); },
    };
  },
};
