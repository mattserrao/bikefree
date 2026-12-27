// [1.28.0] Where a goal takes you (owner: "Yes" to "have it open the route or race that earns it"): the home's goal cards
// and the Achievements screen's achievements still to do open what earns them. A goal's `go` is a short text, so it travels
// in the markup (data-go):
//   map:<map id>[:<km>]   its route (the shortest that's km long, for a one-ride distance)     race   Races, a single race
//   tours · tour:<id>     Races, the tours (that one opened)                                   easy   today's easy spin
//   climb                 the most climbing in about an hour     workout · ftp   the workouts, the FTP test, on a route
//   velo · velo-ftp · velo-workout   the velodrome (the test, a workout chosen)                kit    the rider kit
// (Part of the app: js/app.js imports every module in js/app/.)
import { $, toast } from './core.js';
import { routeFacts, factOf, minutesOf } from './route-browser.js';
import { routeItems } from './routes-menu.js';
import { flipDialog, flipView } from './flip.js';

/** A General achievement's go. `ridden`: the places you have a ride in (a Set); `doc`: routes/general-achievements.json. */
export function goOfGeneral(a, { ridden = new Set(), doc = {} } = {}) {
  const c = a.criteria || {}, fresh = (list) => list.find((p) => !ridden.has(p));
  switch (c.type) {
    case 'lifetime': return c.metric === 'climbM' ? 'climb' : 'easy';
    case 'streak': return 'easy';
    case 'countries': { const had = new Set([...ridden].map((p) => doc.countries?.[p])), p = Object.keys(doc.countries || {}).find((x) => !had.has(doc.countries[x])); return p ? `map:${p}` : 'easy'; }
    case 'region': { const p = fresh(c.region === 'all' ? Object.values(doc.regions || {}).flat() : doc.regions?.[c.region] || []); return p ? `map:${p}` : 'easy'; }
    case 'race': return 'race';
    case 'tour': return c.tour ? `tour:${c.tour}` : 'tours';
    case 'workouts': return 'workout';
    case 'ftpTest': return 'ftp';
    case 'kit': return 'kit';
    case 'velodrome': return 'velo';
    case 'place': return c.place !== 'velodrome' ? `map:${c.place}` : c.metric === 'ftpTest' ? 'velo-ftp' : c.metric === 'workouts' ? 'velo-workout' : 'velo';
    default: return 'easy';
  }
}
/** A map's achievement's go. */
export const goOfMap = (a, mapId) => `map:${mapId}${a.criteria?.type === 'distance' && a.criteria.scope === 'ride' ? `:${a.criteria.km}` : ''}`;

const mapOfItem = (it) => (it.graph ? String(it.baseId || '').replace(/^builtin-graph-/, '') : it.routeId);
const kmOf = (f) => (f.km || 0) * (f.item.raceLaps || 1);
/** The route for a map's goal: the shortest (that's km long; none is: the longest); null when the map has none. */
export function routeFor(mapId, km = 0) {   // (a draft's too — Osnabrück: no races on it, but it's ridden)
  const all = routeItems.filter((it) => it.kind === 'route' && !it.free && !it.endless && mapOfItem(it) === mapId).map(factOf).sort((a, b) => kmOf(a) - kmOf(b));
  return all.find((f) => kmOf(f) >= km - 0.5) || all.at(-1) || null;
}
/** The most climbing in an hour and a quarter or less. */
const climbRoute = (facts = routeFacts()) => facts.filter((f) => f.climb > 0 && f.profile && f.region !== 'mine' && minutesOf(f) <= 75).sort((a, b) => b.climb - a.climb)[0] || null;

/** What the card says it does. */
export function goLabel(go) {
  const k = String(go).split(':')[0];
  return { map: 'See the route', easy: 'See an easy route', climb: 'See a climb', race: 'Set up a race', tours: 'See the tours', tour: 'See the tour', workout: 'Pick a workout', ftp: 'Take the FTP test',
    velo: 'See the velodrome', 'velo-ftp': 'Take the test there', 'velo-workout': 'Pick a workout', kit: 'See the kit' }[k] || 'See how';
}

/** Go there (the Achievements screen closed first). */
export async function goTo(go) {
  const [k, id, km] = String(go).split(':');
  const { setView, openRoute } = await import('./home.js');
  for (const d of ['achievements', 'kitDlg', 'passportDlg', 'profileDlg']) if ($(d).open) $(d).close();
  const velo = () => routeFacts().find((f) => f.item.velodrome)?.item;
  const workouts = () => { if ($('wkPick').hidden) $('wkOpen').click(); $('wkPick').scrollIntoView?.({ block: 'center' }); };
  const easy = async () => { const { easySpin } = await import('./today.js'); return (easySpin()?.f || routeFacts()[0])?.item; };
  const test = async () => { const { chooseWorkout } = await import('./workouts-ui.js'); const w = await chooseWorkout((it) => it.ftpTest); if (w) toast(`${w.name} chosen: press Start when you're ready`); };
  if (k === 'map') {
    const f = routeFor(id, Number(km) || 0);
    if (f) return openRoute(f.item);
    setView('routes');
  } else if (k === 'race' || k === 'tours' || k === 'tour') {
    if (k === 'tour') { const { openTour } = await import('./today.js'); return openTour(id); }
    const { showTab } = await import('./races-view.js'); setView('races'); showTab(k === 'race' ? 'single' : 'tours');
  } else if (k === 'kit') $('pdKit').click();
  else if (k.startsWith('velo')) { await openRoute(velo()); if (k === 'velo-ftp') await test(); else if (k === 'velo-workout') workouts(); }
  else if (k === 'climb') await openRoute((climbRoute() || {}).item || await easy());
  else { await openRoute(await easy()); if (k === 'ftp') await test(); else if (k === 'workout') workouts(); }
}
// (the Achievements screen's and the home's: one listener)
document.addEventListener('click', (e) => { const el = e.target.closest?.('[data-go]'); if (!el) return; const go = el.dataset.go;
  if (!el.matches('button.ach-card')) goTo(go); else if (go === 'kit') flipDialog(el, $('kitDlg'), () => $('pdKit').click()); else flipView(el, () => goTo(go)); });   // ([1.30.0] the home's cards turn over)
document.addEventListener('keydown', (e) => { const el = e.target.closest?.('.ach[data-go]'); if (el && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); goTo(el.dataset.go); } });
