// [1.30.0] How an item of kit is earned, and how you earned yours (owner: "rider kit: clicking on items: how to display how to
// unlock them or show how you included them"). Pure: from the saved records.
//   earnedBy(it, rec)   { free } | { at, note } | null — rec: { achievements, awards, levels (js/app/ach-feed.js levelTimes) }
//   levelGoal(it, xp)   for a level's item: { need, have, left } in XP, else null
import { ruleMatches, inSeason } from './catalog.js';
import { levelFor, xpForLevel } from '../xp.js';

const ord = (n) => `${n}${['th', 'st', 'nd', 'rd'][n % 100 > 10 && n % 100 < 14 ? 0 : n % 10] || 'th'}`;
const ms = (t) => (t == null ? null : Number.isFinite(t) ? t : Date.parse(t) || null);

/** Every time one rule was met: [{ at, note }]. */
function timesOf(r, { achievements = [], awards = [], levels = [] }) {
  const items = (kind) => awards.flatMap((a) => (a.items || []).filter((i) => i.kind === kind).map((i) => ({ i, at: ms(a.at) })));
  switch (r.type) {
    case 'level': return levels.filter((l) => l.level === r.level).map((l) => ({ at: ms(l.at), note: '' }));
    case 'achievement': return achievements.filter((a) => a.unlockedAt && r.ids.some((p) => ruleMatches(p, a.achievementId))).map((a) => ({ at: ms(a.unlockedAt), note: '' }));
    case 'segmentTop': return items('segment').filter(({ i }) => /top time/.test(i.label) && /^KOM/.test(i.label) === (r.kind === 'climb')).map(({ at }) => ({ at, note: 'a top time' }));
    case 'race': return items('race').map(({ i, at }) => ({ at, race: i.race || (() => { const m = /(\d+)\D+of (\d+)/.exec(i.label || ''); return m ? { place: +m[1], field: +m[2] } : null; })() }))
      .filter(({ race: x }) => x && x.place <= r.place && x.field >= (r.minField || 1) && (!r.difficulty || (x.difficulty || 'medium') === r.difficulty)).map(({ at, race: x }) => ({ at, note: `${ord(x.place)} of ${x.field}` }));
    case 'season': return awards.filter((a) => a.rideId != null && a.at && inSeason(a.at, r.from, r.to)).map((a) => ({ at: ms(a.at), note: '' }));
    case 'tour': return items('tour').filter(({ i: { tour: t } }) => t && (r.kind === 'winAll' ? r.tours.includes(t.id) && t.gcPlace === 1 : r.kind === 'finish' ? !r.tour || t.id === r.tour
      : r.kind === 'jersey' ? (t.jerseys || []).includes(r.jersey) : t.gcPlace === 1 && (!r.tour || (r.tour === 'custom' ? t.custom : t.id === r.tour)))).map(({ i, at }) => ({ at, note: i.tour.gcPlace ? `${ord(i.tour.gcPlace)} overall` : '' }));
    default: return [];
  }
}
export function earnedBy(it, rec = {}) {
  if (it.unlock.some((r) => r.type === 'default' || r.type === 'free')) return { free: true };
  const first = it.unlock.flatMap((r) => { const t = timesOf(r, rec).filter((x) => x.at).sort((a, b) => a.at - b.at); return (r.kind === 'winAll' ? t.slice(-1) : t.slice(0, 1)); }).sort((a, b) => a.at - b.at)[0];
  return first || null;
}
export function levelGoal(it, xp = 0) {
  const r = it.unlock.find((x) => x.type === 'level');
  if (!r) return null;
  const need = xpForLevel(r.level);
  return { level: levelFor(xp).level, target: r.level, need, have: Math.min(need, xp), left: Math.max(0, Math.ceil(need - xp)) };
}
