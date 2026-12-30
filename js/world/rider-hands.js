// A rider's hands off the bars — open, flat, a fist, pointing — and what they hold in an emote (js/world/rider-emotes.js). The model's own hands are cast round the hoods; these
// take their place while the arms are free. Made here, small, shared by every rider. [fans and animation, 30 Dec 2026]
//
//   const H = new RiderHands(parent)      H.show(side, shape, wrist, fingers, palm) · H.hold(side, kind, at, axis, from?) · H.none(side) · H.colour(css) · H.dispose()
// A hand's own frame: fingers up y, palm towards z, a right hand's thumb towards x.
import * as THREE from '../../vendor/three.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), Y = V(0, 1, 0), Q = new THREE.Quaternion();
/** One geometry out of several (each [geometry, colour]). */
function join(list) {
  const P = [], N = [], C = [], I = [], c = new THREE.Color(); let o = 0;
  for (const [g, col] of list) { const p = g.attributes.position, n = g.attributes.normal; c.set(col); for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); C.push(c.r, c.g, c.b); } if (g.index) for (const i of g.index.array) I.push(i + o); else for (let i = 0; i < p.count; i++) I.push(i + o); o += p.count; g.dispose(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeBoundingSphere(); return g;
}
const ball = (x, y, z, a, b, c) => new THREE.SphereGeometry(1, 14, 10).scale(a, b, c).translate(x, y, z);
const bone = (a, b, r0, r1 = r0) => { const d = b.clone().sub(a), L = d.length(); const g = new THREE.CapsuleGeometry(1, L / ((r0 + r1) / 2), 4, 9), p = g.attributes.position, h = L / 2; g.scale(1, (r0 + r1) / 2, 1); for (let i = 0; i < p.count; i++) { const k = Math.max(0, Math.min(1, (p.getY(i) + h) / L)), r = r0 + (r1 - r0) * k; p.setX(i, p.getX(i) * r); p.setZ(i, p.getZ(i) * r); } g.applyQuaternion(Q.setFromUnitVectors(Y, d.normalize())); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); return g; };
const W = '#ffffff';
function hand(shape) {
  const L = [[new THREE.CylinderGeometry(.0305, .0325, .062, 16, 1, true).translate(0, -.012, 0), W], [new THREE.TorusGeometry(.0318, .0035, 6, 18).rotateX(Math.PI / 2).translate(0, .012, 0), '#c9ccd2']], add = (g) => L.push([g, W]);
  const open = shape === 'open', flat = shape === 'flat', x = [.0335, .0112, -.0112, -.0325], len = [.066, .075, .070, .055];
  if (open || flat) {
    add(ball(0, .052, 0, .043, .047, .0175)); add(ball(.018, .036, .008, .024, .028, .015));
    for (let i = 0; i < 4; i++) { const s = open ? x[i] * 4.6 : x[i] * .5, a = V(x[i], .083, 0), b = V(x[i] + s * .24, .083 + len[i] * .55, .003), c = V(x[i] + s * .42, .083 + len[i], open ? .010 : .006); add(bone(a, b, .0108, .0098)); add(bone(b, c, .0098, .0082)); }
    add(bone(V(.032, .034, .006), V(open ? .066 : .046, .064, .012), .0125, .0110)); add(bone(V(open ? .066 : .046, .064, .012), V(open ? .082 : .045, open ? .088 : .092, .014), .0108, .0090));
  } else {
    add(ball(0, .050, .004, .042, .044, .027));
    for (let i = shape === 'point' ? 1 : 0; i < 4; i++) { const a = V(x[i], .083, -.004), b = V(x[i], .080, .032), c = V(x[i] * .95, .048, .036); add(bone(a, b, .0118, .0112)); add(bone(b, c, .0112, .0100)); }
    if (shape === 'point') { add(bone(V(x[0], .080, 0), V(.030, .118, .002), .0112, .0100)); add(bone(V(.030, .118, .002), V(.028, .156, .003), .0100, .0080)); }
    add(bone(V(.036, .036, .014), V(.028, .058, .040), .0122, .0112)); add(bone(V(.028, .058, .040), V(.000, .064, .046), .0110, .0092));
  }
  return join(L);
}
// what is held: its own upright along y, the hand at the origin
const lathe = (pts, n = 18) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r, y)), n);
const PROP = {
  glass: () => join([[lathe([[.0005, -.050], [.030, -.050], [.030, -.047], [.005, -.043], [.0045, .012], [.012, .022], [.031, .045], [.036, .070], [.031, .108], [.029, .108], [.034, .070]]), '#dfe9ee'], [lathe([[.0005, .024], [.029, .046], [.0335, .070], [.0325, .078], [.0005, .078]]), '#8e1630']]),
  teaglass: () => join([[lathe([[.0005, -.040], [.024, -.040], [.021, -.010], [.029, .035], [.027, .035], [.019, -.008]]), '#dcebe2'], [lathe([[.0005, -.036], [.021, -.036], [.019, -.008], [.024, .016], [.0005, .016]]), '#b98a2e']]),
  pot: () => join([[lathe([[.0005, -.115], [.052, -.115], [.060, -.080], [.066, -.045], [.050, -.008], [.034, .010], [.030, .014], [.012, .034], [.006, .040], [.011, .050], [.0005, .058]], 22).translate(-.075, .02, 0), '#c9ccd4'], [bone(V(-.125, -.065, 0), V(-.175, -.020, 0), .013, .009), '#c9ccd4'], [bone(V(-.175, -.020, 0), V(-.195, .022, 0), .009, .006), '#c9ccd4'], [new THREE.TorusGeometry(.044, .0065, 7, 18, Math.PI * 1.15).rotateZ(-Math.PI * .58).translate(-.022, -.028, 0), '#3a2c22']]),
  stick: () => join([[bone(V(0, -.10, 0), V(0, .30, 0), .0125, .0105), '#d9b98a']]),
  pole: () => join([[bone(V(0, -.05, 0), V(0, .06, 0), .013, .012), '#1c1e22'], [bone(V(0, .06, 0), V(0, .98, 0), .0065, .0045), '#e23b3b'], [new THREE.CylinderGeometry(.030, .010, .02, 10).translate(0, .93, 0), '#1c1e22'], [bone(V(0, .98, 0), V(0, 1.02, 0), .004, .001), '#c9ccd4']]),
  bottle: () => join([[lathe([[.0005, -.085], [.034, -.085], [.036, -.080], [.036, -.010], [.031, .000], [.031, .018], [.036, .026], [.036, .070], [.030, .084]], 20), '#e9ecef'], [lathe([[.031, .083], [.031, .100], [.013, .108], [.012, .122], [.0005, .124]], 16), '#ff7a1a']]),
  stream: () => join([[new THREE.CylinderGeometry(.0028, .0036, 1, 6).translate(0, -.5, 0), '#b98a2e']]),
};
const CACHE = {}; const geo = (k) => (CACHE[k] ||= PROP[k] ? PROP[k]() : hand(k));
/** The shared shapes off the GPU with a world (rider.js disposeRiderAssets). */
export const disposeHands = () => { for (const g of Object.values(CACHE)) g.dispose(); };

