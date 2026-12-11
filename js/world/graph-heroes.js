// PGH's landmarks: the Pittsburgh map's own hero models (toolbox/city/heroes.js, landmark-heroes.js,
// heroes-northshore.js) built in a free-ride graph's world. The builders were written for the city scene (CityScene),
// so they get a small stand-in for it: the city's own materials (CityScene.prototype._materials — the towers' windows,
// the solid details, the night glows), the map footprints round each hero (tools/pgh_heroes.mjs: the models size and
// turn themselves from them), and the graph world's ground for their heights. No streets, no route: PGH has neither.
//
//   const h = await buildGraphHeroes(world, json)   → { group, tick(time, dt), setNight(v), dispose(), heroes }
import * as THREE from '../../vendor/three.js';

export async function buildGraphHeroes(world, json) {
  const [{ CityScene }, { buildHeroes }, { buildPghLandmarks }, { frameOf, orient }] = await Promise.all([import('./toolbox/city/city.js'), import('./toolbox/city/heroes.js'),
    import('./toolbox/landmarks/pgh-landmarks.js'), import('./toolbox/city/hero-geom.js')]);
  (await import('./toolbox/landmarks/cny-landmarks.js')).resetCanal();
  (await import('./toolbox/structures/houses/house-engine.js')).CHIMNEYS.clear();
  const proj = world.proj;
  const host = Object.create(CityScene.prototype);
  host.group = new THREE.Group(); host.group.name = 'PGH landmarks';
  host.disposables = new Set();
  host.night = { value: 0 };
  host.uniforms = { uSkyTop: { value: new THREE.Color('#7fb0e0') }, uTime: { value: 0 } };
  host.qualityKey = world.qualityKey || 'balanced';
  host.profile = world.profile;   // ([4 Dec] Long Valley's trim sheet: profile.trims)
  host.photo = !!world.photo;
  host.world = world; host.heroJson = json;   // ([11 Dec] Long Valley's soundscape: the ride's clock and pause, the land and the desert; its sources from the hero data)
  host.camera = world.camera;   // ([10 Dec, audit item 1] the desert builds near the rider: landmarks/longvalley/desert.js)   // ([10 Dec] the desert's sea fog: the post pass's in the photo look, sheets otherwise)
  // (Long Valley's detail pass: the trim sheet's textures — one read a surface on Balanced and High, the full sets on Ultra, none on Light)
  let trimLib = null, trimHeld = false;   // ([4 Dec, pass 2] released again in dispose(): a tier switch or another map must not keep Ultra's two sets)
  if (world.profile?.trims && host.qualityKey !== 'low' && world.renderer) { trimLib = await import('./toolbox/materials/lv-trim.js'); trimLib.loadTrimSheet(world.renderer, { ultra: host.qualityKey === 'high' }); trimHeld = true; }
  host.route = { scene: { heroes: json.heroes.map((h) => ({ ...h })) }, dist: [0], turnIdx: 0 };   // (no views, overlooks or fountain: PGH has its own Point)
  host.D = { proj };
  host.waterMaterial = world.mats.water; host.waterTime = world.cloudTime;   // (the creeks' surfaces: the water effect's ripples and glints)
  // Saint Josaphat (twin towers, copper domes, buff brick) and the Union Project (the old Union Baptist: Gothic stone,
  // one square corner tower) are churches: the map's church builder, sized and turned from their OSM outlines
  const CHURCHES = { josaphat: { look: 'ihm', style: { wall: '#c7a873', towerM: 40, crown: 'onion', crownM: 12 } },
    unionproject: { look: 'holyname', style: { wall: '#8a8274', roof: '#4b4f52', crown: 'pinnacles', crownM: 4, towerM: 26 } } };
  for (const l of json.landmarks || []) {
    const c = CHURCHES[l.model]; if (!c || !l.ring) continue;
    const F = frameOf(orient(l.ring.map(([a, o]) => proj.toLocal(a, o))));
    host.route.scene.heroes.push({ model: 'church', name: l.label, ...c, lat: l.center[0], lon: l.center[1], lengthM: F.hl * 2, widthM: F.hw * 2, axisDeg: Math.atan2(F.u.x, -F.u.z) * 180 / Math.PI });
  }
  host.index = { nearest: () => null, xs: [], zs: [] };
  host.streets = [];
  const pool = () => world.waterY - 0.35;
  const H = (x, z) => world._groundH(x, z);
  host.landscape = {
    decoded: { proj }, level: pool(), landmarks: [], routeBridges: [],
    // ([test ride 28 Nov] houses, barns and landmarks stand on the ground as its mesh draws it — graph-world.js heightAt)
    heightAt: (x, z) => world.surfaceH(x, z), terrainAt: H,
    waterAt: (x, z) => (H(x, z) < world.poolAt(x, z) ? 1 : 0),
    poolAt: (x, z) => world.poolAt(x, z),
    lifeSpots: world.lifeSpots,
    pools: world.pools || [], edges: world.G.edges, wOf: world.wOf ? (e) => world.wOf(e) : null,   // (NYC's park: its ponds' rings, the ways for the lamps and benches)
    // a PGH way within r of (x, z) (its edge): monuments and dressing keep off the ways
    wayNear: (x, z, r = 1) => { const g = world.cut, c = g.cell, k = Math.ceil((r + 8) / c); for (let i = -k; i <= k; i++) for (let j = -k; j <= k; j++) { const a = g.cellAt(Math.floor(x / c) + i, Math.floor(z / c) + j); if (!a) continue; for (let q = 0; q < a.length; q += 5) if (Math.hypot(a[q] - x, a[q + 1] - z) - a[q + 3] < r) return true; } return false; },
    routeDist: () => 1e9, streetsNear: () => [], onStreet: () => false, inRouteTube: () => false, sheltered: () => false,
    /** How far (x, z) is from the edge of the nearest way, up to r (segments, not samples: CNY's canal banks keep off
     *  the towpath between its samples too). */
    wayDist: (x, z, r = 10) => {
      const G = host._segGrid ||= (() => {
        const m = new Map();
        for (const e of world.G.edges) for (let i = 0; i + 1 < e.x.length; i++) {
          const k = `${Math.floor((e.x[i] + e.x[i + 1]) / 40)},${Math.floor((e.z[i] + e.z[i + 1]) / 40)}`;
          if (!m.has(k)) m.set(k, []); m.get(k).push(e, i);
        }
        return m;
      })();
      let best = r;
      const gx = Math.floor(x / 20), gz = Math.floor(z / 20), k = Math.ceil((r + 12) / 20);
      for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) {
        const arr = G.get(`${gx + a},${gz + b}`); if (!arr) continue;
        for (let q = 0; q < arr.length; q += 2) {
          const e = arr[q], i = arr[q + 1], ax = e.x[i], az = e.z[i], dx = e.x[i + 1] - ax, dz = e.z[i + 1] - az, l2 = dx * dx + dz * dz || 1;
          const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2));
          const d = Math.hypot(x - ax - dx * t, z - az - dz * t) - (world.wOf ? world.wOf(e) : 7) / 2;
          if (d < best) best = d;
        }
      }
      return best;
    },
    /** The height of the nearest trail (a path edge) within r of (x, z), or null: the canal's water keeps under its
     *  towpath (user, 23 Nov: "Raise the towpath so it sits at its traditional height above the canal"). */
    pathY: (x, z, r = 30) => {
      let best = null, bd = r;
      const gx = Math.floor(x / 20), gz = Math.floor(z / 20), k = Math.ceil(r / 20) + 1;
      host.landscape.wayDist(x, z, 0);   // (builds the segment grid)
      for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) {
        const arr = host._segGrid.get(`${gx + a},${gz + b}`); if (!arr) continue;
        for (let q = 0; q < arr.length; q += 2) {
          const e = arr[q], i = arr[q + 1]; if (e.kind !== 'path') continue;
          const ax = e.x[i], az = e.z[i], dx = e.x[i + 1] - ax, dz = e.z[i + 1] - az, l2 = dx * dx + dz * dz || 1;
          const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), d = Math.hypot(x - ax - dx * t, z - az - dz * t);
          if (d < bd) { bd = d; best = e.ele[i] + (e.ele[i + 1] - e.ele[i]) * t; }
        }
      }
      return best;
    },
    /** The nearest ridden deck (a way's bridge run) within r of (x, z): { x, z, y, e } — CNY's aqueduct carries the trail's. */
    deckNear: (x, z, r = 30) => {
      let best = null;
      for (const e of world.G.edges) for (const [a, b] of e.bridges || []) for (let i = a + 1; i < b; i++) { const d = Math.hypot(e.x[i] - x, e.z[i] - z); if (d < r && (!best || d < best.d)) best = { d, x: e.x[i], z: e.z[i], y: e.ele[i], e }; }
      return best;
    },
  };
  // the footprints round the heroes, as the city decodes them
  host.buildings = json.buildings.map((b, k) => {
    const ring = b.ring.map(([la, lo]) => proj.toLocal(la, lo));
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const p of ring) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
    return { k, ring, h: b.h, mh: b.mh, kind: b.kind, name: b.name, bb: [x0, x1, z0, z1] };
  });
  host.buildingGrid = new Map();
  for (const b of host.buildings) for (let gx = Math.floor(b.bb[0] / 40); gx <= Math.floor(b.bb[1] / 40); gx++) for (let gz = Math.floor(b.bb[2] / 40); gz <= Math.floor(b.bb[3] / 40); gz++) {
    const key = `${gx},${gz}`; if (!host.buildingGrid.has(key)) host.buildingGrid.set(key, []); host.buildingGrid.get(key).push(b);
  }
  // the windows' night light, softer than the city scenes' (PGH's exposure is higher and there's no bloom: the lit
  // windows burnt out white)
  host.windowNight = { value: 0 };
  // the city's facades (brick, stone, metal, window frames, sills) as the Pittsburgh map draws them: they come with a
  // building kit in the scene (js/world/graph-city.js plans PGH's homes with it)
  // (Light / phones: the city's plain window shader, not the brick-and-frames facade shader — a third of a frame's GPU time)
  host.route.scene.buildingKit = { cityFacades: world.qualityKey !== 'low', detailM: 150, dressingM: 80, styles: world.profile.buildingStyles };   // (the map profile: toolbox/map-profile.js)
  host._materials();
  // (Long Valley: its Blender kits, loaded before the landmarks are built — toolbox/city/kit-loader.js)
  if (json.kits?.length) { const { loadKits } = await import('./toolbox/city/kit-loader.js'); host.kits = await loadKits(host.qualityKey === 'low' ? json.kits.filter((k) => !/pillars/.test(k)) : json.kits); host.disposables.add(host.kits); }   // (Light: the pillars' hero meshes aren't fetched — its pillars are the cheap turned columns)
  // (NYC's front row: the pre-war co-op kit appended to the park-facing shells — toolbox/landmarks/nyc-frontrow.js)
  if (world.profile.frontRow && host.kits && json.park?.outline) { const { makeFrontRow } = await import('./toolbox/landmarks/nyc-frontrow.js'); host.frontRow = makeFrontRow(host, world.profile.frontRow, json.park.outline); }
  // [visual rework] any catalogued model on any map: "place" in the heroes JSON (toolbox/city/kit-place.js, ASSETS.md)
  if (json.place?.length && host.kits) {
    const { placeKitAssets } = await import('./toolbox/city/kit-place.js');
    host.placed = placeKitAssets(host.kits, json.place, { toLocal: (la, lo) => proj.toLocal(la, lo), heightAt: (x, z) => world.surfaceH(x, z) });
    host.group.add(host.placed.group); host.disposables.add(host.placed);
  }
  const heroes = buildHeroes(host);
  let landmarks = { count: 0, tick() {} };
  // [11 Dec, segments on every map] the timed segments' gantries from the map's segments file (routes/cities/<map>-segments.json,
  // tools/segments/build_segments.mjs): a `segarches` landmark (toolbox/roadside/segment-arches.js) — unless the map's
  // own heroes place them (Long Valley's lv_segarches)
  let data = json;
  if (world.json?.id && !(json.landmarks || []).some((l) => /segarches$/.test(l.model))) {
    try {
      const { archesFromSegments, loadSegmentsFile } = await import('./toolbox/roadside/segment-arches.js');
      const arches = archesFromSegments(await loadSegmentsFile(world.json.id));
      if (arches.length) data = { ...json, landmarks: [...(json.landmarks || []), { label: 'Segment gantries', model: 'segarches', arches }] };
    } catch { /* (no segments file, or offline: no gantries) */ }
  }
  try { landmarks = buildPghLandmarks(host, data); } catch (err) { console.warn(`PGH landmarks: ${err.message}`); }
  // [maps port, 11 Dec] profile.roadside: climb signs, village entry signs, trail mile posts (toolbox/roadside/graph-roadside.js)
  if (world.profile?.roadside && world.qualityKey !== 'low') {
    try {
      const R = world.profile.roadside, Gr = await import('./toolbox/roadside/graph-roadside.js'), E = world.G.edges.filter((e) => e.x);
      const signs = [];
      if (R.climbs) for (const s of Gr.planClimbSigns(Gr.planClimbs(Gr.chainEdges(E), R.climbs), R.climbs)) signs.push({ roadKind: 'residential', ...s });
      if (R.villages?.length) signs.push(...Gr.planVillageSigns(E, R.villages.map((v) => ({ ...v, ...proj.toLocal(v.lat, v.lon) }))).map((s) => ({ ...s, roadKind: 'primary' })));
      if (R.trailMiles) signs.push(...Gr.planTrailMiles(E, R.trailMiles).map((s) => ({ ...s, roadKind: 'path' })));
      const side = world.profile.dressing === 'city' ? 2.6 : 1.8;
      host.roadside = Gr.buildGraphRoadside(host, signs, { offsetOf: (s) => (world.widths?.[s.roadKind] || 7) / 2 + (s.roadKind === 'path' ? .9 : side) });
      host.disposables.add(host.roadside);
    } catch (err) { console.warn(`roadside signs: ${err.message}`); }
  }
  // [11 Dec, the maps port] the moving moments and the soundscape of the other maps (profile.moments, profile.soundscape: toolbox/life/map-life.js)
  try { host.mapLife = await (await import('./toolbox/life/map-life.js')).graphLife(host, world); } catch (err) { console.warn(`map life: ${err.message}`); }
  // the footprints the heroes stand on (claimed) — for the clash check: a PGH way through one is a conflict
  const claimed = host.buildings.filter((b) => b.hero);
  return {
    claimed,
    group: host.group, heroes, landmarks, host, json,
    addGlows: (list, name) => host.addGlows(list, name),
    tick(time, dt) { host.uniforms.uTime.value = time; heroes.tick?.(time, dt); host.placed?.tick(world.camera); distanceLods(host.distanceLods, world.camera); if (host.geoLods && (host._lodF = (host._lodF || 0) + 1) % 6 === 0) host.geoLods.update(world.camera, world.renderer); landmarks.tick(time); host.lvLandmarks?.tick(time, dt); host.mapLife?.tick(time); },
    setNight(v) { host.night.value = v; host.windowNight.value = v * 0.45; for (const m of host.nightOnly || []) m.visible = v > 0.01; heroes.setNight?.(v); host.lvLandmarks?.setNight(v); host.mapLife?.setNight(v); },
    /** [pass 3] A mid-ride tier switch (GraphWorld.setQuality): the trim sheet drops to the new tier's level at once (Light: released, nothing read; Balanced/High:
     *  Ultra's two sets released; Ultra: fetched), and the landmarks' pillars and ring take the tier's reach. */
    async setQuality(key) {
      host.qualityKey = key;
      host.lvLandmarks?.setTier?.(key);
      if (!world.profile?.trims || !world.renderer) return;
      trimLib ||= await import('./toolbox/materials/lv-trim.js');
      trimHeld = trimLib.setTrimTier(world.renderer, key, trimHeld);
    },
    dispose() { host.mapLife?.dispose(); host.group.removeFromParent(); for (const d of host.disposables) d.dispose?.(); if (trimHeld) trimLib?.releaseTrim(); trimHeld = false; trimLib = null; },
  };
}

/** [open items, 6 Dec] Static sets drawn by distance: [{ x, z, r, bands: [[mesh, fromM, toM], …] }] — each mesh shown
 *  while the camera's distance to the set's edge is in its band (the Pic's crowd: 'lo' figures near, 'far' further). */
export function distanceLods(list, cam) {
  if (!list || !cam) return;
  const p = cam.position;
  for (const s of list) {
    const d = Math.max(0, Math.hypot(s.x - p.x, s.z - p.z) - s.r);
    for (const [m, a, b] of s.bands) m.visible = d >= a && d < b;
  }
}
