// The moving moments on the maps and scenes other than Long Valley (11 Dec 2026, the maps port) — data-driven: a graph
// map's profile.moments (tools/city/<map>.json), a route scene's life.movers (routes/scenes/<id>.json). Long Valley keeps
// its own (landmarks/longvalley/moments.js), on the same toolbox module (life/moments.js).
// (The synthesized soundscape that ran here was removed on 19 Dec 2026, owner: "low quality … no ambient noises on rides
// for right now". The maps' and scenes' notes of what should be heard where — profile.soundscape, `sound` — stay in the data.)
//
//   const life = await graphLife(host, world)   (js/world/graph-heroes.js)   → { tick(time), setNight(v), dispose(), stats }
//   const life = sceneLife(terrain)             (js/world/stylized-terrain.js) → { tick(camera, dt), setNight(v), dispose(), stats }
// A moment's spec as life/moments.js has it; in a scene a point may also be a route metre: { atM, side, lateralM } in place
// of [lat, lon] (center, berth; path points as such objects too).
import * as THREE from '../../../../vendor/three.js';
import { Moments } from './moments.js';

/** The kit file each moving piece is in (tools/blender/life/movers.py). */
export function kitFileOf(name) {
  if (/^mv_tow/.test(name)) return 'models/life/tow.json';
  if (/^mv_(paraglider|balloon|condor|whale|kite)/.test(name)) return 'models/life/air.json';
  if (name === 'mv_hangglider') return 'models/life/hangglider.json';   // [linncove, 24 Dec 2026] tools/linncove/kit.py
  if (/^mv_/.test(name)) return 'models/life/boats.json';
  return null;
}
/** The kits a list of moment specs needs. */
export function kitFilesFor(specs = []) {
  const s = new Set();
  for (const m of specs) for (const k of [m.kit, ...(m.kits || []), ...(m.items || []).map((i) => i[0])]) { const f = k && kitFileOf(k); if (f) s.add(f); }
  return [...s];
}

/** A graph map's moments (its profile's). */
export async function graphLife(host, world) {
  const P = world.profile || {}, specs = P.moments || [];
  if (!specs.length) return null;
  const local = (la, lo) => world.proj.toLocal(la, lo);
  let M = null;
  if (specs.length) {
    const { loadKits } = await import('../city/kit-loader.js');
    const kits = await loadKits(kitFilesFor(specs)); host.disposables?.add(kits);
    const L = host.landscape;
    M = new Moments({ group: host.group, kits, material: host.solidMaterial, local, uTime: host.uniforms.uTime, name: world.json?.name || 'Map',
      heightAt: (x, z) => world.surfaceH(x, z), wet: (x, z) => !!L.waterAt(x, z), waterY: (x, z) => world.waterTop(x, z), timeKey: () => world.timeKey || 'midday' });
    // (a spec on CNY's canal: its water is the canal's ribbon, not the map's pools — landmarks/cny-landmarks.js canalAt)
    const canal = specs.some((s) => s.water === 'canal') ? (await import('../landmarks/cny-landmarks.js')).canalAt : null;
    for (const s of specs) M.add(s.water === 'canal' && canal ? { ...s, wetFn: (x, z) => !!canal(x, z, 1.5), waterYFn: (x, z) => (canal(x, z, 3)?.y ?? world.surfaceH(x, z)) + .05 } : s);
  }
  const stats = { moments: M?.stats() || null };
  host.mapLifeStats = stats;
  return {
    stats,
    tick(time) { M?.tick(time, world.camera?.position); },
    setNight() {},
    dispose() { M?.dispose(); },
  };
}

