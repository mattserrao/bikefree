// Falling water in front of a rock model: a sheet that leaves the lip in one piece and frays on its way down, thin strands beside it, white water at its foot, slow spray. For either renderer. [jokulsarlon treatment, 25 Dec 2026]
//
//   scene "veilFalls": [{ "at": [lat, lon], "bearing": the compass way its face looks, "y": metres added to the ground (0), "scale": 1,
//     "sheets": [[across: metres right of the middle as you look at it, height of the lip, half its width at the lip, at the foot, how far the lip stands out, the foot], …], "spray": 1 (0 none), "poolM": radius of the white water, 5, "tone": [r, g, b] on the first: how bright all of them are, [1, 1, 1] }]
//   const F = new VeilFalls(parent, list, { toLocal, heightAt, uTime, low })      F.tick() · F.dispose()
// The rock is a placed model (models/island/land.json is_svartifoss, for one) at the same spot. Two draws for all falls of a scene.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

/** One sheet's rows from the lip down: [across, height, half width, out] where t is 0–1; water leaves level and falls ever steeper        pure */
export function sheetAt([x, top, w0, w1, o0, o1], t) { const h = top * (1 - t); return [x, h, w0 + (w1 - w0) * t ** .7, o0 + (o1 - o0) * Math.sqrt(t)]; }

const HEAD = `#include <common>\n#include <logdepthbuf_pars_vertex>\n#include <fog_pars_vertex>\n`, TAIL = `\n#include <logdepthbuf_vertex>\n#include <fog_vertex>\n`;
const FRAG = `#include <common>\n#include <logdepthbuf_pars_fragment>\n#include <fog_pars_fragment>\nuniform float uTime; uniform vec3 uTone; varying vec4 vF; varying vec2 vQ;\n${HASH_GLSL}\n`, END = `\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n#include <fog_fragment>\n`;

export class VeilFalls {
  constructor(parent, list, { toLocal, heightAt, uTime = { value: 0 }, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Veil falls'; parent.add(this.group); const A = { p: [], f: [], i: [] }, B = { p: [], f: [], q: [], i: [] }; let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (const s of list) {
      const o = toLocal(...s.at), a = s.bearing * Math.PI / 180, fx = Math.sin(a), fz = -Math.cos(a), k = s.scale || 1, y0 = heightAt(o.x + fx * 9 * k, o.z + fz * 9 * k) + (s.y || 0), at = (u, h, out) => [o.x + (fz * u + fx * out) * k, y0 + h * k, o.z + (-fx * u + fz * out) * k];
      for (const [n, q] of s.sheets.entries()) {
        const N = low ? 4 : 9, T = low ? 8 : 18, b = A.p.length / 3; for (let j = 0; j <= T; j++) { const t = j / T, [x, h, w, out] = sheetAt(q, t); for (let i = 0; i <= N; i++) { const u = i / N; A.p.push(...at(x + (u - .5) * 2 * w, h - (j === T ? .5 : 0), out + .5 * Math.sin(u * 3.14))); A.f.push(u, q[1] - h, (u - .5) * 2 * q[2] + n * 31, q[1]); if (i && j) { const c = b + j * (N + 1) + i; A.i.push(c - N - 2, c - 1, c - N - 1, c - N - 1, c - 1, c); } } }
        if (s.spray === 0) continue; for (let j = 0, m = Math.round((low ? 5 : 16) * (s.spray ?? 1) * Math.min(1, q[2] / 2)); j < m; j++) { const c = B.p.length / 3, p = at(q[0] + (rnd() - .5) * q[3] * 3, .4, q[5] + rnd() * 3), f = [rnd(), .07 + .06 * rnd(), q[1] * .12 * (.6 + .8 * rnd()) * k, q[1] * .22 * k]; for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { B.p.push(...p); B.q.push(u, v); B.f.push(...f); } B.i.push(c, c + 1, c + 2, c, c + 2, c + 3); }
      }
    }
    const geo = (o) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(o.p, 3)); g.setAttribute('aF', new THREE.Float32BufferAttribute(o.f, 4)); if (o.q) g.setAttribute('aQ', new THREE.Float32BufferAttribute(o.q, 2)); g.setIndex(o.i); g.computeBoundingSphere(); g.boundingSphere.radius += 8; return g; };
    const mat = (vertexShader, fragmentShader) => { const m = new THREE.ShaderMaterial({ vertexShader, fragmentShader, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime, uTone: { value: new THREE.Color(...(list[0]?.tone || [1, 1, 1])) } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true }); return m; };
    this.water = mat(`${HEAD}attribute vec4 aF; varying vec4 vF; varying vec2 vQ;\nvoid main() { vF = aF; vQ = vec2(0.); vec4 mvPosition = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mvPosition;${TAIL}}`,
      `${FRAG}void main() {\n#include <logdepthbuf_fragment>\nfloat t = vF.y / vF.w, fall = 5.2 * sqrt(max(vF.y, 0.) + .15) - uTime * 6.5, w = vF.z, sway = vn2(vec2(w * .3, fall * .10)) * 1.2, cord = vn2(vec2(w * 2.3 + sway, fall * .16)), fine = vn2(vec2(w * 8., fall * .7)), gust = vn2(vec2(w * .5, fall * .22 + 9.));
        float edge = smoothstep(0., .05 + .20 * t, vF.x + (fine - .5) * .16 * t) * smoothstep(1., .95 - .20 * t, vF.x + (cord - .5) * .16 * t); float a = edge * clamp(1.15 - .62 * t + (cord - .55) * (.5 + 1.1 * t) + (fine - .5) * .35 + (gust - .5) * .7 * t, 0., .97); a = mix(a, max(a, edge * .7), smoothstep(.93, 1., t));
        vec3 col = mix(vec3(.46, .56, .61), vec3(.90, .94, .97), clamp(cord * .8 + fine * .35 + .12 * t, 0., 1.)); gl_FragColor = vec4(col * uTone, a);${END}}`);
    this.mist = mat(`${HEAD}attribute vec4 aF; attribute vec2 aQ; uniform float uTime; varying vec4 vF; varying vec2 vQ;\nvoid main() { float t = fract(aF.x + uTime * aF.y); vQ = aQ; vF = vec4(t, aF.x, 0., 0.); vec3 p = position; p.y += aF.w * t; p.x += aF.w * .5 * t * t; vec4 mvPosition = modelViewMatrix * vec4(p, 1.); mvPosition.xy += aQ * aF.z * mix(.5, 1.7, t); gl_Position = projectionMatrix * mvPosition;${TAIL}}`,
      `${FRAG}void main() {\n#include <logdepthbuf_fragment>\nfloat n = vn2(vQ * 2.4 + vF.y * 40.) * .6 + vn2(vQ * 5. + vF.y * 70. - uTime * .3) * .4, a = smoothstep(1., .1, length(vQ)) * smoothstep(0., .15, vF.x) * smoothstep(1., .3, vF.x) * (.12 + .7 * n) * .30; gl_FragColor = vec4(vec3(.80, .86, .90) * uTone, a);${END}}`);
    const W = new THREE.Mesh(geo(A), this.water); W.name = 'Engine veil water'; W.renderOrder = 3; this.group.add(W); if (B.i.length) { const M = new THREE.Mesh(geo(B), this.mist); M.name = 'Engine veil spray'; M.renderOrder = 4; this.group.add(M); }
  }
  tick() {}
  dispose() { this.group.traverse((o) => o.geometry?.dispose()); this.water.dispose(); this.mist.dispose(); this.group.removeFromParent(); }
}
