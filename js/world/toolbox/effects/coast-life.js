// [Long Valley visual pass, 9 Dec 2026] Life on the coast and in the towns (user chose "sailboats at sea, gulls, chimney
// smoke, flags moving in the wind"; the photo look only). Four instanced or merged meshes — four draws, each only where
// it shows:
//   sailboats  dinghies and small yachts sailing slow ovals offshore (opts.boats: [lat, lon, rx m, rz m, knots]), heeled to
//              the wind, riding the swell (world.seaHeightAt: sea-swell.js), a pennant at the masthead
//   gulls      wheeling over their roosts (opts.gulls: [lat, lon, count, radius m, height m]): glides with now and then a
//              few wing beats (the beat in the vertex shader)
//   smoke      a thin plume from a share of the chimneys near the camera (world.chimneys: the building kit's chimney tops,
//              by tile), puffs rising and drifting downwind, fading (points, their motion in the shader)
//   flags      on poles along the quay and in the squares (opts.flags: [lat, lon, design]), flying downwind, rippling
//              (the ripple in the vertex shader)
// The wind: WIND (m/s, from the west-south-west — the cloud shadows' drift too: post.js uCloudWind).
//   "effects": { "coastLife": { "photoOnly": true, "boats": [...], "gulls": [...], "flags": [...] } }
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { anchor } from '../core/shader-patch.js';

const WIND = new THREE.Vector2(6.5, 2.5), WDIR = WIND.clone().normalize();
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// ------------------------------------------------------------------ sailboats
function boatGeometry() {
  const M = new MeshBuilder(), V = (x, y, z) => new THREE.Vector3(x, y, z);
  // the hull: a tapered box (bow at +z), white topsides, a navy boot stripe, antifouling red below the water
  const hull = (y0, y1, w0, w1, col) => {
    M.color(col);
    const L = 3.1, B = 2.2;
    const P = (x, y, z) => V(x, y, z);
    const a = [P(-w0, y0, -L), P(w0, y0, -L), P(w0 * .55, y0, B), P(0, y0, L + .4), P(-w0 * .55, y0, B)];
    const b = [P(-w1, y1, -L - .1), P(w1, y1, -L - .1), P(w1 * .6, y1, B + .1), P(0, y1, L + .7), P(-w1 * .6, y1, B + .1)];
    for (let k = 0; k < 5; k++) { const j = (k + 1) % 5; M.quad(a[k], a[j], b[j], b[k]); }
    return b;
  };
  hull(-.5, -.15, .55, .95, '#8a2f2a');
  hull(-.15, .05, .95, 1.05, '#24344f');
  const deck = hull(.05, .75, 1.05, 1.12, '#f2f0ea');
  M.color('#d8cfb8');   // the deck (teak-ish)
  M.triangle(deck[0], deck[2], deck[1]); M.triangle(deck[0], deck[4], deck[2]); M.triangle(deck[4], deck[3], deck[2]);
  M.color('#efece4'); M.box(0, .75, -.8, 1.3, .45, 1.6);   // the cabin
  M.color('#3a3d40'); M.cylinder(0, .75, .4, .06, 9.5, 6, .045);   // the mast
  M.color('#3a3d40'); M.beam(V(0, 1.6, .4), V(0, 1.6, -3.0), .07, .07);   // the boom
  // the sails (both faces): the main abaft the mast, the jib forward to the bow
  const sail = (a, b, c, col) => { M.color(col); M.triangle(a, b, c); M.triangle(a, c, b); };
  sail(V(0, 1.7, .35), V(0, 10, .35), V(0, 1.7, -2.95), '#f7f5ef');
  sail(V(0, 1.0, 3.6), V(0, 9.2, .5), V(0, 1.0, .7), '#f2efe6');
  M.color('#c0392b'); M.triangle(V(0, 10.1, .4), V(0, 10.4, .4), V(0, 10.25, -.5));   // the pennant
  return M.geometry();
}