/** The route's frame at s m (its 10 m samples, as real-terrain.js frameAt), for a scene whose landscape has none. */
function routeFrame(T) {
  const R = T.route, I = T.index; if (!R?.dist || !I?.xs) return null;
  const n = I.xs.length;
  return (s) => {
    let lo = 0, hi = Math.min(n, R.dist.length) - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (R.dist[m] <= s) lo = m; else hi = m; }
    const i = Math.min(lo, n - 2), j = i + 1, f = Math.max(0, Math.min(1, (s - R.dist[i]) / (R.dist[j] - R.dist[i] || 1)));
    const dx = I.xs[j] - I.xs[i], dz = I.zs[j] - I.zs[i], l = Math.hypot(dx, dz) || 1;
    return { x: I.xs[i] + dx * f, z: I.zs[i] + dz * f, y: R.ele[i] + (R.ele[j] - R.ele[i]) * f, fx: dx / l, fz: dz / l };
  };
}

/** A route scene's moments (its life.movers). */
export function sceneLife(T) {
  const C = T.config || {}, specs = C.life?.movers || [], L = T.landscape;
  if (!specs.length) return null;
  const total = T.route.turnS || T.route.total, frame = L.frameAt || routeFrame(T), frameAt = frame ? (s) => frame(Math.max(0, Math.min(total - 1, s))) : null;
  const toLocal = (la, lo) => T.proj.toLocal(la, lo);
  // (a point by route metre: { atM, side, lateralM } — `local` takes either)
  const pt = (a) => {
    if (Array.isArray(a)) return a;
    if (a && a.atM != null && frameAt) { const p = frameAt(a.atM), sd = a.side ?? 1, lat = a.lateralM ?? 0; return { x: p.x - p.fz * sd * lat, z: p.z + p.fx * sd * lat }; }
    return a;
  };
  const resolve = (s) => {
    const o = { ...s };
    for (const k of ['center', 'berth']) if (o[k] && !Array.isArray(o[k])) o[k] = { __xz: pt(o[k]) };
    if (o.path) o.path = o.path.map((p) => (Array.isArray(p) ? p : { __xz: pt(p) }));
    return o;
  };
  const local = (a, b) => (a && a.__xz ? a.__xz : toLocal(a, b));
  const wet = (x, z) => { const h = L.heightAt(x, z); return L.isWater ? !!L.isWater(x, z, h) : false; };
  const waterY = (x, z) => { const w = L.waterLevelAt?.(x, z); return Number.isFinite(w) ? w : L.mountain ? L.heightAt(x, z) : .05; };
  let M = null, ready = false, time = 0;
  const own = [];
  if (specs.length) {
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .75, metalness: .05 }); own.push(mat);
    const group = new THREE.Group(); group.name = 'Scene moments'; T.group.add(group);
    import('../city/kit-loader.js').then(({ loadKits }) => loadKits(kitFilesFor(specs))).then((kits) => {
      if (T.disposed) { kits.dispose(); return; }
      own.push(kits);
      M = new Moments({ group, kits, material: mat, local: (a, b) => (Array.isArray(a) ? toLocal(a[0], a[1]) : local(a, b)), uTime: T.uniforms.uTime, name: C.title || 'Scene',
        heightAt: (x, z) => L.heightAt(x, z), wet, waterY, timeKey: () => T._timeKey || 'midday' });
      // (the specs' points: [lat, lon] pairs, or route points resolved above — Moments' _pt passes either to local)
      M._pt = (a) => (Array.isArray(a) ? toLocal(a[0], a[1]) : a.__xz);
      for (const s of specs) M.add(resolve(s));
      ready = true; T.mapLifeStats = { ...(T.mapLifeStats || {}), moments: M.stats() };
    }).catch((err) => console.warn(`scene moments: ${err.message}`));
    own.push({ dispose: () => group.removeFromParent() });
  }
  return {
    get stats() { return T.mapLifeStats; },
    tick(camera, dt) {
      time += dt || 0;
      const t = T.uniforms.uTime.value || time;
      if (ready) M.tick(t, camera?.position || camera);
    },
    setNight() {},
    dispose() { M?.dispose(); for (const o of own) o.dispose?.(); },
  };
}
