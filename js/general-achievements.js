// The General achievements ([home, 14 Dec 2026], owner: "Lifetime milestones, Places, Races, Habits & training"): across
// every map, worked out from what the rider has already saved — so past rides count. Pure: the app (js/app/general-ui.js)
// gathers the facts and stores the unlocks through the data layer.
//
//   routes/general-achievements.json: { regions: { US|EU|FR|IT|CO|condores|AN|ES|JP|GR|NZ|NO|AL|ZA|AU|MA|PT|WC: [place…] }, countries: { place: code }, achievements: [
//     { id, name, description, group, criteria } ] }
//   criteria:
//     { type: 'lifetime', metric: 'km' | 'climbM' | 'rides', value }
//     { type: 'countries', count }                 { type: 'region', region: 'US' | 'EU' | 'FR' | 'IT' | 'CO' | 'all' }
//     { type: 'race', kind: 'finish' | 'podium' | 'win' | 'domestique', count?, minField?, difficulty? }
//     { type: 'tour', kind: 'stage' | 'finish' | 'win' | 'jersey', jersey? }
//     { type: 'place', place, metric: 'rides' | 'km' | 'workouts' | 'ftpTest' | 'rideKm', value }   ([1.4.0] the velodrome's)
//     { type: 'velodrome', metric: 'laps' | 'lapUnderS' | 'event' | 'allEvents', value?, event? }   ([1.5.0]: f.velo { laps, bestLapS, events })
//     { type: 'streak', unit: 'day' | 'week', count }   { type: 'workouts', count }   { type: 'ftpTest' }   { type: 'kit', count }
//
//   facts: { rides: [{ startedAt, distanceM, ascentM, place, mode, name }], races: [{ place, field, difficulty, role,
//            leaderPlace }], tours: [{ stageWins, finished, won, jerseys: [] }], kit: n }

const dayKey = (t) => { const d = new Date(t); return `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`; };
const dayIndex = (t) => { const d = new Date(t); return Math.round(new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime() / 864e5); };
const weekIndex = (t) => Math.floor((dayIndex(t) + 3) / 7);   // (weeks from Monday)

/** The longest run of consecutive days (or weeks) with a ride. */
export function longestStreak(times, unit = 'day') {
  const idx = [...new Set(times.map((t) => (unit === 'week' ? weekIndex(t) : dayIndex(t))))].sort((a, b) => a - b);
  let best = 0, run = 0, prev = null;
  for (const i of idx) { run = prev != null && i === prev + 1 ? run + 1 : 1; best = Math.max(best, run); prev = i; }
  return best;
}

/** Each achievement's progress: [{ a, have, need, done }]. */
export function generalStatus(doc, f) {
  const rides = f.rides || [], races = f.races || [], tours = f.tours || [];
  const places = new Set(rides.map((r) => r.place).filter(Boolean));
  const countries = new Set([...places].map((p) => doc.countries?.[p]).filter(Boolean));
  const allPlaces = Object.values(doc.regions || {}).flat();
  return (doc.achievements || []).map((a) => {
    const c = a.criteria || {};
    let have = 0, need = 1;
    switch (c.type) {
      case 'lifetime':
        need = c.value;
        have = c.metric === 'km' ? rides.reduce((t, r) => t + (r.distanceM || 0), 0) / 1000
          : c.metric === 'climbM' ? rides.reduce((t, r) => t + (r.ascentM || 0), 0) : rides.length;
        break;
      case 'countries': need = c.count; have = countries.size; break;
      case 'region': { const list = c.region === 'all' ? allPlaces : doc.regions?.[c.region] || []; need = list.length; have = list.filter((p) => places.has(p)).length; break; }
      case 'race': {
        need = c.count || 1;
        const ok = races.filter((r) => (c.kind === 'finish' ? true : c.kind === 'podium' ? r.place <= 3 : c.kind === 'win' ? r.place === 1 && r.role !== 'domestique'
          : c.kind === 'domestique' ? r.role === 'domestique' && r.leaderPlace === 1 : false)
          && (!c.minField || r.field >= c.minField) && (!c.difficulty || r.difficulty === c.difficulty));
        have = ok.length;
        break;
      }
      case 'tour':
        // ([brumes tours, 14 Dec] `tour`: one tour's own; kind 'winAll': each of `tours` won; a jersey held at that tour's end)
        { const of = c.tour ? tours.filter((x) => x.id === c.tour) : tours;
          if (c.kind === 'winAll') { need = c.tours.length; have = c.tours.filter((id) => tours.some((x) => x.id === id && x.won)).length; break; }
          have = c.kind === 'stage' ? of.reduce((t, x) => t + (x.stageWins || 0), 0) : c.kind === 'finish' ? of.filter((x) => x.finished).length
            : c.kind === 'win' ? of.filter((x) => x.won).length : c.kind === 'anyJersey' ? of.filter((x) => (x.jerseys || []).some((j) => j !== 'equipo')).length
            : of.filter((x) => (x.jerseys || []).includes(c.jersey)).length; }
        break;
      case 'streak': need = c.count; have = longestStreak(rides.map((r) => r.startedAt), c.unit); break;
      case 'workouts': need = c.count; have = rides.filter((r) => r.mode === 'workout').length; break;
      case 'ftpTest': have = rides.some((r) => r.mode === 'workout' && /\bftp\b|ramp test/i.test(r.name || '')) ? 1 : 0; break;
      case 'kit': need = c.count; have = f.kit || 0; break;
      case 'velodrome': {   // ([1.5.0] the arena's own: { metric: 'laps' | 'lapUnderS' | 'event' | 'allEvents', value, event })
        const v = f.velo || {};
        need = c.metric === 'laps' ? c.value : c.metric === 'allEvents' ? 3 : 1;
        have = c.metric === 'laps' ? v.laps || 0 : c.metric === 'lapUnderS' ? (v.bestLapS != null && v.bestLapS < c.value ? 1 : 0)
          : c.metric === 'event' ? ((v.events || []).includes(c.event) ? 1 : 0) : c.metric === 'allEvents' ? new Set(v.events || []).size : 0;
        break;
      }
      case 'place': {   // ([1.4.0] one place's own: { place, metric: 'rides' | 'km' | 'workouts' | 'ftpTest' | 'rideKm' | 'streakDays', value })
        const at = rides.filter((r) => r.place === c.place);
        need = c.metric === 'ftpTest' ? 1 : c.value;
        have = c.metric === 'km' ? at.reduce((t, r) => t + (r.distanceM || 0), 0) / 1000 : c.metric === 'rideKm' ? Math.max(0, ...at.map((r) => (r.distanceM || 0) / 1000))
          : c.metric === 'streakDays' ? longestStreak(at.map((r) => r.startedAt), 'day') : c.metric === 'workouts' ? at.filter((r) => r.mode === 'workout').length : c.metric === 'ftpTest' ? (at.some((r) => r.mode === 'workout' && /\bftp\b|ramp test/i.test(r.name || '')) ? 1 : 0) : at.length;
        break;
      }
      default: need = 1; have = 0;
    }
    return { a, have: Math.min(have, need), need, done: have >= need };
  });
}
export { dayKey };
