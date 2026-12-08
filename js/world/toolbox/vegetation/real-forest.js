// [tree-lab → Long Valley, 8 Dec 2026] (user: "Load the new trees into Long Valley so I can test ride for performance
// changes") The Tree Lab's realistic trees (real-trees.js, real-impostors.js) in a whole map, in place of the tree
// engine's own: ?realtrees in the app's URL (any graph map; made for Long Valley).
//
// How it sits on the tree engine (tree-engine.js), which stays the map's bookkeeper:
//   - every tile still goes through engine.setTile (its rules thin and size the trees as before), then the trees whose
//     species has a realistic stand-in (REAL_OF) are taken out of the engine's tile and planted here instead — the
//     same places, heights and turns. The rest (the understory, small ornamentals, willows, snags) stay the engine's;
//   - engine.tick then re-sorts only what it still draws; this forest's update() follows it each frame;
//   - the crowns (canopy shade, the canopy's sky light) come from both: engine.crownsNear / crownDiscs wrapped.
//
// Drawing: a tree's full model inside ~SWAP (120) m of the camera (its own distance ± 15 %, a dissolve band — REAL_LOD),
// in view; every tree's hemi-octahedral impostor always in one instanced draw, the impostor shader dropping the ones
// still inside their swap (collapsed in the vertex shader: no fragment work). The impostors are rewritten only when the
// tiles change; the near list each time the camera has moved 2 m.
import * as THREE from '../../../../vendor/three.js';
import { makeRealTrees, realTreeMesh, realTreeTexturesReady, REAL_LOD, REAL_WIND, REAL_FOLIAGE } from './real-trees.js';
import { bakeRealImpostors, REAL_NOW } from './real-impostors.js';

/** The engine's species → the realistic species that stands in for it (null: kept as the engine's). */
export function realOf(sp) {
  if (/spruce|hemlock|fir$/.test(sp)) return 'spruce';
  if (/pine/.test(sp)) return 'whitepine';
  if (/^birch/.test(sp)) return 'birch';
  if (/palm/.test(sp)) return 'palm';
  if (/oak|hickory|whiteash|beech|cottonwood|^elm|chestnut/.test(sp)) return 'redoak';
  if (/sugarmaple|redmaple|basswood|blackcherry|plane|tupelo|ginkgo|selm|aash/.test(sp)) return 'sugarmaple';
  return null;
}

// (user, 8 Dec ride: "LOD change needs to happen further away from the rider": 70 → 120 m, its dissolve over 24 m;
//  ?realswap=<m> to try others. The full models cast shadows within SHADOW m, the impostors beyond: real-impostors.js)
const P = typeof location !== 'undefined' ? new URLSearchParams(location.search) : new URLSearchParams();
const SWAP = Math.max(30, Math.min(300, +P.get('realswap') || 120)), BAND = 24, SHADOW = 60, STEP = 2;
// ([photo look, 8 Dec] the reference photos' woods are closed stands, one canopy: the map's rules thin every planting to
//  half. In the woods' land cover each tree gets DENSE more beside it (?realdense=0–3, default 1), a little smaller)
const DENSE = Math.max(0, Math.min(3, P.has('realdense') ? +P.get('realdense') : 1)), WOODS = 2;
const hash = (x, z) => { const s = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return s - Math.floor(s); };

export class RealForest {
  /** Hook into a tree engine now (synchronously: no tile missed); draws once the textures and the bake are ready. */
  // (pending: the tile keys the engine was handed before this module had loaded — taken over now)
  static attach(world, engine, { tier = 'balanced', variants = 3, pending = [] } = {}) {
    const f = new RealForest(world, engine);
    for (const key of pending) f._take(key);
    f.ready = realTreeTexturesReady().then(() => f._build(tier, variants)).catch((e) => console.warn('real trees:', e));
    return f;
  }

