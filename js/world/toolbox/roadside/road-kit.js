// A village street, walls, animals, stones beside a country road, every thing in one draw: a street kit (toolbox/city/tokyo-street.js) for routes without city blocks or avenues. [hunza treatment, 24 Dec 2026]
//
//   scene "roadKit": { "kit": "models/hunza/street.json", "kits": [further ones], "items": [{ "asset", "atM", "side": "left" | "right", "lat": m from the road's middle, "face": "road" (its front to the road) | "along" (up the road) | "away", "rot": degrees more,
//     "scale", "up": m over the ground, "y": a height of its own, "tilt": false, "foot": false (no soft shadow under it), "ll": [lat, lon] with "yaw" (its place on the map, not by the road),
//     "held": it keeps the height it was first given, "spin": { "rpm", "axis": "y" (a merry-go-round; else in the plane it faces), "up": its hub over the ground } a thing that turns where it stands }],
//     "lie": { "stonewall": 5, … } things so many metres long that lean with the ground along them, so that a fence or a wall runs on over a slope without steps }        [skaneateles treatment, 24 Dec 2026: held, spin, lie]
//     "walls": true: brick courses, tiles and stains on faces the kit marks (materials/kit-walls.js) [roubaix treatment, 25 Dec 2026]
//     "live": true: its windows and lamps follow the evening of the ride (js/engine/ride-light.js), dim by day; "fade": true: its near and far models go over into each other instead of changing at once; a number: how near they stand in full, of their own distances        [santorini treatment, 25 Dec 2026]
//     items[].beyondM: only drawn from farther off than this: a town in large forms for the eye across a bay, the town itself takes over when one is there        [santorini treatment]
//     "shadow": { "none": [assets] }: near things throw their simple model's shadow, those named none        [santorini treatment]
//     "lean": beside "y": its own rise, metres up per metre towards its right-hand end: a pavement of slabs in one plane with its street [mapileng treatment, 25 Dec 2026]
//   const K = await roadKit(parent, cfg, { frameAt, heightAt, toLocal, land, low })      K.tick(dt, camera) · K.dispose()
// Each thing stands on the ground as it is drawn: once the near land is there it is set down on it. Silent.
import { StreetKit, loadStreetKit } from '../city/tokyo-street.js';
import { wallSkin } from '../materials/kit-walls.js';

/** Where each thing stands: [{ asset, x, y, z, rot, scale }]        pure */
export function planRoadKit(items, { frameAt, heightAt, toLocal }) {
  return items.map((q) => {
    const sd = q.side === 'left' ? -1 : 1, f = frameAt(q.atM ?? 0), o = q.ll ? toLocal(...q.ll) : { x: f.x - f.fz * sd * (q.lat ?? 8), z: f.z + f.fx * sd * (q.lat ?? 8) };
    const [nx, nz] = q.face === 'along' ? [f.fx, f.fz] : q.face === 'away' ? [-f.fz * sd, f.fx * sd] : [f.fz * sd, -f.fx * sd];      // (a model's front is three's −z)
    return { asset: q.asset, x: o.x, z: o.z, y: q.y ?? heightAt(o.x, o.z) + (q.up || 0), rot: q.yaw ?? (Math.atan2(-nx, -nz) * 180) / Math.PI + (q.rot || 0), scale: q.scale || 1, ...(q.foot === false ? { foot: false } : {}), ...(q.y == null ? { up: q.up || 0, ...(q.held ? { held: true } : {}) } : { held: true }), ...(q.y != null && q.lean ? { lean: q.lean } : {}), ...(q.beyondM ? { beyondM: q.beyondM } : {}) };
  });
}

/** [santorini treatment] "shadow": { "none": [assets that throw none: pavements] }: near things throw the shadow of their simple model, a fraction of the triangles; the picture itself keeps them in full. */
export function farShadows(K, { none = [] } = {}) {
  const B = K.mesh, was = B.onBeforeShadow, flat = new Set(none), back = [];
  B.onBeforeShadow = function (...a) {
    back.length = 0; for (const q of K.items) if (q.on) { const hide = flat.has(q.asset); if (hide) { B.setVisibleAt(q.i, false); if (q.twin != null) B.setVisibleAt(q.twin, false); back.push(q); } else if (q.lod === 0 || q.twin != null) { B.setGeometryIdAt(q.i, q.ids[1]); if (q.twin != null) B.setVisibleAt(q.twin, false); back.push(q); } }
    try { was.apply(this, a); } finally { for (const q of back) { B.setVisibleAt(q.i, true); B.setGeometryIdAt(q.i, q.ids[q.lod]); if (q.twin != null) B.setVisibleAt(q.twin, true); } }
  };
}

