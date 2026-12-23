// The furniture of a town's sidewalks, by region (tools/blender/fronts/street.py → models/fronts/street.json, listed in ../city/street-models.js):
// benches, bins, bollards, post boxes, bus shelters, kiosks, café tables, vending machines, scooters, pots. Country routes only, and only where the
// route has sidewalks (andenes.js). [18 Dec 2026, route polish: "Cities and building models are the weak points"]
//
//   const list = planFurniture({ country, id, andenes, route, index, buildings, clear, skip })     pure → [{ asset, x, y, z, rot, s }]
//   const f = new StreetFurniture(parent, kit, list, { low, night });   f.tick(camera);   f.dispose()
//
// One mesh per 100 m of street, made when the rider comes near and let go behind: two or three draw calls whatever stands there.
import * as THREE from '../../../../vendor/three.js';
import { STREET_MODELS } from '../city/street-models.js';
import { roadFrame } from './details.js';
import { frontMaterial } from './front-row.js';
import { streetDist } from './route-place.js';

const ROAD_HALF = 3.5, CHUNK = 100;
// [what, how often, at the kerb 'k' · against the houses 'h', metres between two of the same]
const SETS = {
  australia: [['bench_steel', 3, 'k', 60], ['bin_grey', 3, 'k', 70], ['bollards', 2, 'k', 60], ['meter', 3, 'k', 30], ['rack', 2, 'k', 90], ['post_red', 1.5, 'k', 260], ['shelter', 1.5, 'k', 380], ['cafe_white', 4, 'h', 50], ['aboard', 2, 'h', 50], ['planter', 2, 'h', 60], ['cabinet', 1, 'k', 180], ['bike', 1.5, 'h', 80], ['bins_wheelie', 1, 'h', 120]],
  france: [['bench_wood', 3, 'k', 70], ['bin_grey', 2, 'k', 90], ['bollards_iron', 2.5, 'k', 50], ['post_yellow', 1.5, 'k', 260], ['cafe_bistro', 3.5, 'h', 60], ['aboard', 1.5, 'h', 60], ['planter', 3, 'k', 50], ['pots_clay', 3, 'h', 35], ['bike', 2, 'h', 70], ['fountain', 1, 'k', 600]],
  italy: [['bench_stone', 2.5, 'k', 80], ['bin_green', 2, 'k', 90], ['bollards_iron', 2, 'k', 60], ['post_red', 1.5, 'k', 280], ['cafe_red', 3, 'h', 70], ['pots_clay', 4, 'h', 30], ['tubs_olive', 2.5, 'h', 50], ['scooter', 2.5, 'k', 60], ['scooter_green', 2, 'k', 70], ['fountain', 1, 'k', 500], ['aboard', 1, 'h', 70]],
  spain: [['bench_wood', 3, 'k', 70], ['bin_green', 2.5, 'k', 80], ['bollards', 2, 'k', 60], ['post_drum', 1.5, 'k', 280], ['cafe_red', 3.5, 'h', 60], ['planter', 2.5, 'k', 60], ['pots_clay', 2.5, 'h', 40], ['scooter', 1.5, 'k', 80], ['shelter', 1, 'k', 450]],
  greece: [['bench_blue', 2, 'k', 90], ['bin_green', 2, 'k', 90], ['bollards', 1.5, 'k', 70], ['post_drum', 1.2, 'k', 300], ['kiosk', 1.5, 'k', 400], ['cafe_blue', 3, 'h', 70], ['tubs_olive', 3, 'h', 40], ['pots_clay', 3.5, 'h', 35], ['scooter', 2.5, 'k', 60], ['scooter_green', 2, 'k', 70], ['shelter', .8, 'k', 500]],
  japan: [['vending', 4, 'h', 70], ['pots_japan', 5, 'h', 25], ['bike', 4, 'h', 40], ['post_round', 1.2, 'k', 300], ['stop', 1, 'k', 400], ['bollards', 2, 'k', 60], ['aboard', 2, 'h', 60], ['bench_wood', 1, 'h', 150]],
  morocco: [['stall', 2.5, 'h', 90], ['rugs', 2, 'h', 100], ['pots_clay', 3.5, 'h', 35], ['scooter', 3, 'k', 50], ['cafe_red', 2, 'h', 110], ['bench_stone', 1.5, 'k', 110], ['post_drum', 1, 'k', 350], ['bin_green', 1, 'k', 130], ['tubs_olive', 2, 'h', 60]],
  vietnam: [['scooter', 5, 'k', 30], ['scooter_green', 3, 'k', 45], ['stall', 3, 'h', 70], ['pots_clay', 4, 'h', 30], ['bike', 2, 'h', 80], ['cafe_red', 2, 'h', 90], ['bench_stone', 1.5, 'k', 130], ['bin_green', 1.5, 'k', 120]],
  kenya: [['stall', 3, 'h', 80], ['scooter', 2.5, 'k', 70], ['bench_wood', 2, 'k', 100], ['pots_clay', 2, 'h', 60], ['bike', 2, 'h', 90], ['bollards', 1.5, 'k', 80], ['bin_green', 1.5, 'k', 120]],
  alps: [['bench_wood', 3, 'k', 70], ['planter_wood', 4, 'k', 35], ['fountain', 2, 'k', 250], ['post_yellow', 1.5, 'k', 300], ['bin_green', 1.5, 'k', 120], ['shelter_wood', 1, 'k', 600], ['cafe_red', 1.5, 'h', 130], ['bike', 1.5, 'h', 90]],
  norway: [['bench_wood', 3, 'k', 70], ['planter_wood', 3, 'k', 45], ['post_red', 1.5, 'k', 300], ['bin_grey', 2, 'k', 110], ['shelter_wood', 1, 'k', 600], ['bike', 1.5, 'h', 90]],
  south: [['bench_wood', 3, 'k', 70], ['planter_wood', 3, 'k', 45], ['post_red', 1.5, 'k', 300], ['bin_green', 2, 'k', 110], ['aboard', 2, 'h', 70], ['cafe_white', 2, 'h', 110], ['bins_wheelie', 1, 'h', 150]],
  andes: [['bench_wood', 3, 'k', 70], ['pots_clay', 3, 'h', 40], ['stall', 2, 'h', 120], ['bin_green', 1.5, 'k', 130], ['planter', 1.5, 'k', 90], ['scooter', 1.5, 'k', 90]],
  paris: [['bench_paris', 4, 'k', 55], ['bin_hoop', 4, 'k', 60], ['bollards', 3, 'k', 45], ['column', 1.5, 'k', 320], ['kiosk_paris', 1.2, 'k', 420], ['post_yellow', 1.5, 'k', 260], ['shelter', 1.2, 'k', 450], ['cafe_bistro', 6, 'h', 30], ['aboard', 2, 'h', 50], ['bike', 2.5, 'h', 50], ['rack', 1.5, 'k', 120], ['scooter_green', 1.5, 'k', 80]],
};
const OF = { canaries: 'spain', iceland: 'norway', britain: 'south', brazil: 'andes', rwanda: 'kenya', belgium: 'france', romania: 'alps', canada: 'south', switzerland: 'alps', austria: 'alps', newzealand: 'south', southafrica: 'south', isleofman: 'south', chile: 'south', argentina: 'south', peru: 'andes', bolivia: 'andes', colombia: 'andes' }, BIG = /shelter|kiosk|column|stall|cafe|vending|rugs/;
export const furnitureSet = (country, id = '') => (String(id).startsWith('paris') ? SETS.paris : SETS[OF[country] || country]) || null;

