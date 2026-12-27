// Toolbox: roadside details (signs, markers, turnouts, fitted bridge decks) and roadFrame(), the outbound-road
// frame every kit uses to place things by distance and side. Every stylized scene.
import { roundRocks } from './round-rocks.js';
import * as THREE from '../../../../vendor/three.js';
import { pavedGround } from '../materials/paved-ground.js';
import { Quads } from './andenes.js';
import { randomSequence } from '../core/random.js';
import { curveOn, curveXZ } from '../core/road-align.js';   // [w2-align]
import { HASH_GLSL } from '../materials/glsl-noise.js';   // [review 27 Nov] the shared sin-free hash and value noise
import { anchor } from '../core/shader-patch.js';   // [review 27 Nov] T8: a missing shader anchor throws

/** The same outbound-road frame is used for signs, markers and turnouts. */
export function roadFrame(route, index, distance, lateral = 0) {
  const s = Math.max(0, Math.min(route.turnS || route.total, distance));
  const i = Math.min((route.turnIdx || route.dist.length - 1) - 1, Math.floor(s / 10));
  const j = i + 1, f = Math.min(1, (s - route.dist[i]) / (route.dist[j] - route.dist[i] || 1));
  if (curveOn(route)) {
    // [w2-align] on the curved centre line (js/world/toolbox/core/road-align.js), so decks, rails and pads follow the drawn road
    const p = curveXZ(index, i, f), a = curveXZ(index, i, Math.max(0, f - .05)), b = curveXZ(index, i, Math.min(1, f + .05));
    const forward = new THREE.Vector3(b.x - a.x, (route.ele[j] - route.ele[i]) * (Math.min(1, f + .05) - Math.max(0, f - .05)), b.z - a.z).normalize();
    const right = new THREE.Vector3(-forward.z, 0, forward.x).normalize();
    return { position: new THREE.Vector3(p.x, route.ele[i] + (route.ele[j] - route.ele[i]) * f, p.z).addScaledVector(right, lateral), forward, right };
  }
  const forward = new THREE.Vector3(index.xs[j] - index.xs[i], route.ele[j] - route.ele[i], index.zs[j] - index.zs[i]).normalize();
  const right = new THREE.Vector3(-forward.z, 0, forward.x).normalize();
  const position = new THREE.Vector3(index.xs[i] + (index.xs[j] - index.xs[i]) * f,
    route.ele[i] + (route.ele[j] - route.ele[i]) * f, index.zs[i] + (index.zs[j] - index.zs[i]) * f).addScaledVector(right, lateral);
  return { position, forward, right };
}

/** Bend the detailed deck/rails to the GPX, rather than spanning its curved
 * approach with a straight model that can sit metres away from the road. */
export function fitBridgeToRoad(geometry, route, index, landmark) {
  const result = geometry.clone();
  const positions = result.attributes.position;
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i), y = positions.getY(i), z = positions.getZ(i);
    const stretch = landmark.span / (landmark.assetSpanM || 218);
    const depth = (landmark.depth || 65) / (landmark.assetDepthM || 65);
    const frame = roadFrame(route, index, landmark.s + z * stretch, (landmark.lateralM || 0) - x);
    const vertical = y < -1 ? (y + 1) * depth - 1 : y;
    positions.setXYZ(i, frame.position.x, frame.position.y + vertical, frame.position.z);
  }
  positions.needsUpdate = true;
  result.computeVertexNormals(); result.computeBoundingSphere();
  return result;
}

export class RoadsideDetails {
  constructor(parent, route, index, landscape, kit, uniforms) {
    this.group = new THREE.Group(); this.group.name = 'Coastal landmarks and road furniture'; parent.add(this.group);
    this.route = route; this.index = index; this.landscape = landscape; this.kit = kit;
    this.uniforms = uniforms;
    this.geometries = new Set(); this.materials = new Set(); this.instances = [];
    if (!landscape.city && this.route.scene?.reflectorPosts !== false) this._markers();   // "reflectorPosts": false where the verge kit has the road's own posts
    this._signs(); this._lookouts(); if (!landscape.city && route.scene?.coastRocks !== false) this._coastalRocks(); this._creeks();   // ([ascenso polish] coastRocks: false — an inland mountain road)
    if (route.scene?.cliffRocks) this._cliffRocks(route.scene.cliffRocks);   // [hh rock]
  }

  _material(color, options = {}) {
    const material = new THREE.MeshStandardMaterial({ color, roughness: .92, ...options });
    this.materials.add(material); return material;
  }

  _mesh(geometry, material, name, shadow = true) {
    this.geometries.add(geometry);
    const mesh = new THREE.Mesh(geometry, material); mesh.name = name;
    mesh.castShadow = shadow; mesh.receiveShadow = true; this.group.add(mesh); return mesh;
  }

