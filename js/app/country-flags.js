// [1.6.1] Your profile's icon (owner: "profile icons - allow user to set an icon. Should be a flag icon from most common
// countries"): a country's flag in place of your initials — the avatar in the header, the home's profile card and the
// profile dialog. Simplified flags (a 30 × 20 viewBox; the stars and emblems reduced to what reads at 26 px).
// (Part of the app: js/app.js imports every module in js/app/.)
import { escapeHtml } from './core.js';

const tri = (a, b, c) => `<rect width="10" height="20" fill="${a}"/><rect x="10" width="10" height="20" fill="${b}"/><rect x="20" width="10" height="20" fill="${c}"/>`;
const bands = (a, b, c) => `<rect width="30" height="6.67" fill="${a}"/><rect y="6.67" width="30" height="6.67" fill="${b}"/><rect y="13.33" width="30" height="6.67" fill="${c}"/>`;
const nordic = (bg, cross, inner) => `<rect width="30" height="20" fill="${bg}"/><rect x="8" width="${inner ? 6 : 4}" height="20" fill="${cross}"/><rect y="${inner ? 7 : 8}" width="30" height="${inner ? 6 : 4}" fill="${cross}"/>${inner ? `<rect x="9.5" width="3" height="20" fill="${inner}"/><rect y="8.5" width="30" height="3" fill="${inner}"/>` : ''}`;
const star = (cx, cy, r, fill) => { const p = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, rr = i % 2 ? r * 0.42 : r; p.push(`${(cx + rr * Math.cos(a)).toFixed(2)},${(cy + rr * Math.sin(a)).toFixed(2)}`); } return `<polygon points="${p.join(' ')}" fill="${fill}"/>`; };
const unionJack = '<rect width="30" height="20" fill="#012169"/><path d="M0 0L30 20M30 0L0 20" stroke="#fff" stroke-width="4"/><path d="M0 0L30 20M30 0L0 20" stroke="#c8102e" stroke-width="1.4"/><path d="M15 0V20M0 10H30" stroke="#fff" stroke-width="6"/><path d="M15 0V20M0 10H30" stroke="#c8102e" stroke-width="3.4"/>';

