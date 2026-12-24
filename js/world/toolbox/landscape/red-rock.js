// Red-rock country beside a route: the free-ride map Out West's own builders (landmarks/outwest-landmarks.js: canyon walls, hoodoos, arches, buttes, a bored tunnel with galleries, a movie street, adobe), standing in a route scene. [grid replacements, 24 Dec 2026]
//   scene "redRock": { "file": "routes/scenes/rocks/<id>.json" }      a list of landmarks as in that map's heroes file ({ model: 'ow_hoodoos', points … }), written by the route's scene script
//   const R = new RedRock(parent, { heightAt, toLocal, wayDist, ground = null, uTime }); await R.load(cfg) · R.tick(time, eye) · R.dispose()
// Its rocks keep their own strata and streaks; the engine only lights them. Trees keep away by the scene's "viewLanes" (tools/kanab_scenes.py writes them). What of the range's props a route wants comes from the kits models/outwest/country*.json by "place".
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { outwestLandmarkModels } from '../landmarks/outwest-landmarks.js';

export class RedRock {
  constructor(parent, { heightAt, toLocal, wayDist, ground = null, uTime = { value: 0 } }) {
    this.group = new THREE.Group(); this.group.name = 'Red rock country'; parent.add(this.group); this.owned = []; this.lods = [];
    this.L = { heightAt, wayDist }; this.ground = ground; this.toLocal = toLocal; this.uniforms = { uTime };
  }
  async load(cfg) {
    const D = await (await fetch(new URL(`../../../../${cfg.file}`, import.meta.url))).json(); if (this.gone) return;
    this.build(D.landmarks);
  }
  /** The landmarks into the group (pure of any fetch: the tests use it). */
  build(list) {
    // nothing grows on a bored road: the landscape calls its floor paved (js/engine/under.js pavedFor)
    const bore = list.filter((l) => l.model === 'ow_tunnel').flatMap((l) => l.path.map(([a, o]) => this.toLocal(a, o))), G = this.ground;
    if (bore.length && G) { const was = G.pavedAt; G.pavedAt = (x, z) => bore.some((p) => Math.abs(p.x - x) < 7.5 && Math.abs(p.z - z) < 7.5) || !!was?.call(G, x, z); }
    const S = new MeshBuilder(), own = (x) => { this.owned.push(x); return x; }, host = { group: this.group, own, uniforms: this.uniforms, distanceLods: this.lods };
    const M = outwestLandmarkModels({ S, glows: [], local: this.toLocal, L: this.L, host });
    for (const l of list) M.models[l.model]?.(l);
    M.finish();
    if (S.i.length) { const m = new THREE.Mesh(own(S.geometry()), own(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92 }))); m.name = 'Red rock country timber'; m.castShadow = m.receiveShadow = true; this.group.add(m); }
    this.group.traverse((o) => { if (o.isMesh && !o.material.transparent) o.castShadow = o.receiveShadow = true; });
  }
  tick(time, eye) { if (eye) for (const q of this.lods) { const d = Math.max(0, Math.hypot(eye.x - q.x, eye.z - q.z) - (q.r || 0)); for (const [m, a, b] of q.bands) m.visible = d >= a && d < b; } }
  dispose() { this.gone = true; for (const o of this.owned) o.dispose?.(); this.group.removeFromParent(); }
}
