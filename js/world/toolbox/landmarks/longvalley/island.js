// Long Valley — ÎLE DE BRAISE (7 Dec 2026; see index.js), placed by tools/longvalley/placements/braise.py:
//
//   lv_braise   the volcanic island's dressing (user: "Island earlier"; Project doc claude/long-valley-biomes-plan.md):
//               · basalt boulders and spatter beside the ring road and the climb, a few big blocks on the lava fields
//               · steam from the fumaroles on the shelf and in the crater's walls, the crater's plume drifting off
//                 (one draw each: points that rise and fade in the vertex shader)
//               · the lava lake's glow after dark (the landmarks' night glows)
//               · race day on the Montée du Cratère: the flamme rouge at 1 km to go, flags up the spiral, barriers
//                 along the crest and the crowd behind them, the line on the crest — Kerbrume's cheering crowd
//   (the viaduct is high.js's lv_viaduct, the lava tube valley.js's lv_tunnel; the ground's ash, basalt, lava
//    tongues and the lake are the ground shader's: materials/graph-ground.js VOLC, profile.volcanic)
//
// Heights are read at run time (L.heightAt); the rocks and race pieces go into the landmarks' solid builder (ctx.S).
import * as THREE from '../../../../../vendor/three.js';
import { HASH_GLSL } from '../../materials/glsl-noise.js';
import { RockBuilder } from '../../landscape/redrock.js';
import { setTrim } from '../../materials/lv-trim.js';
import { randomSequence } from '../../core/random.js';
import { V, QC_HOOK } from '../../city/hero-geom.js';
import { LAVA } from '../../effects/lava-clock.js';
import { dressRoute } from './race-dress.js';   // ([8 Dec, pass 3]) race-day pennants and gantries
import { plantModels } from '../../structures/glasshouse.js';   // ([7 Dec, pass 2] the palm house's palms, bananas, tree ferns and agaves)
import { litMaterial } from '../../materials/lit.js';

const TAU = Math.PI * 2;
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const C = (hex) => new THREE.Color(hex);
const BASALT = [C('#2b2927'), C('#353230'), C('#24221f'), C('#3d3936')], RUST = C('#5a3424');
const ISLAND_ROADS = /^(Route de Braise|Montée du Cratère|Bord du Cratère)/;
const PIECE_M = 200, CROWD_LO_M = 260, CROWD_FAR_M = 1600;
const FLAG_COLS = [['#c8102e', '#ffffff'], ['#1b2a4a', '#f2c12e'], ['#e8752a', '#1d1d1f'], ['#ffffff', '#2a6fb0']];

/** Steam (and the plume): points rising from their vents, growing and fading over their life, drifting downwind. */
function steamMaterial(uTime, color, far, uBurst = { value: 0 }) {
  const canvas = typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: 64, height: 64 }) : null;
  let map = null;
  if (canvas) {
    const g = canvas.getContext('2d'), gr = g.createRadialGradient(32, 32, 2, 32, 32, 31);
    gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(.45, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    map = new THREE.CanvasTexture(canvas);
  }
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uBurst, uMap: { value: map }, uColor: { value: new THREE.Color(color) }, uFar: { value: far } },
    vertexShader: `
      attribute vec4 aSeed;   // x: phase, y: life (s), z: rise (m), w: size (m)
      uniform float uTime; uniform float uFar; uniform float uBurst;
      varying float vA; varying float vDark;
      void main() {
        float t = fract(uTime / aSeed.y + aSeed.x);
        float up = aSeed.z * (1. + 2.4 * uBurst);   // (an eruption: the plume boils up faster, bigger and darker)
        vec3 p = position + vec3(t * up * .35, t * up, t * up * .12);   // (up, and off with the wind)
        vDark = uBurst * (1. - t * .6);
        vec4 mv = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mv;
        float d = -mv.z;
        gl_PointSize = aSeed.w * (.5 + 1.6 * t) * (1. + 1.2 * uBurst) * 600. / max(d, 1.);
        vA = smoothstep(0., .12, t) * (1. - smoothstep(.45, 1., t)) * (1. - smoothstep(uFar * .7, uFar, d)) * smoothstep(5., 22., d);   // ([cdb polish, 11 Dec] review item 38: a puff by the lens faded out — white blobs read as dirt on it)
      }`,
    fragmentShader: `
      uniform sampler2D uMap; uniform vec3 uColor;
      varying float vA; varying float vDark;
      void main() {
        float a = texture2D(uMap, gl_PointCoord).a * vA;
        if (a < .01) discard;
        gl_FragColor = vec4(mix(uColor, vec3(.22, .2, .19), vDark), a * (.55 + .3 * vDark));
      }`,
    transparent: true, depthWrite: false,
  });
}

/** The eruption's bombs and sparks: each point thrown from the crater's floor in the burst's first seconds, flying a
 *  ballistic arc, glowing and cooling (orange → dark) as it falls; hidden between bursts. aSeed: x launch (0…1 of the
 *  burst), y life (s), z size (m), w spare; aVel: its throw (m/s). The cycle: uCycle s, the burst uBurstS s at its start. */
const SPARK_OFF = { value: 0 };   // (a still's eruption: globalThis.__lvEruptT puts the cycle there — snapshots and QC)
function sparkMaterial(uTime, cycle, burstS) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uCycle: { value: cycle }, uBurstS: { value: burstS }, uOff: SPARK_OFF },
    vertexShader: `
      attribute vec4 aSeed; attribute vec3 aVel;
      uniform float uTime, uCycle, uBurstS, uOff;
      varying float vHeat;
      void main() {
        float tc = mod(uTime + uOff, uCycle), age = tc - aSeed.x * uBurstS * .8;
        float on = step(0., age) * step(age, aSeed.y);
        vec3 p = position + aVel * age + vec3(0., -4.9 * age * age, 0.);
        vec4 mv = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mv;
        vHeat = 1. - clamp(age / aSeed.y, 0., 1.);
        gl_PointSize = on * aSeed.z * (.6 + .6 * vHeat) * 700. / max(-mv.z, 1.);
      }`,
    fragmentShader: `
      varying float vHeat;
      void main() {
        float r = length(gl_PointCoord - .5); if (r > .5) discard;
        vec3 c = mix(vec3(.35, .08, .02), vec3(1.6, .75, .25), vHeat);
        gl_FragColor = vec4(c, (1. - r * 2.) * (.4 + .6 * vHeat));
      }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  });
}

/** ([8 Dec, pass 3]) The surf on the island's black-sand shore: bands of foam running in on a ribbon at the sea's level,
 *  uv.y 0 at the sand, 1 out at sea; fading out to sea. */
function surfMaterial(uTime) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime },
    vertexShader: 'varying vec2 vUv; varying vec3 vW; void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float uTime; varying vec2 vUv; varying vec3 vW;
      ${HASH_GLSL}
      void main() {
        float v = vUv.y, n = vn2(vW.xz * .05) * .35 + vn2(vW.xz * .2) * .12;
        float w = fract(v * 2.6 + uTime * .11 + n);            // (the bands come in: phase rises with time toward the sand)
        float band = smoothstep(.0, .12, w) * (1. - smoothstep(.18, .42, w));
        float lap = 1. - smoothstep(.0, .2, v);               // (the wash on the sand's edge, always)
        float a = max(band * (1. - smoothstep(.35, 1., v)), lap * (.55 + .25 * sin(uTime * .9 + vW.x * .02))) * smoothstep(.0, .03, v + .03);
        a *= .55 + .45 * vn2(vW.xz * .09 + uTime * .03);
        gl_FragColor = vec4(vec3(.9, .94, .95), a * .8);
      }`,
    transparent: true, depthWrite: false,
  });
}