  constructor(world, engine) {
    this.world = world; this.engine = engine; this.renderer = world.renderer;
    this.tiles = new Map(); this.tileVersion = 0;
    this.group = new THREE.Group(); this.group.name = 'Real trees (?realtrees)';
    engine.group.parent ? engine.group.parent.add(this.group) : world.scene.add(this.group);
    this.pools = new Map(); this.stats = { trees: 0, near: 0, far: 0, triangles: 0 };
    this._frustum = new THREE.Frustum(); this._m = new THREE.Matrix4(); this._sphere = new THREE.Sphere();
    this._dirty = false; this._at = null; this._lastFar = -1e9;
    REAL_FOLIAGE.uTrans.value = .35; REAL_FOLIAGE.uLeafK.value = .9;   // (as the lab's Long Valley look)
    REAL_LOD.uBand.value = BAND; REAL_LOD.uShadow.value = SHADOW;
    const E = engine, setTile = E.setTile.bind(E), removeTile = E.removeTile.bind(E), tick = E.tick.bind(E);
    const crownsNear = E.crownsNear.bind(E), crownDiscs = E.crownDiscs.bind(E), dispose = E.dispose.bind(E);
    E.setTile = (key, trees) => { setTile(key, trees); this._take(key); };
    E.removeTile = (key) => { removeTile(key); if (this.tiles.delete(key)) { this._dirty = true; this.tileVersion++; } };
    E.tick = (camera) => { tick(camera); this.update(camera); };
    E.crownsNear = (x, z, R) => crownsNear(x, z, R).concat(this.crownsNear(x, z, R));
    E.crownDiscs = function* (x, z, R) { yield* crownDiscs(x, z, R); yield* E._real.crownDiscs(x, z, R); };
    E.dispose = () => { dispose(); this.dispose(); };
    const tv = Object.getOwnPropertyDescriptor(E, 'tileVersion');
    if (!tv || tv.writable) { let v = E.tileVersion || 0; Object.defineProperty(E, 'tileVersion', { get: () => v + this.tileVersion, set: (n) => { v = n; }, configurable: true }); }
    E._real = this;
  }

  /** Move the stand-in species out of the engine's tile `key` into this forest. */
  _take(key) {
    const list = this.engine.tiles.get(key); if (!list) return;
    const mine = [], born = this.far && !this.tiles.has(key) ? performance.now() / 1000 : -99;   // (a tile re-sent: no fade again)
    let k = 0;
    for (const t of list) {
      const name = t.e?.nearOnly ? null : realOf(t.sp);
      if (!name) { list[k++] = t; continue; }
      // (the crown, for the canopy's shade and light, from the engine's own model: as crownsNear works it out)
      const lb = t.e.leafBox || t.e.box, sy = t.sy ?? t.s, top = lb.max.y * sy, bot = Math.max(0, (t.e.leafBox ? lb.min.y : lb.max.y * .34) * sy);
      const r = Math.max(lb.max.x - lb.min.x, lb.max.z - lb.min.z) * .5 * t.s;
      mine.push({ born, name, v: Math.floor(hash(t.x, t.z) * 97), x: t.x, y: t.y, z: t.z, rot: t.rot || 0, h: t.h, crown: top - bot >= 1.5 ? { r: r * .85, cy: (top + bot) / 2, ry: (top - bot) / 2, cb: bot + (top - bot) * .15 } : null });
    }
    list.length = k; list._bb = null; list._settled = 0;
    // (the woods closed up: DENSE neighbours for each tree standing in woods, on woods, each its own species of the same mix)
    const city = this.world.city, gh = this.world._groundH?.bind(this.world);
    if (DENSE && city?.landAt && gh) {
      const n0 = mine.length;
      for (let i = 0; i < n0; i++) {
        const t = mine[i]; if (city.landAt(t.x, t.z) !== WOODS) continue;
        for (let d = 0; d < DENSE; d++) {
          const h1 = hash(t.x + d * 7.1, t.z - d * 3.3), h2 = hash(t.z + d * 1.7, t.x + 11), a = h1 * 6.283, r = 3.6 + h2 * 3.2;
          const x = t.x + Math.cos(a) * r, z = t.z + Math.sin(a) * r;
          if (city.landAt(x, z) !== WOODS || city.inWater?.(x, z)) continue;
          const o = mine[Math.floor(hash(x, z) * n0)], k2 = .72 + hash(z, x) * .26;
          mine.push({ born, name: o.name, v: Math.floor(hash(z, x) * 97), x, y: gh(x, z) - .1, z, rot: h2 * 6.283, h: t.h * k2, crown: t.crown && { r: t.crown.r * k2, cy: t.crown.cy * k2, ry: t.crown.ry * k2, cb: t.crown.cb * k2 } });
        }
      }
    }
    if (mine.length) { this.tiles.set(key, mine); mine._bb = bounds(mine); this._dirty = true; this.tileVersion++; if (this.kit) this._fit(mine); }
    else if (this.tiles.delete(key)) { this._dirty = true; this.tileVersion++; }
  }

