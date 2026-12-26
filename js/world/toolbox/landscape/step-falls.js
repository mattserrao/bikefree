// A great waterfall that comes down a mountainside in leaps, close enough to a road to feel: a bowl of bare rock in beds, water that jumps clear of every ledge, foam and a pool under each leap, spray that drifts over the road, a rainbow in it. [trollstigen treatment, 24 Dec 2026]
//
//   scene "stepFalls": [{ "name", "at": [lat, lon]: the place its metres count from, "bearing": the compass way the water runs,
//     "line": [[along, height above the sea, half the water's width, the rock's reach to the left, to the right (as the water runs), how far its rim curves forward], …] from the top down: two places nearly above each other are a leap,
//     "bedM": 2.6, "jointM": 6, "deepM": 1.6, "color", "color2": the rock's greys, "pool": the still water's colour, "deepWater": 0–1,
//     "spray": [{ "along", "y", "across": 0, "wide", "n", "size", "rise", "rate", "drift": [m along, m across] }],
//     "foam": 0–1, how white it lies in its pools, 1; "foamM": metres until it has gone out under a leap, 16 (more: rapids, white under the smallest step too); "rock": false: the water alone, over rock that stands there already (a model of its own) [machupicchu treatment]; "tuck": true: the rock keeps its own shape and simply goes into the hill where the hill stands higher (without it, it lies on the land there); "flood": 0–1, spring flood: the water denser and whiter, for all the falls of a scene (the first one's counts) [hetch hetchy treatment]; "bow": { "sun": [height, compass way], "along", "y", "across", "size": metres, "from": [lat, lon], "nearM": seen from within so many metres of that place, 150; "eyeY": and about this high; "footY": it fades out down to this height; "strength": 1 } }]
//   const F = new StepFalls(parent, list, { heightAt, toLocal, uTime, low, gain: how much brighter the rock is painted (a renderer without a stone skin of its own) })      F.group · F.tick(dt, camera) · F.dispose()
// The ground under it is lowered beforehand (citylib/grid_edit.py; tools/trollstigen/ground.py for one): the rock stands over it, and its rim goes down into the hillside. Two draws, three with spray, one more with a bow.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { Faces, bedRows, blockOut, blockTone, chance, wave } from './bedrock.js';

const mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** The line's corners set closer: steep pieces from bed to bed, flat ones every `step` metres → [{ s, y, w, l, r, b, steep, run, foam, bed }] from the top down; run: metres of water behind it; foam 1 at a leap's foot, fading        pure */
export function rowsOf(line, bedM, step = 2, foamM = 16) {
  const out = []; let run = 0, foam = 0;
  const add = (p, steep, bed, d) => { run += d; foam = steep ? Math.max(foam, foamM > 16 ? .95 : .35) : Math.max(0, foam - d / foamM); out.push({ s: p[0], y: p[1], w: p[2], l: p[3], r: p[4], b: p[5] || 0, steep, run, foam: steep ? 1 : foam, bed }); };
  add(line[0], 0, Math.floor(line[0][1] / bedM), 0);
  for (let i = 1; i < line.length; i++) {
    const a = line[i - 1], b = line[i], ds = b[0] - a[0], dy = a[1] - b[1], L = Math.hypot(ds, dy), steep = Math.min(1, Math.max(0, dy / L - .25) / .5), at = (t) => a.map((v, k) => mix(v, b[k] ?? 0, t));
    if (dy > bedM * 1.6 && steep > .25) { const E = bedRows(b[1], a[1], bedM).reverse(); let was = 0; for (const [y, k] of E.slice(1)) { const t = (a[1] - y) / dy; add(at(t), steep, k, (t - was) * L); was = t; } foam = 1; }
    else { const n = Math.max(1, Math.round(L / step)); for (let k = 1; k <= n; k++) { const p = at(k / n); add(p, steep, Math.floor(p[1] / bedM), L / n); } }
  }
  return out;
}

