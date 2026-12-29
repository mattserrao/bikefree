// A whole city goes dark for a moment, and comes back at once. [lasvegas second round, 28 Dec 2026]
//   scene "blackOut": { "spans": [[fromM, toM], …] by the ride's metres over all laps, "easeM": 9 (how gently the lights go), "backM": 5 (how quickly they return) }
//   darkness(cfg, ride) → 0 (lit) to 1 (dark)        pure
//   darken(terrain, k)      windows, lamps, neon, picture walls and searchlights together (after setDusk, which has set the evening's own value)
export function darkness(cfg, ride) { if (ride == null) return 0; const e = cfg.easeM ?? 9, b = cfg.backM ?? 5; let k = 0; for (const [a, z] of cfg.spans || []) k = Math.max(k, Math.min(1, Math.max(0, (ride - a) / e), Math.max(0, (z - ride) / b))); return k * k * (3 - 2 * k); }
export function darken(T, k) {
  if (!k && !T._dark) return; T._dark = k; if (T.duskU) T.duskU.value += (-.3 - T.duskU.value) * k;
  for (const o of [T.showLights, T.livingScreens, T.searchLights]) if (o?.u?.uPow) o.u.uPow.value = (o.cfg.power ?? 1) * (1 - k);
}
