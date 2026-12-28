// The shared "is it on screen?" test the life pools and the near plant pools use when they pack their instances (culling review 4 Dec 2026).
//
// The pools (people, cyclists, cars, parked cars) are InstancedMeshes with frustumCulled off: one bounding sphere round
// every instance would always be in view. So they test each instance as they write it instead, and leave out the ones
// behind the camera or off to the side — in the main pass and in the shadow map's. The world sets the view once a
// frame, before the sims tick (inView.frame(camera)); a sim with no view set draws everything, as before.
//
//   import { inView } from './in-view.js';
//   if (!inView.sees(x, y + 1, z, 2)) continue;   // a figure: centre at hip height, ~2 m round it
import * as THREE from '../../../../vendor/three.js';

const MARGIN = 4;   // metres added to every radius: the shadow a figure casts into view, and a frame of turning

class InView {
  constructor() { this.on = false; this.minAspect = 0; this.fr = new THREE.Frustum(); this.pv = new THREE.Matrix4(); this.s = new THREE.Sphere(); this.cam = new THREE.Vector3(); this.dir = new THREE.Vector3(0, 0, -1); }
  /** Once a frame, before the sims tick. Pass null to switch the test off (everything drawn). */
  frame(camera) {
    if (!camera || !camera.projectionMatrix) { this.on = false; return this; }
    camera.updateMatrixWorld();
    // (minAspect: as if the picture were at least this wide — a photo about to be taken wider than an upright phone's screen, js/app/photo-shot.js)
    this.pv.copy(camera.projectionMatrix); if (camera.aspect < this.minAspect) this.pv.elements[0] *= camera.aspect / this.minAspect;
    this.fr.setFromProjectionMatrix(this.pv.multiply(camera.matrixWorldInverse));
    this.cam.setFromMatrixPosition(camera.matrixWorld); camera.getWorldDirection(this.dir);
    this.on = !globalThis.BF_NO_LIFE_CULL;
    return this;
  }
  /** True if a sphere at (x, y, z) of radius r (metres) is in view, or near enough (within `near`) to keep anyway. */
  sees(x, y, z, r = 2, near = 6) {
    if (!this.on) return true;
    const dx = x - this.cam.x, dz = z - this.cam.z;
    if (dx * dx + dz * dz < near * near) return true;
    this.s.center.set(x, y, z); this.s.radius = r + MARGIN;
    return this.fr.intersectsSphere(this.s);
  }
}

export const inView = new InView();