const h01 = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };

/** skip: [[fromM, toM, side?], …] left empty (a race day's crowd and barriers); clear: [{ x, z, r }] kept clear of (lamps, trees, boards). */
export function planFurniture({ country, id = '', andenes, route, index, buildings = [], clear = [], skip = [], bridgeAt = null, everyM = 11, heightAt = null }) {
  const set = furnitureSet(country, id), out = []; if (!set || !andenes?.built) return out;
  const { built, BIN, W, end } = andenes, G = 20, key = (x, z) => `${Math.floor(x / G)},${Math.floor(z / G)}`, grid = new Map(), put = (o) => { const k = key(o.x, o.z); (grid.get(k) || grid.set(k, []).get(k)).push(o); };
  for (const b of buildings) put({ x: b.x, z: b.z, r: 0, b }); for (const c of clear) put({ x: c.x, z: c.z, r: c.r ?? .5 });
  const near = (x, z) => { const o = [], i = Math.floor(x / G), j = Math.floor(z / G); for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) o.push(...(grid.get(`${i + a},${j + b}`) || [])); return o; };
  const inHouse = (b, x, z, m) => {
    if (b.w) { const dx = x - b.x, dz = z - b.z; return Math.abs(dx * b.fx + dz * b.fz) < b.d / 2 + m && Math.abs(-dx * b.fz + dz * b.fx) < b.w / 2 + m; }   // (a front-row house)
    if (!b.pts) return Math.hypot(x - b.x, z - b.z) < b.r * .75 + m;
    let c = false; for (let i = 0, j = b.pts.length - 1; i < b.pts.length; j = i++) { const [u, v] = b.pts[i], [p, q] = b.pts[j]; if ((v > z) !== (q > z) && x < (p - u) * (z - v) / (q - v) + u) c = !c; const L = Math.hypot(p - u, q - v) || 1, t = Math.max(0, Math.min(1, ((x - u) * (p - u) + (z - v) * (q - v)) / L / L)); if (Math.hypot(u + (p - u) * t - x, v + (q - v) * t - z) < m) return true; } return c;
  };
  for (const side of [0, 1]) {
    const sg = side ? 1 : -1, last = {};
    for (let s = Math.max(andenes.fromM, 12) + side * 5; s < end - 8; s += everyM * (.7 + .6 * h01(s, side))) {
      if (!built[side][Math.floor(s / BIN)] || skip.some(([a, b, only]) => s > a - 6 && s < b + 6 && (!only || (only === 'right') === !!side))) continue;
      const ok = set.filter(([n, , , gap]) => s - (last[n] ?? -1e9) > gap), total = ok.reduce((v, q) => v + q[1], 0); if (!ok.length || h01(s * 1.7, side + 3) < .12) continue;
      let pick = h01(s * .37, side + 9) * total, it = ok[0]; for (const q of ok) if ((pick -= q[1]) <= 0) { it = q; break; }
      const [n, , where] = it, [half, back, front] = STREET_MODELS[`sf_${n}`], big = BIG.test(n), span = Math.ceil((half + .3) / BIN), k = Math.floor(s / BIN);
      let free = true; for (let q = -span; q <= span; q++) if (!built[side][k + q]) free = false; if (!free) continue;
      // at the kerb: its front 45 cm in (a shelter or a kiosk needs a wide walk); against the houses: at the walk's far edge, then beyond it
      const tries = where === 'k' ? [ROAD_HALF + .45 + front] : [ROAD_HALF + W + .9 - back, ROAD_HALF + W + .2 - back, ROAD_HALF + W - .1 + back];
      for (const lat of tries) {
        if (lat - front < ROAD_HALF + .4 || where === 'k' && big && lat - back > ROAD_HALF + W + .5) continue;
        const f = roadFrame(route, index, s, sg * lat), p = f.position, rx = f.right.x * -sg, rz = f.right.z * -sg, beyond = lat - back > ROAD_HALF + W + .05;
        if (bridgeAt?.(p.x, p.z, 4) || [-1, 0, 1].some((e) => streetDist(index, p.x + rx * front + f.right.z * e * half, p.z + rz * front - f.right.x * e * half) < ROAD_HALF + .3)) continue;
        const ground = heightAt ? heightAt(p.x, p.z) : p.y; if (beyond && Math.abs(ground - p.y) > .3) continue;
        const around = near(p.x, p.z), pts = [[0, 0], [-half, front], [half, front], [-half, back], [half, back]].map(([a, b]) => [p.x + f.right.z * a + rx * b, p.z - f.right.x * a + rz * b]);
        if (around.some((o) => (o.b ? pts.some(([x, z]) => inHouse(o.b, x, z, .12)) : Math.hypot(o.x - p.x, o.z - p.z) < o.r + Math.max(half, .5) + .5))) continue;
        out.push({ asset: `sf_${n}`, x: p.x, y: beyond ? Math.max(ground + .04, Math.min(p.y + .14, ground + .16)) : p.y + .14, z: p.z, rot: Math.atan2(-rx, -rz), s, side }); put({ x: p.x, z: p.z, r: Math.max(half, .4) }); last[n] = s; break;
      }
    }
  }
  return out.sort((a, b) => a.s - b.s);
}

