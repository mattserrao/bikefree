// Toolbox: arch bridges, built for every gorge on a real-terrain scene's road. First built for Big Sur:
//
// Procedural concrete bridges for the real-coast landform (Big Sur): every span the road takes over
// a real gorge gets a deck with parapets; the deep ones (Bixby Creek, Rocky Creek, Garrapata) get the
// open-spandrel arch of the 1930s Highway 1 bridges — twin ribs, spandrel columns, and tall piers that
// reach the real ground. Built from instanced boxes so the whole set is a handful of draw calls.
import * as THREE from '../../../../vendor/three.js';
import { decorateSceneryMaterial } from '../materials/surfaces.js';
import { ROAD_WIDTH } from '../core/road-frame.js';
import { girderParts } from './box-girder.js';

const DECK_HALF = ROAD_WIDTH / 2 + 1.7;   // road + walkway
const RIB = 3.0;                           // ribs either side of the centre line

export class ArchBridges {
  constructor(parent, landscape, uniforms) {
    this.group = new THREE.Group(); this.group.name = 'Highway 1 bridges'; parent.add(this.group);
    this.L = landscape;
    this.boxes = [];       // [matrix] concrete
    this.rails = [];       // [matrix] parapet
    for (const b of landscape.bridges) if (!b.girder && (!b.style || b.style === 'quay' || b.style === 'haunch')) this._bridge(b);   // ([greece] 'quay': the slab alone, deep, with no parapets or piers) styled ones (the Triple Arches) are built elsewhere
    const unit = new THREE.BoxGeometry(1, 1, 1);
    this.geometry = unit;
    // a scene can dress them in its own stone (Glacier: rubble masonry)
    const colors = landscape.bridgeColors || {};
    this.concrete = decorateSceneryMaterial(new THREE.MeshStandardMaterial({ color: colors.structure || '#d6d0c1', roughness: .93 }), 'concrete', uniforms);
    this.railMaterial = decorateSceneryMaterial(new THREE.MeshStandardMaterial({ color: colors.rail || '#e3ddce', roughness: .9 }), 'concrete', uniforms);
    for (const [list, material, name] of [[this.boxes, this.concrete, 'Bridge structure'], [this.rails, this.railMaterial, 'Bridge parapets']]) {
      const mesh = new THREE.InstancedMesh(unit, material, list.length);
      list.forEach((m, i) => mesh.setMatrixAt(i, m));
      mesh.instanceMatrix.needsUpdate = true; mesh.castShadow = mesh.receiveShadow = true; mesh.name = name;
      mesh.computeBoundingSphere(); this.group.add(mesh);
    }
    // [atlantic treatment] a bridge with a "girder": cast in one curve (structures/box-girder.js)
    for (const b of landscape.bridges) if (b.girder) { const q = girderParts(b, { frameAt: (m) => this.L.frameAt(m), ground: (x, z) => this.L.baseHeight(x, z) }); for (const [g, m, name] of [[q.deck, b.girder.color ? this._tinted(b.girder.color) : this.concrete, 'Bridge structure cast'], [q.rails, this.railMaterial, 'Bridge parapets steel']]) { const mesh = new THREE.Mesh(g, m); mesh.castShadow = mesh.receiveShadow = true; mesh.name = name; this.group.add(mesh); } }
  }

  /** [linncove] girder.color: this bridge's own concrete, when it should not shine beside its bigger sister */
  _tinted(c) { const T = this.tints ||= new Map(); if (!T.has(c)) { const m = this.concrete.clone(); m.onBeforeCompile = this.concrete.onBeforeCompile; m.customProgramCacheKey = this.concrete.customProgramCacheKey; m.color.set(c); T.set(c, m); } return T.get(c); }