/** ([8 Dec, pass 3]) Seabirds: each a point drawn as a gliding "V", circling its roost (aRoost: centre x, y, z, radius)
 *  at its own speed and phase (aSeed: x phase, y speed, z bob, w size m), the wings' beat in the V's angle. */
function birdMaterial(uTime) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime },
    vertexShader: `
      attribute vec4 aRoost; attribute vec4 aSeed; uniform float uTime; varying float vFlap;
      void main() {
        float a = aSeed.x + uTime * aSeed.y;
        vec3 p = aRoost.xyz + vec3(cos(a) * aRoost.w, sin(uTime * .3 + aSeed.x * 3.) * aSeed.z, sin(a * 1.07) * aRoost.w * .8);
        vec4 mv = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mv;
        vFlap = sin(uTime * 7. + aSeed.x * 11.) * step(.6, fract(uTime * .07 + aSeed.x));
        gl_PointSize = aSeed.w * 1400. / max(-mv.z, 1.);
      }`,
    fragmentShader: `
      varying float vFlap;
      void main() {
        vec2 q = gl_PointCoord - vec2(.5, .45); q.y = -q.y;
        float k = .45 + .25 * vFlap, x = abs(q.x);
        float d = abs(q.y - x * k + .02 * (1. - x * 4.));     // (two wings from the body, bent a little)
        if (x > .48 || d > .045) discard;
        gl_FragColor = vec4(vec3(.93, .94, .95) * (q.y > -.02 ? 1. : .8), 1.);
      }`,
  });
}

/** The lava flow: a ribbon down its channel — dark crust plates rafting downstream over the glow, brighter at the
 *  vent and where the crust breaks, cooling toward the sea. uv: x across (0…1), y metres from the vent. */
function lavaRiverMaterial(uTime) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uLen: { value: 1 } },
    vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `
      uniform float uTime, uLen; varying vec2 vUv;
      ${HASH_GLSL}
      float cells(vec2 p) {   // (Voronoi: the crust's plates — F2 − F1; the cell hash is the shared hw21)
        vec2 i = floor(p); vec2 f = p - i; float d1 = 8., d2 = 8.;
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); vec2 o = vec2(hw21(i + g), hw21(i + g + 17.)); float d = length(g + o - f); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
        return d2 - d1; }
      void main() {
        float along = vUv.y, across = abs(vUv.x - .5) * 2.;
        float speed = mix(2.2, .6, clamp(along / uLen, 0., 1.));   // (fast at the vent, sluggish by the sea)
        vec2 q = vec2(vUv.x * 2.2, (along - uTime * speed) * .32);
        float seam = 1. - smoothstep(.03, .16, cells(q));
        float cool = clamp(along / uLen, 0., 1.);
        float hot = max(seam, smoothstep(.55, .85, vn2(q * .7 + 3.)) * (1. - cool * .7)) * (1. - smoothstep(.6, 1., across));
        vec3 crust = vec3(.05, .045, .045) * (.7 + .5 * vn2(q * 3.));
        vec3 glow = mix(vec3(1.7, .5, .08), vec3(1.0, .25, .04), cool) * (1. - .55 * cool);
        gl_FragColor = vec4(mix(crust, glow, hot), 1.);
      }`,
  });
}

