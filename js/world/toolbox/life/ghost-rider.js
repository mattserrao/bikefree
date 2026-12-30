// [1.3.2] The ghost (owner: "Ghost rider: your PB on a segment, your best time on a route; the gap on screen"): a
// see-through rider riding your best effort beside you. The app says where it is (js/app/ghost-ui.js: a route metre or
// a path metre, as the race's riders); this draws it — the app's rider model (passed in: the toolbox imports nothing of
// the app's world), its materials made see-through and pale, no shadow, a lane's width to the left of your line (straight ahead it would hide behind you).
//
//   const G = new GhostRider(world, { loadRider });   G.tick(dt, src, place, follow)   src: { pos, speed, cadence, kit } | null
//   G.dispose()
import * as THREE from '../../../../vendor/three.js';
import { ROAD_WIDTH, leanAlong, stepLean } from '../core/road-frame.js';
const _l = { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };

export const GHOST = { lane: 0.22 - 1.3 / ROAD_WIDTH, opacity: 0.42, tint: '#bfe3ff' };
const _o = { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };

export class GhostRider {
  constructor(world, { loadRider } = {}) {
    this.world = world; this.model = null; this.ps = null; this.crank = 0; this.sf = null; this.kitKey = null; this.disposed = false;
    loadRider?.().then((m) => {
      if (this.disposed) { m.dispose(); return; }
      this.model = m; m.group.name = 'Ghost rider'; m.group.visible = false; world.scene.add(m.group);
    }).catch((err) => world.log?.('3d', `Ghost model: ${err.message}`, 'debug'));
  }

  /** Every mesh of the model (its bike's variants too, as they load): see-through, pale, no shadow. */
  _ghostly() {
    this.model.group.traverse((o) => {
      if (!o.material || o.userData.ghost) return;
      const ms = [].concat(o.material);
      for (const m of ms) { m.transparent = true; m.opacity = GHOST.opacity; m.depthWrite = false; if (m.emissive) { m.emissive.set(GHOST.tint); m.emissiveIntensity = .35; } m.needsUpdate = true; }
      o.castShadow = false; o.receiveShadow = false; o.renderOrder = 5; o.userData.ghost = true;
      if (o.name === 'rider-ground-shadow') o.visible = false;
    });
  }

  tick(dt, src, place, follow) {
    if (this.disposed || !this.model) return;
    const g = this.model.group;
    if (!src) { g.visible = false; this.ps = null; return; }
    if (src.kit && this.kitKey !== src.kitKey) { this.kitKey = src.kitKey; this.model.setKit(src.kit); }
    this.ps = this.ps == null || Math.abs(this.ps - src.pos) > 80 ? src.pos : follow(this.ps, src.pos, src.speed || 0, dt);
    const p = place(this.ps, GHOST.lane, _o);
    if (!this.sf) this.sf = p.fwd.clone(); else this.sf.lerp(p.fwd, Math.min(1, dt * 8)).normalize();
    this.crank += ((src.cadence || 0) / 60) * Math.PI * 2 * Math.min(dt, .1);
    g.visible = true;
    { const lane = GHOST.lane; if (this.lt == null || (this.n = (this.n || 0) + 1) % 4 === 0) this.lt = leanAlong((s) => place(s, lane, _l), this.ps, src.speed || 0, { minS: 0 }); this.lean = stepLean(this.lean || 0, this.lt, Math.min(dt, .1)); this.model.setLean?.(this.lean); }   // [fans and animation]
    this.model.update(p.pos, this.sf, this.crank, src.speed || 0, Math.min(dt, .1), { grade: src.grade || 0, power: 0, ftp: 250, cadence: src.cadence || 0 });
    this._ghostly();
  }

  dispose() { this.disposed = true; this.model?.dispose(); this.model = null; }
}
