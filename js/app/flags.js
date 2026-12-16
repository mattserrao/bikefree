// [1.3.0] Country flags (owner: "Flags for riding in a country"): a saved ride in a country earns its flag — the United
// States, France, Germany, Italy, Colombia, and the Côte des Brumes's own (an invented flag for an invented coast). Shown as a
// row on the home screen's profile card and in the profile dialog; the race name plate (1.3.2) will carry yours.
// Which country a ride is in: routes/general-achievements.json "countries" (place → country), the Côte des Brumes added.
// (Part of the app: js/app.js imports every module in js/app/.)
import { countriesRidden } from './general-ui.js';
import { $, escapeHtml } from './core.js';

/** The flags, in the order shown: { code, name, svg (a 30 × 20 viewBox) }. */
export const FLAGS = [
  { code: 'US', name: 'United States', svg: `<rect width="30" height="20" fill="#fff"/>${Array.from({ length: 7 }, (_, i) => `<rect y="${(i * 20 / 6.5).toFixed(2)}" width="30" height="1.54" fill="#b22234"/>`).join('')}<rect width="13" height="10.8" fill="#3c3b6e"/>${[[2, 2], [5, 2], [8, 2], [11, 2], [3.5, 4.5], [6.5, 4.5], [9.5, 4.5], [2, 7], [5, 7], [8, 7], [11, 7], [3.5, 9.3], [6.5, 9.3], [9.5, 9.3]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r=".55" fill="#fff"/>`).join('')}` },
  { code: 'FR', name: 'France', svg: '<rect width="10" height="20" fill="#0055a4"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#ef4135"/>' },
  { code: 'DE', name: 'Germany', svg: '<rect width="30" height="6.67" fill="#000"/><rect y="6.67" width="30" height="6.67" fill="#dd0000"/><rect y="13.33" width="30" height="6.67" fill="#ffce00"/>' },
  { code: 'IT', name: 'Italy', svg: '<rect width="10" height="20" fill="#009246"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#ce2b37"/>' },   // [italy]
  { code: 'CO', name: 'Colombia', svg: '<rect width="30" height="10" fill="#fcd116"/><rect y="10" width="30" height="5" fill="#003893"/><rect y="15" width="30" height="5" fill="#ce1126"/>' },
  { code: 'BO', name: 'Bolivia', svg: '<rect width="30" height="6.67" fill="#d52b1e"/><rect y="6.67" width="30" height="6.67" fill="#f9e300"/><rect y="13.33" width="30" height="6.67" fill="#007934"/>' },
  { code: 'PE', name: 'Peru', svg: '<rect width="10" height="20" fill="#d91023"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#d91023"/>' },   // [peru-bolivia]
  { code: 'ES', name: 'Spain', svg: '<rect width="30" height="20" fill="#aa151b"/><rect y="5" width="30" height="10" fill="#f1bf00"/>' },   // [spain]
  { code: 'JP', name: 'Japan', svg: '<rect width="30" height="20" fill="#fff"/><circle cx="15" cy="10" r="6" fill="#bc002d"/>' },   // [japan]
  { code: 'GR', name: 'Greece', svg: '<rect width="30" height="20" fill="#0d5eaf"/><path d="M0 3.33h30M0 7.78h30M0 12.22h30M0 16.67h30" stroke="#fff" stroke-width="2.22"/><rect width="11.1" height="11.1" fill="#0d5eaf"/><path d="M5.55 0v11.1M0 5.55h11.1" stroke="#fff" stroke-width="2.22"/>' },   // [greece]
  // (invented: the coast's mist over the sea, a white wave, its lighthouse's gold light)
  { code: 'BR', name: 'Côte des Brumes', svg: '<rect width="30" height="20" fill="#1d3f66"/><rect width="30" height="9" fill="#9fb4c8"/><path d="M0 11 q4 -3 7.5 0 t7.5 0 t7.5 0 t7.5 0 v2 q-4 -3 -7.5 0 t-7.5 0 t-7.5 0 t-7.5 0z" fill="#eef1f4"/><circle cx="23" cy="5" r="2.2" fill="#e6b422"/>' },
];
/** A ride's place (a city or catalog route's id) → its flag's code (undefined: none). */
export const PLACE_FLAG = { longvalley: 'BR' };

/** A flag drawn inline (earned, or greyed). */
export function flagHtml(f, earned = true) {
  return `<span class="flag${earned ? '' : ' off'}" title="${escapeHtml(earned ? f.name : `${f.name} — ride there to earn it`)}"><svg viewBox="0 0 30 20" aria-hidden="true">${f.svg}</svg></span>`;
}

/** The row: every flag, the earned ones in colour; and how many. */
export async function renderFlags() {
  let have = new Set();
  try { have = await countriesRidden(); } catch { /* none yet */ }
  const html = FLAGS.map((f) => flagHtml(f, have.has(f.code))).join('') + `<small>Countries ridden · ${FLAGS.filter((f) => have.has(f.code)).length} of ${FLAGS.length}</small>`;   // ([1.6.2] not the profile icon's flag)
  for (const id of ['hpFlags', 'pdFlags']) { const el = $(id); if (el) el.innerHTML = html; }
  return have;
}
document.addEventListener('bf:home', () => { renderFlags().catch(() => {}); });
setTimeout(() => renderFlags().catch(() => {}), 1200);
