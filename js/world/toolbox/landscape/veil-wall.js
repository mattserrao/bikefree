// A wide waterfall that comes down a mountain wall like a veil: narrow at the lip, broad at the foot, broken on many small ledges into strands that part, wander and meet again, the dark rock showing between them. For a fall seen from a long way off and then from close by. [dynjandi treatment, 25 Dec 2026]
//
//   scene "veilWall": [{ "at": [lat, lon]: the middle of its lip, "bearing": the compass way the water runs, "line": [[metres on from the lip, height above the sea, half the water's width], …] from the lip down,
//     "beds": how many ledges (18), "bankM": bare rock beyond the water at each side (26), "jointM": width of a block (7), "deepM": how far blocks stand out (1.7), "color", "color2": the rock's two tones, "full": 0–1 how much of the rock the water hides (.6; the first one's counts), "fine": how many times finer its strands and ledges are than a hundred-metre fall's (1; a brook 10 m wide: 5; "jointM", "deepM", "bankM" are then in the large fall's metres), "seed" }]
//     "phone" (on the first): its paint's share of brightness on the phone renderer, for warm rock that comes out white there, 1 [iten treatment]
//   const V = new VeilWall(parent, list, { toLocal, heightAt, uTime, low, gain })      V.group · V.tick() · V.dispose()
// The ground under it is lowered beforehand (tools/dynjandi/land.py for one). Two draws for all that lie within 2.5 km of each other. Spray, a bow and the river below it: "stepFalls".
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { Faces, blockOut, blockTone, chance, wave } from './bedrock.js';

const mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** the line's place at a height: [metres on from the lip, half width]        pure */
export function along(line, y) { for (let i = 1; i < line.length; i++) if (y >= line[i][1]) { const a = line[i - 1], b = line[i], t = Math.max(0, (a[1] - y) / (a[1] - b[1] || 1)); return [mix(a[0], b[0], t), mix(a[2], b[2], t)]; } const e = line.at(-1); return [e[0], e[2]]; }
/** the ledges' heights from the lip to the foot, thick and thin beds by turns        pure */
export function ledges(line, n, seed = 0) { const top = line[0][1], low = line.at(-1)[1], w = Array.from({ length: n }, (_, k) => .45 + 1.1 * chance(k, 3, seed)), sum = w.reduce((a, b) => a + b); let y = top; return [top, ...w.map((q) => (y -= q / sum * (top - low)))]; }

/** the list in groups whose first members lie more than 2.5 km apart, so that what is far behind is not drawn        pure */
export function nearby(list, toLocal, reach = 2500) { const out = []; for (const q of list) { const p = toLocal(...q.at), s = out.find((g) => Math.hypot(g.x - p.x, g.z - p.z) < reach); if (s) s.list.push(q); else out.push({ x: p.x, z: p.z, list: [q] }); } return out.map((g) => g.list); }