  _instances(geometry, material, matrices, name, owned = true) {
    if (owned) this.geometries.add(geometry);
    const mesh = new THREE.InstancedMesh(geometry, material, matrices.length);
    matrices.forEach((m, i) => mesh.setMatrixAt(i, m)); mesh.instanceMatrix.needsUpdate = true;
    mesh.name = name; mesh.castShadow = true; mesh.receiveShadow = true; mesh.computeBoundingSphere();
    this.instances.push(mesh); this.group.add(mesh); return mesh;
  }

  _markers() {
    const posts = [], bands = [], reflectors = [];
    const matrix = new THREE.Matrix4(), q = new THREE.Quaternion(), unit = new THREE.Vector3(1, 1, 1);
    for (let s = 40; s < (this.route.turnS || this.route.total); s += 90) {
      const { position, forward } = roadFrame(this.route, this.index, s, 4.75);
      if (this.landscape.bridgeAt(position.x, position.z, 16)) continue;
      // no posts across an overlook's entrance (traffic pulls in there)
      if ((this.route.scene.lookouts || []).some((l) => Math.abs(s - l.atM) < (l.lengthM || 32) / 2 + 30)) continue;
      q.setFromUnitVectors(new THREE.Vector3(0, 0, 1), forward);
      posts.push(matrix.compose(position.clone().add(new THREE.Vector3(0, .6, 0)), q, unit).clone());
      bands.push(matrix.compose(position.clone().add(new THREE.Vector3(0, .88, 0)), q, unit).clone());
      reflectors.push(matrix.compose(position.clone().add(new THREE.Vector3(0, 1.02, -.075)), q, unit).clone());
    }
    this._instances(new THREE.BoxGeometry(.13, 1.2, .13), this._material('#ddd7bd'), posts, 'Reflector posts');
    this._instances(new THREE.BoxGeometry(.135, .23, .135), this._material('#424b43'), bands, 'Marker bands');
    this._instances(new THREE.BoxGeometry(.065, .1, .015), this._material('#edc56a', { emissive: '#9a6d28', emissiveIntensity: .18 }), reflectors, 'Amber reflectors');
  }

  _signs() {
    const poles = {};
    for (const sign of this.route.scene.signs || []) {
      const side = sign.side === 'inland' ? -1 : 1;
      const { position, forward } = roadFrame(this.route, this.index, sign.atM, side * (sign.lateralM || 5.7));
      const diamond = sign.kind === 'diamond';
      const canvas = document.createElement('canvas'); canvas.width = diamond ? 256 : 1024; canvas.height = 256;
      const ctx = canvas.getContext('2d');
      // kinds: default green guide sign, 'warning', 'dec' (Adirondack brown with yellow letters), 'diamond' (yellow warning)
      const style = { warning: ['#d4ae54', '#463d2a', '#352e23'], dec: ['#5a3e27', '#e8c25a', '#e8c25a'], nps: ['#4a3324', '#efe4cc', '#f2e9d4'], diamond: ['#e8b92e', '#1f1d19', '#1f1d19'] }[sign.kind] || ['#405b46', '#eee9d5', '#f4efda'];
      if (diamond) {
        ctx.beginPath(); ctx.moveTo(128, 4); ctx.lineTo(252, 128); ctx.lineTo(128, 252); ctx.lineTo(4, 128); ctx.closePath();
        ctx.fillStyle = style[0]; ctx.fill(); ctx.strokeStyle = style[1]; ctx.lineWidth = 8; ctx.stroke();
      } else {
        ctx.fillStyle = style[0]; ctx.fillRect(0, 0, canvas.width, 256);
        ctx.strokeStyle = style[1]; ctx.lineWidth = 7; ctx.strokeRect(14, 14, canvas.width - 28, 228);
      }
      ctx.fillStyle = style[2]; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      if (diamond) {
        ctx.font = '700 96px sans-serif'; ctx.fillText(sign.symbol || '!', 128, 118);
        ctx.font = '700 26px sans-serif'; ctx.fillText(sign.label || '', 128, 182, 130);
      } else {
        ctx.font = sign.kind === 'dec' || sign.kind === 'nps' ? '700 64px Georgia, serif' : '600 61px sans-serif'; ctx.fillText(sign.label, 512, 104, 930);
        ctx.font = sign.kind === 'dec' || sign.kind === 'nps' ? '400 32px Georgia, serif' : '400 30px sans-serif'; ctx.fillText(sign.subtitle || 'CALIFORNIA HIGHWAY 1', 512, 183, 930);
      }
      const texture = new THREE.CanvasTexture(canvas); texture.colorSpace = THREE.SRGBColorSpace;
      texture.anisotropy = 4;
      const material = this._material('#ffffff', { map: texture, side: THREE.DoubleSide, ...(diamond ? { alphaTest: .5, transparent: false } : {}) });
      const mesh = this._mesh(diamond ? new THREE.PlaneGeometry(1.25, 1.25) : new THREE.BoxGeometry(3.5, .88, .07), material, sign.label || sign.symbol);
      mesh.position.copy(position).add(new THREE.Vector3(0, diamond ? 2.1 : 2.3, 0));
      mesh.userData.sign = true;   // its own supports hold it up (the clipping QC knows)
      mesh.lookAt(mesh.position.clone().addScaledVector(forward, sign.direction === 'return' ? 1 : -1));
      const color = sign.kind === 'dec' || sign.kind === 'nps' ? '#5a3e27' : '#9d9f89';
      for (const offset of diamond ? [0] : [-1.15, 1.15]) {
        // the posts stand just behind the board (not through it)
        const right = new THREE.Vector3(-forward.z, 0, forward.x), behind = new THREE.Vector3(forward.x, 0, forward.z).normalize().multiplyScalar(sign.direction === 'return' ? -.26 : .26);
        const p = position.clone().addScaledVector(right, offset).add(diamond ? new THREE.Vector3() : behind);
        (poles[color] ||= []).push(new THREE.Matrix4().compose(new THREE.Vector3(p.x, p.y + (diamond ? .95 : .93), p.z), new THREE.Quaternion(), new THREE.Vector3(1, diamond ? 1.9 / 1.86 : 1, 1)));   // up to the board's lower edge
      }
    }
    // every sign's supports in one draw call per colour
    for (const [color, matrices] of Object.entries(poles)) this._instances(new THREE.CylinderGeometry(.045, .045, 1.86, 6), this._material(color), matrices, 'Sign support');
  }

