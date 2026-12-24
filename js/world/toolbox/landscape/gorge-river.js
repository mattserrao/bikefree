// A river on the floor of a canyon, seen from high above and from a bridge: brown water between pale bars, white where it runs over stones. [chicamocha treatment, 24 Dec 2026]
//
//   scene "gorgeRiver": [{ "path": [[lat, lon], …] downstream, "widthM": 58, "color": the deep water, "shallow": towards its banks, "bar": the gravel at the edge, "foam": 0–1 how much white water, .5, "depthM": how high the water stands over its bed, 2.4, "stepM": the length of its pieces, 18, "rafts": [{ "at": [lat, lon], "runM": how much of the river it drifts along there, 500, "mps": 2.2, "color", "scale": 1 }] }]
//   const R = new GorgeRiver(parent, list, { heightAt, toLocal, uTime, low })      R.group · R.laid (what the engine keeps its land under) · R.tick(dt): the rafts · R.dispose()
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

/** A rubber raft with five people in helmets, 5 m long: corners, normals and colours, about 400 triangles. */
function raft(tint) {
  const P = [], N = [], C = [], v = new THREE.Vector3(), c = new THREE.Color(), put = (g, col, x, y, z, sx = 1, sy = 1, sz = 1) => { const q = g.index ? g.toNonIndexed() : g; q.scale(sx, sy, sz); q.translate(x, y, z); q.computeVertexNormals(); const p = q.attributes.position, n = q.attributes.normal; c.set(col); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); P.push(v.x, v.y, v.z); N.push(n.getX(i), n.getY(i), n.getZ(i)); C.push(c.r, c.g, c.b); } q.dispose(); };
  const ring = new THREE.TorusGeometry(1, .26, 6, 16); ring.rotateX(Math.PI / 2); put(ring, tint, 0, .3, 0, 1.15, 1.25, 2.4); put(new THREE.BoxGeometry(1.9, .08, 4), '#3a3f45', 0, .22, 0);
  [[-.6, -1.2, '#d8b52c'], [.6, -1, '#2f7fa8'], [-.6, .2, '#c8452e'], [.6, .4, '#d8b52c'], [0, 1.6, '#2f7fa8']].forEach(([x, z, h]) => { put(new THREE.CylinderGeometry(.2, .26, .62, 6), '#c8452e', x, .72, z); put(new THREE.SphereGeometry(.17, 7, 5), h, x, 1.2, z); if (x) put(new THREE.BoxGeometry(.05, .05, 1.5), '#e8dcc0', x * 1.9, .62, z + .2); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return g;
}

export class GorgeRiver {
  constructor(parent, list, { heightAt, toLocal, uTime = { value: 0 }, low = false }) {
    this.rafts = []; const drift = []; const pos = [], col = [], flow = [], idx = [], N = low ? 4 : 8, c = new THREE.Color();
    for (const q of list) {
      const step = (q.stepM || 18) * (low ? 2 : 1), P = evenly(q.path.map(([a, o]) => toLocal(a, o)), step), half = (q.widthM || 50) / 2, deep = new THREE.Color(q.color || '#6e5438'), pale = new THREE.Color(q.shallow || '#94754f'), bar = new THREE.Color(q.bar || '#c3a27c'), foam = q.foam ?? .5;
      const dir = P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z) || 1; return [(b.x - a.x) / l, (b.z - a.z) / l]; });
      const Y = levels(P.map((p, i) => Math.min(...[-.45, 0, .45].map((k) => heightAt(p.x - dir[i][1] * half * k, p.z + dir[i][0] * half * k)))), q.depthM ?? 2.4), o = pos.length / 3;
      for (const k of q.rafts || []) { const a = toLocal(...k.at); let at = 0, d = 1e9; P.forEach((p, i) => { const e = Math.hypot(p.x - a.x, p.z - a.z); if (e < d) { d = e; at = i; } }); const n = Math.round((k.runM || 500) / step / 2), i0 = Math.max(0, at - n), i1 = Math.min(P.length - 1, at + n); drift.push({ P: P.slice(i0, i1 + 1).map((p, i) => ({ ...p, y: Y[i0 + i] })), step, mps: k.mps || 2.2, u: (i1 - i0) * .5, color: k.color || '#e2702a', scale: k.scale || 1 }); }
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
    for (const d of drift) { const b = new THREE.Mesh(raft(d.color), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7 })); b.name = 'Gorge river raft'; b.scale.setScalar(d.scale); b.castShadow = false; b.userData.engS = 1; this.group.add(b); this.rafts.push({ ...d, mesh: b, t: 0 }); } this.tick(0);
  }
  /** The rafts drift down their stretch, turning a little, and start again at its head. */
  tick(dt) {
    for (const r of this.rafts) { const n = r.P.length - 1; r.t += dt; r.u += dt * r.mps / r.step; if (r.u >= n) r.u = 0; const i = Math.min(n - 1, Math.floor(r.u)), f = r.u - i, a = r.P[i], b = r.P[i + 1], m = r.mesh; m.position.set(a.x + (b.x - a.x) * f, a.y + (b.y - a.y) * f + .05 * Math.sin(r.t * 1.3), a.z + (b.z - a.z) * f); m.rotation.set(.03 * Math.sin(r.t * 1.1), Math.atan2(b.x - a.x, b.z - a.z) + .22 * Math.sin(r.t * .23), .04 * Math.sin(r.t * .9)); }
  }
  dispose() { for (const r of this.rafts) { r.mesh.geometry.dispose(); r.mesh.material.dispose(); } this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.group.removeFromParent(); }
}
