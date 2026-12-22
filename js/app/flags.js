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
  { code: 'IC', name: 'Canary Islands', svg: '<rect width="10" height="20" fill="#f2f2ee"/><rect x="10" width="10" height="20" fill="#0768a9"/><rect x="20" width="10" height="20" fill="#fcd116"/>' },   // [new regions, 22 Dec 2026]
  { code: 'VN', name: 'Vietnam', svg: '<rect x="0" y="0" width="30" height="20" fill="#da251d"/><path d="M15 4l1.8 5.4h5.7l-4.6 3.3 1.8 5.4L15 14.8l-4.7 3.3 1.8-5.4L7.5 9.4h5.7z" fill="#ff0"/>' },   // [new regions]
  { code: 'IS', name: 'Iceland', svg: '<rect x="0" y="0" width="30" height="20" fill="#02529c"/><rect x="8" y="0" width="5" height="20" fill="#fff"/><rect x="0" y="7.5" width="30" height="5" fill="#fff"/><rect x="9.3" y="0" width="2.4" height="20" fill="#dc1e35"/><rect x="0" y="8.8" width="30" height="2.4" fill="#dc1e35"/>' },   // [new regions]
  { code: 'KE', name: 'Kenya', svg: '<rect x="0" y="0" width="30" height="20" fill="#fff"/><rect x="0" y="0" width="30" height="6" fill="#111"/><rect x="0" y="7" width="30" height="6" fill="#bb0000"/><rect x="0" y="14" width="30" height="6" fill="#006600"/><ellipse cx="15" cy="10" rx="2.6" ry="6.4" fill="#bb0000" stroke="#fff" stroke-width=".7"/>' },   // [new regions]
  { code: 'RW', name: 'Rwanda', svg: '<rect x="0" y="0" width="30" height="20" fill="#00a1de"/><rect x="0" y="10" width="30" height="5" fill="#fad201"/><rect x="0" y="15" width="30" height="5" fill="#20603d"/><circle cx="24.5" cy="4.8" r="2.3" fill="#e5be01"/>' },   // [new regions]
  { code: 'BX', name: 'Brazil', svg: '<rect x="0" y="0" width="30" height="20" fill="#009739"/><path d="M15 2.4L27 10 15 17.6 3 10z" fill="#fedd00"/><circle cx="15" cy="10" r="4.2" fill="#012169"/><path d="M11 9.2q4.4-1 8.1 1.9" stroke="#fff" stroke-width=".8" fill="none"/>' },   // [new regions]
  { code: 'GB', name: 'Britain', svg: '<rect width="30" height="20" fill="#012169"/><path d="M0 0L30 20M30 0L0 20" stroke="#fff" stroke-width="4"/><path d="M0 0L30 20M30 0L0 20" stroke="#c8102e" stroke-width="1.6"/><path d="M15 0V20M0 10H30" stroke="#fff" stroke-width="6.6"/><path d="M15 0V20M0 10H30" stroke="#c8102e" stroke-width="4"/>' },   // [new regions]
  { code: 'CO', name: 'Colombia', svg: '<rect width="30" height="10" fill="#fcd116"/><rect y="10" width="30" height="5" fill="#003893"/><rect y="15" width="30" height="5" fill="#ce1126"/>' },
  { code: 'BO', name: 'Bolivia', svg: '<rect width="30" height="6.67" fill="#d52b1e"/><rect y="6.67" width="30" height="6.67" fill="#f9e300"/><rect y="13.33" width="30" height="6.67" fill="#007934"/>' },
  { code: 'PE', name: 'Peru', svg: '<rect width="10" height="20" fill="#d91023"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#d91023"/>' },   // [peru-bolivia]
  { code: 'ES', name: 'Spain', svg: '<rect width="30" height="20" fill="#aa151b"/><rect y="5" width="30" height="10" fill="#f1bf00"/>' },   // [spain]
  { code: 'JP', name: 'Japan', svg: '<rect width="30" height="20" fill="#fff"/><circle cx="15" cy="10" r="6" fill="#bc002d"/>' },   // [japan]
  { code: 'GR', name: 'Greece', svg: '<rect width="30" height="20" fill="#0d5eaf"/><path d="M0 3.33h30M0 7.78h30M0 12.22h30M0 16.67h30" stroke="#fff" stroke-width="2.22"/><rect width="11.1" height="11.1" fill="#0d5eaf"/><path d="M5.55 0v11.1M0 5.55h11.1" stroke="#fff" stroke-width="2.22"/>' },   // [greece]
  { code: 'NZ', name: 'New Zealand', svg: '<rect width="30" height="20" fill="#012169"/><path d="M0 0l15 10M15 0L0 10" stroke="#fff" stroke-width="2"/><path d="M0 0l15 10M15 0L0 10" stroke="#c8102e" stroke-width=".8"/><path d="M7.5 0v10M0 5h15" stroke="#fff" stroke-width="3.2"/><path d="M7.5 0v10M0 5h15" stroke="#c8102e" stroke-width="1.9"/><g fill="#c8102e" stroke="#fff" stroke-width=".5"><path d="M22.50 2.50L22.87 3.49L23.93 3.54L23.10 4.19L23.38 5.21L22.50 4.63L21.62 5.21L21.90 4.19L21.07 3.54L22.13 3.49z"/><path d="M19.20 7.20L19.55 8.12L20.53 8.17L19.76 8.78L20.02 9.73L19.20 9.19L18.38 9.73L18.64 8.78L17.87 8.17L18.85 8.12z"/><path d="M25.60 6.40L25.95 7.32L26.93 7.37L26.16 7.98L26.42 8.93L25.60 8.39L24.78 8.93L25.04 7.98L24.27 7.37L25.25 7.32z"/><path d="M22.50 14.20L22.94 15.39L24.21 15.44L23.22 16.23L23.56 17.46L22.50 16.76L21.44 17.46L21.78 16.23L20.79 15.44L22.06 15.39z"/></g>' },   // [new zealand]
  { code: 'NO', name: 'Norway', svg: '<rect width="30" height="20" fill="#ba0c2f"/><path d="M11 0v20M0 10h30" stroke="#fff" stroke-width="5.4"/><path d="M11 0v20M0 10h30" stroke="#00205b" stroke-width="2.7"/>' },   // [norway]
  { code: 'CH', name: 'Switzerland', svg: '<rect width="30" height="20" fill="#d8232a"/><path d="M15 4v12M9 10h12" stroke="#fff" stroke-width="3.6"/>' },   // [alps]
  { code: 'AT', name: 'Austria', svg: '<rect width="30" height="20" fill="#c8102e"/><rect y="6.67" width="30" height="6.67" fill="#fff"/>' },   // [alps]
  { code: 'ZA', name: 'South Africa', svg: '<rect width="30" height="10" fill="#d23a28"/><rect y="10" width="30" height="10" fill="#2a3f94"/><path d="M-2 -1.5 12.5 10-2 21.5M12.5 10H31" stroke="#fff" stroke-width="6.6" fill="none"/><path d="M0 1.5 10.6 10 0 18.5z" fill="#f2b92e"/><path d="M-2 -1.5 12.5 10-2 21.5M12.5 10H31" stroke="#1f7a4c" stroke-width="4" fill="none"/><path d="M0 3.9 7.6 10 0 16.1z" fill="#f2b92e"/><path d="M0 5.2 6 10 0 14.8z" fill="#26241f"/>' },   // [south africa]
  { code: 'CL', name: 'Chile', svg: '<rect width="30" height="20" fill="#fff"/><rect y="10" width="30" height="10" fill="#d52b1e"/><rect width="10" height="10" fill="#0039a6"/><path d="M5 1.8 6 4.2 8.5 4.3 6.5 5.9 7.2 8.3 5 6.9 2.8 8.3 3.5 5.9 1.5 4.3 4 4.2Z" fill="#fff"/>' },
  { code: 'BE', name: 'Belgium', svg: '<rect width="10" height="20" fill="#000"/><rect x="10" width="10" height="20" fill="#fdda24"/><rect x="20" width="10" height="20" fill="#ef3340"/>' },   // [new routes, 20 Dec]
  { code: 'RO', name: 'Romania', svg: '<rect width="10" height="20" fill="#002b7f"/><rect x="10" width="10" height="20" fill="#fcd116"/><rect x="20" width="10" height="20" fill="#ce1126"/>' },   // [new routes]
  { code: 'CA', name: 'Canada', svg: '<rect width="30" height="20" fill="#fff"/><rect width="7.5" height="20" fill="#d80621"/><rect x="22.5" width="7.5" height="20" fill="#d80621"/><path d="M15 4.2l1 1.9 1.1-.5-.5 2.9 1.4-1.4.3.8 1.6-.3-.5 1.7.6.3-2.6 2.1.2.8-2.5-.3v2.4h-.5v-2.4l-2.5.3.2-.8-2.6-2.1.6-.3-.5-1.7 1.6.3.3-.8 1.4 1.4-.5-2.9 1.1.5z" fill="#d80621"/>' },   // [new routes]
  { code: 'AR', name: 'Argentina', svg: '<rect width="30" height="20" fill="#75aadb"/><rect y="6.67" width="30" height="6.67" fill="#fff"/><circle cx="15" cy="10" r="2.3" fill="#f6b40e"/>' },
  { code: 'AU', name: 'Australia', svg: '<rect width="30" height="20" fill="#12246a"/><path d="M0 0 15 10M15 0 0 10" stroke="#fff" stroke-width="2.4"/><path d="M0 0 15 10M15 0 0 10" stroke="#c8102e" stroke-width="1"/><path d="M7.5 0v10M0 5h15" stroke="#fff" stroke-width="3.4"/><path d="M7.5 0v10M0 5h15" stroke="#c8102e" stroke-width="2"/><g fill="#fff"><circle cx="7.5" cy="15" r="2"/><circle cx="22.5" cy="3.4" r="1.1"/><circle cx="18.8" cy="9" r="1.1"/><circle cx="26" cy="7.8" r="1.1"/><circle cx="22.5" cy="16.4" r="1.1"/><circle cx="24.2" cy="11.2" r=".7"/></g>' },   // [australia]
  { code: 'TW', name: 'Taiwan', svg: '<rect width="30" height="20" fill="#fe0000"/><rect width="15" height="10" fill="#000095"/><circle cx="7.5" cy="5" r="3.1" fill="none" stroke="#fff" stroke-width="1.7" stroke-dasharray=".95 .67"/><circle cx="7.5" cy="5" r="1.9" fill="#fff"/>' },   // [iconic]
  { code: 'IM', name: 'Isle of Man', svg: '<rect width="30" height="20" fill="#cf142b"/><g fill="none" stroke="#f7f5ee" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"><path d="M15 10l1.2-4.6 4.3 1.5 1-1.2"/><path d="M15 10l3.4 3.4-3.4 3-.6 1.5" /><path d="M15 10l-4.6 1.2-.9-4.5-1.5-.3"/></g>' },   // [iconic]
  { code: 'MA', name: 'Morocco', svg: '<rect width="30" height="20" fill="#c1272d"/><path d="M15 4.6l3.2 9.8-8.4-6.1h10.4l-8.4 6.1z" fill="none" stroke="#0f6b3c" stroke-width="1.2" stroke-linejoin="round"/>' },   // [morocco]
  // (invented: the coast's mist over the sea, a white wave, its lighthouse's gold light)
  { code: 'BR', name: 'Côte des Brumes', svg: '<rect width="30" height="20" fill="#1d3f66"/><rect width="30" height="9" fill="#9fb4c8"/><path d="M0 11 q4 -3 7.5 0 t7.5 0 t7.5 0 t7.5 0 v2 q-4 -3 -7.5 0 t-7.5 0 t-7.5 0 t-7.5 0z" fill="#eef1f4"/><circle cx="23" cy="5" r="2.2" fill="#e6b422"/>' },
];
/** Small flags in a row, decoration beside a name ([globe declutter] the Routes globe's labels, its buttons, the rows of cards). */
export const flagRow = (codes) => { const l = codes.map((c) => FLAGS.find((f) => f.code === c)).filter(Boolean); return l.length ? `<span class="fl-row" aria-hidden="true">${l.map((f) => `<svg viewBox="0 0 30 20" preserveAspectRatio="xMidYMid slice">${f.svg}</svg>`).join('')}</span>` : ''; };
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
