// Water that falls on a road hewn into a cliff: over the lip of the rock, clear of it through the air, onto the road's edge or past it into the drop, and on down the wall below; spray where it breaks. [deathroad treatment, 24 Dec 2026]
//
//   scene "ledgeFalls": [{ "name", "atM", "side": "left" | "right": where the rock stands, "wideM": 5, "fromLat": metres from the road's middle toward the rock where it leaves the lip, 4; "highM": the lip over the road, 12;
//     "toLat": where it comes down (toward the rock +, toward the drop −): between the road's two edges it breaks on it and runs across, beyond −edge it falls clear, 3; "downM": how far it goes on below the road, 24; "edgeM": 3.9,
//     "deepM": how far out from the rock it reaches, so that it is broad seen from along the road too, 0; "under": true: it goes under the road, not over it; "thick": 0–1, how close the sheet is, .6; "spray": 0–2, 1; "mist": a lasting veil round its foot, 0–1; "aboveM": how far up the mountain over its lip it is seen coming down, 0; "straight": true: its face stays flat in a tight bend; "seed" }]
//   const F = new LedgeFalls(parent, list, { frameAt, heightAt, uTime, low })      F.group · F.tick(dt, camera) · F.dispose()
// Two draws a fall, only within 700 m. A lit material: it takes the light of whichever renderer draws it.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { chance, wave } from '../landscape/bedrock.js';

/** the water's way in a cut across the road: [toward the rock, height over the road, how steep 0–1, how far it is torn 0–1] from the top down        pure */
export function wayOf({ fromLat = 4, highM = 12, toLat = 3, downM = 24, edgeM = 3.9 }) {
  const P = [], drop = (l0, y0, l1, y1, n, torn0, torn1) => { for (let i = 1; i <= n; i++) { const t = i / n; P.push([l0 + (l1 - l0) * Math.sqrt(t), y0 + (y1 - y0) * t, 1, torn0 + (torn1 - torn0) * t]); } };
  P.push([fromLat + 3.4, highM + 4.2, .8, 0], [fromLat + 1.8, highM + 2.0, .8, .05], [fromLat + .5, highM + .35, .7, .1]); const clear = toLat < -edgeM;
  if (clear) { const t = highM / (highM + downM), l = fromLat + (toLat - fromLat) * Math.sqrt(t); drop(fromLat + .5, highM + .35, l, 0, 12, .1, .5); drop(l, 0, toLat - .6, -downM, 14, .5, 1); }
  else { drop(fromLat + .5, highM + .35, toLat, .10, 13, .1, .7); for (let l = toLat - .7; l > -edgeM; l -= .7) P.push([l, .10, 0, .5]); P.push([-edgeM - .3, -.35, .5, .5]); drop(-edgeM - .3, -.35, -edgeM - 1.2 - downM * .27, -downM, 14, .4, 1); }
  return P;
}