  _lookouts() {
    for (const lookout of this.route.scene.lookouts || []) {
      const side = lookout.side === 'inland' ? -1 : 1;
      const width = lookout.widthM || 10, length = lookout.lengthM || 32;
      const { position, forward, right } = roadFrame(this.route, this.index, lookout.atM, side * (3.5 + width / 2));
      // ([ascenso polish, 12 Dec] style 'concrete': a poured pad, a concrete balustrade, no timber or benches — a Colombian
      //  mirador, its benches the kit's, placed by the scene; [route polish, 18 Dec] 'asphalt': a car park, its bays painted along the far side)
      const concrete = lookout.style === 'concrete', asphalt = lookout.style === 'asphalt';
      // the pad: one ribbon along the road's own curve and grade, flush with the road's edge, a skirt down into the ground all round
      // (it was a box every 4 m: gaps and steps on bends), its surface worn by paved-ground.js. Two draw calls a lookout, not three.
      // ([goingtothesun treatment] color: the yard's own, where its gravel is not the coast's pale sand; benches: false: none)
      const pad = new Quads(), rail = new Quads(), top = .1, W0 = 3.42, W1 = 3.5 + width, N = Math.ceil(length / 4), L0 = lookout.atM - length / 2, C = (h) => new THREE.Color(h);
      const at = (s, lat, y = top) => { const v = roadFrame(this.route, this.index, s, side * lat).position; v.y += y; return v; };
      const flat = (q, a, b, c, d, col) => (side > 0 ? q.quad(a, b, c, d, col) : q.quad(a, d, c, b, col));   // (upward: it was wound the other way, its light upside down)
      const base = C(lookout.color || (concrete ? '#a9a59c' : asphalt ? '#85827e' : '#b3a78a')), edge = C(concrete ? '#8f8b82' : asphalt ? '#a9a59c' : '#8f8268');
      // (the near edge lies just under the road's, the pad climbing to its height over the first half metre)
      const lats = [W0, W0 + .6, (W0 + W1) / 2, W1], ys = [-.04, top, top, top];
      for (let k = 0; k < N; k++) {
        const s0 = L0 + length * k / N, s1 = L0 + length * (k + 1) / N;
        for (let j = 0; j < 3; j++) flat(pad, at(s0, lats[j], ys[j]), at(s0, lats[j + 1], ys[j + 1]), at(s1, lats[j + 1], ys[j + 1]), at(s1, lats[j], ys[j]), base);
        flat(pad, at(s0, W1), at(s0, W1 + .3, -1.1), at(s1, W1 + .3, -1.1), at(s1, W1), edge);
      }
      if (asphalt && width >= 9) for (let s = L0 + 2.5; s < L0 + length - 2; s += 2.6) flat(pad, at(s, W1 - 5.6, top + .03), at(s, W1 - .8, top + .03), at(s + .15, W1 - .8, top + .03), at(s + .15, W1 - 5.6, top + .03), C('#e4e2dc'));   // the bays
      for (const [s, dir] of [[L0, -1], [L0 + length, 1]]) {
        // [shared faults, 27 Dec 2026] the yard runs out along the road at either end, its far edge drawing in to the road's and down into the ground (it ended in a step across, a hand high)
        const OUT = Math.min(9, 3 + width * .6), K = 5, far = (k) => W1 - (W1 - W0 - .15) * (k / K) ** 1.4, dip = (k) => top - (top + .05) * (k / K) ** 2;
        for (let k = 0; k < K; k++) {
          const sa = s + dir * OUT * k / K, sb = s + dir * OUT * (k + 1) / K, P = [at(sa, W0, ys[0]), at(sa, W0 + (far(k) - W0) * .12, dip(k)), at(sa, far(k), dip(k)), at(sa, far(k) + .3, -1.1)], Q = [at(sb, W0, ys[0]), at(sb, W0 + (far(k + 1) - W0) * .12, dip(k + 1)), at(sb, far(k + 1), dip(k + 1)), at(sb, far(k + 1) + .3, -1.1)];
          for (let j = 0; j < 3; j++) { const col = j < 2 ? base : edge; if (dir > 0) flat(pad, P[j], P[j + 1], Q[j + 1], Q[j], col); else flat(pad, Q[j], Q[j + 1], P[j + 1], P[j], col); }
        }
      }
      const padMaterial = pavedGround(this._material('#ffffff', { vertexColors: true, side: THREE.DoubleSide })); padMaterial.userData.shadeLift = .6;
      const add = (q, material, name, cast) => { const g = q.geometry(); this.geometries.add(g); const m = new THREE.Mesh(g, material); m.name = name; m.receiveShadow = true; m.castShadow = cast; this.group.add(m); return m; };
      add(pad, padMaterial, concrete ? 'Mirador pad' : asphalt ? 'Car park' : 'Coastal overlook gravel', false);
      const wood = C(concrete ? '#b8b3a8' : '#918568'), r = concrete ? .11 : .07, box = (s0, s1, lat, y0, y1, w) => {   // a bar along the road, its top and two faces (and ends)
        const A = at(s0, lat - w, y1), B = at(s0, lat + w, y1), D = at(s1, lat + w, y1), E = at(s1, lat - w, y1), dn = (v) => v.clone().setY(v.y - (y1 - y0));
        flat(rail, A, B, D, E, wood); flat(rail, dn(A), A, E, dn(E), wood); flat(rail, B, dn(B), dn(D), D, wood); flat(rail, dn(A), dn(B), B, A, wood); flat(rail, E, D, dn(D), dn(E), wood);
      };
      for (let k = 0; k <= N; k++) {
        const s = L0 + r + (length - 2 * r) * k / N; box(s - r, s + r, W1 - .3, -.02, 1.08, r);
        if (k < N) box(s, s + length / N, W1 - .3, .78, concrete ? .94 : .91, concrete ? .1 : .05);
      }
      add(rail, this._material('#ffffff', { vertexColors: true, side: THREE.DoubleSide }), concrete ? 'Mirador balustrade' : 'Overlook timber', true);
      if (this.kit.assets.bench && !concrete && lookout.benches !== false) {
        const asset = this.kit.assets.bench;
        for (const along of [-7, 7]) {
          const bench = new THREE.Mesh(asset.geometry, asset.material); bench.name = 'Ocean-facing bench';
          bench.position.copy(position).addScaledVector(forward, along).addScaledVector(right, side * 2.1);
          bench.lookAt(bench.position.clone().addScaledVector(right, -side)); bench.castShadow = bench.receiveShadow = true;
          this.group.add(bench);
        }
      }
    }
  }

