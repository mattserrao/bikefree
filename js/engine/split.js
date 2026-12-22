// One instanced mesh laid along a whole route, cut into square cells so that only what is near is drawn.
import * as THREE from '../../vendor/three.js';

export function splitInstances(mesh, cell = 400) {
  const by = new Map(), M = new THREE.Matrix4(), C = new THREE.Color(), out = [];
  for (let i = 0; i < mesh.count; i++) { mesh.getMatrixAt(i, M); const k = `${Math.floor(M.elements[12] / cell)},${Math.floor(M.elements[14] / cell)}`; (by.get(k) || by.set(k, []).get(k)).push(i); }
  for (const ids of by.values()) {
    const m = new THREE.InstancedMesh(mesh.geometry, mesh.material, ids.length); ids.forEach((i, n) => { mesh.getMatrixAt(i, M); m.setMatrixAt(n, M); if (mesh.instanceColor) { mesh.getColorAt(i, C); m.setColorAt(n, C); } });
    m.name = mesh.name; m.castShadow = mesh.castShadow; m.receiveShadow = mesh.receiveShadow; m.customDepthMaterial = mesh.customDepthMaterial; m.position.copy(mesh.position); m.quaternion.copy(mesh.quaternion); m.scale.copy(mesh.scale); m.matrixAutoUpdate = false; m.updateMatrix(); m.computeBoundingSphere(); out.push(m);
  }
  return out;
}
/** Show only the pieces within reach m of the eye. */
export function nearOnly(list, eye, reach) { for (const m of list) { const s = m.boundingSphere || m.geometry.boundingSphere; m.visible = !s || Math.hypot(s.center.x - eye.x, s.center.z - eye.z) < reach + s.radius; } }
