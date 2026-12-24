// A river on the floor of a canyon, seen from high above and from a bridge: brown water between pale bars, white where it runs over stones. [chicamocha treatment, 24 Dec 2026]
//
//   scene "gorgeRiver": [{ "path": [[lat, lon], …] downstream, "widthM": 58, "color": the deep water, "shallow": towards its banks, "bar": the gravel at the edge, "foam": 0–1 how much white water, .5, "depthM": how high the water stands over its bed, 2.4, "stepM": the length of its pieces, 18 }]
//   const R = new GorgeRiver(parent, list, { heightAt, toLocal, uTime, low })      R.group · R.laid (what the engine keeps its land under) · R.dispose()
// The bed is cut in the ground beforehand (citylib/grid_edit.py; tools/chicamocha/ground.py for one). One draw for all of them. (scene "streams" makes creeks beside a road; this is for water a kilometre off, which the coarser land there would cover.)
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

/** The water's height along the river: over its bed, never rising downstream, even        pure */
export function levels(bed, depth = 2.4, reach = 6) {
  const y = bed.map((h) => h + depth); for (let i = 1; i < y.length; i++) y[i] = Math.min(y[i], y[i - 1]);
  return y.map((_, i) => { let s = 0, n = 0; for (let k = Math.max(0, i - reach); k <= Math.min(y.length - 1, i + reach); k++) { s += y[k]; n++; } return s / n; });
}
/** A line's points every `step` metres        pure */
export function evenly(P, step) {
  const out = [{ ...P[0] }]; let left = step;
  for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], L = Math.hypot(b.x - a.x, b.z - a.z); let d = left; while (d <= L) { out.push({ x: a.x + (b.x - a.x) * d / L, z: a.z + (b.z - a.z) * d / L }); d += step; } left = d - L; }
  return out;
}

export class GorgeRiver {
  constructor(parent, list, { heightAt, toLocal, uTime = { value: 0 }, low = false }) {
    const pos = [], col = [], flow = [], idx = [], N = low ? 4 : 8, c = new THREE.Color();
    for (const q of list) {
      const step = (q.stepM || 18) * (low ? 2 : 1), P = evenly(q.path.map(([a, o]) => toLocal(a, o)), step), half = (q.widthM || 50) / 2, deep = new THREE.Color(q.color || '#6e5438'), pale = new THREE.Color(q.shallow || '#94754f'), bar = new THREE.Color(q.bar || '#c3a27c'), foam = q.foam ?? .5;
      const dir = P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z) || 1; return [(b.x - a.x) / l, (b.z - a.z) / l]; });
      const Y = levels(P.map((p, i) => Math.min(...[-.45, 0, .45].map((k) => heightAt(p.x - dir[i][1] * half * k, p.z + dir[i][0] * half * k)))), q.depthM ?? 2.4), o = pos.length / 3;
      P.forEach((p, i) => {
        const w = half * (1 + .16 * Math.sin(i * .21) + .10 * Math.sin(i * .083 + 2)), fast = Math.max(0, Math.sin(i * .137 + 1) * .6 + Math.sin(i * .049) * .6 - .35) * foam;
        for (let k = 0; k <= N; k++) { const t = k / N * 2 - 1, a = Math.abs(t); pos.push(p.x - dir[i][1] * w * t, Y[i] - (a > .98 ? .5 : 0), p.z + dir[i][0] * w * t); c.copy(deep).lerp(pale, a * a * .8).lerp(bar, a > .98 ? .85 : 0); col.push(c.r, c.g, c.b); flow.push(t, i * step, fast * (1 - a * .5)); }
        if (i) for (let k = 0; k < N; k++) { const b = o + i * (N + 1) + k, d = b - N - 1; idx.push(d, d + 1, b, d + 1, b + 1, b); }
      });
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('aFlow', new THREE.Float32BufferAttribute(flow, 3)); g.setIndex(idx); g.computeVertexNormals();
    if (g.attributes.normal.getY(0) < 0) { for (let i = 0; i < idx.length; i += 3) [idx[i], idx[i + 1]] = [idx[i + 1], idx[i]]; g.setIndex(idx); g.computeVertexNormals(); }
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: 0 }); m.customProgramCacheKey = () => 'gorge-river';
    m.onBeforeCompile = (s) => {
      s.uniforms.uRiverT = uTime;
      s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aFlow; varying vec3 vFlow;')      // (far off the land is drawn in wide cells: there the water stands a little higher over it)
        .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvFlow = aFlow; transformed.y += 7. * smoothstep(1300., 3000., distance((modelMatrix * vec4(position, 1.)).xyz, cameraPosition));');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vFlow; uniform float uRiverT;\n${HASH_GLSL}`)
        .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
          { vec2 q = vec2(vFlow.x * 7., vFlow.y / 11. - uRiverT * .16); float a = vn2(q), b = vn2(q * vec2(2.7, 2.1) + 7.), px = fwidth(q.y), near = smoothstep(1.2, .3, px);
            diffuseColor.rgb *= mix(1., .82 + .36 * (a * .6 + b * .4), near);
            float white = smoothstep(.62 - .22 * vFlow.z, .74 - .18 * vFlow.z, a * .55 + b * .45 + vFlow.z * .12) * smoothstep(.02, .20, vFlow.z); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.70, .64, .55), white * .8 * near + vFlow.z * .22 * (1. - near)); }`);
    };
    this.group = new THREE.Group(); this.group.name = 'Gorge river'; this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Gorge river water'; this.mesh.receiveShadow = true; this.mesh.castShadow = false; this.mesh.userData.engS = 1;
    this.group.add(this.mesh); this.laid = [this.mesh]; parent.add(this.group);
  }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.group.removeFromParent(); }
}