  /** Real coast: rocks scattered along the true shoreline, and the sea stacks set offshore of the road. */
  _realCoastRocks() {
    const own = this.route.scene.shoreRocks, round = own ? roundRocks(own) : null; if (round) this.materials.add(round.material);   // [atlantic treatment] worn round, for a scene that asks (round-rocks.js)
    const S = this.landscape.shore, rand = randomSequence(7741), groups = { outcrop0: [], outcrop1: [] };
    const matrix = new THREE.Matrix4(), rotation = new THREE.Quaternion(), position = new THREE.Vector3(), scale = new THREE.Vector3();
    const up = new THREE.Vector3(0, 1, 0), still = this.landscape.still || [];
    for (let j = 1; j < S.nz - 1; j++) for (let i = 1; i < S.nx - 1; i++) {
      const v = S.field[j * S.nx + i];
      if (v > 0 || v < -60 || rand() > (v > -14 ? .28 : .025) * (own?.share ?? 1)) continue;
      const x = S.x0 + (i + rand() - .5) * S.cell, z = S.z0 + (j + rand() - .5) * S.cell;
      if (this.landscape.nearCreek(x, z, 10)) continue;   // not in a creek mouth
      if (still.some((q) => Math.hypot(x - q.x, z - q.z) < q.r)) continue;      // [shimanami treatment] nor in a moat or a harbour basin (js/engine/still-water.js)
      const wide = (.3 + rand() * 1.1) * (v > -14 ? 1 : 1.6);
      position.set(x, -1.4 - rand() * .8, z); rotation.setFromAxisAngle(up, rand() * 6.28);
      scale.set(wide, .35 + rand() * .9, wide * (.6 + rand() * .5));
      groups[`outcrop${rand() > .5 ? 1 : 0}`].push(matrix.compose(position, rotation, scale).clone());
    }
    for (const stack of this.route.scene.seaStacks || []) {
      const frame = roadFrame(this.route, this.index, stack.atM);
      const side = stack.side === 'inland' ? -1 : 1;
      let off = 0;
      for (; off < 2500; off += 4) { const p = frame.position.clone().addScaledVector(frame.right, side * off); if (this.landscape.inlandAt(p.x, p.z) < -stack.offshoreM) break; }
      const p = frame.position.clone().addScaledVector(frame.right, side * off);
      position.set(p.x, -2, p.z);
      scale.set(stack.widthM / 7, stack.heightM / 5, stack.widthM / 8);
      rotation.setFromAxisAngle(up, stack.atM * .001);
      groups.outcrop0.push(matrix.compose(position, rotation, scale).clone());
    }
    for (const [name, matrices] of Object.entries(groups)) {
      const asset = round ? { geometry: round.geometry[+name.at(-1)], material: round.material } : this.kit.assets[name];
      if (asset) this._instances(asset.geometry, asset.material, matrices, 'Shoreline rocks and sea stacks', false);
    }
  }