// ------------------------------------------------------------------ gulls
function gullGeometry() {
  // a body and two wings (each two triangles: inner and outer), uv.x: −1 / 1 the wing's tip, 0 the body (the beat)
  const P = [], N = [], C = [], U = [], I = [];
  const v = (x, y, z, u, c) => { P.push(x, y, z); N.push(0, 1, 0); C.push(...c); U.push(u, 0); return P.length / 3 - 1; };
  const w = [.95, .95, .93], g = [.62, .65, .68], k = [.15, .15, .16];
  const b0 = v(0, 0, .45, 0, w), b1 = v(.09, 0, -.3, 0, w), b2 = v(-.09, 0, -.3, 0, w), b3 = v(0, .07, 0, 0, w);
  I.push(b0, b1, b3, b0, b3, b2, b0, b2, b1);
  for (const s of [-1, 1]) {
    const r0 = v(s * .08, 0, .12, 0, g), r1 = v(s * .08, 0, -.12, 0, g), m0 = v(s * .55, .02, .05, s * .5, g), m1 = v(s * .55, .02, -.16, s * .5, g), t0 = v(s * .95, -.02, -.12, s, k);
    if (s > 0) I.push(r0, m0, r1, r1, m0, m1, m0, t0, m1); else I.push(r0, r1, m0, r1, m1, m0, m0, m1, t0);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  geo.setIndex(I);
  return geo;
}

// ------------------------------------------------------------------ flags
const DESIGNS = [
  [['#1f3a6e', '#f4f4f0', '#c8102e'], 'v'],   // blue, white, red: in vertical bands
  [['#1b2a4a', '#e8c44a', '#1b2a4a'], 'h'],   // the valley's own: navy with a gold band
  [['#f4f4f0', '#2c4a3a', '#f4f4f0'], 'h'],   // Kerbrume's: white, bottle green, white
  [['#c0392b', '#f4f4f0', '#c0392b'], 'q'],   // a club's: red and white quarters
];
function flagMesh(list, proj, heightAt, uTime) {
  const P = [], C = [], U = [], I = [], NB = 10, NV = 5, FL = 1.6, FH = 1.05;
  const pole = new MeshBuilder();
  for (const [lat, lon, d] of list) {
    const q = proj.toLocal(lat, lon), y0 = heightAt(q.x, q.z); if (!Number.isFinite(y0)) continue;
    const top = y0 + 6.5;
    pole.color('#e9e7e1'); pole.cylinder(q.x, y0, q.z, .07, 6.7, 6, .045); pole.color('#c9a54e'); pole.cylinder(q.x, top + .2, q.z, .09, .14, 6, .09);
    const [cols, kind] = DESIGNS[d % DESIGNS.length], base = P.length / 3;
    for (let j = 0; j <= NV; j++) for (let i = 0; i <= NB; i++) {
      const u = i / NB, v = j / NV;
      P.push(q.x, top - FH + v * FH, q.z); U.push(u, v);
      const band = kind === 'v' ? Math.min(2, Math.floor(u * 3)) : kind === 'h' ? Math.min(2, Math.floor((1 - v) * 3)) : ((u < .5) === (v > .5) ? 0 : 1);
      const c = new THREE.Color(cols[band]); C.push(c.r, c.g, c.b);
    }
    for (let j = 0; j < NV; j++) for (let i = 0; i < NB; i++) { const a = base + j * (NB + 1) + i, b = a + 1, c = a + NB + 1, e = c + 1; I.push(a, b, e, a, e, c); }
  }
  if (!I.length) return null;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(P.length).fill(0).map((_, k) => (k % 3 === 1 ? 1 : 0)), 3));
  geo.setIndex(I); geo.computeBoundingSphere(); geo.boundingSphere.radius += 3;
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = uTime;
    sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uTime;`)
      .replace(anchor('#include <beginnormal_vertex>'), `#include <beginnormal_vertex>
      // the cloth: out downwind from the pole (uv.x), a ripple running out along it, growing toward the fly; a little sag
      vec2 bfW = vec2(${WDIR.x.toFixed(4)}, ${WDIR.y.toFixed(4)}), bfS = vec2(-bfW.y, bfW.x);
      float bfU = uv.x, bfPh = bfU * 7. - uTime * 6.5 + position.x * .13 + position.z * .07;
      float bfR = sin(bfPh) * .22 * bfU + sin(bfPh * 1.7 + 1.3) * .07 * bfU;
      float bfAl = bfU * ${FL.toFixed(2)} * (1. - .05 * bfU);
      vec3 bfOff = vec3(bfW.x * bfAl + bfS.x * bfR, -.08 * bfU * bfU, bfW.y * bfAl + bfS.y * bfR);
      float bfD = cos(bfPh) * .22 * 7. * bfU / ${FL.toFixed(2)};
      objectNormal = normalize(vec3(bfS.x, 0., bfS.y) - vec3(bfW.x, 0., bfW.y) * bfD);`)
      .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\ntransformed += bfOff;');
  };
  mat.customProgramCacheKey = () => 'bf-flags-1';
  const flags = new THREE.Mesh(geo, mat); flags.name = 'Flags'; flags.castShadow = true; flags.frustumCulled = true;
  const poles = new THREE.Mesh(pole.geometry(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .3 })); poles.name = 'Flagpoles'; poles.castShadow = true;
  return [flags, poles];
}

// ------------------------------------------------------------------ smoke
const SMOKE_PER = 14, SMOKE_MAX = 60, SMOKE_REACH = 380;
function smokePoints(uTime) {
  const geo = new THREE.BufferGeometry(), n = SMOKE_MAX * SMOKE_PER;
  geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
  geo.setAttribute('aPuff', new THREE.Float32BufferAttribute(new Float32Array(n * 2), 2));   // (its place in the plume 0–1, its seed)
  geo.setDrawRange(0, 0);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime, uScale: { value: 600 }, uCol: { value: new THREE.Color(.8, .8, .8) } },
    vertexShader: /* glsl */`
      attribute vec2 aPuff; uniform float uTime, uScale; varying float vA; varying float vS;
      #include <fog_pars_vertex>
      #include <logdepthbuf_pars_vertex>
      void main() {
        float age = fract(aPuff.x + uTime * .07 + aPuff.y * 3.1);
        vec3 p = position + vec3(${WDIR.x.toFixed(3)}, 0., ${WDIR.y.toFixed(3)}) * (age * age * 14. + age * 3.) + vec3(0., age * 7., 0.);
        p.xz += vec2(sin(aPuff.y * 40. + uTime * .5), cos(aPuff.y * 31. + uTime * .4)) * age * 1.2;
        vec4 mvPosition = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        float size = .6 + age * 2.6;
        gl_PointSize = size * uScale / max(-mvPosition.z, 1.);
        vA = smoothstep(0., .12, age) * (1. - smoothstep(.45, 1., age)) * .45 * (1. - smoothstep(250., ${SMOKE_REACH}., -mvPosition.z)); vS = aPuff.y;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uCol; varying float vA; varying float vS;
      #include <fog_pars_fragment>
      #include <logdepthbuf_pars_fragment>
      void main() {
        #include <logdepthbuf_fragment>
        vec2 q = gl_PointCoord * 2. - 1.; float r = dot(q, q); if (r > 1.) discard;
        float a = vA * (1. - r) * (.75 + .25 * sin(q.x * 5. + vS * 20.) * sin(q.y * 4. + vS * 9.));
        gl_FragColor = vec4(uCol * (.9 + .1 * q.y), a);
        #include <fog_fragment>
      }`,
  });
  const pts = new THREE.Points(geo, mat); pts.name = 'Chimney smoke'; pts.frustumCulled = false; pts.renderOrder = 2;
  return pts;
}

export const coastLife = {
  install(world, opts = {}) {
    if (opts.photoOnly && !world.photo) return null;
    const uTime = { value: 0 };
    const group = new THREE.Group(); group.name = 'Coast life';
    let built = false, boats = null, gulls = null, smoke = null, lastSmoke = null;
    const B = [], G = [], m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), e3 = new THREE.Euler(0, 0, 0, 'YXZ'), v3 = new THREE.Vector3(), s3 = new THREE.Vector3(1, 1, 1);
    const build = () => {
      const proj = world.proj, H = (x, z) => world.surfaceH(x, z);
      // the boats
      const bl = opts.boats || [];
      if (bl.length) {
        boats = new THREE.InstancedMesh(boatGeometry(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6 }), bl.length);
        boats.name = 'Sailboats'; boats.castShadow = true; boats.frustumCulled = false;
        bl.forEach(([la, lo, rx, rz, kn], k) => { const c = proj.toLocal(la, lo); B.push({ cx: c.x, cz: c.z, rx, rz, w: (kn * .514) / Math.max(rx, rz) * (k % 2 ? 1 : -1), a: hash(k * 3.3) * 6.283, s: .8 + .35 * hash(k * 5.1) }); });
        group.add(boats);
      }
      // the gulls
      const gl = opts.gulls || [];
      const n = gl.reduce((a, g) => a + g[2], 0);
      if (n) {
        const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, side: THREE.DoubleSide });
        mat.onBeforeCompile = (sh) => {
          sh.uniforms.uTime = uTime;
          sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nuniform float uTime;')
            .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
            // the beat: a few strokes every few seconds, gliding between (each gull its own phase: its matrix's position)
            float gP = instanceMatrix[3].x * .37 + instanceMatrix[3].z * .23;
            float gB = smoothstep(.55, .7, fract(uTime * .18 + gP)) * (1. - smoothstep(.85, 1., fract(uTime * .18 + gP)));
            float gA = sin(uTime * 11. + gP * 6.) * .55 * gB + .12;
            transformed.y += abs(uv.x) * sin(gA) * abs(transformed.x) * 1.2 + abs(uv.x) * .05;`);
        };
        mat.customProgramCacheKey = () => 'bf-gulls-1';
        gulls = new THREE.InstancedMesh(gullGeometry(), mat, n); gulls.name = 'Gulls'; gulls.frustumCulled = false;
        let k = 0;
        for (const [la, lo, cnt, r, h] of gl) { const c = proj.toLocal(la, lo); for (let i = 0; i < cnt; i++, k++) G.push({ cx: c.x, cz: c.z, r: r * (.5 + .7 * hash(k * 1.7)), h: h * (.6 + .7 * hash(k * 2.9)), w: (.18 + .12 * hash(k * 4.1)) * (hash(k * 9.3) < .5 ? -1 : 1), a: hash(k * 6.7) * 6.283, ph: hash(k * 8.1) * 6.283, s: 1.3 + .4 * hash(k) }); }
        group.add(gulls);
      }
      // the flags
      const fl = flagMesh(opts.flags || [], proj, H, uTime);
      if (fl) for (const m of fl) group.add(m);
      // the smoke
      smoke = smokePoints(uTime); group.add(smoke);
      world.scene.add(group);
      built = true;
    };
    const updateSmoke = () => {
      const cam = world.camera.position, map = world.chimneys; if (!map) return;
      const pos = smoke.geometry.attributes.position, puff = smoke.geometry.attributes.aPuff;
      const list = [];
      // ([11 Dec] user: "time-of-day life — bread-oven smoke in the morning") more hearths lit at breakfast and at dusk
      const share = { morning: .55, golden: .45, night: .4 }[world.timeKey] ?? .25;
      for (const arr of map.values()) for (let i = 0; i < arr.length; i += 3) {
        const x = arr[i], y = arr[i + 1], z = arr[i + 2], d = Math.hypot(x - cam.x, z - cam.z);
        if (d > SMOKE_REACH || hash(Math.round(x * 3.1) + Math.round(z * 7.7) * 13) > share) continue;   // (a quarter to a half of the chimneys smoke)
        list.push([d, x, y, z]);
      }
      list.sort((a, b) => a[0] - b[0]);
      let n = 0;
      for (const [, x, y, z] of list.slice(0, SMOKE_MAX)) {
        const sd = hash(x * .71 + z * 1.3);
        for (let k = 0; k < SMOKE_PER; k++, n++) { pos.setXYZ(n, x, y, z); puff.setXY(n, k / SMOKE_PER, sd); }
      }
      pos.needsUpdate = puff.needsUpdate = true; smoke.geometry.setDrawRange(0, n);
      lastSmoke = cam.clone();
    };
    return {
      tick(t, dt) {
        uTime.value = t;
        if (!built) { if (!world.proj || !world.ground || !world.scene || !world.camera) return; build(); }
        // the boats: round their ovals, heeled, on the swell
        if (boats) {
          for (let k = 0; k < B.length; k++) {
            const b = B[k]; b.a += b.w * (dt || 0);
            const x = b.cx + Math.cos(b.a) * b.rx, z = b.cz + Math.sin(b.a) * b.rz;
            const hx = -Math.sin(b.a) * b.rx * Math.sign(b.w), hz = Math.cos(b.a) * b.rz * Math.sign(b.w);
            const yaw = Math.atan2(hx, hz), sea = world.seaHeightAt ? world.seaHeightAt(x, z) : 0;
            const ahead = world.seaHeightAt ? world.seaHeightAt(x + Math.sin(yaw) * 3, z + Math.cos(yaw) * 3) : 0;
            const side = Math.sign(WDIR.x * Math.cos(yaw) - WDIR.y * Math.sin(yaw)) || 1;   // (heeled away from the wind)
            e3.set(Math.atan2(sea - ahead, 3) * .8, yaw, side * (.16 + .04 * Math.sin(t * .7 + k)));
            q4.setFromEuler(e3); v3.set(x, (world.waterY ?? .35) + sea - .05, z); s3.setScalar(b.s);
            boats.setMatrixAt(k, m4.compose(v3, q4, s3));
          }
          boats.instanceMatrix.needsUpdate = true;
        }
        // the gulls: wheeling
        if (gulls) {
          for (let k = 0; k < G.length; k++) {
            const g = G[k]; g.a += g.w * (dt || 0);
            const r = g.r * (1 + .25 * Math.sin(t * .13 + g.ph)), x = g.cx + Math.cos(g.a) * r, z = g.cz + Math.sin(g.a) * r;
            const yaw = Math.atan2(-Math.sin(g.a) * Math.sign(g.w), Math.cos(g.a) * Math.sign(g.w));
            const base = Math.max(world.waterY ?? 0, world.surfaceH(g.cx, g.cz) || 0);
            e3.set(0, yaw, -Math.sign(g.w) * .35); q4.setFromEuler(e3);
            v3.set(x, base + g.h + 3 * Math.sin(t * .21 + g.ph), z); s3.setScalar(g.s);
            gulls.setMatrixAt(k, m4.compose(v3, q4, s3));
          }
          gulls.instanceMatrix.needsUpdate = true;
        }
        if (smoke && (!lastSmoke || lastSmoke.distanceTo(world.camera.position) > 40 || (Math.floor(t) % 5 === 0 && Math.floor(t - (dt || 0)) % 5 !== 0))) updateSmoke();
      },
      dispose() { world.scene?.remove(group); group.traverse((o) => { o.geometry?.dispose(); o.material?.dispose?.(); }); },
    };
  },
};