export async function roadKit(parent, cfg, { frameAt, heightAt, toLocal, land = () => null, low = false }) {
  const kit = await loadStreetKit(cfg.kit, cfg.kits || []), has = cfg.items.filter((q) => kit.get(q.asset)), plan = planRoadKit(has.filter((q) => !q.spin), { frameAt, heightAt, toLocal }), K = new StreetKit(parent, kit, plan, { low, sky: cfg.sky, name: 'Road kit', fade: cfg.fade || false }), tick = K.tick.bind(K); let at = 0;
  if (cfg.walls) wallSkin(K.material);
  // (lie: turned about its own front-to-back line by the ground's rise from one end to the other)
  const lie = cfg.lie || {}, Z = K._m?.clone(), put = (q, y, h) => { K.move(q, q.x, y, q.z, q.rot); const L = lie[q.asset] * (q.scale || 1); if (!L) return; const r = q.rot * Math.PI / 180, dx = Math.cos(r) * L / 2, dz = -Math.sin(r) * L / 2; K._m.multiply(Z.makeRotationZ(Math.max(-.5, Math.min(.5, Math.atan2(h(q.x + dx, q.z + dz) - h(q.x - dx, q.z - dz), L))))); K.mesh.setMatrixAt(q.i, K._m); if (q.twin != null) K.mesh.setMatrixAt(q.twin, K._m); };
  if (cfg.lie && K.mesh) for (const q of plan) if (lie[q.asset] && !q.held) put(q, q.y, heightAt);
  if (K.mesh) for (const q of plan) if (q.lean) { K.move(q, q.x, q.y, q.z, q.rot); K._m.multiply(new K._m.constructor().makeRotationZ(Math.atan(q.lean))); K.mesh.setMatrixAt(q.i, K._m); if (q.twin != null) K.mesh.setMatrixAt(q.twin, K._m); }
  const S = has.filter((q) => q.spin), M = S.length ? new (await import('../city/street-movers.js')).StreetMovers(parent, StreetKit, kit, planRoadKit(S, { frameAt, heightAt, toLocal }).map((q, i) => ({ kind: 'spin', asset: q.asset, at: [q.x, q.z], y: q.y + (S[i].spin.up || 0), yaw: q.rot, scale: q.scale, rpm: S[i].spin.rpm, axis: S[i].spin.axis })), { frameAt, heightAt, toLocal: (x, z) => ({ x, z }), low, sky: cfg.sky }) : null;
  const from = plan.filter((q) => q.beyondM);
  K.tick = (dt, camera) => {      // a few dozen a frame are looked at: whoever is near and not yet on the drawn ground is set down on it
    const G = land(), c = camera?.position || camera; if (G && c) for (let n = 0; n < 60 && plan.length; n++) { const q = plan[at++ % plan.length]; if (q.held || q.down || (q.x - c.x) ** 2 + (q.z - c.z) ** 2 > 48400 || !G.has?.(q.x, q.z)) continue; const y = (G.linAt?.(q.x, q.z) ?? q.y) + q.up; q.down = true; if (Math.abs(y - q.y) > .02 || lie[q.asset]) { q.y = y; put(q, y, (x, z) => (G.has(x, z) ? G.linAt?.(x, z) : null) ?? heightAt(x, z)); } }
    for (const q of from) q.hidden = !!c && (q.x - c.x) ** 2 + (q.z - c.z) ** 2 < q.beyondM ** 2;
    tick(dt, camera); M?.tick(dt, camera);
  };
  if (cfg.shadow && K.mesh) farShadows(K, cfg.shadow);
  if (cfg.live && K.mesh) { const U = { value: .35 }; (await import('../city/live-light.js')).liveKit(K.material, U); K.live = (v) => { U.value = v; }; }
  if (M) { const end = K.dispose.bind(K); K.dispose = () => { M.dispose(); end(); }; }
  return K;
}