export class RiderHands {
  constructor(parent, { shadow = true } = {}) {
    this.parent = parent; this.glove = new THREE.MeshStandardMaterial({ color: '#17181c', roughness: .72, vertexColors: true }); this.thing = new THREE.MeshStandardMaterial({ roughness: .3, vertexColors: true }); this.m = {}; this.shadow = shadow;
    this.x = V(); this.y = V(); this.z = V();
  }
  colour(css) { this.glove.color.set(css || '#17181c'); }
  _mesh(key, mat) { let m = this.m[key]; if (!m) { m = this.m[key] = new THREE.Mesh(geo('fist'), mat); m.name = `rider ${key}`; m.matrixAutoUpdate = false; m.castShadow = this.shadow; m.receiveShadow = true; m.frustumCulled = false; m.userData.engS = 1; this.parent.add(m); } m.visible = true; return m; }
  /** A hand at its wrist: fingers and palm, directions in the rider's frame. */
  show(side, shape, at, fingers, palm) {
    const m = this._mesh(`hand ${side}`, this.glove); m.geometry = geo(shape); const y = this.y.copy(fingers).normalize(), z = this.z.copy(palm).addScaledVector(y, -palm.dot(y)); if (z.lengthSq() < 1e-4) z.set(0, y.z > .7 ? 1 : 0, y.z > .7 ? 0 : 1).addScaledVector(y, -(y.z > .7 ? y.y : y.z)); z.normalize(); const x = this.x.crossVectors(y, z);
    if (side === 'L') x.negate(); m.matrix.makeBasis(x, y, z).setPosition(at); m.matrixWorldNeedsUpdate = true;      // (the left one is the right one's mirror image)
  }
  /** What a hand holds: at its grip, standing along axis, its own x away from him. */
  hold(side, kind, at, axis) { const m = this._mesh(`thing ${side}`, this.thing), o = side === 'R' ? -1 : 1; m.geometry = geo(kind); const y = this.y.copy(axis).normalize(), x = this.x.set(o, 0, 0).addScaledVector(y, -y.x * o).normalize(), z = this.z.crossVectors(x, y); m.matrix.makeBasis(x, y, z).setPosition(at); m.matrixWorldNeedsUpdate = true; }
  pour(from, to) { const m = this._mesh('stream', this.thing); m.geometry = geo('stream'); const L = from.distanceTo(to), y = this.y.copy(from).sub(to).normalize(), x = this.x.set(1, 0, 0).addScaledVector(y, -y.x).normalize(), z = this.z.crossVectors(x, y); m.matrix.makeBasis(x, y.clone().multiplyScalar(L), z).setPosition(from); m.matrixWorldNeedsUpdate = true; }
  hide(key) { if (this.m[key]) this.m[key].visible = false; }
  none(side) { this.hide(`hand ${side}`); this.hide(`thing ${side}`); if (side === 'R') this.hide('stream'); }
  dispose() { for (const m of Object.values(this.m)) m.removeFromParent(); this.glove.dispose(); this.thing.dispose(); }
}
