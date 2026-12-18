// Toolbox: the great suspension bridges of a strait, carried by the route's own road. [japan, 16 Dec 2026] First built for the
// Shimanami Kaidō: the Hakata–Ōshima Bridge and the three Kurushima Kaikyō bridges end to end over the Inland Sea.
//
//   "bridges": [{ fromM, toM, name, style: "strait", halfM, towers: [{ atM, topM }], anchors: [atM, …], sagM, hangerM,
//                 paint: { steel, deck, cable, concrete } }]
//
// Distances along the route; topM: the tower's top over the sea. The main cable runs anchor → saddle → (sag) → saddle → anchor for each
// pair of towers; anchors.length = towers.length / 2 + 1 (neighbours share one, as at Kurushima). The deck is a shallow box girder
// wider than our road, with walkways and open rails. Instanced boxes, one set of draws a bridge (culled on its own).
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { anchor } from '../core/shader-patch.js';
import { decorateSceneryMaterial } from '../materials/surfaces.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);

export class StraitBridges {
  constructor(parent, landscape, uniforms) {
    this.group = new THREE.Group(); this.group.name = 'Strait bridges'; parent.add(this.group);
    this.L = landscape; this.unit = new THREE.BoxGeometry(1, 1, 1); this.round = new THREE.CylinderGeometry(.5, .5, 1, 9, 1, true).rotateX(Math.PI / 2); this.materials = []; this.uniforms = uniforms; this.triangles = 0;
    for (const b of landscape.bridges) if (b.style === 'strait') this._bridge(b);
  }

  _beam(list, a, b, w, h, right = null) {
    const d = b.clone().sub(a), len = d.length(); if (len < .01) return;
    const z = d.multiplyScalar(1 / len), x = right ? right.clone().projectOnPlane(z) : V(-z.z, 0, z.x);
    if (x.lengthSq() < 1e-4) x.set(1, 0, 0); x.normalize();
    const m = new THREE.Matrix4().makeBasis(x, V(0, 0, 0).crossVectors(z, x).normalize(), z);
    m.scale(V(w, h, len)); m.setPosition(a.clone().add(b).multiplyScalar(.5)); list.push(m);
  }