  /**
   * [hh rock] Rock on the steep walls beside the road ("cliffRocks": { fromM, toM, everyM, reachM, minSlope, density,
   * scale }): the ground is a height field, so a sheer face is a few long smooth triangles; real granite there is
   * buttresses, slabs and blocks standing out of it. Outcrops are set into the face (sunk, leaning in with the
   * slope) wherever the ground within reach of the road is steeper than minSlope (rise over run), uphill only.
   */
  _cliffRocks(cfg) {
    const L = this.landscape, rand = randomSequence(9157), groups = {};   // (by name and kilometre: each its own mesh, so the ones out of view are culled)
    const matrix = new THREE.Matrix4(), q = new THREE.Quaternion(), qy = new THREE.Quaternion(), position = new THREE.Vector3(), scale = new THREE.Vector3();
    const up = new THREE.Vector3(0, 1, 0), n = new THREE.Vector3();
    const end = Math.min(cfg.toM ?? Infinity, this.route.turnS || this.route.total), every = cfg.everyM || 10, reach = cfg.reachM || 45;
    const [s0, s1] = cfg.scale || [.6, 1.5];
    for (let s = cfg.fromM || 0; s < end; s += every) {
      const { position: p, right } = roadFrame(this.route, this.index, s);
      for (const side of [-1, 1]) for (let off = 9 + rand() * 4; off < reach; off += 7 + rand() * 6) {
        if (rand() > (cfg.density ?? .55)) continue;
        const x = p.x + right.x * side * off, z = p.z + right.z * side * off, y = L.heightAt(x, z);
        if (y < p.y + 2.5) continue;                                     // uphill faces only
        const gx = (L.heightAt(x + 3, z) - L.heightAt(x - 3, z)) / 6, gz = (L.heightAt(x, z + 3) - L.heightAt(x, z - 3)) / 6;
        const slope = Math.hypot(gx, gz);
        if (slope < (cfg.minSlope ?? .9)) continue;
        const hit = this.index.nearest(x, z, 10);
        if (hit && hit.d < 8.5) continue;                               // never on the road
        if (L.bridgeAt?.(x, z, 12) || L.creekAt?.(x, z) || (L.shoreAt && L.shoreAt(x, z) < 6)) continue;
        const w = s0 + rand() * (s1 - s0), h = w * (.8 + rand() * .9);
        // lean in with the face (half way to its normal), turned at random about it, sunk to a third of its height
        n.set(-gx, 1, -gz).normalize();
        q.setFromUnitVectors(up, up.clone().lerp(n, .55).normalize());
        qy.setFromAxisAngle(up, rand() * 6.283);
        position.set(x, y - h * 5.2 * (.3 + rand() * .15), z);
        scale.set(w, h, w * (.7 + rand() * .5));
        (groups[`outcrop${rand() > .5 ? 1 : 0}|${Math.floor(s / 1000)}`] ||= []).push(matrix.compose(position, q.multiply(qy), scale).clone());
      }
    }
    const tinted = {};
    for (const [key, matrices] of Object.entries(groups)) {
      const name = key.split('|')[0], asset = this.kit.assets[name];
      if (!asset || !matrices.length) continue;
      let material = asset.material;
      if (cfg.color) {
        if (!tinted[name]) { tinted[name] = asset.material.clone(); tinted[name].color = new THREE.Color(cfg.color); this.materials.add(tinted[name]); }
        material = tinted[name];
      }
      this._instances(asset.geometry, material, matrices, 'Cliff rock', false);
    }
  }

