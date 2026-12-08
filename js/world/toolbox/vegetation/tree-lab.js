// The Tree Lab (tree-lab-test, 8 Dec 2026 — user: "create a tree spawn so we can go back and forth improving them
// rapidly"): the realistic trees (real-trees.js) set out where they can be judged as a rider sees them —
//   tools/tree-lab.html   a clearing with a road; the species along it at every distance, in groves behind, or side
//                         by side; ride / hill / lineup / orbit cameras; time of day, wind; the current game trees on
//                         the other side of the road to compare; live draw calls, triangles and frame time
//   spawnTreeLab(world)   the same trees planted along the road ahead of the rider in a real map (Long Valley:
//                         ?treelab in the app's URL, or from the console / a snapshot's --eval)
import * as THREE from '../../../../vendor/three.js';
import { makeRealTrees, realTreeMesh, realTreeTexturesReady, REAL_WIND, REAL_FOLIAGE, REAL_LOD, SPECIES } from './real-trees.js';
import { bakeRealImpostors } from './real-impostors.js';
import { randomSequence } from '../core/random.js';

export const LAB_SPECIES = Object.keys(SPECIES);

/**
 * Plant `list` ([{ name, v, x, y, z, rot, s }]) as instanced meshes (one pair per species and shape) under a group.
 * Returns { group, stats: { trees, triangles } }.
 */
export function plant(kit, list, { shadows = true } = {}) {
  const group = new THREE.Group(); group.name = 'Tree Lab trees';
  const by = new Map();
  for (const t of list) { const k = `${t.name}:${t.v % kit.species[t.name].variants.length}`; if (!by.has(k)) by.set(k, []); by.get(k).push(t); }
  let tris = 0;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), Yax = new THREE.Vector3(0, 1, 0);
  for (const [k, ts] of by) {
    const [name, v] = k.split(':');
    const g = realTreeMesh(kit, name, +v, { instances: ts.length, shadows });
    ts.forEach((t, i) => { q.setFromAxisAngle(Yax, t.rot); p.set(t.x, t.y, t.z); s.setScalar(t.s); m.compose(p, q, s); g.userData.wood.setMatrixAt(i, m); g.userData.leaves.setMatrixAt(i, m); });
    for (const mm of [g.userData.wood, g.userData.leaves]) { mm.count = ts.length; mm.instanceMatrix.needsUpdate = true; tris += (mm.geometry.index.count / 3) * ts.length; }
    group.add(g);
  }
  group.onBeforeRender = () => { REAL_WIND.uTime.value = performance.now() / 1000; };
  // (onBeforeRender runs for meshes, not groups: the first mesh carries the clock)
  const first = group.children[0]?.children[0]; if (first) first.onBeforeRender = () => { REAL_WIND.uTime.value = performance.now() / 1000; };
  return { group, stats: { trees: list.length, triangles: tris } };
}

/**
 * A planting plan for the lab. layout: 'road' (an avenue both sides of a road running toward −z, groves behind it, out
 * to 600 m), 'lineup' (each species side by side across the view), 'forest' (a closed stand round the road).
 * side: 1 right only, −1 left only, 0 both. Returns [{ name, v, x, y, z, rot, s }].
 */
export function labPlan(layout, species, { side = 0, seed = 1 } = {}) {
  const r = randomSequence(seed), out = [], S = species.length ? species : LAB_SPECIES;
  const pick = (i) => S[i % S.length], sides = side ? [side] : [-1, 1];
  const t = (name, x, z, i) => out.push({ name, v: Math.floor(r() * 3), x, y: 0, z, rot: r() * 6.283, s: .9 + r() * .2, i });
  if (layout === 'lineup') { S.forEach((n, i) => t(n, (i - (S.length - 1) / 2) * 13, -30, i)); return out; }
  let i = 0;
  if (layout === 'forest') {
    for (let z = -8; z > -400; z -= 5.5) for (const sd of sides) for (let x = 7; x < 90; x += 5.5 + r() * 3) t(pick(i++ + Math.floor(r() * 2)), sd * (x + r() * 2), z + r() * 3, i);
    return out;
  }
  // road: an avenue every ~10 m each side, then groves in the fields behind
  for (let z = -6; z > -620; z -= 9 + r() * 4) for (const sd of sides) t(pick(i++), sd * (7 + r() * 3), z, i);
  for (let g = 0; g < 26; g++) {
    const sd = sides[g % sides.length], cz = -30 - g * 22 - r() * 10, cx = sd * (35 + r() * 60), sp = pick(g + 2);
    for (let k = 0; k < 12; k++) t(sp, cx + (r() - .5) * 26, cz + (r() - .5) * 26, i++);
  }
  return out;
}

/**
 * Plant the lab's trees along the road ahead of the rider in a real map (a graph world: Long Valley, CNY …): an
 * avenue of the species from `ahead[0]` to `ahead[1]` m, each side, `off` m out from the road's centre, on the ground.
 * Returns the group (in world.scene).
 */
