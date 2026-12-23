// What is drawn after what. Near, solid things first, then the road, the ground, the sea and the far trees, and the sky last of the solid things:
// a pixel already covered by something nearer is thrown away before its shader runs. The ground's and the sky's are the dearest there are, and
// they used to be worked out for the whole screen and then painted over. (three sorts by material before distance, so distance alone does not do it.)
const ORDER = [[/^Engine road/, 2], [/^Engine ground/, 3], [/^Engine sea/, 4], [/^Engine tree cards/, 5], [/^Sky$/, 6]];
const DONE = new WeakSet();
export function drawOrder(scene) {
  const walk = (o, n) => { if (o.userData.replaced) return; for (const [r, k] of ORDER) if (o.name && r.test(o.name)) { n = k; break; } if (n && o.isMesh && !DONE.has(o)) { DONE.add(o); if (o.renderOrder <= 1) o.renderOrder = n; } for (const c of o.children) walk(c, n); };
  walk(scene, 0);
}