/** The flags to pick from: { code, name, svg }, in the picker's order (alphabetical by name). */
export const COUNTRY_FLAGS = [
  { code: 'AR', name: 'Argentina', svg: `${bands('#74acdf', '#fff', '#74acdf')}<circle cx="15" cy="10" r="2" fill="#f6b40e"/>` },
  { code: 'AU', name: 'Australia', svg: `<rect width="30" height="20" fill="#012169"/><g transform="scale(.5)">${unionJack}</g>${star(7.5, 15, 2.2, '#fff')}${star(23, 5, 1.2, '#fff')}${star(20, 10, 1.2, '#fff')}${star(25.5, 9, 1.2, '#fff')}${star(23, 16, 1.2, '#fff')}` },
  { code: 'AT', name: 'Austria', svg: bands('#ed2939', '#fff', '#ed2939') },
  { code: 'BE', name: 'Belgium', svg: tri('#000', '#fdda24', '#ef3340') },
  { code: 'BR', name: 'Brazil', svg: '<rect width="30" height="20" fill="#009c3b"/><polygon points="15,2.5 27,10 15,17.5 3,10" fill="#ffdf00"/><circle cx="15" cy="10" r="4" fill="#002776"/>' },
  { code: 'CA', name: 'Canada', svg: '<rect width="30" height="20" fill="#fff"/><rect width="7.5" height="20" fill="#d80621"/><rect x="22.5" width="7.5" height="20" fill="#d80621"/><path d="M15 4l1.2 2.4 1.6-.6-.6 3.4 1.8-1.6.6 1.2 1.8-.4-.8 2.2.9.6-3.5 2.6.4 1.4-3-.4.1 3h-1l.1-3-3 .4.4-1.4-3.5-2.6.9-.6-.8-2.2 1.8.4.6-1.2 1.8 1.6-.6-3.4 1.6.6z" fill="#d80621"/>' },
  { code: 'CN', name: 'China', svg: `<rect width="30" height="20" fill="#de2910"/>${star(5.5, 5, 3, '#ffde00')}${star(10.5, 2.2, 1, '#ffde00')}${star(12.5, 4.5, 1, '#ffde00')}${star(12.5, 7.5, 1, '#ffde00')}${star(10.5, 9.5, 1, '#ffde00')}` },
  { code: 'IC', name: 'Canary Islands', svg: '<rect width="10" height="20" fill="#f2f2ee"/><rect x="10" width="10" height="20" fill="#0768a9"/><rect x="20" width="10" height="20" fill="#fcd116"/>' },   // [new regions, 22 Dec 2026]
  { code: 'CO', name: 'Colombia', svg: '<rect width="30" height="10" fill="#fcd116"/><rect y="10" width="30" height="5" fill="#003893"/><rect y="15" width="30" height="5" fill="#ce1126"/>' },
  { code: 'BO', name: 'Bolivia', svg: '<rect width="30" height="6.67" fill="#d52b1e"/><rect y="6.67" width="30" height="6.67" fill="#f9e300"/><rect y="13.33" width="30" height="6.67" fill="#007934"/>' },
  { code: 'PE', name: 'Peru', svg: '<rect width="10" height="20" fill="#d91023"/><rect x="10" width="10" height="20" fill="#fff"/><rect x="20" width="10" height="20" fill="#d91023"/>' },   // [peru-bolivia]
  { code: 'CZ', name: 'Czechia', svg: '<rect width="30" height="10" fill="#fff"/><rect y="10" width="30" height="10" fill="#d7141a"/><polygon points="0,0 15,10 0,20" fill="#11457e"/>' },
  { code: 'DK', name: 'Denmark', svg: nordic('#c8102e', '#fff') },
  { code: 'FI', name: 'Finland', svg: nordic('#fff', '#002f6c') },
  { code: 'FR', name: 'France', svg: tri('#0055a4', '#fff', '#ef4135') },
  { code: 'DE', name: 'Germany', svg: bands('#000', '#dd0000', '#ffce00') },
  { code: 'IN', name: 'India', svg: `${bands('#ff9933', '#fff', '#138808')}<circle cx="15" cy="10" r="2.4" fill="none" stroke="#000080" stroke-width=".6"/>` },
  { code: 'IE', name: 'Ireland', svg: tri('#169b62', '#fff', '#ff883e') },
  { code: 'IT', name: 'Italy', svg: tri('#009246', '#fff', '#ce2b37') },
  { code: 'JP', name: 'Japan', svg: '<rect width="30" height="20" fill="#fff"/><circle cx="15" cy="10" r="6" fill="#bc002d"/>' },
  { code: 'MX', name: 'Mexico', svg: `${tri('#006847', '#fff', '#ce1126')}<circle cx="15" cy="10" r="2.2" fill="#8c5a2b"/>` },
  { code: 'NL', name: 'Netherlands', svg: bands('#ae1c28', '#fff', '#21468b') },
  { code: 'NZ', name: 'New Zealand', svg: `<rect width="30" height="20" fill="#012169"/><g transform="scale(.5)">${unionJack}</g>${star(22, 5, 1.4, '#cc142b')}${star(19, 10, 1.4, '#cc142b')}${star(25, 9, 1.2, '#cc142b')}${star(22, 16, 1.6, '#cc142b')}` },
  { code: 'NO', name: 'Norway', svg: nordic('#ba0c2f', '#fff', '#00205b') },
  { code: 'PL', name: 'Poland', svg: '<rect width="30" height="10" fill="#fff"/><rect y="10" width="30" height="10" fill="#dc143c"/>' },
  { code: 'PT', name: 'Portugal', svg: '<rect width="12" height="20" fill="#006600"/><rect x="12" width="18" height="20" fill="#ff0000"/><circle cx="12" cy="10" r="3.6" fill="#ffcc00"/><circle cx="12" cy="10" r="2" fill="#fff" stroke="#ff0000" stroke-width=".6"/>' },
  { code: 'SI', name: 'Slovenia', svg: `${bands('#fff', '#005da4', '#ed1c24')}<path d="M6 4h5v4.5q0 3-2.5 4q-2.5-1-2.5-4z" fill="#005da4" stroke="#ed1c24" stroke-width=".5"/>` },
  { code: 'ZA', name: 'South Africa', svg: '<rect width="30" height="10" fill="#e03c31"/><rect y="10" width="30" height="10" fill="#001489"/><path d="M0 0L13 10L0 20" fill="none" stroke="#fff" stroke-width="7"/><path d="M0 10H30" stroke="#fff" stroke-width="6.5"/><path d="M0 0L13 10L0 20" fill="none" stroke="#007749" stroke-width="4"/><path d="M13 10H30" stroke="#007749" stroke-width="4"/><polygon points="0,3 9.5,10 0,17" fill="#ffb81c"/><polygon points="0,4.8 7.2,10 0,15.2" fill="#000"/>' },
  { code: 'KR', name: 'South Korea', svg: '<rect width="30" height="20" fill="#fff"/><circle cx="15" cy="10" r="5" fill="#003478"/><path d="M10 10a5 5 0 0 1 10 0a2.5 2.5 0 0 1-5 0a2.5 2.5 0 0 0-5 0z" fill="#cd2e3a"/><g stroke="#000" stroke-width="1"><path d="M4 4.5l3-2.5M5 6l3-2.5M6 7.5l3-2.5M23 15l3-2.5M24 16.5l3-2.5M22 13.5l3-2.5M4 15.5l3 2.5M5 14l3 2.5M23 5l3 2.5M22 6.5l3 2.5"/></g>' },
  { code: 'ES', name: 'Spain', svg: '<rect width="30" height="20" fill="#aa151b"/><rect y="5" width="30" height="10" fill="#f1bf00"/>' },
  { code: 'SE', name: 'Sweden', svg: nordic('#006aa7', '#fecc00') },
  { code: 'CH', name: 'Switzerland', svg: '<rect width="30" height="20" fill="#d52b1e"/><rect x="13" y="4" width="4" height="12" fill="#fff"/><rect x="9" y="8" width="12" height="4" fill="#fff"/>' },
  { code: 'GB', name: 'United Kingdom', svg: unionJack },
  { code: 'US', name: 'United States', svg: `<rect width="30" height="20" fill="#fff"/>${Array.from({ length: 7 }, (_, i) => `<rect y="${(i * 20 / 6.5).toFixed(2)}" width="30" height="1.54" fill="#b22234"/>`).join('')}<rect width="13" height="10.8" fill="#3c3b6e"/>` },
];
export const COUNTRY_BY_CODE = Object.fromEntries(COUNTRY_FLAGS.map((f) => [f.code, f]));

/** A profile's icon: its flag (an inline svg), or null (the initials). */
export function avatarFlagSvg(code) {
  const f = COUNTRY_BY_CODE[code];
  return f ? `<svg viewBox="0 0 30 20" preserveAspectRatio="xMidYMid slice" role="img" aria-label="${escapeHtml(f.name)}"><title>${escapeHtml(f.name)}</title>${f.svg}</svg>` : null;
}
/** Draw a profile's avatar into `el`: the flag when one is set, else its initials. */
export function paintAvatar(el, p, initials) {
  if (!el) return;
  const svg = avatarFlagSvg(p?.flag);
  el.classList.toggle('has-flag', !!svg);
  if (svg) el.innerHTML = svg; else el.textContent = initials;
}