export class LedgeFalls {
  constructor(parent, list, { frameAt, heightAt, uTime = { value: 0 }, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Ledge falls'; parent.add(this.group); this.parts = [];
    const water = this.water = new THREE.MeshStandardMaterial({ color: '#e6eef0', roughness: .34, metalness: 0, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true }); water.customProgramCacheKey = () => 'ledge-falls-water';
    water.onBeforeCompile = (s) => {
      s.uniforms.uFallT = uTime; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aFall; attribute vec2 aHow; varying vec4 vFall; varying vec2 vHow;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvFall = aFall; vHow = aHow;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vFall; varying vec2 vHow; uniform float uFallT;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { /* vFall: across (m), run (m), steep, sheet + how far in from its edge; vHow: torn, how close it hangs */
          float sheet = floor(vFall.w), edge = fract(vFall.w), st = vFall.z, torn = vHow.x, u = vFall.x + (vn2(vec2(vFall.y / 7., sheet * 5.)) - .5) * .9 * torn, v = vFall.y - uFallT * 11.;      /* (one pace for the whole way: two would pull the threads apart where it lands) */
          float a = vn2(vec2(u * .8 + sheet * 13., v / 5.5)), b = vn2(vec2(u * 3.1 + sheet * 3., v / 1.9)), c = vn2(vec2(u * 11., v / .8)), thread = a * .46 + b * .34 + c * .20, close = mix(.30, .56, torn) - (vHow.y - .5) * .30 + sheet * .07;
          float side = smoothstep(0., mix(.26, .60, torn), edge + (a - .5) * .30 + (b - .5) * .16), fall = side * smoothstep(close, close + .26, thread);
          diffuseColor.rgb = mix(vec3(.50, .59, .60), vec3(.84, .885, .905), smoothstep(close + .05, close + .34, thread)); diffuseColor.a = fall * mix(.84, .50, min(1., sheet * .5)) * smoothstep(.55, 1., st) * smoothstep(0., 3.5, vFall.y); { vec3 gn = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); diffuseColor.a *= smoothstep(.03, .22, abs(dot(gn, normalize(vViewPosition)))); }   /* a sheet seen along its own edge would be a hard white line */ if (diffuseColor.a < .02) discard; }`);
    };
    const spray = this.spray = new THREE.MeshStandardMaterial({ color: '#eef4f6', roughness: 1, metalness: 0, transparent: true, depthWrite: false }); spray.customProgramCacheKey = () => 'ledge-falls-spray';
    spray.onBeforeCompile = (s) => {
      s.uniforms.uFallT = uTime; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aWay; attribute vec4 aPuff; attribute vec2 aPace; uniform float uFallT; varying vec4 vPuff; varying float vThick;')
        .replace(anchor('#include <begin_vertex>'), `#include <begin_vertex>
          { float t = fract(aPuff.z + uFallT * aPace.x), g = aPuff.w * mix(.45, 1.6, t); transformed += vec3(aWay.x * t, aWay.y * (1. - (1. - t) * (1. - t)), aWay.z * t); vec3 rt = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); transformed += (rt * aPuff.x + up * aPuff.y) * g; vPuff = vec4(aPuff.xy, t, aPuff.z);
            float near = length((viewMatrix * vec4(transformed, 1.)).xyz); vThick = aPace.y * smoothstep(0., .15, t) * smoothstep(1., .35, t) * smoothstep(4., 26., near); }`);
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec4 vPuff; varying float vThick; uniform float uFallT;\n${HASH_GLSL}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { float n = vn2(vPuff.xy * 1.6 + vPuff.w * 31. + uFallT * .12) * .6 + vn2(vPuff.xy * 3.7 + vPuff.w * 17.) * .4; diffuseColor.a = smoothstep(1., .1, length(vPuff.xy)) * vThick * smoothstep(.18, .8, n) * 1.5; if (diffuseColor.a < .004) discard; }`);
    };
    for (const q of list || []) {
      const sd = q.side === 'right' ? 1 : -1, seed = q.seed ?? Math.round(q.atM), W = q.wideM ?? 5, top = this._above(q, sd, frameAt, heightAt), way = [...top, ...wayOf(q).slice(top.length ? 2 : 0)], M = low ? 6 : 14, P = [], N = [], F = [], H = [], I = [], here = new THREE.Group(), f0 = frameAt(q.atM);
      const at = (u, l) => { if (q.straight) return [f0.x + f0.fx * u - f0.fz * sd * l, f0.z + f0.fz * u + f0.fx * sd * l, f0.y]; const f = frameAt(q.atM + u); return [f.x - f.fz * sd * l, f.z + f.fx * sd * l, f.y]; };
      const across = q.deepM ? (low ? [-.2] : [-.42, -.16, .12, .38]) : []; for (const sheet of [...(low ? [0] : [0, 1, 2]), ...across.map((_, i) => 3 + i)]) {
        const b0 = P.length / 3; let run = 0; way.forEach(([l, y, steep, torn], j) => {
          if (j) run += Math.hypot(l - way[j - 1][0], y - way[j - 1][1]); const half = W / 2 * (.72 + .5 * torn) * (1 + .12 * wave(run / 6, seed + sheet)) * (sheet === 2 ? 1.15 : 1);
          for (let i = 0; i <= M; i++) { const t = i / M * 2 - 1, X = sheet > 2, u = (X ? across[sheet - 3] * W * (.8 + .4 * torn) : t * half) + .5 * wave(run / 9, seed + 3) * torn, out = X ? steep * ((t * .5 + .5) * q.deepM * (.45 + .55 * torn) - .3) + .5 * wave(t * 3 + run / 5, seed + sheet) * torn : steep * ((sheet - 1) * .45 * (.3 + torn) + .5 * wave(u / 2.2 + sheet * 3, seed + 5) * torn), [x, z, y0] = at(u, l - out); P.push(x, y0 + y + (steep ? 0 : sheet * .03), z); N.push(-(-f0.fz * sd) * .8, .6, -(f0.fx * sd) * .8); let k = 0; while (k < 3 && way[j + k] && way[j + k][2] >= .3) k++; F.push(X ? t * q.deepM / 2 + sheet * 7 : u, run, steep, (X ? 1 : sheet) + (1 - Math.abs(t)) * .98 * (sheet ? k / 3 : 1));      // (the sheets that end where it lands thin out first)
          H.push(torn, q.thick ?? .6); }
        });
        for (let j = 1; j < way.length; j++) { if (sheet && way[j][2] < .3 || q.under && Math.abs(way[j][0]) < (q.edgeM ?? 3.9) + .5 && Math.abs(way[j][1]) < .8) continue; for (let i = 1; i <= M; i++) { const d = b0 + j * (M + 1) + i, e = d - M - 1; I.push(e - 1, d - 1, d, e - 1, d, e); } }
      }
      const g = new THREE.BufferGeometry(); for (const [k, v, n] of [['position', P, 3], ['normal', N, 3], ['aFall', F, 4], ['aHow', H, 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); g.setIndex(I); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, water); m.name = 'Ledge falls water'; m.renderOrder = 8; m.receiveShadow = true; here.add(m);
      const K = q.spray ?? 1, clear = (q.toLat ?? 3) < -(q.edgeM ?? 3.9), puffs = { p: [], n: [], a: [], b: [], i: [] }, foot = clear ? [q.toLat, -(q.downM ?? 24)] : [q.toLat ?? 3, .3];
      const puff = (n, u, l, y, size, rise, rate, thick, drift) => { for (let i = 0; i < (low ? Math.ceil(n / 2) : n); i++) { const b = puffs.p.length / 3, [x, z, y0] = at((chance(i, 1, seed) - .5) * u, l + (chance(i, 2, seed) - .5) * 1.6), ph = chance(i, 3, seed + n), sz = size * (.6 + .8 * chance(i, 4, seed)); for (const [a, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { puffs.p.push(x, y0 + y, z); puffs.n.push(f0.fz * sd * drift, rise, -f0.fx * sd * drift); puffs.a.push(a, v, ph, sz); puffs.b.push(rate * (.8 + .4 * chance(i, 5, seed)), thick); } puffs.i.push(b, b + 1, b + 2, b, b + 2, b + 3); } };
      if (K) { puff(Math.round(16 * K), W * 1.1, foot[0], foot[1], .9 + W * .11, 1.6 + W * .12, .5, .06, 1.6); puff(Math.round(8 * K), W * 1.4, foot[0] - .8, foot[1] + .6, 2.0 + W * .16, 2.6, .18, .05, 3.2); }
      if (q.mist) puff(Math.round(22 * q.mist), W * 2.2, (foot[0] - (q.edgeM ?? 3.9)) / 2, clear ? -6 : 0, 4.2, 4.5, .06, .032, 5);
      if (puffs.i.length) { const g2 = new THREE.BufferGeometry(); for (const [k, v, n] of [['position', puffs.p, 3], ['normal', puffs.p.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3], ['aWay', puffs.n, 3], ['aPuff', puffs.a, 4], ['aPace', puffs.b, 2]]) g2.setAttribute(k, new THREE.Float32BufferAttribute(v, n)); g2.setIndex(puffs.i); g2.computeBoundingSphere(); g2.boundingSphere.radius += 12; const s = new THREE.Mesh(g2, spray); s.name = 'Ledge falls spray'; s.renderOrder = 9; here.add(s); }
      for (const o of here.children) { o.userData.engS = 1; o.userData.bake = false; } this.group.add(here); this.parts.push([f0.x, f0.z, here]);
    }
  }
  /** its way down the mountain above the lip, on the land as it is, from the top */
  _above(q, sd, frameAt, heightAt) {
    if (!(q.aboveM > 0)) return []; const f = frameAt(q.atM), h = (l) => heightAt(f.x - f.fz * sd * l, f.z + f.fx * sd * l) - f.y, out = [], y0 = (q.highM ?? 12) + .9, l0 = (q.fromLat ?? 4) + .8; let l = l0;
    for (let y = y0; y < y0 + q.aboveM; y += 3) { while (l < 160 && h(l) < y) l += .8; if (l >= 160) break; out.push([Math.min(l - 1.6, l0 + .52 * (y - y0)) - .5 * wave(y / 9, 4), y, .95, .25 + .3 * (.5 + .5 * wave(y / 14, 7))]); } return out.reverse();
  }
  tick(dt, camera) { const c = camera?.position; if (c) for (const [x, z, g] of this.parts) g.visible = Math.hypot(x - c.x, z - c.z) < 700; }
  dispose() { for (const [, , g] of this.parts) for (const m of g.children) m.geometry.dispose(); this.water.dispose(); this.spray.dispose(); this.group.removeFromParent(); }
}