  async _build(tier, variants) {
    if (this.disposed) return;
    this.kit = makeRealTrees({ variants });
    this.imp = bakeRealImpostors(this.renderer, this.kit, { tier });
    for (const list of this.tiles.values()) this._fit(list);
    this.far = this.imp.mesh(1024); this.group.add(this.far);
    // ([LV ride] "stuttering": a species' first trees inside the swap built its meshes and compiled their programs —
    //  colour and shadow — mid-ride. Every species' pool now made here, each with one tree far under the ground, so the
    //  programs compile while the map loads)
    for (const key of this.imp.entries.keys()) { const g = this._pool(key, 48), m = new THREE.Matrix4().makeTranslation(0, -9000, 0); for (const im of [g.userData.wood, g.userData.leaves]) { im.setMatrixAt(0, m); im.count = 1; im.instanceMatrix.needsUpdate = true; } g.userData.sc = 1; }
    try { this.renderer.compile(this.world.scene, this.world.camera); } catch { /* (compiled on first draw instead) */ }
    this._warm = 20;   // (frames the placeholders stay, for the shadow pass's programs: renderer.compile doesn't make those)
    try { this.calibration = this.imp.calibrate(this.renderer, this.world.scene, SWAP); } catch (e) { console.warn('real trees: calibration', e); }
    this._dirty = true; this._at = null;
    console.log(`[real trees] ${this.count()} trees in ${this.tiles.size} tiles · far atlas ${this.imp.atlasMB} MB (${tier})`);
  }

  /** Each tree's scale: its engine height over the realistic model's, and its variant/key. */
  _fit(list) {
    for (const t of list) {
      const sp = this.kit.species[t.name], n = sp.variants.length;
      t.key = `${t.name}:${t.v % n}`;
      const top = this.imp.entries.get(t.key)?.top || 20;
      t.s = Math.min(1.6, Math.max(.45, (t.h || top) / top));
    }
  }

  count() { let n = 0; for (const l of this.tiles.values()) n += l.length; return n; }

  _pool(key, need) {
    let g = this.pools.get(key);
    if (g && g.userData.cap >= need) return g;
    const cap = Math.max(16, Math.ceil(need * 1.5)), [name, v] = key.split(':');
    if (g) { g.removeFromParent(); g.userData.wood.dispose(); g.userData.leaves.dispose(); }
    g = realTreeMesh(this.kit, name, +v, { instances: cap, shadows: true }); g.userData.cap = cap; g.userData.sc = 0;
    // (the shadow pass draws only the first userData.sc instances: the trees within SHADOW m, listed first)
    for (const im of [g.userData.wood, g.userData.leaves]) { im.onBeforeShadow = () => { im._n = im.count; im.count = Math.min(im._n, g.userData.sc); }; im.onAfterShadow = () => { im.count = im._n; }; }
    this.pools.set(key, g); this.group.add(g);
    return g;
  }

  _rebuildFar() {
    const n = this.count();
    if (n > this.far.geometry.attributes.iA.count) { this.far.removeFromParent(); this.far.geometry.dispose(); this.far = this.imp.mesh(Math.ceil(n * 1.4)); this.group.add(this.far); }
    let k = 0;
    for (const list of this.tiles.values()) for (const t of list) this.far.setTree(k++, t.key, t.x, t.y, t.z, t.rot, t.s, t.born);
    this.far.commit(k);
    this.stats.far = k;
  }