  // A box from a to b (centre line), w wide (across), h tall (perpendicular), in the vertical plane of `right`.
  _beam(list, a, b, w, h, right = null) {
    const d = new THREE.Vector3().subVectors(b, a), len = d.length();
    if (len < .01) return;
    const z = d.clone().normalize();
    const x = right ? right.clone().projectOnPlane(z).normalize() : new THREE.Vector3(-z.z, 0, z.x).normalize();
    if (x.lengthSq() < .5) x.set(1, 0, 0);
    const y = new THREE.Vector3().crossVectors(z, x).normalize();
    const m = new THREE.Matrix4().makeBasis(x, y, z);
    m.scale(new THREE.Vector3(w, h, len));
    m.setPosition(a.clone().add(b).multiplyScalar(.5));
    list.push(m);
  }

  _column(list, x, z, top, bottom, w, d, forward) {
    if (top - bottom < .3) return;
    const right = new THREE.Vector3(-forward.z, 0, forward.x);
    const m = new THREE.Matrix4().makeBasis(right, new THREE.Vector3(0, 1, 0), forward);
    m.scale(new THREE.Vector3(w, top - bottom, d));
    m.setPosition(x, (top + bottom) / 2, z);
    list.push(m);
  }

  _bridge(b) {
    const L = this.L, P = (s) => L.frameAt(s);
    const ground = (x, z) => L.baseHeight(x, z);
    // deck and parapets, in 4 m pieces that follow the road's curve and grade
    const step = 4;
    // [hh dam] on a curve two straight pieces meet at the centre line and leave a wedge open on the outside edge (the
    // road's edge over the river — QC road-floating): each piece runs on past its ends by the deck's half width × the
    // turn to its neighbour, and every other one sits 2 cm lower so the overlaps don't flicker
    const dirOf = (s0, s1) => { const p0 = P(s0), p1 = P(s1); return Math.atan2(p1.z - p0.z, p1.x - p0.x); };
    const turn = (x, y) => Math.abs(Math.atan2(Math.sin(x - y), Math.cos(x - y)));
    // ([hh dam] the deck runs ON metres onto each bank: the gorge can start a few metres before the span's mapped end
    //  — QC road-floating found Big Sur's road edges 4–7 m over the drop just before three decks began)
    const ON = 6, d0 = b.fromM - ON, d1 = b.toM + ON;
    for (let s = d0, k = 0; s < d1 - .01; s += step, k++) {
      const e = Math.min(d1, s + step), p = P(s), q = P(e);
      const f = new THREE.Vector3(p.fx, 0, p.fz), r = new THREE.Vector3(-p.fz, 0, p.fx);
      const sk = .75 + (b.sinkM || 0), a = new THREE.Vector3(p.x, p.y - sk, p.z), c = new THREE.Vector3(q.x, q.y - sk, q.z);      // ([trollstigen treatment] sinkM: the deck lies so much lower, where a steep bend tipped its corners up through the road)
      const here = dirOf(s, e), before = s > d0 ? dirOf(Math.max(d0, s - step), s) : here, after = e < d1 ? dirOf(e, Math.min(d1, e + step)) : here;
      const ext = (t) => Math.min(2.5, DECK_HALF * Math.tan(Math.min(.6, t)));
      const d = c.clone().sub(a).normalize(), lo = k % 2 ? .02 : 0;
      this._beam(this.boxes, a.clone().addScaledVector(d, -ext(turn(here, before))).setY(a.y - lo / 2), c.clone().addScaledVector(d, .05 + ext(turn(here, after))).setY(c.y - lo / 2), (DECK_HALF + (b.railM || 0)) * 2, 1.45 - lo, r);   // (railM: rails and deck so much further out, where the road's shoulder runs on past them)
      if (b.style === 'quay') { this._beam(this.boxes, a.clone().addScaledVector(d, -ext(turn(here, before))).setY(a.y - 2.1 - lo), c.clone().addScaledVector(d, .05 + ext(turn(here, after))).setY(c.y - 2.1 - lo), DECK_HALF * 2 - .1, 3, r); continue; }
      if (b.style === 'haunch') {   // [norway] a box girder that deepens to its piers (Storseisundet), under thin steel rails
        const hh = (m) => 1.2 + 5.2 * Math.max(...(b.piers || []).map((q) => Math.max(0, 1 - Math.abs(m - q) / (b.haunchM || 62)) ** 1.8), 0), h = hh((s + e) / 2);
        this._beam(this.boxes, a.clone().addScaledVector(d, -.4).setY(a.y - .7 - h / 2), c.clone().addScaledVector(d, .4).setY(c.y - .7 - h / 2), 5.4, h, r);
        for (const side of [-1, 1]) { const o = b.joined ? new THREE.Vector3(-p.fz, 0, p.fx).multiplyScalar(side * (DECK_HALF + (b.railM || 0) - .25)) : r.clone().multiplyScalar(side * (DECK_HALF + (b.railM || 0) - .25)), oq = b.joined ? new THREE.Vector3(-q.fz, 0, q.fx).multiplyScalar(side * (DECK_HALF + (b.railM || 0) - .25)) : o; for (const [y, t] of [[.45, .07], [.8, .07], [1.15, .11]]) this._beam(this.rails, a.clone().add(o).setY(p.y + y), c.clone().add(oq).setY(q.y + y), t, t, r); this._column(this.rails, a.x + o.x, a.z + o.z, p.y + 1.15, p.y - .1, .09, .09, f); }
        continue;
      }
      for (const side of [-1, 1]) {
        const o = r.clone().multiplyScalar(side * (DECK_HALF - .2)), oc = b.joined ? new THREE.Vector3(-q.fz, 0, q.fx).multiplyScalar(side * (DECK_HALF - .2)) : o;   // ([letras treatment] joined: on a bend each piece of parapet ends where the next begins, with no gap on the outside)
        // open balustrade: a low curb, square posts and a capping rail — you can see the sea between them
        this._beam(this.rails, a.clone().add(o).setY(p.y + .2), c.clone().add(oc).setY(q.y + .2), .34, .4, r);
        this._beam(this.rails, a.clone().add(o).setY(p.y + 1.02), c.clone().add(oc).setY(q.y + 1.02), .36, .2, r);
        for (const k of [0, .25, .5, .75]) {
          const m = a.clone().add(o).lerp(c.clone().add(oc), k);   // (its y is the deck's middle, .75 under the road: the posts had stood inside the deck and the rail hung in the air)
          this._column(this.rails, m.x, m.z, m.y + .75 + .96, m.y + .75 + .3, .2, k ? .2 : .34, f);
        }
        // fascia: a slightly proud band under the parapet reads as the deck edge from below
        this._beam(this.boxes, a.clone().add(o).setY(p.y - 1.25), c.clone().add(oc).setY(q.y - 1.25), .5, .7, r);
      }
    }
    if (b.style === 'haunch') { for (const m of b.piers || []) { const p = P(m); this._column(this.boxes, p.x, p.z, p.y - 6, Math.min(-3, ground(p.x, p.z) - 2), 4.6, 2.6, new THREE.Vector3(p.fx, 0, p.fz)); } return; }
    if (b.style === 'quay') return;
    const mid = P(b.s), depth = b.depth;
    const forward = (s) => { const p = P(s); return new THREE.Vector3(p.fx, 0, p.fz); };
    const arch = b.arch || depth > 22;
    // the arch springs from the gorge walls at about a third of the deck height below the deck
    let a0 = b.s, a1 = b.s;
    if (arch) {
      const target = mid.y - Math.max(8, depth * .78);
      // walk out from the deepest point until the ground climbs to the springing level
      let low = b.s, lowH = Infinity;
      for (let s = b.fromM; s <= b.toM; s += 2) { const p = P(s), h = ground(p.x, p.z); if (h < lowH) { lowH = h; low = s; } }
      a0 = low; a1 = low;
      while (a0 > b.fromM + 6) { const p = P(a0); if (ground(p.x, p.z) > target) break; a0 -= 2; }
      while (a1 < b.toM - 6) { const p = P(a1); if (ground(p.x, p.z) > target) break; a1 += 2; }
      const spring0 = (() => { const p = P(a0); return Math.max(ground(p.x, p.z), target); })();
      const spring1 = (() => { const p = P(a1); return Math.max(ground(p.x, p.z), target); })();
      const crown = (a0 + a1) / 2, half = (a1 - a0) / 2, top = mid.y - 3.6;
      // y = lerp(spring0, spring1, u) + (top − lerp) · 4u(1 − u): exact at both springings, crown under the deck
      const yArch = (s) => { const u = (s - a0) / (a1 - a0), base = spring0 + (spring1 - spring0) * u; return base + (top - base) * 4 * u * (1 - u); };
      for (const side of [-1, 1]) {
        let prev = null;
        for (let s = a0; s <= a1 + .01; s += 3) {
          const p = P(s), r = new THREE.Vector3(-p.fz, 0, p.fx);
          const pt = new THREE.Vector3(p.x, yArch(s), p.z).addScaledVector(r, side * RIB);
          if (prev) this._beam(this.boxes, prev, pt, 2.1, 2.5, r);
          prev = pt;
        }
      }
      // cross-bracing between the ribs, and spandrel columns from the ribs to the deck
      for (let s = a0 + 4; s < a1 - 2; s += 7.5) {
        const p = P(s), y = yArch(s), r = new THREE.Vector3(-p.fz, 0, p.fx), f = forward(s);
        this._beam(this.boxes, new THREE.Vector3(p.x, y, p.z).addScaledVector(r, -RIB), new THREE.Vector3(p.x, y, p.z).addScaledVector(r, RIB), .9, .9);
        if (P(s).y - 1.5 - y > 1.2) for (const side of [-1, 1]) {
          const c = new THREE.Vector3(p.x, 0, p.z).addScaledVector(r, side * RIB);
          this._column(this.boxes, c.x, c.z, p.y - 1.4, y + .6, .85, .85, f);
        }
      }
      // the two great piers at the springings
      for (const s of [a0, a1]) {
        const p = P(s), f = forward(s);
        this._column(this.boxes, p.x, p.z, p.y - 1.4, ground(p.x, p.z) - 2, RIB * 2 + 3.2, 4.2, f);
      }
    }
    // approach piers: twin columns to the real ground with tie beams up the height
    for (let s = b.fromM + 14; s < b.toM - 10; s += arch ? 11 : 24) {
      if (arch && s > a0 - 4 && s < a1 + 4) continue;
      const p = P(s), f = forward(s), r = new THREE.Vector3(-p.fz, 0, p.fx);
      let foot = Infinity;
      for (const side of [-1, 1]) { const c = new THREE.Vector3(p.x, 0, p.z).addScaledVector(r, side * RIB); foot = Math.min(foot, ground(c.x, c.z)); }
      if (p.y - 1.4 - foot < 1.5) continue;
      for (const side of [-1, 1]) {
        const c = new THREE.Vector3(p.x, 0, p.z).addScaledVector(r, side * RIB);
        this._column(this.boxes, c.x, c.z, p.y - 1.4, ground(c.x, c.z) - 1.5, 1.25, 1.25, f);
      }
      for (let y = p.y - 1.4 - 14; y > foot + 4; y -= 14) {
        this._beam(this.boxes, new THREE.Vector3(p.x, y, p.z).addScaledVector(r, -RIB), new THREE.Vector3(p.x, y, p.z).addScaledVector(r, RIB), .8, .9);
      }
    }
  }

  dispose() {
    this.group.removeFromParent();
    this.group.children.forEach((m) => (m.dispose ? m.dispose() : m.geometry.dispose()));
    this.geometry.dispose(); this.concrete.dispose(); for (const m of this.tints?.values() || []) m.dispose(); this.railMaterial.dispose();
  }
}
