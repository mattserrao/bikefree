// After sunset a city's road, pavements and snowbanks throw no shadow anyone can see (their kerbs are a hand high, the light comes
// from all round): a tenth of a street's shadow triangles, and a dozen draws. Only a stretch that stands over the ground, a bridge's
// deck above its river, still throws one, and only while it is near. By day all of it does, as before.
import * as THREE from '../../vendor/three.js';

const OVER = 1.6, _v = new THREE.Vector3();
/** Where a piece stands clear of the ground: a box round those of its corners, or null. */
function deckOf(o, ground) {
  const g = o.geometry, a = g.attributes.position; if (!a?.array?.length) return null; const n = g.index ? g.index.count : a.count, step = Math.max(1, Math.floor(n / 900)); let box = null;
  o.updateWorldMatrix(true, false); for (let i = 0; i < n; i += step) { _v.fromBufferAttribute(a, g.index ? g.index.getX(i) : i).applyMatrix4(o.matrixWorld); if (_v.y - ground(_v.x, _v.z) > OVER) (box ||= new THREE.Box3()).expandByPoint(_v); } return box;
}
export function avenueShade(world, eye) {
  const T = world.terrain, G = T?.avenue?.group; if (!G || !world.look2 || !T.heightAt) return; const seen = world._avenueShade ||= new Map(), dusk = !!world.look2.dusk, reach = world.sun2.shadow.camera.far * 1.6;
  G.traverse((o) => {
    if (!o.isMesh || !o.userData.engS) return; let q = seen.get(o); if (!q) { if (!o.castShadow) return; seen.set(o, q = { deck: deckOf(o, (x, z) => T.heightAt(x, z)) }); }
    o.castShadow = !dusk || !!q.deck && q.deck.distanceToPoint(eye) < reach;
  });
}