  _coastalRocks() {
    if (this.landscape.real) return this._realCoastRocks();
    if (this.landscape.hasOcean === false || this.landscape.kind === 'tropical') return;
    const coastSide = this.landscape.coastSide || 1;
    const rand = randomSequence(7741), groups = { outcrop0: [], outcrop1: [] };
    const matrix = new THREE.Matrix4(), rotation = new THREE.Quaternion(), position = new THREE.Vector3(), scale = new THREE.Vector3();
    for (let z = this.landscape.coast[0].z; z < this.landscape.coast.at(-1).z; z += 75) {
      const x = this.landscape.coastX(z) + coastSide * (rand() * 15 - 12);
      const wide = .3 + rand() * .9;
      position.set(x, -1.6, z + rand() * 32); rotation.setFromAxisAngle(new THREE.Vector3(0, 1, 0), rand() * 6.28);
      scale.set(wide, .4 + rand() * .8, wide * .8);
      groups[`outcrop${rand() > .5 ? 1 : 0}`].push(matrix.compose(position, rotation, scale).clone());
    }
    for (const stack of this.route.scene.seaStacks || []) {
      // Config uses distance along the GPX to avoid baking projection coordinates.
      const frame = roadFrame(this.route, this.index, stack.atM);
      const sz = frame.position.z;
      position.set(this.landscape.coastX(sz) - coastSide * stack.offshoreM, -1.5, sz);
      scale.set(stack.widthM / 7, stack.heightM / 5, stack.widthM / 8);
      rotation.setFromAxisAngle(new THREE.Vector3(0, 1, 0), stack.atM * .001);
      groups.outcrop0.push(matrix.compose(position, rotation, scale).clone());
    }
    for (const [name, matrices] of Object.entries(groups)) {
      const asset = this.kit.assets[name];
      if (asset) this._instances(asset.geometry, asset.material, matrices, 'Shoreline rocks and sea stacks', false);
    }
  }

