// [v1.0.2, 14 Dec 2026] (owner: the home screen's race pictures "show other riders to show they're races … change the
// jerseys to some of the elite level unlocks") A preview page's race: ?race=<riders> puts a bunch of bot riders round you
// (in the catalog's kits, as in a race), ?kit=<outfit> dresses you in one of the elite unlocks. Used by tools/pgh-preview.html
// (the road-graph maps) and tools/world-preview.html (the scenes); tools/race_shots.mjs takes the pictures.
import { botKit, resolveKit } from '../../js/kit/catalog.js';
import { setPlayerKit } from '../../js/kit/current.js';

/** The elite outfits (level 30–50 and race unlocks), by name. */
export const OUTFITS = {
  legend: { jersey: 'jersey-legend', frame: 'frame-gold', wheels: 'wheels-gold', helmet: 'helmet-gold', glasses: 'glasses-gold', socks: 'socks-white' },
  pro: { jersey: 'jersey-pro', frame: 'frame-carbon-gold', wheels: 'wheels-carbon', helmet: 'helmet-black', glasses: 'glasses-blue', socks: 'socks-black' },
  hivis: { jersey: 'jersey-hivis', frame: 'frame-chrome', wheels: 'wheels-black', helmet: 'helmet-white', glasses: 'glasses-smoke', socks: 'socks-fluo' },
  retro: { jersey: 'jersey-retro', frame: 'frame-rosso', wheels: 'wheels-white', helmet: 'helmet-white', glasses: 'glasses-dark', socks: 'socks-white' },
  leader: { jersey: 'jersey-lider', frame: 'frame-gold', wheels: 'wheels-gold', helmet: 'helmet-gold', glasses: 'glasses-gold', socks: 'socks-white' },
  chrome: { jersey: 'jersey-tour-grand', frame: 'frame-chrome', wheels: 'wheels-white', helmet: 'helmet-white', glasses: 'glasses-blue', socks: 'socks-brumes' },
};

/** Seeded random (the same bunch each run). */
function rng(seed) { let s = seed >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/**
 * Dress the player and put a bunch round them. `posNow()`: your metre on the route; `wrap(m)`: a metre kept on the route.
 * The riders ride at your speed, fanned out across the road ahead of you (in the chase camera's view).
 */
export function raceShot(world, q, posNow, wrap = (m) => m) {
  const outfit = OUTFITS[q.get('kit')];
  if (outfit) {
    const kit = resolveKit({ shorts: 'shorts-black', ...outfit });
    setPlayerKit(kit);
    // (the rider model loads after the world: dressed again once it's there)
    const t = setInterval(() => { if (world.rider?.setKit) { world.rider.setKit(kit); setPlayerKit(kit); clearInterval(t); } }, 200);
  }
  const n = Math.max(0, Math.min(30, Number(q.get('race')) || 0));
  if (!n || !world.setRaceSource) return;
  const rand = rng(Number(q.get('seed')) || 7), speed = Number(q.get('raceSpeed')) || Number(q.get('move')) || 11;
  const bunch = [];
  for (let i = 0; i < n; i++) {
    // rows of three, 1.9 m apart, starting beside you; the first two just behind
    // a fan ahead of you: rows of three to four across the road, 2.4 m apart, the first row just off your shoulders
    const per = 3 + (Math.floor(i / 3) % 2), row = Math.floor(i / 3.5), col = (i % per) - (per - 1) / 2;
    bunch.push({ id: `b${i}`, dm: 2.2 + row * 2.4 + rand() * 0.9, x: col * 0.75 + (rand() - 0.5) * 0.15, kit: botKit(rand), hue: rand(), light: 0.5, cad: 84 + rand() * 12 });
  }
  world.setRaceSource(() => bunch.map((b) => ({ id: b.id, pos: wrap(posNow() + b.dm), x: b.x, speed, cadence: b.cad, grade: 0, power: 260, ftp: 280, hue: b.hue, light: b.light, kit: b.kit })));
}