/** A race day's close crowds and barriers: no furniture among them. */
export const crowded = (day) => [...(day?.crowd || []).filter((c) => (c.rows || 1) >= 2 && (c.perM || 0) >= .4), ...(day?.barriers || [])].map((c) => [c.fromM, c.toM, c.sides]);

export class StreetFurniture {
  constructor(parent, kits, list, { low = false, night = 0 } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Street furniture'; parent.add(this.group); this.kits = kits; this.low = low; this.reachM = low ? 110 : 190;
    this.material = frontMaterial(false, night); this.chunks = new Map(); this.t = 0; this.count = list.length;
    for (const p of list) { const k = Math.floor(p.s / CHUNK); const c = this.chunks.get(k) || this.chunks.set(k, { items: [], mesh: null, x: 0, z: 0 }).get(k); c.items.push(p); }
    for (const c of this.chunks.values()) { for (const p of c.items) { c.x += p.x / c.items.length; c.z += p.z / c.items.length; } c.r = Math.max(...c.items.map((p) => Math.hypot(p.x - c.x, p.z - c.z))) + 3; }
  }

  _build(c) {
    const gs = c.items.map((p) => [p, this.kits.get(p.asset + (this.low ? '-lod1' : ''))]).filter(([, g]) => g), N = gs.reduce((v, [, g]) => v + g.attributes.position.count, 0), P = new Float32Array(N * 3), Q = new Float32Array(N * 3), C = new Float32Array(N * 3), X = new Float32Array(N); let i = 0;
    for (const [p, g] of gs) {
      const a = g.attributes, co = Math.cos(p.rot), si = Math.sin(p.rot), fx = g.userData.fx;
      for (let k = 0; k < a.position.count; k++, i++) {
        const x = a.position.getX(k), z = a.position.getZ(k), u = a.normal.getX(k), w = a.normal.getZ(k);
        P[i * 3] = p.x - c.x + x * co + z * si; P[i * 3 + 1] = p.y + a.position.getY(k); P[i * 3 + 2] = p.z - c.z - x * si + z * co; Q[i * 3] = u * co + w * si; Q[i * 3 + 1] = a.normal.getY(k); Q[i * 3 + 2] = -u * si + w * co;
        C[i * 3] = a.color.getX(k); C[i * 3 + 1] = a.color.getY(k); C[i * 3 + 2] = a.color.getZ(k); X[i] = fx ? fx[k] : 0;
      }
    }
    const g = new THREE.BufferGeometry(); for (const [n, b, k] of [['position', P, 3], ['normal', Q, 3], ['color', C, 3], ['aFx', X, 1]]) g.setAttribute(n, new THREE.BufferAttribute(b, k));
    const m = new THREE.Mesh(g, this.material); m.position.set(c.x, 0, c.z); m.name = 'Street furniture'; m.castShadow = !this.low; m.receiveShadow = true; g.computeBoundingSphere(); return m;
  }

  tick(camera, force = false) {
    if (!camera || !force && this.t++ % 15) return; const { x, z } = camera.position || camera; let made = 0;
    for (const c of this.chunks.values()) {
      const d = Math.hypot(c.x - x, c.z - z) - c.r;
      if (d < this.reachM && !c.mesh && (force || made++ < 1)) this.group.add(c.mesh = this._build(c));
      else if (d > this.reachM + 40 && c.mesh) { c.mesh.removeFromParent(); c.mesh.geometry.dispose(); c.mesh = null; }
    }
  }

  dispose() { for (const c of this.chunks.values()) if (c.mesh) c.mesh.geometry.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