export class StepFalls {
  constructor(parent, list, { heightAt, toLocal, uTime = { value: 0 }, low = false, gain = 1 }) {
    this.gain = gain; this.group = new THREE.Group(); this.group.name = 'Step falls'; parent.add(this.group); this.mats = []; this.bows = [];
    const rock = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: 0 }), P = [], N = [], C = [], W = [], I = [], puffs = { p: [], n: [], a: [], b: [], i: [] }; rock.color.setScalar(gain); this.mats.push(rock);
    for (const q of list) {
      const o = toLocal(...q.at), a = q.bearing * Math.PI / 180, fx = Math.sin(a), fz = -Math.cos(a), at2 = (s, u) => [o.x + fx * s - fz * u, o.z + fz * s + fx * u];      // (u: to the right as the water runs)
      const bedM = (q.bedM ?? 2.6) * (low ? 1.8 : 1), J = { jointM: q.jointM ?? 6, deepM: q.deepM ?? 1.6, seed: q.seed ?? 3 }, R = rowsOf(q.line, bedM, low ? 5 : 2.4, q.foamM), K = low ? 26 : 64, A = new THREE.Color(q.color || '#34393b'), B = new THREE.Color(q.color2 || '#565b5b'), F = new Faces(), c = new THREE.Color();
      const bend = (r, u) => { const e = Math.abs(u) / (u < 0 ? r.l : r.r); return r.b * e * e; };
      // the rock: the water's own bed, its banks rising away from it, the leaps' faces broken into blocks; at its rim it goes down into the hill
      const V = R.map((r, j) => Array.from({ length: K + 1 }, (_, i) => {
        const t = i / K * 2 - 1, u = Math.sign(t) * Math.abs(t) ** 1.18 * (t < 0 ? r.l : r.r), e = Math.abs(u) / (u < 0 ? r.l : r.r), off = Math.max(0, Math.abs(u) - r.w), out = blockOut(r.bed, u, J), s0 = r.s + bend(r, u) + r.steep * (out - .9 + .8 * wave(u / 13, 4)) * ss(0, 3, off + 1) * (q.tuck ? 1 - ss(5, 14, off) : 1) - (q.tuck ? 7 * r.steep * ss(5, 20, off) : 0);
        const bank = .16 * off + 2.2 * ss(0, 7, off) + (1 - r.steep) * (.9 * out * ss(1, 5, off) + 1.6 * wave(u / 9 + r.s / 15, 6) * ss(3, 10, off)), rim = Math.max(ss(.74, 1, e), 1 - ss(0, 16, r.s - R[0].s), 1 - ss(0, 14, R.at(-1).s - r.s)), [x, z] = at2(s0, u), g = heightAt(x, z);
        const y = r.y - (off ? .25 : .9) + bank; return [x, q.tuck ? (off > 4 ? Math.min(y, mix(y, g - 9, rim)) - 15 * ss(3, 13, off) : y) : mix(Math.max(y, mix(-1e4, g + .4, off > 6 ? 1 : 0)), g - 2.2, rim), z, u];
      }));
      for (let j = 1; j < R.length; j++) for (let i = 1; i <= K; i++) {
        const p = V[j - 1][i - 1], r = V[j - 1][i], m = V[j][i], n = V[j][i - 1], u = (p[3] + r[3]) / 2, k = R[j], off = Math.max(0, Math.abs(u) - k.w), wet = 1 - ss(1, 15, off - k.steep * 3 + 3 * wave(u / 3.1, k.bed)), tone = blockTone(k.bed, u, J);
        const run = Math.max(0, wave(u / 2.3, 11) * .7 + wave(u / .9, 12) * .3 - .15) * k.steep; c.copy(A).lerp(B, tone - .72).multiplyScalar(tone * (1 - .50 * wet) * (1 - .45 * run)); F.quad(p.slice(0, 3), n.slice(0, 3), m.slice(0, 3), r.slice(0, 3), c);
      }
      if (q.rock !== false) { const mesh = F.mesh('Falls_crag', rock); this.group.add(mesh); }
      // the water, in two sheets: one on the rock, one that has jumped clear of it and is torn
      const M = low ? 8 : 16, deep = new THREE.Color(q.pool || '#1d3b3c'), white = new THREE.Color('#e9f1f3'); let since = 0;
      const spate = Math.max(0, Math.min(1, list[0].flood || 0)), rush = R.map((r, j) => { const u = R[Math.max(0, j - 2)], d = R[Math.min(R.length - 1, j + 2)]; return Math.max(r.steep, spate * .40 * ss(.10, .24, (u.y - d.y) / Math.max(.1, d.s - u.s))); });      // (in flood the ledges between the leaps run white too: from afar the falls are one, not a row of dashes)
      const jump = R.map((r, j) => { since = r.steep > .3 && j ? since + R[j - 1].y - r.y : 0; return since; });
      for (const sheet of [0, 1]) {
        const b0 = P.length / 3, ahead = []; R.forEach((r, j) => { const fall = Math.min(1, jump[j] / 12), w = r.w * (1 + .22 * sheet * Math.min(1, jump[j] / 30)) * (1 + (spate ? .20 : .10) * wave(r.run / 11, 8 + sheet)); for (let i = 0; i <= M; i++) { const t = i / M * 2 - 1, u = t * w + (1 - r.steep) * .5 * wave(r.run / 7, 2), clear = r.steep * (1.1 + sheet * (.8 + 2.4 * Math.sqrt(fall)) * (1 - .55 * t * t)), lip = spate && r.steep < .3 && R[j + 1]?.steep > .3 || spate && r.steep > .3 ? spate * (2.2 + 2.4 * wave(u / 8.3, 23) + 1.1 * wave(u / 3.7, 21) + .6 * wave(u / 1.3, 22)) : 0, s1 = r.s + bend(r, u) + clear + lip, s2 = spate && j ? Math.max(s1, ahead[i] + .15) : s1, [x, z] = at2(s2, u); ahead[i] = s2; P.push(x, r.y + (r.steep > .3 ? 0 : .12 + sheet * (spate ? .34 : .10)) - (Math.abs(t) > .99 ? .35 : 0), z); const ny = mix(1, .45, Math.min(1, rush[j] * 1.8)); N.push(fx * Math.sqrt(1 - ny * ny), ny, fz * Math.sqrt(1 - ny * ny)); c.copy(deep).lerp(white, Math.max(rush[j], r.foam ** 1.5 * .9 * (q.foam ?? 1))); C.push(c.r, c.g, c.b); W.push(u, r.run, rush[j], sheet + (spate ? .004 : 0) + (1 - Math.abs(t)) * .98); } });
        for (let j = 1; j < R.length; j++) { if (sheet && R[j].steep < .3 && R[j].foam < .25) continue; for (let i = 1; i <= M; i++) { const d = b0 + j * (M + 1) + i, e = d - M - 1; I.push(e - 1, d - 1, d, e - 1, d, e); } }
      }
      for (const k of q.spray || []) for (let i = 0; i < (low ? Math.ceil(k.n / 2) : k.n); i++) {
        const b = puffs.p.length / 3, [x, z] = at2(k.along + (chance(i, 1) - .5) * 5, (k.across || 0) + (chance(i, 2) - .5) * (k.wide ?? 10)), [dx, dz] = [fx * (k.drift?.[0] || 0) - fz * (k.drift?.[1] || 0), fz * (k.drift?.[0] || 0) + fx * (k.drift?.[1] || 0)], ph = chance(i, 3), size = (k.size ?? 6) * (.6 + .8 * chance(i, 4));
        for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { puffs.p.push(x, k.y, z); puffs.n.push(dx, k.rise ?? 8, dz); puffs.a.push(u, v, ph, size); puffs.b.push((k.rate ?? .1) * (.8 + .4 * chance(i, 5)), k.thick ?? .3); } puffs.i.push(b, b + 1, b + 2, b, b + 2, b + 3);
      }
      if (q.bow) this._bow(q.bow, at2, q.bow.from && toLocal(...q.bow.from));
    }
    const geo = (o, idx) => { const g = new THREE.BufferGeometry(); for (const [k, [v, n]] of Object.entries(o)) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); g.setIndex(idx); g.computeBoundingSphere(); return g; };
    // the water: threads that run down with it, torn at the edges; still and dark where it stands
    const water = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .30, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true }); const flood = Math.max(0, Math.min(1, list?.[0]?.flood || 0)); water.customProgramCacheKey = () => `step-falls-water${flood || ''}`;
    water.onBeforeCompile = (s) => {
      s.uniforms.uFallT = uTime; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aFall; varying vec4 vFall;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvFall = aFall;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vFall; uniform float uFallT;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { float sheet = floor(vFall.w), edge = fract(vFall.w), st = smoothstep(.15, .6, vFall.z), u = vFall.x, far = smoothstep(120., 700., length(vViewPosition)), sway = (vn2(vec2(vFall.y / 9., sheet * 7.)) - .5) * 1.6;
          float v = vFall.y - uFallT * mix(2.2, 13., st), a = vn2(vec2((u + sway) * .55 + sheet * 11., v / 9.)), b = vn2(vec2((u + sway) * 1.9, v / 4.2)), c = vn2(vec2(u * 5.2, v / 1.7)), thread = smoothstep(.30, .68, a * .5 + b * .33 + c * .17);
          float torn = smoothstep(0., mix(.16, .34, sheet), edge + (a - .5) * .22 + (b - .5) * .12), fall = torn * mix(mix(.62, 1., thread), smoothstep(.36, .62, a * .55 + b * .45) * .85, sheet); fall = mix(fall, torn * .82, far * .6);
          float foam = clamp(dot(diffuseColor.rgb, vec3(.333)) * 1.15, 0., 1.), lace = smoothstep(.72 - foam * .62, .92 - foam * .5, vn2(vec2(u * .8, v * .7)) * .6 + vn2(vec2(u * 2.3, v * 1.9)) * .4), pool = smoothstep(0., .10, edge) * mix(.94, lace * .8, sheet);
          vec3 run = mix(vec3(.42, .52, .55), vec3(.95, .98, 1.), thread), still = mix(diffuseColor.rgb, vec3(.86, .92, .94), lace * foam); ${flood ? `{ float w1 = smoothstep(.34, .70, vn2(vec2(u * .55 + b, v * .22)) * .55 + vn2(vec2(u * 1.7, v * .62)) * .45); still = mix(still, mix(diffuseColor.rgb * .42, vec3(1.25, 1.30, 1.32), w1), smoothstep(.25, .6, foam)); } run = mix(run, vec3(1.55, 1.60, 1.64) * (.74 + .30 * thread) * (1. + .5 * far), ${flood.toFixed(2)}); fall = mix(fall, torn * (.80 + .20 * thread) * (1. - .45 * sheet), ${flood.toFixed(2)}); ` : ''}diffuseColor.rgb = mix(still, run, st);${flood ? ' diffuseColor.rgb = min(diffuseColor.rgb, vec3(mix(1.8, .85, (1. - far) * smoothstep(1., .9, st) * smoothstep(.02, .10, st))));   /* (a ledge lies in the full light of the sky: no white bars) */' : ''} diffuseColor.a = mix(pool, fall, st); if (diffuseColor.a < .02) discard; }`)
        .replace(anchor('#include <roughnessmap_fragment>'), `#include <roughnessmap_fragment>\nroughnessFactor = mix(.46, .8, smoothstep(.1, .5, vFall.z));${flood ? ' roughnessFactor = max(roughnessFactor, .92 * smoothstep(.0, .06, vFall.z));' : ''}`);
    };
    const w = new THREE.Mesh(geo({ position: [P, 3], normal: [N, 3], color: [C, 3], aFall: [W, 4] }, I), water); w.name = 'Step falls water'; w.renderOrder = 8; w.receiveShadow = true; w.userData.engS = 1; w.userData.bake = false; this.group.add(w); this.mats.push(water);
    if (puffs.i.length) {
      const spray = new THREE.MeshStandardMaterial({ color: '#eef4f6', roughness: 1, metalness: 0, transparent: true, depthWrite: false }); spray.customProgramCacheKey = () => 'step-falls-spray';
      spray.onBeforeCompile = (s) => {
        s.uniforms.uFallT = uTime; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aWay; attribute vec4 aPuff; attribute vec2 aPace; uniform float uFallT; varying vec4 vPuff; varying float vThick;')
          .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
            { float t = fract(aPuff.z + uFallT * aPace.x), g = aPuff.w * mix(.45, 1.7, t); transformed += vec3(aWay.x * t, aWay.y * (1. - (1. - t) * (1. - t)), aWay.z * t); vec3 rt = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); transformed += (rt * aPuff.x + up * aPuff.y) * g; vPuff = vec4(aPuff.xy, t, aPuff.z);
              float near = length((viewMatrix * vec4(transformed, 1.)).xyz); vThick = aPace.y * smoothstep(0., .15, t) * smoothstep(1., .35, t) * smoothstep(7., 34., near); }`);
        s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vPuff; varying float vThick; uniform float uFallT;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
          { float n = vn2(vPuff.xy * 1.6 + vPuff.w * 31. + uFallT * .12) * .6 + vn2(vPuff.xy * 3.7 + vPuff.w * 17.) * .4; diffuseColor.a = smoothstep(1., .1, length(vPuff.xy)) * vThick * smoothstep(.18, .8, n) * 1.5; if (diffuseColor.a < .004) discard; }`);
      };
      const m = new THREE.Mesh(geo({ position: [puffs.p, 3], normal: [puffs.p.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3], aWay: [puffs.n, 3], aPuff: [puffs.a, 4], aPace: [puffs.b, 2] }, puffs.i), spray); m.geometry.boundingSphere.radius += 40; m.name = 'Step falls spray'; m.renderOrder = 9; m.userData.engS = 1; m.userData.bake = false; this.group.add(m); this.mats.push(spray);
    }
    this.tick();
  }
  /** Red outside at 42.3° from the point away from the sun, violet inside at 40.6°, the second bow fainter and turned round: only where there is spray for it to stand in. */
  _bow(q, at2, from) {
    const [x, z] = at2(q.along, q.across || 0), e = q.sun[0] * Math.PI / 180, a = q.sun[1] * Math.PI / 180, U = { uAnti: { value: new THREE.Vector3(-Math.sin(a) * Math.cos(e), -Math.sin(e), Math.cos(a) * Math.cos(e)) }, uBow: { value: 0 } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: U, toneMapped: false,
      vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nvarying vec3 vP; varying vec2 vQ; void main() { vQ = uv * 2. - 1.; vec3 rt = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); vP = modelMatrix[3].xyz + (rt * vQ.x + up * vQ.y) * ${((q.size || 90) / 2).toFixed(1)}; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying vec3 vP; varying vec2 vQ; uniform vec3 uAnti; uniform float uBow;
        vec3 hues(float t) { return t < 0. || t > 1. ? vec3(0.) : clamp(vec3(smoothstep(.38, .62, t) + .45 * smoothstep(.16, .0, t), smoothstep(.12, .42, t) * smoothstep(.98, .62, t), smoothstep(.0, .12, t) * smoothstep(.52, .25, t)), 0., 1.) * smoothstep(0., .12, t) * smoothstep(1., .88, t); }
        void main() {
        #include <logdepthbuf_fragment>
        float d = degrees(acos(clamp(dot(normalize(vP - cameraPosition), uAnti), -1., 1.))); vec3 c = hues((d - 39.6) / 3.1) + .30 * hues((55.2 - d) / 5.) + vec3(.035) * smoothstep(41., 34., d); float k = smoothstep(1., .45, length(vQ)) * uBow${q.footY != null ? ` * smoothstep(${(q.footY).toFixed(1)}, ${(q.footY + 16).toFixed(1)}, vP.y)` : ''}; gl_FragColor = vec4(c * k, 1.); if (k < .002) discard;
        #include <colorspace_fragment>
        }` });
    const g = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); g.position.set(x, q.y, z); g.frustumCulled = false; g.name = 'Step falls bow'; g.renderOrder = 10; g.userData.engS = 1; g.userData.bake = false; this.group.add(g); this.mats.push(m); this.bows.push({ q, U, g, from });
  }
  tick(dt, camera) { for (const b of this.bows) { const c = camera?.position, d = b.from && c ? Math.hypot(c.x - b.from.x, c.z - b.from.z, b.q.eyeY == null ? 0 : (c.y - b.q.eyeY) * 4) : 0, k = (b.from && !c ? 0 : 1 - ss(.7, 1, d / (b.q.nearM ?? 150))) * (b.q.strength ?? 1) * (this.gain > 1 ? .4 : 1); b.U.uBow.value = k; b.g.visible = k > .003; } }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.mats.forEach((m) => m.dispose()); this.group.removeFromParent(); }
}