  _bridge(b) {
    const P = (s) => this.L.frameAt(s), half = b.halfM || 8, G = half + 1.1, C = { steel: '#b4c3c0', deck: '#8b979a', cable: '#e2e4dc', concrete: '#a9a496', ...(b.paint || {}) }   /* (paint: a scene's own; its older `colors` were one near-white for all) */;
    const at = (s, side, y) => { const p = P(s); return V(p.x - p.fz * side, y ?? p.y, p.z + p.fx * side); };
    const right = (s) => { const p = P(s); return V(-p.fz, 0, p.fx); };
    const steel = [], deck = [], cable = [], stone = [];
    // the deck: 12 m pieces of a shallow box girder; walkway, outer girder, open rail
    const step = 12;
    for (let s = b.fromM - 4; s < b.toM + 4; s += step) {
      const e = Math.min(b.toM + 4, s + step), r = right((s + e) / 2), q = (sd, dy, ext = .15) => { const a = at(s, sd), c = at(e, sd), d = c.clone().sub(a).normalize(); a.y += dy; c.y += dy; return [a.addScaledVector(d, -ext), c.addScaledVector(d, ext)]; };
      this._beam(deck, ...q(0, -1.0), half * 2, 1.5, r); this._beam(deck, ...q(0, -2.2), half * 1.35, 1.2, r);
      for (const sd of [-1, 1]) {
        this._beam(steel, ...q(sd * G, -.75), .7, 1.9, r); this._beam(steel, ...q(sd * (half - .5), .62), .08, .1, r); this._beam(steel, ...q(sd * (half - .5), 1.16), .12, .1, r);
        for (let k = 0; k < 4; k++) { const p = at(Math.min(b.toM + 4, s + k * 3), sd * (half - .5)); this._beam(steel, V(p.x, p.y - .3, p.z), V(p.x, p.y + 1.2, p.z), .09, .09); }
      }
    }
    const T = b.towers, A = b.anchors, floor = (s, sd) => { const p = at(s, sd); return Math.max(-9, this.L.baseHeight(p.x, p.z)) - 3; };
    // the towers: two legs leaning in a little, a pier in the water, portal beams and the crossed bracing above the deck
    for (const t of T) {
      const y0 = P(t.atM).y, r = right(t.atM), f = P(t.atM), gx = G + 1.4, inset = 1.1, X = (y) => gx - inset * Math.max(0, (y - y0) / (t.topM - y0));
      const foot = Math.min(floor(t.atM, gx), floor(t.atM, -gx)), pier = Math.max(foot + 4, 6);
      this._beam(stone, at(t.atM, -gx - 5, (foot + pier) / 2), at(t.atM, gx + 5, (foot + pier) / 2), 13, pier - foot, V(f.fx, 0, f.fz));
      const leg = (sd, ya, yb) => this._beam(steel, at(t.atM, sd * X(ya), ya), at(t.atM, sd * X(yb), yb), 4.4, 3.1, V(f.fx, 0, f.fz));
      for (const sd of [-1, 1]) { leg(sd, pier, y0); leg(sd, y0, t.topM); }
      const H = t.topM - y0, beams = [y0 - 6, y0 + H * .3, y0 + H * .62, t.topM - 2.2];
      beams.forEach((y, k) => this._beam(steel, at(t.atM, -X(y), y), at(t.atM, X(y), y), 3.2, k === 3 ? 4 : 3.4, V(f.fx, 0, f.fz)));
      for (const sd of [-1, 1]) for (const [ya, yb] of [[beams[1], beams[2]], [beams[2], beams[3]]]) this._beam(steel, at(t.atM, sd * X(ya), ya), at(t.atM, -sd * X(yb), yb), 1.5, 1.5, r.clone().cross(V(0, 1, 0)));
    }
    // the anchorages: concrete blocks under the deck's end (or out in the strait, two bridges on one)
    for (const s of A) { const p = P(s), y = p.y - 3, g = Math.min(floor(s, 0), floor(s, half), floor(s, -half)); if (y - g > 1) this._beam(stone, at(s - 17, 0, (y + g) / 2), at(s + 17, 0, (y + g) / 2), (half + 4) * 2, y - g, right(s)); for (const sd of [-1, 1]) this._beam(stone, at(s - 6, sd * (G + .6), p.y - 1), at(s + 6, sd * (G + .6), p.y - 1), 2.4, 5, right(s)); }
    // the cables and their hangers
    const every = b.hangerM || 14, curve = [];
    for (let k = 0; k < T.length; k += 2) {
      const a0 = A[k / 2], a1 = A[k / 2 + 1], t0 = T[k], t1 = T[k + 1], low = P((t0.atM + t1.atM) / 2).y + 3.2;
      const main = (s) => { const u = (s - t0.atM) / (t1.atM - t0.atM); return t0.topM + (t1.topM - t0.topM) * u - 4 * u * (1 - u) * ((t0.topM + t1.topM) / 2 - low); };
      const side = (s, t, a) => { const u = (s - t.atM) / (a - t.atM), ya = P(a).y + 1.5; return t.topM + (ya - t.topM) * u - (t.topM - ya) * .14 * 4 * u * (1 - u) * .5; };
      curve.push([a0, t0.atM, (s) => side(s, t0, a0)], [t0.atM, t1.atM, main], [t1.atM, a1, (s) => side(s, t1, a1)]);
    }
    for (const [s0, s1, y] of curve) {
      const n = Math.max(6, Math.round((s1 - s0) / 22));
      for (const sd of [-1, 1]) {
        for (let k = 0; k < n; k++) { const a = s0 + (s1 - s0) * k / n, c = s0 + (s1 - s0) * (k + 1) / n; this._beam(cable, at(a, sd * G, y(a)), at(c, sd * G, y(c)), .72, .72, right(a)); }
        for (let s = s0 + every; s < s1 - every * .6; s += every) { const p = P(s).y - .2, t = y(s); if (t - p > .4) { const r2 = right(s); this._beam(steel, at(s - .45, sd * G, y(s - .45)), at(s + .45, sd * G, y(s + .45)), .92, .92, r2); this._beam(steel, at(s, sd * G, p), at(s, sd * G, p + .9), .5, .42, r2); } if (t - p > 1) this._beam(cable, at(s, sd * G, p), at(s, sd * G, t), .16, .16, right(s)); }
      }
    }
    // [route polish 4, 17 Dec — the owner: "cables and supports need better colour and texture"] steel in painted plates: seams every 4 m along a member and
    // at its edges, the run of the weather under them, each plate its own shade; round cables with a band at each hanger
    const plates = (m, every) => { const prev = m.onBeforeCompile, key = m.customProgramCacheKey?.() || ''; m.onBeforeCompile = (sh, r) => { prev?.call(m, sh, r);
      sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec3 vPl; flat varying vec3 vPs;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\n vPs = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz)); vPl = position * vPs;');
      sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${HASH_GLSL}\nvarying vec3 vPl; flat varying vec3 vPs;`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
        { float e = ${every.toFixed(1)}, z = vPl.z + vPs.z * .5, w = fwidth(z); float q = abs(fract(z / e + .5) - .5) * e; float k = 1. - smoothstep(.3, 1.2, w);
          float seam = (1. - smoothstep(.02, .05 + w, q)) * k; float plate = hw21(vec2(floor(z / e + .5), vPs.z * 3.1));
          vec2 ed = vec2(vPs.x * .5 - abs(vPl.x), vPs.y * .5 - abs(vPl.y)); float m2 = min(ed.x > .004 ? ed.x : 9., ed.y > .004 ? ed.y : 9.); float edge = vPs.x > .6 && vPs.y > .6 ? (1. - smoothstep(.1, .16 + w, m2)) * k : 0.;
          float run = smoothstep(.0, 1.4, q) ; diffuseColor.rgb *= (1. - .34 * seam) * (1. - .12 * edge) * (.93 + .1 * plate) * (.9 + .1 * run); }`); };
      m.customProgramCacheKey = () => `${key}|plates-${every}`; return m; };
    const mat = (color, kind) => { const m = decorateSceneryMaterial(new THREE.MeshStandardMaterial({ color, roughness: .82 }), kind, this.uniforms); this.materials.push(m); return m; };
    const g = new THREE.Group(); g.name = b.name || 'Strait bridge'; this.group.add(g);
    for (const [list, color, kind, name, cast] of [[steel, C.steel, 'concrete', 'towers and rails', true], [deck, C.deck, 'concrete', 'deck', true], [cable, C.cable, 'concrete', 'cables', false], [stone, C.concrete, 'concrete', 'anchorages', true]]) {
      if (!list.length) continue;
      const mesh = new THREE.InstancedMesh(list === cable ? this.round : this.unit, plates(mat(color, kind), list === cable ? 22 : list === deck ? 6 : list === stone ? 5 : 4), list.length); list.forEach((m, i) => mesh.setMatrixAt(i, m));
      mesh.name = `${g.name}: ${name}`; mesh.castShadow = cast; mesh.receiveShadow = true; mesh.computeBoundingSphere(); g.add(mesh); this.triangles += list.length * 12;
    }
  }

  dispose() { this.group.removeFromParent(); this.group.traverse((o) => o.isInstancedMesh && o.dispose()); this.unit.dispose(); this.round.dispose(); this.materials.forEach((m) => m.dispose()); }
}