  _creeks() {
    for (const creek of this.landscape.creeks) {
      const makeRibbon = (width, bank) => {
        const positions = [], uv = [], indices = [], foam = [];
        const offsets = bank ? [-width / 2, -creek.width / 2, creek.width / 2, width / 2] : [-width / 2, width / 2];
        const columns = offsets.length;
        const wild = bank ? 0 : creek.stream?.wild || 0, stepM = wild ? Math.max(.8, creek.width * .1) : 6, reach = wild ? 5 : 1, edge = (t, sd) => 1.1 + wild * (.26 * Math.sin(t * .37 + sd * 2.1) + .15 * Math.sin(t * .9 + sd * 4.7) + .16 * Math.sin(t * .13 + sd));   // ([milford] wild 0–1: a stream's edge comes and goes, where a ruled one lay like a strip)
        for (let t = creek.start, i = 0; t <= creek.mouth; t += stepM, i++) {
          const p = creek.positionAt(t), next = creek.positionAt(t + reach);
          const previous = creek.positionAt(t - reach);
          const dx = next.x - previous.x, dz = next.z - previous.z, len = Math.hypot(dx, dz) || 1;
          for (const offset of offsets) {
            const w = wild ? offset * edge(t, Math.sign(offset)) : offset, x = p.x - dz / len * w, z = p.z + dx / len * w;
            const y = bank ? this.landscape.heightAt(x, z) + .025 : creek.waterAt(t);
            positions.push(x, y, z); uv.push(offset / width + .5, t / 16);
            // white water where the creek drops quickly (rapids, cascades)
            foam.push(Math.min(1, Math.max(0, (creek.waterAt(t - 8) - creek.waterAt(t + 8)) / 16 - .012) * 18) * (creek.stream?.foam ?? 1));   // ([trollstigen treatment] foam 0–1: less white on a river that falls all the way)
          }
          if (i) for (const pair of bank ? [0, 2] : [0]) {
            const a = (i - 1) * columns + pair;
            indices.push(a, a + 1, a + columns, a + 1, a + columns + 1, a + columns);
          }
        }
        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
        geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
        geometry.setAttribute('aFoam', new THREE.Float32BufferAttribute(foam, 1));
        geometry.setIndex(indices); geometry.computeVertexNormals();
        return geometry;
      };
      if (creek.stream?.bank !== false) this._mesh(makeRibbon(creek.width + 5, true), this._material(creek.stream?.bank || '#9b987e', { side: THREE.DoubleSide }), 'Creek gravel banks', false);
      const wildWater = creek.stream?.wild || 0;
      const material = this._material(creek.color || '#67948c', { roughness: .32, metalness: .08, side: THREE.DoubleSide, ...(wildWater ? { transparent: true, depthWrite: false, forceSinglePass: true } : {}) });
      material.onBeforeCompile = (shader) => {
        shader.uniforms.uTime = this.uniforms.uTime;
        shader.vertexShader = shader.vertexShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec2 vBfCreek; attribute float aFoam; varying float vBfFoam;')
          .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvBfCreek = uv; vBfFoam = aFoam;');
        shader.fragmentShader = shader.fragmentShader.replace(anchor('#include <common>'), `#include <common>
            varying vec2 vBfCreek; uniform float uTime; varying float vBfFoam;
${HASH_GLSL}`)
          .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
            float bfFlow = sin(vBfCreek.y * 35. - uTime * 1.6 + sin(vBfCreek.x * 18.) * 2.);
            diffuseColor.rgb *= .96 + bfFlow * .055;
            // rapids: white water streaming downstream, thickest mid-channel and over the steepest drops
            float bfWW = vn2(vec2(vBfCreek.x * 9., vBfCreek.y * 12. - uTime * 3.2)) * .6 + vn2(vec2(vBfCreek.x * 23., vBfCreek.y * 30. - uTime * 5.)) * .4;
            float bfMid = 1. - abs(vBfCreek.x - .5) * 1.4;
            float bfWhite = smoothstep(.55 - vBfFoam * .35, .62 - vBfFoam * .35, bfWW * bfMid + vBfFoam * .2) * smoothstep(.02, .15, vBfFoam + .03);
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.93, .96, .97), bfWhite * ${wildWater ? ".40" : ".85"});
            ${wildWater ? `// a mountain stream: darker in the middle, broken white over its stones and along its edges, which run out into the ground
            { float side = abs(vBfCreek.x - .5) * 2., m = vBfCreek.y * 16.;
              float lace = vn2(vec2(vBfCreek.x * 7., m * .55 - uTime * .9)) * .55 + vn2(vec2(vBfCreek.x * 19., m * 1.5 - uTime * 2.1)) * .45;
              float bars = vn2(vec2(vBfCreek.x * 2.5 + 7., m * .22));
              diffuseColor.rgb *= mix(1.25, .78, smoothstep(1., .2, side));
              float w = smoothstep(.56, .74, lace + .30 * smoothstep(.55, .8, bars) + .20 * smoothstep(.55, .95, side) + .09 * vBfFoam);
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .91, .92), w * .8);
              diffuseColor.a *= 1. - smoothstep(.80, .98, side + (lace - .5) * .28); }` : ''}
          `);
      };
      // [pico de águila treatment, 23 Dec 2026] "riffle" (0–1): a mountain river's own face: a ragged edge over its shallows, deeper in the middle, white streaks where it runs over stones
      // [Erie Canal, 24 Dec 2026] a canal ("levelM"): still, dark water that holds the trees over it ("mirror": their colour) and the sky far off, leaves lying along its banks ("leaves" 0–1)
      if (creek.stream?.levelM != null) {
        const base = material.onBeforeCompile, M = new THREE.Color(creek.stream.mirror || '#5d6a3c'), v = (q) => q.toFixed(3), leaves = (creek.stream.leaves ?? 0).toFixed(2); material.roughness = .92; material.metalness = 0; material.customProgramCacheKey = () => `creek-canal-${M.getHexString()}-${leaves}`;
        material.onBeforeCompile = (shader, r) => { base(shader, r); const f = shader.fragmentShader, a = f.indexOf('float bfFlow'), b = f.indexOf('diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.93', a), e = f.indexOf(';', b) + 1;
          shader.fragmentShader = f.slice(0, a) + `float bfE = abs(vBfCreek.x - .5) * 2.; vec2 bfP = vec2(vBfCreek.x * 13., vBfCreek.y * 16.);
            float bfC = abs(dot(normalize(vViewPosition), normalize(vNormal))), bfF = pow(1. - clamp(bfC, 0., 1.), 2.4), bfR = vn2(vec2(bfP.x * .5 + uTime * .05, bfP.y * .9 - uTime * .12)), bfT = vn2(vec2(bfP.x * .22 + 5., bfP.y * .13));
            vec3 bfTree = vec3(${v(M.r)}, ${v(M.g)}, ${v(M.b)}) * (.35 + .7 * bfT) * (.82 + .36 * bfR), bfSky = vec3(.25, .32, .38);
            diffuseColor.rgb = mix(diffuseColor.rgb * (.7 + .3 * bfR), mix(bfTree, bfSky, smoothstep(.30, .62, bfT * .6 + bfR * .25) * smoothstep(1., .25, bfE)), .25 + .65 * bfF);
            { vec2 q = bfP * 2.6; float l = vn2(q * 2.7 + 11.), h = vn2(floor(q * 2.) + 3.); float bed = smoothstep(.45, 1., bfE + (vn2(bfP * .35) - .5) * .7); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.62, .30, .07), vec3(.70, .50, .12), h), smoothstep(.74, .78, l + bed * .16) * bed * ${leaves}); }
            ` + f.slice(e); };
      }
      const lively = creek.stream?.riffle; if (lively) { const base = material.onBeforeCompile, k = Number(lively).toFixed(2); material.roughness = .5; material.metalness = 0; material.customProgramCacheKey = () => `creek-riffle-${k}`; material.onBeforeCompile = (shader, r) => { base(shader, r); shader.fragmentShader = shader.fragmentShader.replace('float bfMid = 1.', `float bfE = abs(vBfCreek.x - .5) * 2., bfN = vn2(vec2(vBfCreek.x * 3., vBfCreek.y * 5.)), bfS = vn2(vec2(vBfCreek.x * 17., vBfCreek.y * 6.3 - uTime * 1.1));
            if (bfE > .80 + .20 * bfN) discard;
            diffuseColor.rgb = mix(diffuseColor.rgb * mix(1., .55, smoothstep(.75, .1, bfE)), vec3(.40, .46, .34), smoothstep(.55, 1., bfE) * .4);
            float bfRun = smoothstep(.56, .78, vn2(vec2(vBfCreek.x * 1.7 + 3., vBfCreek.y * 1.3))) * ${k}; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .92, .92), smoothstep(.62, .80, bfS) * bfRun * .7 + smoothstep(.07, .0, .80 + .20 * bfN - bfE) * .2 * bfS);
            float bfMid = 1.`).replace('bfWhite * .85', `bfWhite * ${(.35 * lively).toFixed(2)}`); }; }
      // [hardknott treatment, 25 Dec 2026] "beck" (0–1: how white it breaks): clear brown hill water: its stony bed seen through it near the eye, the sky lying on it further off in long soft streaks, a wandering edge, a little white where it runs fast
      if (creek.stream?.beck != null) { const base = material.onBeforeCompile, k = Number(creek.stream.beck).toFixed(2); material.roughness = .95; material.metalness = 0; material.customProgramCacheKey = () => `creek-beck-${k}`; material.onBeforeCompile = (shader, r) => { base(shader, r); const f = shader.fragmentShader, a = f.indexOf('float bfFlow'), b = f.indexOf('diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.93', a), e = f.indexOf(';', b) + 1;
          shader.fragmentShader = f.slice(0, a) + `float bfE = abs(vBfCreek.x - .5) * 2.; vec2 bfP = vec2((vBfCreek.x - .5) * ${creek.width.toFixed(1)}, vBfCreek.y * 16.);
            float bfN = vn2(vec2(vBfCreek.x > .5 ? 7. : 2., bfP.y * .42)) * .6 + vn2(vec2(vBfCreek.x > .5 ? 3. : 11., bfP.y * 1.3)) * .4; if (bfE > .74 + .26 * bfN) discard;
            float bfD = length(vViewPosition), bfNear = smoothstep(46., 10., bfD), bfC = abs(dot(normalize(vViewPosition), normalize(vNormal))), bfF = pow(1. - clamp(bfC, 0., 1.), 3.);
            float bfDeep = smoothstep(1., .25, bfE + (bfN - .5) * .5), bfBed = mix(.5, vn2(bfP * 2.3) * .6 + vn2(bfP * 5.1) * .4, bfNear);
            vec3 bfC0 = mix(vec3(.120, .098, .050), diffuseColor.rgb * .62, bfDeep) * (.72 + .56 * bfBed);
            float bfRun = vn2(vec2(bfP.x * .9, bfP.y * .16 - uTime * .32)) * .6 + vn2(vec2(bfP.x * 2.1 + 4., bfP.y * .34 - uTime * .7)) * .4;
            diffuseColor.rgb = mix(bfC0, mix(vec3(.055, .095, .100), vec3(.19, .27, .32), smoothstep(.34, .66, bfRun)), clamp(.10 + .95 * bfF, 0., .82));
            float bfW = vn2(vec2(bfP.x * 1.6 + 9., bfP.y * .8 - uTime * 1.5)) * .55 + vn2(vec2(bfP.x * 4.3, bfP.y * 1.9 - uTime * 2.6)) * .45, bfPatch = smoothstep(.50, .74, vn2(vec2(bfP.x * .25 + 1., bfP.y * .085)));
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.80, .85, .85), smoothstep(.60, .78, bfW + .10 * vBfFoam) * bfPatch * ${k});
            ` + f.slice(e); }; }
      const name = creek.name || creek.bridge?.creekName || creek.bridge?.name.replace(/ Bridge$/, '') || 'River';
      this._mesh(makeRibbon(creek.width, false), material, `${name} water`, false);
    }
  }

  dispose() {
    this.group.removeFromParent(); this.instances.forEach((m) => m.dispose());
    this.geometries.forEach((g) => g.dispose());
    this.materials.forEach((m) => { m.map?.dispose(); m.dispose(); });
  }
}
