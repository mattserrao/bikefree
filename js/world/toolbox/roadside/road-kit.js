// A village street, walls, animals, stones beside a country road, every thing in one draw: a street kit (toolbox/city/tokyo-street.js) for routes without city blocks or avenues. [hunza treatment, 24 Dec 2026]
//
//   scene "roadKit": { "kit": "models/hunza/street.json", "kits": [further ones], "items": [{ "asset", "atM", "side": "left" | "right", "lat": m from the road's middle, "face": "road" (its front to the road) | "along" (up the road) | "away", "rot": degrees more,
//     "scale", "up": m over the ground, "y": a height of its own, "tilt": false, "foot": false (no soft shadow under it), "ll": [lat, lon] with "yaw" (its place on the map, not by the road) }] }
//   const K = await roadKit(parent, cfg, { frameAt, heightAt, toLocal, land, low })      K.tick(dt, camera) · K.dispose()
// Each thing stands on the ground as it is drawn: once the near land is there it is set down on it. Silent.
import { StreetKit, loadStreetKit } from '../city/tokyo-street.js';

/** Where each thing stands: [{ asset, x, y, z, rot, scale }]        pure */
export function planRoadKit(items, { frameAt, heightAt, toLocal }) {
  return items.map((q) => {
    const sd = q.side === 'left' ? -1 : 1, f = frameAt(q.atM ?? 0), o = q.ll ? toLocal(...q.ll) : { x: f.x - f.fz * sd * (q.lat ?? 8), z: f.z + f.fx * sd * (q.lat ?? 8) };
    const [nx, nz] = q.face === 'along' ? [f.fx, f.fz] : q.face === 'away' ? [-f.fz * sd, f.fx * sd] : [f.fz * sd, -f.fx * sd];      // (a model's front is three's −z)
    return { asset: q.asset, x: o.x, z: o.z, y: q.y ?? heightAt(o.x, o.z) + (q.up || 0), rot: q.yaw ?? (Math.atan2(-nx, -nz) * 180) / Math.PI + (q.rot || 0), scale: q.scale || 1, ...(q.foot === false ? { foot: false } : {}), ...(q.y == null ? { up: q.up || 0 } : { held: true }) };
  });
}

export async function roadKit(parent, cfg, { frameAt, heightAt, toLocal, land = () => null, low = false }) {
  const kit = await loadStreetKit(cfg.kit, cfg.kits || []), plan = planRoadKit(cfg.items.filter((q) => kit.get(q.asset)), { frameAt, heightAt, toLocal }), K = new StreetKit(parent, kit, plan, { low, sky: cfg.sky, name: 'Road kit' }), tick = K.tick.bind(K); let at = 0;
  K.tick = (dt, camera) => {      // a few dozen a frame are looked at: whoever is near and not yet on the drawn ground is set down on it
    const G = land(), c = camera?.position || camera; if (G && c) for (let n = 0; n < 60 && plan.length; n++) { const q = plan[at++ % plan.length]; if (q.held || q.down || (q.x - c.x) ** 2 + (q.z - c.z) ** 2 > 48400 || !G.has?.(q.x, q.z)) continue; const y = (G.linAt?.(q.x, q.z) ?? q.y) + q.up; q.down = true; if (Math.abs(y - q.y) > .02) { q.y = y; K.move(q, q.x, y, q.z, q.rot); } }
    tick(dt, camera);
  };
  return K;
}
