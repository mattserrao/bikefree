// [1.3.2] Your own team (owner: "Name own team — name and 3-letter code, a kit for your bot teammates, one team per
// profile, available from the start"), and your flag on the name plate (one of the flags you've earned, js/app/flags.js).
// Kept per rider on this device; set in the kit screen's Team tab. Read by the race (js/app/race-ui.js: your team's
// name, code and teammates' kit; the plates and the standings).
// (Part of the app: js/app.js imports every module in js/app/.)
import { KIT_BY_ID, resolveKit } from '../kit/catalog.js';
import { playerKit } from '../kit/current.js';
import { profiles } from './core.js';
import { codeOf, cleanCode } from '../race/field.js';   // (a team's code: pure)
export { codeOf, cleanCode };

const KEY = (u) => `bikefree.team.${u}`;
const userId = () => profiles.active?.id || 'local';

/** Your team: { name, code, jersey (a jersey's id, or null: your own), flag (a flag's code, or null) }. */
export function myTeam(u = userId()) {
  let t = {};
  try { t = JSON.parse(localStorage.getItem(KEY(u)) || '{}') || {}; } catch { t = {}; }
  const name = String(t.name || '').trim() || 'bikefree Racing';
  // (a code of your own, once you've typed one; else your team's name's)
  const code = t.codeSet && cleanCode(t.code).length === 3 ? cleanCode(t.code) : String(t.name || '').trim() ? codeOf(name) : 'BKF';
  return { name, code, codeSet: !!t.codeSet && cleanCode(t.code).length === 3, jersey: KIT_BY_ID[t.jersey]?.slot === 'jersey' ? t.jersey : null, flag: t.flag || null };
}
export function setTeam(patch, u = userId()) {
  const t = { ...myTeam(u), ...patch };
  try { localStorage.setItem(KEY(u), JSON.stringify(t)); } catch { /* private mode: for this visit only */ }
  return myTeam(u);
}
/** Your team for a race (js/race/field.js makeField userTeam): its name, code, and the kit your teammates ride in. */
export function raceTeam(u = userId()) {
  const t = myTeam(u), mine = { ...(playerKit() || resolveKit({})) };
  delete mine.body;      // (your kit, not your body: js/kit/body.js)
  const kit = t.jersey ? { ...mine, jersey: resolveKit({ jersey: t.jersey }).jersey } : mine;
  return { name: t.name, code: t.code, flag: t.flag, kit };
}
