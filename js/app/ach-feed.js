// [1.5.2] The recent feed (owner: the home's achievements "scroll through up to 5 of the most recent"; categories — "Type,
// Place, Levels, Kit unlocks" — for the Achievements screen; the home card auto-rotates, only what's earned).
// One list, newest first, of what you've earned: achievements (General and every map's), levels reached (worked out from
// your saved rides' XP awards) and kit unlocks (the time each was first seen: js/app/kit-ui.js kitSeen). Each item:
//   { kind: 'ach' | 'level' | 'kit', id, name, description, icon, at, place (a map's name, or null), placeId, cat, swatch? }
// cat (achievements): climb · sprint · sights · distance · races · habits · places; levels: level; kit: kit.
// (Part of the app: js/app.js imports every module in js/app/.)
import { levelFor, xpForLevel } from '../xp.js';
import { KIT_BY_ID } from '../kit/catalog.js';

export const CATEGORIES = [
  ['climb', 'Climbs'], ['sprint', 'Sprints'], ['sights', 'Landmarks and views'], ['distance', 'Distance'],
  ['races', 'Races and tours'], ['habits', 'Habits and training'], ['places', 'Places'], ['level', 'Levels'], ['kit', 'Kit unlocks'],
];
const SIGHTS = new Set(['landmark', 'view', 'bridge', 'river', 'chapel', 'map']);

/** An achievement's type: by its icon (a map's), else its General group and criterion. */
export function catOf(a, group = null) {
  const icon = a?.icon, c = a?.criteria || {};
  if (icon === 'kom') return 'climb';
  if (icon === 'sprint') return 'sprint';
  if (SIGHTS.has(icon)) return 'sights';
  if (icon === 'distance') return 'distance';
  if (group === 'Races') return 'races';
  if (group === 'Habits & training') return 'habits';
  if (group === 'Places' || icon === 'velodrome') return 'places';
  if (c.type === 'lifetime') return c.metric === 'climbM' ? 'climb' : 'distance';
  return 'distance';
}

/** When each level was reached: the saved rides' XP awards, oldest first, added up → [{ level, at }] (level 2 up). */
export function levelTimes(awards = []) {
  const list = [...awards].filter((a) => !a.demo && Number.isFinite(a.xp) && a.xp > 0).sort((x, y) => (x.at ?? 0) - (y.at ?? 0));
  const out = [];
  let xp = 0, level = 1;
  for (const a of list) {
    xp += a.xp;
    const L = levelFor(xp).level;
    for (let n = level + 1; n <= L; n++) out.push({ level: n, at: a.at ?? 0, xp: xpForLevel(n) });
    level = Math.max(level, L);
  }
  return out;
}

/**
 * The feed: earned achievements (state: [{ achievementId, unlockedAt }], defs: Map id → { name, description, icon, cat,
 * place, placeId }), levels (levelTimes), kit unlocks (seen: { itemId: time }) → newest first; times unknown (0) left out.
 */
export function buildFeed({ state = [], defs = new Map(), levels = [], seen = {} } = {}) {
  const t = (v) => (typeof v === 'number' ? v : Date.parse(v));
  const out = [];
  for (const s of state) {
    const d = defs.get(s.achievementId), at = t(s.unlockedAt);
    if (d && Number.isFinite(at) && at > 0) out.push({ kind: 'ach', id: s.achievementId, name: d.name, description: d.description, icon: d.icon || 'medal', at, place: d.place || null, placeId: d.placeId || 'general', cat: d.cat });
  }
  for (const l of levels) if (l.at > 0) out.push({ kind: 'level', id: `level-${l.level}`, name: `Level ${l.level}`, description: `${l.xp.toLocaleString('en-US')} XP`, icon: 'level', at: l.at, place: null, placeId: null, cat: 'level' });
  for (const [id, at] of Object.entries(seen || {})) {
    const it = KIT_BY_ID[id];
    if (it && at > 0) out.push({ kind: 'kit', id, name: it.name, description: `${it.slot[0].toUpperCase()}${it.slot.slice(1)}`, icon: 'kit', at, place: null, placeId: null, cat: 'kit', item: it });
  }
  return out.sort((x, y) => y.at - x.at);
}