export function islandModels(ctx) {
  const { S, glows, local, L, host } = ctx;
  const tris = {};
  const H = (x, z) => L.heightAt(x, z);
  const offWay = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) >= r : true);
  const count = (label, f) => { const s0 = S.i.length; f(); tris[label] = (tris[label] || 0) + (S.i.length - s0) / 3; };
  const steam = [], plume = [], crowd = [], sparks = [], plantSpots = [], boatSpots = [], bathers = [], boats = [];
  let cycle = 210, burstS = 16;
  const uBurst = { value: 0 };
  const rand = randomSequence(2061);

  /** A RockBuilder's triangles into S, flat-shaded, each face turned out from (ax, ay, az). (as pic.js) */
  const putRock = (R, ax, ay, az) => {
    const p = R.pos, c = R.col, I = R.idx, A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), n = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
    for (let t = 0; t + 2 < I.length; t += 3) {
      let [a, b, d] = [I[t], I[t + 1], I[t + 2]];
      A.fromArray(p, a * 3); B.fromArray(p, b * 3); D.fromArray(p, d * 3);
      n.crossVectors(e1.subVectors(B, A), e2.subVectors(D, A)); if (n.lengthSq() < 1e-10) continue; n.normalize();
      const cx = (A.x + B.x + D.x) / 3 - ax, cy = (A.y + B.y + D.y) / 3 - ay, cz = (A.z + B.z + D.z) / 3 - az;
      if (n.x * cx + n.y * cy + n.z * cz < 0) { [b, d] = [d, b]; n.negate(); }
      const base = S.count;
      for (const k of [a, b, d]) { S.cur.color = [c[k * 3], c[k * 3 + 1], c[k * 3 + 2]]; S.vertex(p[k * 3], p[k * 3 + 1], p[k * 3 + 2], n.x, n.y, n.z); }
      S.tri(base, base + 1, base + 2);
    }
  };
  /** A basalt block: low, blocky, its top a little rusty with weather. */
  const basalt = (x, z, rr, seed) => {
    const g = H(x, z); if (g == null) return;
    const hh = rr * (.45 + hash(seed * 1.9) * .6), ang = hash(seed * 1.7) * TAU, flat = .25 + .3 * hash(seed), R = new RockBuilder();
    R.lathe(x, g, z, [[rr, 0], [rr * 1.03, hh * .3], [rr * .9, hh * .62], [rr * .6, hh * .88], [rr * .2, hh]], 7, {
      seed, rough: .6, freq: .45, sink: Math.min(1.2, rr * .3), ground: H,
      rOf: (a, t) => (1 - flat * Math.abs(Math.sin(a - ang))) * (1 + .25 * Math.sin(a * 3 + seed)) * (1 - .1 * Math.sin(t * 7 + seed)),
      colorAt: (t, yy, a) => BASALT[Math.floor(hash(seed + Math.floor(yy / 1.1) + a) * 4)].clone().lerp(RUST, .18 * t * hash(seed * 3.3)),
    });
    putRock(R, x, g + hh * .35, z);
  };

  const models = {
    lv_braise(l) {
      setTrim(S, null);
      const edges = (L.edges || []).filter((e) => ISLAND_ROADS.test(e.name || ''));
      const wOf = (e) => (L.wOf ? L.wOf(e) : 7);
      const inDeck = (e, i) => (e.bridges || []).some(([a, b]) => i >= a - 6 && i <= b + 6);
      const cone = local(l.cone[0], l.cone[1]);

      // the rocks: by the ring road and the climb (both sides, a few metres off), bigger blocks out on the lava
      count('basalt', () => {
        let k = 0;
        for (const e of edges) {
          const n = e.x.length, hw = wOf(e) / 2, climb = /Montée|Bord/.test(e.name);
          for (let i = 2; i + 2 < n; i += 2) {
            if (inDeck(e, i)) continue;
            for (const sd of [-1, 1]) {
              k++;
              if (hash(k * 1.37) > (climb ? .3 : .45)) continue;
              const tx = e.x[i + 1] - e.x[i - 1], tz = e.z[i + 1] - e.z[i - 1], tl = Math.hypot(tx, tz) || 1;
              const o = hw + 2.5 + hash(k * 2.9) * (climb ? 9 : 26), x = e.x[i] - tz / tl * sd * o, z = e.z[i] + tx / tl * sd * o;
              const rr = .35 + hash(k * 4.1) ** 2 * (climb ? 1.4 : 2.4);
              if (!offWay(x, z, rr + 1.5)) continue;
              basalt(x, z, rr, k * 7.7);
            }
          }
        }
        // the lava fields: big blocks scattered on the cone's lower flank and the shelf (south and west)
        for (let j = 0; j < 140; j++) {
          const a = 1.6 + hash(j * 3.7) * 3.4, r = l.footM * (.55 + hash(j * 5.1) * .75), x = cone.x + Math.cos(a) * r, z = cone.z + Math.sin(a) * r;
          if (!offWay(x, z, 6)) continue;
          const g = H(x, z); if (g == null || g < 1.5) continue;
          basalt(x, z, 1.2 + hash(j * 9.1) * 3.2, 900 + j * 3.1);
        }
      });

      // steam: each vent a column of puffs; the crater's plume, bigger and higher
      for (const [la, lo, s] of l.vents || []) {
        const q = local(la, lo), g = H(q.x, q.z); if (g == null) continue;
        const crater = Math.hypot(q.x - cone.x, q.z - cone.z) < l.rimM;
        for (let k = 0; k < (crater ? 14 : 9); k++) steam.push([q.x + (rand() - .5) * 3, g + .5, q.z + (rand() - .5) * 3, rand(), 5 + rand() * 4, (crater ? 40 : 14) * s, (crater ? 7 : 3.5) * s]);
      }
      { const g = l.floorZ ?? 160;
        for (let k = 0; k < 40; k++) { const a = rand() * TAU, r = rand() * l.rimM * .45; plume.push([cone.x + Math.cos(a) * r, g + 2, cone.z + Math.sin(a) * r, rand(), 16 + rand() * 10, 260, 34 + rand() * 20]); } }
      // the lava flow: its ribbon down the channel (2 m up its levees' insides), steam where it meets the sea
      if (l.flow?.length > 2) {
        const pts = l.flow.map(([la, lo]) => local(la, lo)), P = [], UV = [], I = [];
        let acc = 0, last = null;
        for (let i = 0; i < pts.length; i++) {
          const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = b.x - a.x, dz = b.z - a.z, dl = Math.hypot(dx, dz) || 1;
          const nx = -dz / dl, nz = dx / dl, p = pts[i]; if (last) acc += Math.hypot(p.x - last.x, p.z - last.z); last = p;
          const g = H(p.x, p.z); if (g == null) continue;
          const y = Math.max(g + .35, .25);   // (over the channel's floor; on the sea it ends at the water)
          for (const sd of [-1, 1]) { P.push(p.x + nx * sd * 3.6, y, p.z + nz * sd * 3.6); UV.push(sd < 0 ? 0 : 1, acc); }
          const k = P.length / 3 - 2; if (k >= 2) I.push(k - 2, k - 1, k, k - 1, k + 1, k);
        }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setIndex(I); g.computeBoundingSphere();
        const mat = lavaRiverMaterial(host.uniforms?.uTime || { value: 0 }); mat.uniforms.uLen.value = acc || 1;
        const m = new THREE.Mesh(host.own(g), host.own(mat)); m.name = 'Braise lava flow'; host.group.add(m); tris['lava flow'] = I.length / 3;
        const end = pts[pts.length - 1], e2 = pts[pts.length - 4] || end;
        for (let k = 0; k < 30; k++) steam.push([end.x + (e2.x - end.x) * rand() + (rand() - .5) * 14, .5, end.z + (e2.z - end.z) * rand() + (rand() - .5) * 14, rand(), 4 + rand() * 3, 22, 7 + rand() * 4]);
        for (let i = 2; i < pts.length - 4; i += 6) { const p = pts[i], g0 = H(p.x, p.z); if (g0 != null) glows.push({ x: p.x, y: g0 + 1.5, z: p.z, size: 10, color: '#ff5a14' }); }
      }
      // the eruption's sparks and bombs: thrown from the crater's floor in a burst every cycle
      { const g0 = l.floorZ ?? 160;
        for (let k = 0; k < 560; k++) {
          const a = rand() * TAU, sp = 14 + rand() * 32, up = 32 + rand() * 52;
          sparks.push([cone.x + (rand() - .5) * 30, g0 + 2, cone.z + (rand() - .5) * 30, rand(), 3.5 + rand() * 5, 2 + rand() * 3, Math.cos(a) * sp, up, Math.sin(a) * sp]);
        }
        // ([8 Dec, pass 3] "a bit bigger") a lava fountain over the vent in the burst's first half: a tight column, short-lived
        for (let k = 0; k < 480; k++) {
          const a = rand() * TAU, sp = 1.5 + rand() * 5, up = 42 + rand() * 30, r = rand() * 7;
          sparks.push([cone.x + Math.cos(a) * r, g0 + 1, cone.z + Math.sin(a) * r, rand() * .55, 2.2 + rand() * 2, 1.6 + rand() * 2.2, Math.cos(a) * sp, up, Math.sin(a) * sp]);
        } }
      cycle = l.eruptS || 210; burstS = l.burstS || 16;
      // the lava lake's glow after dark
      for (let k = 0; k < 4; k++) { const a = k * TAU / 4; glows.push({ x: cone.x + Math.cos(a) * l.rimM * .3, y: (l.floorZ ?? 160) + 4, z: cone.z + Math.sin(a) * l.rimM * .3, size: 46, color: '#ff6a1c' }); }

      // ([7 Dec, pass 2]) the planting (instanced at finish), the vineyards' walled plots, the quay and its boats, the
      // sea arches and stacks, the hot spring's steam and bathers
      for (const [la, lo, kind, hgt] of l.plants || []) { const q = local(la, lo), g = H(q.x, q.z); if (g == null || !offWay(q.x, q.z, 3)) continue; plantSpots.push({ x: q.x, y: g - .1, z: q.z, kind, hgt }); }
      count('currais', () => {
        const ca = l.currAng ?? 0, ux = Math.cos(ca), uz = -Math.sin(ca), vx = -uz, vz = ux;   // (the map's north is −z)
        let k = 0;
        for (const [la, lo, sz, turn = 0] of l.currais || []) {
          const c = local(la, lo), g = H(c.x, c.z); if (g == null) continue; k++;
          const hs = sz / 2, ux = Math.cos(ca + turn), uz = -Math.sin(ca + turn), vx = -uz, vz = ux;
          const corner = (a, b) => ({ x: c.x + ux * a + vx * b, z: c.z + uz * a + vz * b });
          const sides = [[corner(-hs, -hs), corner(hs, -hs)], [corner(hs, -hs), corner(hs, hs)], [corner(hs, hs), corner(-hs, hs)], [corner(-hs, hs), corner(-hs, -hs)]];
          sides.forEach(([a, b], j) => {
            if (hash(k * 3 + j) < .14) return;   // (a gap: the plot's way in)
            const n = 4;
            for (let i = 0; i < n; i++) {
              const t0 = i / n, t1 = (i + 1) / n, x = a.x + (b.x - a.x) * (t0 + t1) / 2, z = a.z + (b.z - a.z) * (t0 + t1) / 2, gg = H(x, z) ?? g;
              if (!offWay(x, z, 1.5)) continue;
              S.color(BASALT[(k + i + j) % 4].getHexString ? '#' + BASALT[(k + i + j) % 4].getHexString() : '#2b2927');
              S.box(x, gg - .2, z, sz / n + .05, .9 + .5 * hash(k * 9 + i + j), .7 + .2 * hash(k + i), Math.atan2(-(b.z - a.z), b.x - a.x));
            }
          });
          // the vines inside: low clumps in rows, sheltered by the walls
          for (let r = -1; r <= 1; r++) for (let q = -1; q <= 1; q++) {
            if (hash(k * 13 + r * 3 + q) < .25) continue;
            const x = c.x + ux * r * hs * .55 + vx * q * hs * .55, z = c.z + uz * r * hs * .55 + vz * q * hs * .55, gg = H(x, z) ?? g;
            S.color(hash(k + r + q) < .5 ? '#4c6b2c' : '#5b7a34'); S.box(x, gg, z, 1.4, .7 + .3 * hash(k * 5 + r), 1.4, hash(k + q) * 3);
          }
        }
      });
      count('quay', () => {
        if (!l.quay) return;
        const a = local(l.quay[0][0], l.quay[0][1]), b = local(l.quay[1][0], l.quay[1][1]), dx = b.x - a.x, dz = b.z - a.z, dl = Math.hypot(dx, dz) || 1;
        const ux = dx / dl, uz = dz / dl, len = 46, yaw = Math.atan2(-uz, ux);
        // the quay: a basalt mole out from the beach, its top 1.6 m over the sea, bollards, the boats alongside
        for (let i = 0; i < 12; i++) {
          const t = (i + .5) / 12 * len, x = a.x + ux * (t - 6), z = a.z + uz * (t - 6);
          S.color(i % 2 ? '#2e2b29' : '#35322f'); S.box(x, -6, z, len / 12 + .05, 7.6, 7, yaw);
          S.color('#4a4643'); S.box(x, 1.55, z, len / 12 + .05, .12, 7.2, yaw);
        }
        for (let i = 1; i < 6; i++) { const t = i * len / 6 - 6; for (const sd of [-1, 1]) { const x = a.x + ux * t - uz * sd * 3.2, z = a.z + uz * t + ux * sd * 3.2; S.color('#1d1b1a'); S.cylinder(x, 1.6, z, .22, .7, 7, .26); } }
        for (let i = 0; i < 4; i++) {
          const sd = i % 2 ? 1 : -1, t = 10 + Math.floor(i / 2) * 16, x = a.x + ux * (t - 6) - uz * sd * 6.8, z = a.z + uz * (t - 6) + ux * sd * 6.8;
          boatSpots.push({ x, z, yaw: Math.atan2(-ux, -uz), v: 1 + (i % 5) });
        }
      });
      count('sea arches', () => {
        const pal = [new THREE.Color('#2f2c2a'), new THREE.Color('#3c3835'), new THREE.Color('#57504a')];
        const Hs = (x, z) => H(x, z) ?? -20;
        (l.arches || []).forEach((a, k) => {
          const c = local(a.at[0], a.at[1]), R = new RockBuilder();
          R.arch({ o: c, u: { x: Math.cos(a.dir), z: -Math.sin(a.dir) } }, Hs, { span: a.span, height: a.h + Math.max(0, -(Hs(c.x, c.z))), thick: 5.5, deep: 7, foot: 1.6, seed: 31 + k, pal, pedestal: false });
          putRock(R, c.x, (Hs(c.x, c.z)) + a.h * .5, c.z);
        });
        (l.stacks || []).forEach(([la, lo, rr, hh], k) => {
          const c = local(la, lo), g = Hs(c.x, c.z), R = new RockBuilder(), top = 2 + hh;
          R.lathe(c.x, g, c.z, [[rr, 0], [rr * .95, (top - g) * .4], [rr * .8, (top - g) * .75], [rr * .5, (top - g) * .95], [rr * .2, top - g]], 9, {
            seed: 50 + k, rough: .45, freq: .3, rOf: (a2) => 1 + .2 * Math.sin(a2 * 3 + k),
            colorAt: (t, yy, a2) => BASALT[Math.floor(hash(k + a2 + Math.floor(yy / 2)) * 4)].clone().lerp(new THREE.Color('#d8d4c8'), t > .9 ? .5 * hash(k + a2) : 0),   // (guano on the tops)
          });
          putRock(R, c.x, g + (top - g) * .4, c.z);
        });
      });
      // the shore: a band of wet black sand at the sea's level from just inland to just past the waterline — the 24 m
      // ground grid's triangles cut the water's edge into teeth on the gentle beach; this gives it one clean line
      if (l.island && l.island.length > 8) {
        const R0 = l.island.map(([la, lo]) => local(la, lo)), n0 = R0.length;
        let cx = 0, cz = 0; for (const p of R0) { cx += p.x / n0; cz += p.z / n0; }
        const ring = []; for (let i = 0; i < n0; i++) { const a = R0[i], b = R0[(i + 1) % n0]; for (let k = 0; k < 4; k++) ring.push({ x: a.x + (b.x - a.x) * k / 4, z: a.z + (b.z - a.z) * k / 4 }); }
        const P = [], I = [], m = ring.length;
        for (const p of ring) for (const f of [.935, .968]) P.push(cx + (p.x - cx) * f, .39, cz + (p.z - cz) * f);   /* (the sea's surface: its level + 0.35) */
        for (let i = 0; i < m; i++) { const a = i * 2, b = ((i + 1) % m) * 2; I.push(a, b, a + 1, b, b + 1, a + 1); }
        const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); gg.setIndex(I); gg.computeVertexNormals();
        const sm = new THREE.Mesh(host.own(gg), host.own(new THREE.MeshStandardMaterial({ color: '#1c1a19', roughness: .3, metalness: 0, side: THREE.DoubleSide })));
        sm.name = 'Île de Braise wet shore'; host.group.add(sm);
      }
      // ([8 Dec, pass 3]) the surf: foam bands running in on the black sand all round, from the wet band out to sea
      if (l.island && l.island.length > 8) {
        const R0 = l.island.map(([la, lo]) => local(la, lo)), n0 = R0.length;
        let cx = 0, cz = 0; for (const p of R0) { cx += p.x / n0; cz += p.z / n0; }
        const ring = []; for (let i = 0; i < n0; i++) { const a = R0[i], b = R0[(i + 1) % n0]; for (let k = 0; k < 4; k++) ring.push({ x: a.x + (b.x - a.x) * k / 4, z: a.z + (b.z - a.z) * k / 4 }); }
        const P = [], UV = [], I = [], m = ring.length, F = [.958, .972, .99, 1.015];
        ring.forEach((p, i) => F.forEach((f, j) => { P.push(cx + (p.x - cx) * f, .42, cz + (p.z - cz) * f); UV.push(i / 8, j / (F.length - 1)); }));
        for (let i = 0; i < m; i++) for (let j = 0; j < F.length - 1; j++) { const a = i * F.length + j, b = ((i + 1) % m) * F.length + j; I.push(a, b, a + 1, b, b + 1, a + 1); }
        const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); gg.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); gg.setIndex(I);
        const sm = new THREE.Mesh(host.own(gg), host.own(surfMaterial(host.uniforms?.uTime || { value: 0 }))); sm.material.side = THREE.DoubleSide;
        sm.name = 'Île de Braise surf'; sm.renderOrder = 2; host.group.add(sm);
      }
      // ([8 Dec, pass 3]) the lighthouse on the island's west point: a white tower with a red band, its gallery and
      // lantern, the keeper's house; the lamp's glow after dark
      if (l.lighthouse) {
        const c = local(l.lighthouse[0], l.lighthouse[1]), g = H(c.x, c.z) ?? 4, yaw = l.lighthouse[2] || 0;
        S.color('#3b3734'); S.cylinder(c.x, g - 1.5, c.z, 4.6, 2.6, 12);
        S.color('#f1efe8'); S.cylinder(c.x, g + 1, c.z, 3.4, 11, 12, 2.9);
        S.color('#b3261e'); S.cylinder(c.x, g + 12, c.z, 2.9, 4, 12, 2.6);
        S.color('#f1efe8'); S.cylinder(c.x, g + 16, c.z, 2.6, 6, 12, 2.3);
        S.color('#2b2b2d'); S.cylinder(c.x, g + 22, c.z, 3.3, .45, 12);
        for (let k = 0; k < 12; k++) { const a = k * TAU / 12; S.box(c.x + Math.cos(a) * 3.1, g + 22.45, c.z + Math.sin(a) * 3.1, .08, 1.0, .08); }
        S.color('#fff2b8'); S.cylinder(c.x, g + 22.45, c.z, 1.7, 2.6, 10);
        S.color('#b3261e'); S.cylinder(c.x, g + 25.05, c.z, 2.0, 1.4, 10, .2);
        const hx = c.x + Math.cos(yaw) * 9, hz = c.z - Math.sin(yaw) * 9, hg = H(hx, hz) ?? g;
        S.color('#f1efe8'); S.box(hx, hg - .8, hz, 9, 4.6, 6, yaw); S.color('#2e2d2c'); S.pyramid(hx, hg + 3.8, hz, 9.6, 2.4, 6.6, yaw);
        glows.push({ x: c.x, y: g + 23.8, z: c.z, size: 26, color: '#fff0b0' });
      }
      // ([8 Dec, pass 3]) seabirds: gulls round the lighthouse, the sea stacks and the harbour
      if (l.birds?.length) {
        const pos = [], roost = [], seed = [];
        for (const [la, lo, n, rad, hgt] of l.birds) {
          const c = local(la, lo), g = Math.max(0, H(c.x, c.z) ?? 0);
          for (let k = 0; k < n; k++) { pos.push(0, 0, 0); roost.push(c.x + (rand() - .5) * rad, g + hgt + rand() * 14, c.z + (rand() - .5) * rad, rad * (.4 + .6 * rand())); seed.push(rand() * TAU, (.08 + rand() * .1) * (rand() < .5 ? -1 : 1), 2 + rand() * 3, .9 + rand() * .5); }
        }
        const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); bg.setAttribute('aRoost', new THREE.Float32BufferAttribute(roost, 4)); bg.setAttribute('aSeed', new THREE.Float32BufferAttribute(seed, 4));
        bg.boundingSphere = new THREE.Sphere(new THREE.Vector3(cone.x, 40, cone.z), 2500);
        const bp = new THREE.Points(host.own(bg), host.own(birdMaterial(host.uniforms?.uTime || { value: 0 }))); bp.name = 'Île de Braise seabirds'; bp.frustumCulled = false; host.group.add(bp);
      }
      if (l.spring) {
        const c = local(l.spring[0], l.spring[1]), g = H(c.x, c.z) ?? 10;
        for (let k = 0; k < 26; k++) { const a = rand() * TAU, r = rand(); steam.push([c.x + Math.cos(a) * r * l.spring[2] * .8, g + .6, c.z + Math.sin(a) * r * l.spring[3] * .8, rand(), 6 + rand() * 3, 7, 3.5 + rand() * 2]); }
        for (let k = 0; k < 7; k++) { const a = k * TAU / 7 + rand() * .4, r = .55 + rand() * .2; bathers.push({ x: c.x + Math.cos(a) * l.spring[2] * r, y: g - .75, z: c.z + Math.sin(a) * l.spring[3] * r, yaw: a + Math.PI }); }
        let level = g;
        // its water: a disc on the ground's own heights, milky turquoise, steaming
        { const a0 = l.spring[2], b0 = l.spring[3], P = [], I = [], NR = 6, NA = 28;
          P.push(c.x, g - .25, c.z);
          for (let r = 1; r <= NR; r++) for (let k = 0; k < NA; k++) { const t = k * TAU / NA, x = c.x + Math.cos(t) * a0 * r / NR, z = c.z + Math.sin(t) * b0 * r / NR; P.push(x, (H(x, z) ?? g) + .12, z); }
          for (let k = 0; k < NA; k++) I.push(0, 1 + (k + 1) % NA, 1 + k);
          for (let r = 1; r < NR; r++) for (let k = 0; k < NA; k++) { const a = 1 + (r - 1) * NA + k, b = 1 + (r - 1) * NA + (k + 1) % NA, c2 = a + NA, d2 = b + NA; I.push(a, b, c2, b, d2, c2); }
          // (level, one surface: the basin's highest ground under it + a little; the outer ring tucked under the rim)
          let lv = -1e9; for (let i = 1; i < P.length / 3 - NA; i++) lv = Math.max(lv, P[i * 3 + 1]); lv += .05; level = lv;
          for (let i = 0; i < P.length / 3; i++) P[i * 3 + 1] = i >= P.length / 3 - NA ? Math.min(lv, P[i * 3 + 1] - .3) : lv;
          const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); gg.setIndex(I); gg.computeVertexNormals();
          const wm = new THREE.Mesh(host.own(gg), host.own(new THREE.MeshStandardMaterial({ color: '#5fb7b0', roughness: .12, metalness: 0, transparent: true, opacity: .88 }))); wm.name = 'Source de Braise water'; host.group.add(wm); }
        // its rim: a ring of dressed basalt round the basin
        for (let k = 0; k < 28; k++) { const a = k * TAU / 28, x = c.x + Math.cos(a) * (l.spring[2] + .8), z = c.z + Math.sin(a) * (l.spring[3] + .8), gg = H(x, z) ?? g, top = Math.max(gg + .45, level + .35), bot = gg - .3; S.color(k % 2 ? '#3a3633' : '#454039'); S.box(x, bot, z, 3.6, top - bot, 1.1, -a + Math.PI / 2); }   /* (box y: its foot) */
      }

      // race day on the Montée du Cratère
      count('race', () => raceDay(l, edges, wOf, inDeck));
      // ([8 Dec, pass 3]) race day on the Tour de Braise too: pennants round the island's roads, two gantries
      count('race', () => dressRoute({ S, H, offWay, V }, edges.filter((e) => /^Route de Braise/.test(e.name || '')), { wOf, inDeck, every: 220, gantries: [500, 2700] }));
    },
  };

  // ---- race day: the climb's metres to the line (the crest loop's length after the climb's top), the flamme rouge,
  // flags on the spiral's outside every ~250 m, barriers along the last kilometre, the crowd behind them, the line
  function raceDay(l, edges, wOf, inDeck) {
    const climb = edges.find((e) => /Montée du Cratère/.test(e.name)); if (!climb) return;
    const F = local(l.finish[0], l.finish[1]);
    const n = climb.x.length, top = Math.hypot(climb.x[n - 1] - F.x, climb.z[n - 1] - F.z) < Math.hypot(climb.x[0] - F.x, climb.z[0] - F.z) ? n - 1 : 0;
    const dir = top === n - 1 ? 1 : -1;   // (+1: the samples run up the climb)
    const tg = new Float32Array(n); let acc = l.crestM || 0;
    for (let k = 0, i = top; k < n; k++, i -= dir) { if (k) acc += Math.hypot(climb.x[i] - climb.x[i + dir], climb.z[i] - climb.z[i + dir]); tg[i] = acc; }
    const at = (e, i, d = dir) => {
      const m = e.x.length, a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1), dx = (e.x[b] - e.x[a]) * d, dz = (e.z[b] - e.z[a]) * d, dl = Math.hypot(dx, dz) || 1;
      return { x: e.x[i], y: e.ele[i], z: e.z[i], dx: dx / dl, dz: dz / dl, nx: -dz / dl, nz: dx / dl };
    };
    const hw = wOf(climb) / 2;
    // the flamme rouge (and banners at 3 km and 2 km)
    for (const [m, red] of [[3000, false], [2000, false], [1000, true]]) {
      let i = 0; while (i + 1 < n && !((tg[i] - m) * (tg[i + 1] - m) <= 0)) i++;
      if (i + 1 >= n || inDeck(climb, i)) continue;
      const p = at(climb, i), hh = hw + 1.6;
      S.color(red ? '#c8102e' : '#e8e8e6');
      for (const sd of [-1, 1]) { const x = p.x + p.nx * sd * hh, z = p.z + p.nz * sd * hh, g0 = H(x, z) ?? p.y; S.box(x, Math.min(g0, p.y) - .3, z, .5, p.y + 6.6 - Math.min(g0, p.y) + .3, .5, Math.atan2(p.dx, p.dz)); }
      S.beam(V(p.x - p.nx * hh, p.y + 6.6, p.z - p.nz * hh), V(p.x + p.nx * hh, p.y + 6.6, p.z + p.nz * hh), .5, .5);
      S.color(red ? '#c8102e' : '#d9d9d6');
      const w = hh - .4; S.box(p.x, p.y + 5.8, p.z, .12, 1.0, 2 * w, Math.atan2(p.dx, p.dz) + Math.PI / 2);
      QC_HOOK.mount?.(1);   // ([10 Dec audit] the banner hangs from the beam, up into it: the map QC's floating check passes it)
      if (red) { const a = V(p.x - p.nx * 2.2, p.y + 5.2, p.z - p.nz * 2.2), b = V(p.x + p.nx * 2.2, p.y + 5.2, p.z + p.nz * 2.2), m3 = V(p.x, p.y + 3.9, p.z); S.triangle(a, b, m3); S.triangle(b, a, m3); }
    }
    // flags on the spiral (the outside: downhill), every ~250 m
    let f = 0;
    for (let i = 6; i + 6 < n; i += 25) {
      if (inDeck(climb, i)) continue;
      const p = at(climb, i), outS = (Math.hypot(p.x + p.nx * 5 - (local(l.cone[0], l.cone[1]).x), p.z + p.nz * 5 - local(l.cone[0], l.cone[1]).z) > Math.hypot(p.x - local(l.cone[0], l.cone[1]).x, p.z - local(l.cone[0], l.cone[1]).z)) ? 1 : -1;
      for (const k of [-1, 1]) {
        const x = p.x + p.nx * outS * (hw + 2.2) + p.dx * k * 3, z = p.z + p.nz * outS * (hw + 2.2) + p.dz * k * 3;
        if (!offWay(x, z, 1.2)) continue;
        const g = H(x, z) ?? p.y, [c0, c1] = FLAG_COLS[(f++) % FLAG_COLS.length];
        S.color('#d8d8d4'); S.cylinder(x, g - .2, z, .05, 5.4, 6, .04);
        const t = g + 5, a = V(x, t, z), b = V(x + p.dx * 1.3, t, z + p.dz * 1.3), c = V(x + p.dx * 1.3, t - .45, z + p.dz * 1.3), d = V(x, t - .45, z);
        const b2 = V(x + p.dx * 1.3, t - .9, z + p.dz * 1.3), d2 = V(x, t - .9, z);
        S.color(c0); S.triangle(a, b, c); S.triangle(a, c, d); S.triangle(b, a, c); S.triangle(c, a, d);
        S.color(c1); S.triangle(d, c, b2); S.triangle(d, b2, d2); S.triangle(c, d, b2); S.triangle(b2, d, d2);
      }
    }
    // barriers and the crowd: the climb's last kilometre, and all round the crest (the loop is the last ~870 m)
    const person = (x, z, nx, nz) => {
      if (!offWay(x, z, .8)) return;
      const g = H(x, z); if (g == null) return;
      if (Math.abs((H(x + .5, z) ?? g) - g) > .45 || Math.abs((H(x, z + .5) ?? g) - g) > .45) return;
      crowd.push({ x, y: g, z, yaw: Math.atan2(-nx, -nz) + (rand() - .5) * .7 });
    };
    const lastKm = (e) => /Bord du Cratère/.test(e.name) ? () => true : e === climb ? (i) => tg[i] <= 1000 : () => false;
    for (const e of edges) {
      const inLast = lastKm(e), m = e.x.length, ehw = wOf(e) / 2;
      for (const sd of [-1, 1]) {
        let prev = null;
        for (let i = 0; i < m; i++) {
          if (!inLast(i) || inDeck(e, i)) { prev = null; continue; }
          const p = at(e, i, 1), x = p.x + p.nx * sd * (ehw + 1.0), z = p.z + p.nz * sd * (ehw + 1.0);
          if (!offWay(x, z, .6)) { prev = null; continue; }
          const y = Math.max(H(x, z) ?? p.y, p.y - .2);
          if (prev) {
            S.color('#c9ccce');
            S.beam(V(prev.x, prev.y + 1.1, prev.z), V(x, y + 1.1, z), .05, .05); S.beam(V(prev.x, prev.y + .12, prev.z), V(x, y + .12, z), .05, .05);
            S.beam(V(prev.x, prev.y - .1, prev.z), V(prev.x, prev.y + 1.12, prev.z), .05, .05);
            // ([cdb polish, 11 Dec] review item 37, "flat pure-red planes": a deeper red panel with the race's white band and a
            //  dark foot strip, like a printed barrier skirt)
            S.color(sd > 0 ? '#a8202b' : '#1b2a4a'); S.beam(V(prev.x, prev.y + .6, prev.z), V(x, y + .6, z), .02, .8);
            S.color('#ecebe6'); S.beam(V(prev.x, prev.y + .72, prev.z), V(x, y + .72, z), .03, .16);
            S.color('#2a2a2c'); S.beam(V(prev.x, prev.y + .26, prev.z), V(x, y + .26, z), .03, .08);
          }
          prev = { x, y, z };
          // the crowd behind the barrier
          const seg = i + 1 < m ? Math.hypot(e.x[i + 1] - e.x[i], e.z[i + 1] - e.z[i]) : 0;
          for (let j = 0; j < seg * 1.2; j++) {
            if (rand() > (/Bord/.test(e.name) ? .6 : .45)) continue;
            const ff = rand(), back = ehw + 1.6 + rand() * 1.8;
            person(e.x[i] + (e.x[i + 1] - e.x[i]) * ff + p.nx * sd * back, e.z[i] + (e.z[i + 1] - e.z[i]) * ff + p.nz * sd * back, p.nx * sd, p.nz * sd);
          }
        }
      }
    }
    // the line on the crest: a chequered strip across the road
    const crest = edges.filter((e) => /Bord du Cratère/.test(e.name));
    let best = null;
    for (const e of crest) for (let i = 0; i < e.x.length; i++) { const d = Math.hypot(e.x[i] - F.x, e.z[i] - F.z); if (!best || d < best.d) best = { e, i, d }; }
    if (best) {
      const p = at(best.e, best.i, 1), ehw = wOf(best.e) / 2, fy = p.y;
      for (let k = -Math.ceil(ehw / .6); k < Math.ceil(ehw / .6); k++) for (let r = 0; r < 2; r++) {
        S.color((k + r) % 2 ? '#111111' : '#f4f4f4');
        S.box(p.x + p.nx * (k + .5) * .6 + p.dx * (r - .5) * .6, fy + .04, p.z + p.nz * (k + .5) * .6 + p.dz * (r - .5) * .6, .6, .02, .6, Math.atan2(-p.dz, p.dx));
      }
    }
  }

  return {
    models,
    /** The eruption's cycle (no camera shake: user, 7 Dec): the plume's burst and the lava lake's glow. */
    tick(time) {
      const force = globalThis.__lvEruptT;
      SPARK_OFF.value = force != null ? force - (time % cycle) : 0;
      const tc = force != null ? force : ((time % cycle) + cycle) % cycle;
      const b = tc < burstS ? Math.sin(Math.PI / 2 * Math.min(1, tc / (burstS * .25))) * (1 - Math.max(0, tc - burstS * .25) / (burstS * .75)) : 0;
      uBurst.value = Math.max(0, b + (tc >= burstS && tc < burstS + 20 ? .25 * (1 - (tc - burstS) / 20) : 0));
      LAVA.pulse.value = 1 + .7 * uBurst.value + .12 * Math.sin(time * .7) + .06 * Math.sin(time * 2.3);
      for (const b of boats) { b.o.position.y = .1 * Math.sin(time * .9 + b.ph); b.o.rotation.z = .03 * Math.sin(time * .7 + b.ph); b.o.rotation.x = .02 * Math.sin(time * .6 + b.ph * 1.3); }
    },
    finish() {
      host.lvBraiseStats = tris;
      const uTime = host.uniforms?.uTime || { value: 0 };
      for (const [list, color, far, name] of [[steam, '#f1f1ee', 900, 'Braise steam'], [plume, '#d9d6d2', 6000, 'Braise plume']]) {
        if (!list.length) continue;
        const g = new THREE.BufferGeometry(), P = new Float32Array(list.length * 3), A = new Float32Array(list.length * 4);
        list.forEach((s, k) => { P.set(s.slice(0, 3), k * 3); A.set(s.slice(3, 7), k * 4); });
        g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aSeed', new THREE.BufferAttribute(A, 4));
        g.computeBoundingSphere(); g.boundingSphere.radius += 300;
        const m = new THREE.Points(host.own(g), host.own(steamMaterial(uTime, color, far, name === 'Braise plume' ? uBurst : undefined))); m.name = name; m.frustumCulled = true; m.renderOrder = 3;
        host.group.add(m); tris[name] = list.length;
      }
      // the planting: one instanced mesh per plant (the palm house's models), tints a little varied
      if (plantSpots.length) {
        let models = null; try { models = plantModels(); } catch (err) { console.warn(`Braise plants: ${err.message}`); }
        if (models) {
          const mat = host.own(litMaterial({ vertexColors: true }, 'foliage'));
          const byKind = {}; for (const p of plantSpots) (byKind[p.kind] ||= []).push(p);
          const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), pos = new THREE.Vector3(), col = new THREE.Color();
          for (const [kind, list] of Object.entries(byKind)) {
            const g = models[kind]; if (!g) continue;
            g.computeBoundingBox(); const h0 = g.boundingBox.max.y || 1;
            const im = new THREE.InstancedMesh(host.own(g), mat, list.length); im.name = `Braise ${kind}`;
            list.forEach((p, i) => {
              const f = p.hgt / h0; q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), hash(p.x * .1 + p.z) * TAU);
              m4.compose(pos.set(p.x, p.y, p.z), q, sc.set(f * (.9 + .2 * hash(p.z)), f, f * (.9 + .2 * hash(p.x)))); im.setMatrixAt(i, m4);
              im.setColorAt(i, col.setHSL(.22 + .06 * hash(p.x), .25, .8 + .15 * hash(p.x + p.z)));   // (a mild tint: it multiplies the trunk's colours too)
            });
            im.computeBoundingSphere(); host.group.add(im); tris[`plants: ${kind}`] = list.length;
          }
        }
      }
      // the boats at the quay (the harbour's kit boats), bobbing
      for (const b of boatSpots) {
        const g0 = host.kits?.get(`lv_boat${b.v}`), g1 = host.kits?.get(`lv_boat${b.v}-lod1`); if (!g0) continue;
        const o = new THREE.LOD(), bm = host.lvTrimMaterial || host.solidMaterial;
        o.addLevel(new THREE.Mesh(g0, bm), 0); if (g1) o.addLevel(new THREE.Mesh(g1, bm), 140);
        o.position.set(b.x, 0, b.z); o.rotation.order = 'YXZ'; o.rotation.y = b.yaw; o.name = 'Port-Braise boat';
        host.group.add(o); boats.push({ o, ph: hash(b.x * .13 + b.z * .07) * TAU });
      }
      if (sparks.length) {
        const g = new THREE.BufferGeometry(), P = new Float32Array(sparks.length * 3), A = new Float32Array(sparks.length * 4), Vv = new Float32Array(sparks.length * 3);
        sparks.forEach((s, k) => { P.set(s.slice(0, 3), k * 3); A.set([s[3], s[4], s[5], 0], k * 4); Vv.set(s.slice(6, 9), k * 3); });
        g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aSeed', new THREE.BufferAttribute(A, 4)); g.setAttribute('aVel', new THREE.BufferAttribute(Vv, 3));
        g.computeBoundingSphere(); g.boundingSphere.radius += 250;
        const m = new THREE.Points(host.own(g), host.own(sparkMaterial(uTime, cycle, burstS))); m.name = 'Braise eruption'; m.renderOrder = 4;
        host.group.add(m); tris['eruption sparks'] = sparks.length;
      }
      if (crowd.length || bathers.length) {
        import('../../life/figures/people.js').then(({ staticCrowdMesh, figureMaterial, randomLook, CLIP, clipRate }) => {
          const r2 = randomSequence(2062), mat = host.own(figureMaterial(uTime));
          const pieces = new Map();
          for (const p of crowd) { const k = `${Math.floor(p.x / PIECE_M)},${Math.floor(p.z / PIECE_M)}`; (pieces.get(k) || pieces.set(k, []).get(k)).push(p); }
          for (const list of pieces.values()) {
            const people = list.map((p) => { const clip = [CLIP.cheer, CLIP.clap, CLIP.wave, CLIP.idle, CLIP.cheer][Math.floor(r2() * 5)]; return { look: randomLook(r2, { kids: .15, jackets: .2 }), ...p, clip, phase: r2(), rate: clipRate(clip) }; });
            const near = staticCrowdMesh(people, mat, 'Braise crowd'), far = staticCrowdMesh(people, mat, 'Braise crowd (far)', 'far');
            for (const m of [near, far]) { host.own(m.geometry); host.group.add(m); }
            const c = near.boundingSphere.center;
            (host.distanceLods ||= []).push({ x: c.x, z: c.z, r: near.boundingSphere.radius, bands: [[near, 0, CROWD_LO_M], [far, CROWD_LO_M, CROWD_FAR_M]] });
          }
          tris['race: people'] = crowd.length;
          if (bathers.length) {
            const people = bathers.map((p) => ({ look: randomLook(r2, { kids: .1, jackets: 0 }), ...p, clip: CLIP.idle, phase: r2(), rate: clipRate(CLIP.idle) }));
            const m = staticCrowdMesh(people, mat, 'Braise bathers'); host.own(m.geometry); host.group.add(m);
          }
        }).catch((err) => console.warn(`Braise crowd: ${err.message}`));
      }
    },
  };
}