  update(camera) {
    if (!this.far) return;
    const c = camera.position, now = performance.now() / 1000;
    REAL_NOW.value = now; REAL_LOD.uSwap.value = SWAP; REAL_LOD.uBand.value = BAND; REAL_LOD.uShadow.value = SHADOW; REAL_LOD.uView.value.copy(c); REAL_WIND.uTime.value = now;
    const sun = this.world.sun, hemi = this.world.hemi;
    if (sun) { const d = (this._sd ||= new THREE.Vector3()).copy(sun.position).sub(sun.target.position).normalize(); this.imp.light(d, (this._sc ||= new THREE.Color()).copy(sun.color).multiplyScalar(sun.intensity / 3), hemi?.color || new THREE.Color(.6, .7, .9), hemi?.groundColor || new THREE.Color(.3, .3, .2)); }
    // (the impostors: rewritten when tiles came or went — at most twice a second)
    if (this._dirty && now - this._lastFar > .5) { this._dirty = false; this._lastFar = now; this._rebuildFar(); this._at = null; }
    camera.getWorldDirection(this._dir ||= new THREE.Vector3());
    if (this._at && this._at.distanceToSquared(c) < STEP * STEP && this._dir.dot(this._lastDir) > .995 && !(this._warm > 0)) return;
    (this._at ||= new THREE.Vector3()).copy(c); (this._lastDir ||= new THREE.Vector3()).copy(this._dir);
    this._m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); this._frustum.setFromProjectionMatrix(this._m);
    const reach = SWAP * 1.16 + REAL_LOD.uBand.value + 4, byKey = new Map();
    for (const list of this.tiles.values()) {
      const b = list._bb; if (b && (Math.abs(c.x - b.cx) > reach + b.hx || Math.abs(c.z - b.cz) > reach + b.hz)) continue;
      for (const t of list) {
        const dx = t.x - c.x, dz = t.z - c.z, d = Math.sqrt(dx * dx + dz * dz);
        if (d > reach) continue;
        // (in view — or within SHADOW m, out of view too: its shadow may fall in view)
        if (d > SHADOW) { this._sphere.center.set(t.x, t.y + t.h * .5, t.z); this._sphere.radius = t.h * .6 + 4; if (!this._frustum.intersectsSphere(this._sphere)) continue; }
        t._d = d;
        let a = byKey.get(t.key); if (!a) byKey.set(t.key, (a = [])); a.push(t);
      }
    }
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);
    let near = 0, tris = 0;
    if (this._warm > 0) this._warm--;
    for (const [key, g] of this.pools) if (!byKey.has(key) && !(this._warm > 0)) { g.userData.wood.count = 0; g.userData.leaves.count = 0; g.userData.sc = 0; }
    for (const [key, a] of byKey) {
      const g = this._pool(key, a.length), W = g.userData.wood, L = g.userData.leaves;
      a.sort((p1, p2) => p1._d - p2._d); let sc = 0; while (sc < a.length && a[sc]._d < SHADOW) sc++; g.userData.sc = sc;
      a.forEach((t, i) => { q.setFromAxisAngle(Y, t.rot); p.set(t.x, t.y, t.z); s.setScalar(t.s); m.compose(p, q, s); W.setMatrixAt(i, m); L.setMatrixAt(i, m); });
      W.count = L.count = a.length; W.instanceMatrix.needsUpdate = L.instanceMatrix.needsUpdate = true;
      tris += (W.geometry.index.count + L.geometry.index.count) / 3 * a.length; near += a.length;
    }
    this.stats = { trees: this.count(), near, far: this.stats.far, triangles: tris };
  }

  crownsNear(x, z, R) {
    const out = [];
    for (const list of this.tiles.values()) {
      const b = list._bb; if (b && (Math.abs(b.cx - x) > R + b.hx || Math.abs(b.cz - z) > R + b.hz)) continue;
      for (const t of list) { const c = t.crown; if (!c || Math.abs(t.x - x) > R || Math.abs(t.z - z) > R) continue; out.push({ x: t.x, y: t.y, z: t.z, r: c.r, cy: c.cy, ry: c.ry, cb: c.cb, dens: .92 }); }
    }
    return out;
  }
  *crownDiscs(x, z, R) {
    const o = [0, 0, 0, .92];
    for (const list of this.tiles.values()) {
      const b = list._bb; if (b && (Math.abs(b.cx - x) > R + b.hx || Math.abs(b.cz - z) > R + b.hz)) continue;
      for (const t of list) { const c = t.crown; if (!c || Math.abs(t.x - x) > R || Math.abs(t.z - z) > R) continue; o[0] = t.x; o[1] = t.z; o[2] = c.r; yield o; }
    }
  }

  dispose() {
    this.disposed = true; this.group.removeFromParent();
    for (const g of this.pools.values()) { g.userData.wood.dispose(); g.userData.leaves.dispose(); }
    this.far?.geometry.dispose(); this.imp?.dispose?.();
  }
}

function bounds(list) {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const t of list) { x0 = Math.min(x0, t.x); x1 = Math.max(x1, t.x); z0 = Math.min(z0, t.z); z1 = Math.max(z1, t.z); }
  return { cx: (x0 + x1) / 2, cz: (z0 + z1) / 2, hx: (x1 - x0) / 2 + 12, hz: (z1 - z0) / 2 + 12 };
}