export class VeilWall {
  constructor(parent, list, { toLocal, heightAt, uTime = { value: 0 }, low = false, gain = 1 }) {
    this.group = new THREE.Group(); this.group.name = 'Veil wall'; parent.add(this.group); const sets = nearby(list, toLocal); if (sets.length > 1) { this.parts = sets.map((q) => new VeilWall(this.group, q, { toLocal, heightAt, uTime, low, gain })); return; } const F = new Faces(), P = [], N = [], A = [], B = [], Z = [], I = [], c = new THREE.Color();
    for (const q of list) {
      const o = toLocal(...q.at), a = q.bearing * Math.PI / 180, fx = Math.sin(a), fz = -Math.cos(a), fine = q.fine ?? 1, at = (s, u) => [o.x + (fx * s - fz * u) / fine, o.z + (fz * s + fx * u) / fine], y0 = q.line.at(-1)[1], up = (y) => y0 + (y - y0) / fine, L = fine === 1 ? q.line : q.line.map(([s, y, w]) => [s * fine, y0 + (y - y0) * fine, w * fine]), seed = q.seed ?? 3, n = low ? Math.round((q.beds ?? 18) * .6) : q.beds ?? 18, Y = ledges(L, n, seed), bank = q.bankM ?? 26, J = { jointM: q.jointM ?? 7, deepM: q.deepM ?? 1.7, seed }, one = new THREE.Color(q.color || '#24211f'), two = new THREE.Color(q.color2 || '#4a433c'), K = fine > 1 ? (low ? 14 : 34) : low ? 44 : 128, wide = L.at(-1)[2] + bank, foot = L.at(-1)[1];
      const edge = (k, u) => k <= 0 ? Y[0] : k >= n ? foot : Y[k] + (Y[0] - foot) / n * .42 * wave(u / 19 + k * 5.3, seed + k) + .5 * (chance(k, Math.floor(u / J.jointM + k * .37), seed + 9) - .5) * 2.2;      // (a bed's edge climbs and sinks along the wall, and breaks at its joints)
      const col = (u, plain) => { let s = -1e9; const out = []; for (let k = 0; k <= n; k++) { const y = k ? Math.min(out.at(-1).y - .6, edge(k, u)) : edge(0, u), [s0] = along(L, k < n ? (y + Math.min(y - .5, edge(k + 1, u))) / 2 : foot); s = Math.max(s + .25, s0 + (plain ? 0 : blockOut(k, u, J)) + 2.1 * wave(u / 27, seed + 40 + k * .2)); out.push({ y, s }); } return out; };
      // the rock: each bed's face a little out at its foot, a ledge under it; beyond the water it goes up its bank and back into the hill
      const G = []; for (let i = 0; i <= K; i++) { const u = (i / K * 2 - 1) * wide; G.push([u, col(u)]); }
      const skin = (u, y, s) => { const w = along(L, Math.min(y, L[0][1]))[1], off = Math.max(0, Math.abs(u) - w - 3), back = 14 * ss(0, 12, off), [x, z] = at(s - back, u); return [x, up(y + .30 * off * ss(0, 9, off)), z]; };
      for (let i = 1; i <= K; i++) { const [u0, p] = G[i - 1], [u1, r] = G[i], u = (u0 + u1) / 2; for (let k = 0; k < n; k++) {
        const w = along(L, (p[k].y + p[k + 1].y) / 2)[1], off = Math.abs(u) - w, wet = 1 - ss(-4, 13, off), t = blockTone(k, u, J); c.copy(one).lerp(two, Math.min(1, Math.max(0, t - .72) * 1.6)).multiplyScalar(t * (1 - .62 * wet) * gain); const lean = .10 * (p[k].y - p[k + 1].y);
        F.quad(skin(u0, p[k].y, p[k].s), skin(u0, p[k + 1].y, p[k].s + lean), skin(u1, r[k + 1].y, r[k].s + lean), skin(u1, r[k].y, r[k].s), c); c.multiplyScalar(1.25); F.quad(skin(u0, p[k + 1].y, p[k].s + lean), skin(u0, p[k + 1].y - .15, p[k + 1].s), skin(u1, r[k + 1].y - .15, r[k + 1].s), skin(u1, r[k + 1].y, r[k].s + lean), c);
      } }
      // the water: one skin that leaps from every ledge, a second one, torn, further out
      const M = fine > 1 ? (low ? 9 : 24) : low ? 30 : 84, T = fine > 1 ? (low ? 1 : 2) : low ? 2 : 4; for (const sheet of low ? [0] : [0, 1]) { const D = Array.from({ length: M + 1 }, (_, i) => { const e = i / M * 2 - 1, W0 = along(L, L[0][1])[1]; return { e, W0 }; });
        for (let k = 0; k < n; k++) { const b0 = P.length / 3; for (let j = 0; j <= T; j++) for (const { e } of D) {
          const t = j / T, w0 = along(L, Y[k])[1], u0 = e * w0, g = col(u0, true), hi = g[k].y, lo = g[k + 1].y, y = mix(hi, lo, t), w = along(L, y)[1], u = e * w * (1 + .05 * wave(y / 13, seed + (e < 0 ? 1 : 2))), drop = hi - lo, s = g[k].s + .10 * drop * t + J.deepM * .8 + .4 + (.55 + .55 * sheet + .35 * wave(u / 11 + k * 3.7, seed + 5)) * Math.sqrt(Math.max(0, t * drop) / 3), [x, z] = at(s, u);
          P.push(x, up(y - (t === 1 ? .1 : 0)), z); Z.push(fine); N.push(fx * .80, .60, fz * .80); A.push(u, L[0][1] - y, t * drop, 1 - Math.abs(e)); B.push(k + t, sheet, t, (L[0][1] - y) / (L[0][1] - foot));
        } for (let j = 1; j <= T; j++) for (let i = 1; i <= M; i++) { const d = b0 + j * (M + 1) + i, h = d - M - 1; I.push(h - 1, d - 1, d, h - 1, d, h); } }
      }
      this.full ??= q.full ?? .6;
    }
    const rock = this.rock = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7, metalness: 0, side: THREE.DoubleSide }), R = F.mesh('Falls_crag', rock); if (R) this.group.add(R);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aVeil', new THREE.Float32BufferAttribute(A, 4)); g.setAttribute('aBed', new THREE.Float32BufferAttribute(B, 4)); g.setAttribute('aFine', new THREE.Float32BufferAttribute(Z, 1)); g.setIndex(I); g.computeBoundingSphere();
    const water = this.water = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: .85, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true }); water.customProgramCacheKey = () => `veil-wall-${this.full}`;
    water.onBeforeCompile = (s) => {
      s.uniforms.uVeilT = uTime; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aVeil, aBed; attribute float aFine; varying vec4 vVeil, vBed; varying float vFine;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvVeil = aVeil; vBed = aBed; vFine = aFine;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vVeil, vBed; varying float vFine; uniform float uVeilT;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { float u = vVeil.x, y = vVeil.y, h = vVeil.z, edge = vVeil.w, k = vBed.x, sheet = vBed.y, down = vBed.w, far = smoothstep(220., 1100., length(vViewPosition) * vFine), run = y * 1.15 + 3.6 * sqrt(max(h, 0.) + .1) - uVeilT * 7.5 * pow(vFine, .6);
          /* strands: broad ones that wander from ledge to ledge, narrow ones in them, threads that run; k grows evenly down the wall, so nothing jumps at a ledge */
          float bent = u + 3.2 * (vn2(vec2(u * .05 + 3., k * .55)) - .5) + 1.1 * (vn2(vec2(u * .3, k * 1.3 + 7.)) - .5), lane = vn2(vec2(bent * .10 + 9. * sheet, k * .16)), strand = vn2(vec2(bent * .42 + sheet * 5., k * .38 + 2.)), cord = vn2(vec2(bent * 1.35, run * .045)), fine = vn2(vec2(bent * 4.4, run * .16)), gust = vn2(vec2(u * .20, run * .030));
          float body = lane * .40 + strand * .40 + mix(cord, .5, far * .5) * .20, need = mix(.30, .485, smoothstep(.0, .26, down)) - .012 - .10 * smoothstep(.86, 1., down) - ${((this.full - .5) * .2).toFixed(3)};
          float cover = smoothstep(need - .02, need + .11 + .05 * far, body + .07 * (fine - .5) * (1. - far)), ragged = smoothstep(.0, .14, edge + (lane - .5) * .22 + (strand - .5) * .16 - .03);
          float splash = vBed.z * vBed.z * vBed.z * smoothstep(need - .10, need + .08, body) * (.25 + .35 * fine), film = .16 * smoothstep(need - .20, need, body); float a = ragged * clamp(max(cover * mix(.78 + .3 * cord, .95, far * .7), max(splash, film)), 0., 1.);
          a = mix(a, ragged * smoothstep(.48, .78, gust * .6 + lane * .4) * .38, sheet); float lit = clamp(.38 + cover * .55 + .55 * (cord - .45) + .30 * (fine - .5) * (1. - far) + far * .18, 0., 1.); diffuseColor.rgb = mix(vec3(.50, .60, .66), vec3(1.62, 1.66, 1.68), lit); diffuseColor.a = a * .97; if (diffuseColor.a < .02) discard; }`);
    };
    const m = new THREE.Mesh(g, water); m.name = 'Veil wall water'; m.renderOrder = 8; m.receiveShadow = true; m.userData.engS = 1; m.userData.bake = false; this.group.add(m);
  }
  tick() {}
  dispose() { if (this.parts) { this.parts.forEach((p) => p.dispose()); this.group.removeFromParent(); return; } this.group.traverse((o) => o.geometry?.dispose()); this.rock.dispose(); this.water.dispose(); this.group.removeFromParent(); }
}
