// [1.4.0] Tips on the loading screen (owner: "show tips (such as race commands)" — race and team calls, keys and buttons,
// features to try, this route's own): one at a time under the progress, a new one every TIPS.everyS while it loads.
// The route's: its timed climbs and sprints (js/app/segments-ui.js segmentsOnRoute), a race's calls in a race.
// (Part of the app: js/app.js imports every module in js/app/.)
import { segmentsOnRoute } from './segments-ui.js';
import { currentRace } from './race-ui.js';
import { fmtDist, distUnit, escapeHtml } from './core.js';

export const TIPS = { everyS: 7 };
/** The general tips: [kind, text] (kind: 'race' | 'keys' | 'try'). */
export const GENERAL_TIPS = [
  ['race', 'In a team race, call your team: 1 attack · 2 chase · 3 pull · 4 sit in — on the handlebars B, ▼, ▲ and Z.'],
  ['race', 'Riding as a domestique? Pull your leader to the climbs and the sprint: your leader’s place earns you XP.'],
  ['race', 'Sit in a wheel: the drafting pill shows how much the riders ahead save you.'],
  ['keys', 'Shift with ← → (or [ ]), and change the grade or a workout step’s power with ↑ ↓.'],
  ['keys', 'Space pauses and resumes. F goes full screen, M changes the minimap, W the weather.'],
  ['keys', 'E opens your emotes — then 1–7. Your arms only leave the bars when it’s safe.'],
  ['keys', 'C (or ▼ on a route) takes a screenshot. L marks a lap.'],
  ['try', 'Ride a route you’ve finished before: your best rides beside you as a ghost, with the gap on screen.'],
  ['try', 'Your PB on a timed climb or sprint rides with you from its start line.'],
  ['try', 'Tours: a few stages over a few days, jerseys for the overall, points and mountains — and a ceremony at the end.'],
  ['try', 'Pick a workout on any route: the ERG holds your power while the scenery goes by.'],
  ['try', 'Kit, frames, wheels and emotes unlock as you ride — see Rider kit in your profile.'],
  ['try', 'A ride in a new country earns its flag for your profile and your name plate.'],
  ['try', 'Name your team (Rider kit › Team): your teammates race in your colours.'],
];

/** This route's tips: its timed climbs and sprints, its length. */
export function routeTips(route) {
  if (!route) return [];
  const out = [];
  const segs = segmentsOnRoute(route) || [];
  const climbs = segs.filter((x) => x.def.kind === 'climb'), sprints = segs.filter((x) => x.def.kind === 'sprint');
  const name = (route.name || '').split(' · ').pop();
  if (climbs.length) {
    const c = climbs.reduce((a, b) => ((b.def.lengthM || 0) > (a.def.lengthM || 0) ? b : a)).def;
    out.push(['route', `${escapeHtml(name)}: ${climbs.length} timed climb${climbs.length > 1 ? 's' : ''} — the longest, ${escapeHtml(c.name)}, ${fmtDist(c.lengthM || 0, 1)} ${distUnit()}${Number.isFinite(c.avgGradePct) ? ` at ${c.avgGradePct.toFixed(1)} %` : ''}.`]);
  }
  if (sprints.length) out.push(['route', `${sprints.length} sprint${sprints.length > 1 ? 's' : ''} on this route: the banner over the road marks the start.`]);
  if (segs.length) out.push(['route', 'A top time on a segment over another rider earns the Climber or Sprinter kit — and a fist pump.']);
  return out;
}

/** The tips for this load, shuffled: the route's first, a race's calls in a race. */
export function tipsFor(route, race = !!currentRace()) {
  const mix = GENERAL_TIPS.filter(([k]) => k !== 'race' || race).map(([k, t]) => [k, escapeHtml(t)]);
  for (let i = mix.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [mix[i], mix[j]] = [mix[j], mix[i]]; }
  const first = race ? mix.filter(([k]) => k === 'race').slice(0, 1) : [];
  return [...first, ...routeTips(route), ...mix.filter((x) => !first.includes(x))];
}

let timer = 0;
/** Show the tips in `el` (one now, the next every TIPS.everyS); stop: showTips(null). */
export function showTips(el, route = null) {
  clearInterval(timer);
  if (!el) return;
  const list = tipsFor(route);
  let k = 0;
  const one = () => { const [kind, html] = list[k++ % list.length] || []; el.innerHTML = html ? `<b>${kind === 'race' ? 'Race tip' : kind === 'route' ? 'This route' : kind === 'keys' ? 'Keys' : 'Try this'}</b> ${html}` : ''; };
  one();
  timer = setInterval(one, TIPS.everyS * 1000);
}