export function spawnTreeLab(world, { species = LAB_SPECIES, ahead = [15, 420], step = 11, off = [8, 13], variants = 3, translucency = .35, leafK = .9 } = {}) {
  // (a map's warm, low sun through the leaves: less translucency than the lab's midday; its lighting a little brighter)
  REAL_FOLIAGE.uTrans.value = translucency; REAL_FOLIAGE.uLeafK.value = leafK;
  const kit = world._treeLabKit ||= makeRealTrees({ variants });
  const r = randomSequence(7), out = { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() }, list = [];
  let i = 0;
  for (let s = world.p + ahead[0]; s < world.p + ahead[1]; s += step) {
    world._place(s, 0, out);
    const f = out.flat.lengthSq() > 1e-6 ? out.flat.clone().normalize() : new THREE.Vector3(0, 0, -1), side = new THREE.Vector3(-f.z, 0, f.x);
    for (const sd of [-1, 1]) {
      const d = off[0] + r() * (off[1] - off[0]), x = out.pos.x + side.x * sd * d, z = out.pos.z + side.z * sd * d;
      const y = world._groundH?.(x, z) ?? out.pos.y;
      list.push({ name: species[i++ % species.length], v: Math.floor(r() * variants), x, y: y - .15, z, rot: r() * 6.283, s: .9 + r() * .2 });
    }
  }
  world._treeLab?.removeFromParent();
  return LodForest.create(world.renderer, kit, list, { swap: 70 }).then((f) => {
    world.scene.add(f.group); world._treeLab = f.group; world._treeLabForest = f;
    const sync = () => { f.update(world.camera); const sun = world.sun; if (sun) { const d = sun.position.clone().sub(sun.target.position).normalize(); f.imp.light(d, sun.color.clone().multiplyScalar(sun.intensity / 3), world.hemi?.color || new THREE.Color(.6, .7, .9), world.hemi?.groundColor || new THREE.Color(.3, .3, .2)); } };
    f.far.onBeforeRender = sync; for (const g of f.pools.values()) g.userData.leaves.onBeforeRender = sync; sync();
    console.log(`[tree lab] ${f.stats.trees} trees: ${f.stats.near} near, ${f.stats.far} far`);
    return f.group;
  });
}

/**
 * [tree-lab] Trees with a far version: each tree its full model within `swap` m of the camera (± a jitter of its own,
 * so the swaps don't make a ring) and its hemi-octahedral impostor beyond. update(camera) re-sorts when the camera has
 * moved a couple of metres. The bake waits for the textures (async: `await LodForest.create(…)`).
 */
export class LodForest {
  static async create(renderer, kit, list, { swap = 70, shadows = true, tier = 'balanced' } = {}) {
    await realTreeTexturesReady();
    const imp = (kit._imp?.tier === tier ? kit._imp : null) || (kit._imp = bakeRealImpostors(renderer, kit, { tier }));
    return new LodForest(kit, imp, list, swap, shadows);
  }
  constructor(kit, imp, list, swap, shadows) {
    this.kit = kit; this.imp = imp; this.list = list; this.swap = swap;
    this.group = new THREE.Group(); this.group.name = 'Tree Lab trees (LOD)';
    this.pools = new Map();
    for (const t of list) { t.key = `${t.name}:${t.v % kit.species[t.name].variants.length}`; t.j = (((t.x * 12.9898 + t.z * 78.233) * 43758.5453) % 1 + 1) % 1; }
    const counts = new Map(); for (const t of list) counts.set(t.key, (counts.get(t.key) || 0) + 1);
    for (const [key, n] of counts) { const [name, v] = key.split(':'); const g = realTreeMesh(kit, name, +v, { instances: n, shadows }); this.pools.set(key, g); this.group.add(g); }
    this.far = imp.mesh(list.length); this.group.add(this.far);
    const first = this.group.children[0]?.children[0]; if (first) first.onBeforeRender = () => { REAL_WIND.uTime.value = performance.now() / 1000; };
    this.stats = { trees: list.length, near: 0, far: 0, triangles: 0 };
    this._at = null;
  }
  update(camera, force = false) {
    const c = camera.position;
    // ([tree-lab] the dissolve's distance and the riding camera, for the shaders: real-trees.js REAL_LOD)
    REAL_LOD.uSwap.value = this.swap; REAL_LOD.uView.value.copy(c);
    if (!force && this._at && this._at.distanceToSquared(c) < 4) return;
    (this._at ||= new THREE.Vector3()).copy(c);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), Yax = new THREE.Vector3(0, 1, 0);
    const n = new Map(); let k = 0, near = 0, tris = 0;
    for (const t of this.list) {
      const d = Math.hypot(t.x - c.x, t.z - c.z);
      // (a tree is in both lists through its dissolve band: the shaders pick each pixel's side — the bands' bounds here
      //  are wide enough for any tree's own swap distance, which the shaders work out from its position)
      const B = REAL_LOD.uBand.value;
      if (d > this.swap * .84) this.far.setTree(k++, t.key, t.x, t.y, t.z, t.rot, t.s);
      if (d < this.swap * 1.16 + B) {
        const g = this.pools.get(t.key), i = n.get(t.key) || 0; n.set(t.key, i + 1);
        q.setFromAxisAngle(Yax, t.rot); p.set(t.x, t.y, t.z); s.setScalar(t.s); m.compose(p, q, s);
        g.userData.wood.setMatrixAt(i, m); g.userData.leaves.setMatrixAt(i, m); near++;
      }
    }
    for (const [key, g] of this.pools) {
      const c2 = n.get(key) || 0;
      for (const mm of [g.userData.wood, g.userData.leaves]) { mm.count = c2; mm.instanceMatrix.needsUpdate = true; tris += mm.geometry.index.count / 3 * c2; }
    }
    this.far.commit(k);
    this.stats = { trees: this.list.length, near, far: k, triangles: tris + k * 2 };
  }
}
