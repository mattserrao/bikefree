// A city whose lamps come on during the ride (scene cityBlocks.live, in the engine): one value from 0 to 1 that windows, signs, street things, lanterns and the lamps' light on the street all follow. [paris treatment, 23 Dec 2026]
//
//   cityBlocks: { live: true, dusk: what the older look keeps, streetLight, lightHighM, treeLight: how much of the lamps' light the crowns take, roadFill: { min, r, color, zones: [[from, to], …] } }
//   feedLamps(light, { list, kit, placed, frameAt, end, fill, floorAt })      the street's own lamps into its light (street-light.js): a kit's thing by its "glow" [reach m, colour, power, height of its lamp], or by its name; then no
//                                                                     black holes in the road between two lamps
//   liveKit(material, U)      a street kit's lit things follow U instead of burning all day
const LAMP = /lamp|reverbere|lantern|lampadaire|candelab/i;

export function feedLamps(light, { list = [], kit = null, placed = [], frameAt = null, end = 0, fill = null, side = null, spots = [], floorAt = () => 0 }) {
  let n = 0; const top = (a) => { const b = kit?.get?.(a)?.geos?.[0]?.boundingBox; return b ? b.max.y : 5; };
  for (const q of list) { if (/^(lamp|gaslamp|jihans|busstop|chika|koban|chochins|izaka|funsui|toro|mon)$/.test(q.asset)) continue; const own = kit?.glow?.[q.asset], g = own || (LAMP.test(q.asset) ? [15, '#ffd69a', 1, top(q.asset) - .5] : null); if (!g) continue; light.spot(q.x, q.z, g[0], g[1], g[2]); const h = g[3] ?? (LAMP.test(q.asset) ? top(q.asset) - .5 : 0); if (h > 0) light.source(q.x, q.y + h * (q.scale || 1), q.z, g[1], Math.min(1.2, g[2])); n++; }
  for (const q of side?.lights || []) light.source(q.x, q.y, q.z, q.color, q.p);
  for (const q of placed) if (q.asset === 'fr_reverbere') { light.spot(q.x, q.z, 17, '#ffd69a', 1); light.source(q.x, floorAt(q.x, q.z) + 4.4, q.z, '#ffd69a', 1); n++; }
  for (const q of spots) light.spot(q.x, q.z, q.r, q.color || '#ffd09a', q.p ?? .6);      // (lightSpots: a square or a court whose light comes from its own fronts)
  if (fill && frameAt) { const r = fill.r || 11, col = fill.color || '#ffcf94'; for (const [a, b] of fill.zones || [[0, end]]) for (let s = a; s <= b; s += 5) { const f = frameAt(Math.min(end - .5, s)); if (!f) continue; const i = Math.floor((f.x - light.x0) / light.c), j = Math.floor((f.z - light.z0) / light.c), o = (j * light.w + i) * 3, has = light.buf[o]; if (i >= 0 && j >= 0 && i < light.w && j < light.h && has < fill.min) light.spot(f.x, f.z, r, col, fill.min - has); } }
  return n;
}

export function liveKit(m, U) {
  if (!m || m.userData.live) return; m.userData.live = 1; const prev = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = (s, r) => { prev.call(m, s, r); const was = 'vK4.r * 1.15'; if (!s.fragmentShader.includes(was)) { console.warn('street kit: its glow did not take the evening'); return; } s.uniforms.uKtLive = U; s.fragmentShader = `uniform float uKtLive;\n${s.fragmentShader}`.replace(was, 'vK4.r * (.35 + 1.15 * uKtLive)'); };
  m.customProgramCacheKey = () => `${key.call(m)}|live`; m.needsUpdate = true;
}
