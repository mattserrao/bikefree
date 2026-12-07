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
import { RockBuilder } from '../../landscape/redrock.js';
import { setTrim } from '../../materials/lv-trim.js';
import { randomSequence } from '../../core/random.js';
import { V } from '../../city/hero-geom.js';

const TAU = Math.PI * 2;
const hash = (k) => { const s = Math.sin(k * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };
const C = (hex) => new THREE.Color(hex);
const BASALT = [C('#2b2927'), C('#353230'), C('#24221f'), C('#3d3936')], RUST = C('#5a3424');
const ISLAND_ROADS = /^(Route de Braise|Montée du Cratère|Bord du Cratère)/;
const PIECE_M = 200, CROWD_LO_M = 260, CROWD_FAR_M = 1600;
const FLAG_COLS = [['#c8102e', '#ffffff'], ['#1b2a4a', '#f2c12e'], ['#e8752a', '#1d1d1f'], ['#ffffff', '#2a6fb0']];

/** Steam (and the plume): points rising from their vents, growing and fading over their life, drifting downwind. */
function steamMaterial(uTime, color, far) {
  const canvas = typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: 64, height: 64 }) : null;
  let map = null;
  if (canvas) {
    const g = canvas.getContext('2d'), gr = g.createRadialGradient(32, 32, 2, 32, 32, 31);
    gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(.45, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    map = new THREE.CanvasTexture(canvas);
  }
  return new THREE.ShaderMaterial({
    uniforms: { uTime, uMap: { value: map }, uColor: { value: new THREE.Color(color) }, uFar: { value: far } },
    vertexShader: `
      attribute vec4 aSeed;   // x: phase, y: life (s), z: rise (m), w: size (m)
      uniform float uTime; uniform float uFar;
      varying float vA;
      void main() {
        float t = fract(uTime / aSeed.y + aSeed.x);
        vec3 p = position + vec3(t * aSeed.z * .35, t * aSeed.z, t * aSeed.z * .12);   // (up, and off with the wind)
        vec4 mv = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * mv;
        float d = -mv.z;
        gl_PointSize = aSeed.w * (.5 + 1.6 * t) * 600. / max(d, 1.);
        vA = smoothstep(0., .12, t) * (1. - smoothstep(.45, 1., t)) * (1. - smoothstep(uFar * .7, uFar, d));
      }`,
    fragmentShader: `
      uniform sampler2D uMap; uniform vec3 uColor;
      varying float vA;
      void main() {
        float a = texture2D(uMap, gl_PointCoord).a * vA;
        if (a < .01) discard;
        gl_FragColor = vec4(uColor, a * .55);
      }`,
    transparent: true, depthWrite: false,
  });
}

export function islandModels(ctx) {
  const { S, glows, local, L, host } = ctx;
  const tris = {};
  const H = (x, z) => L.heightAt(x, z);
  const offWay = (x, z, r) => (L.wayDist ? L.wayDist(x, z, r + 2) >= r : true);
  const count = (label, f) => { const s0 = S.i.length; f(); tris[label] = (tris[label] || 0) + (S.i.length - s0) / 3; };
  const steam = [], plume = [], crowd = [];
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
      // the lava lake's glow after dark
      for (let k = 0; k < 4; k++) { const a = k * TAU / 4; glows.push({ x: cone.x + Math.cos(a) * l.rimM * .3, y: (l.floorZ ?? 160) + 4, z: cone.z + Math.sin(a) * l.rimM * .3, size: 46, color: '#ff6a1c' }); }

      // race day on the Montée du Cratère
      count('race', () => raceDay(l, edges, wOf, inDeck));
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
            S.color(sd > 0 ? '#c8102e' : '#1b2a4a'); S.beam(V(prev.x, prev.y + .6, prev.z), V(x, y + .6, z), .02, .8);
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
    finish() {
      host.lvBraiseStats = tris;
      const uTime = host.uniforms?.uTime || { value: 0 };
      for (const [list, color, far, name] of [[steam, '#f1f1ee', 900, 'Braise steam'], [plume, '#d9d6d2', 6000, 'Braise plume']]) {
        if (!list.length) continue;
        const g = new THREE.BufferGeometry(), P = new Float32Array(list.length * 3), A = new Float32Array(list.length * 4);
        list.forEach((s, k) => { P.set(s.slice(0, 3), k * 3); A.set(s.slice(3, 7), k * 4); });
        g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aSeed', new THREE.BufferAttribute(A, 4));
        g.computeBoundingSphere(); g.boundingSphere.radius += 300;
        const m = new THREE.Points(host.own(g), host.own(steamMaterial(uTime, color, far))); m.name = name; m.frustumCulled = true; m.renderOrder = 3;
        host.group.add(m); tris[name] = list.length;
      }
      if (crowd.length) {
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
        }).catch((err) => console.warn(`Braise crowd: ${err.message}`));
      }
    },
  };
}
