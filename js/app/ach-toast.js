// [1.4.0] Achievement pop-ups (owner: "Achievement unlocks: need to linger 2x as long … bigger card with its icon"): a card
// at the top centre (bottom right on a computer: css/style.css) with the achievement's icon, its name and what it was for, on screen 14 s (twice the 7 s toast);
// several at once stack (up to three; the oldest goes first).
// (Part of the app: js/app.js imports every module in js/app/.)
import { escapeHtml, inUnits } from './core.js';
import { sound } from '../sound.js';
import { achievementXp } from '../xp.js';

export const ACH_TOAST = { showS: 14, max: 3, bigXp: 500 };   // ([1.32.0] from this much XP: the big sound)
const I = (body) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;
/** Icons by the achievements' "icon" names (routes/cities/*-achievements.json, routes/general-achievements.json). */
export const ACH_ICONS = {
  kom: I('<path d="M3 19l6-10 4 6 3-4 5 8z"/><path d="M9 9V4l3 1.5L9 7"/>'),
  sprint: I('<path d="M13 3L5 13h6l-1 8 8-10h-6z"/>'),
  distance: I('<path d="M8 21l2.5-18M16 21L13.5 3"/><path d="M12 7v1.5M12 11.5v1.5M12 16v1.5"/>'),
  landmark: I('<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>'),
  bridge: I('<path d="M2 16h20M4 16v4M20 16v4"/><path d="M2 16c4-7 16-7 20 0"/><path d="M8 12.6V16M12 11.5V16M16 12.6V16"/>'),
  view: I('<path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/>'),
  river: I('<path d="M3 9c2-2 4-2 6 0s4 2 6 0 4-2 6 0M3 15c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/>'),
  map: I('<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>'),
  chapel: I('<path d="M12 2v4M10 4h4"/><path d="M5 21V11l7-5 7 5v10z"/><path d="M10 21v-5a2 2 0 0 1 4 0v5"/>'),
  velodrome: I('<ellipse cx="7" cy="12" rx="5" ry="6"/><ellipse cx="17" cy="12" rx="5" ry="6"/>'),   // [1.4.0] (a figure 8)
  level: I('<path d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.4 6.8 19.1l1-5.8L3.5 9.2l5.9-.9z"/>'),   // [1.5.2] a level reached (a star)
  kit: I('<path d="M8 4l-4 3 2 4 2-1v10h8V10l2 1 2-4-4-3c-.6 1.6-2.2 2.6-4 2.6S8.6 5.6 8 4z"/>'),   // a kit unlock (a jersey)
  // [1.28.1] the General achievements' own (they nearly all had the medal)
  wheel: I('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="1.6"/><path d="M12 3v7.4M12 13.6V21M3 12h7.4M13.6 12H21"/>'),   // rides
  globe: I('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 2.6 4 5.6 4 9s-1 6.4-4 9c-3-2.6-4-5.6-4-9s1-6.4 4-9z"/>'),   // countries, regions
  flag: I('<path d="M5 21V4M5 4h14v10H5M5 9h14M9.7 4v10M14.3 4v10"/>'),   // races
  trophy: I('<path d="M8 4h8v5a4 4 0 0 1-8 0zM8 5H4.500c0 3 1.2 4.6 3.7 5M16 5h3.500c0 3-1.2 4.6-3.7 5M12 13v4M8.5 20h7M10 17h4v3h-4z"/>'),   // wins
  jersey: I('<path d="M8 4l-4 3 2 4 2-1v10h8V10l2 1 2-4-4-3c-.6 1.6-2.2 2.6-4 2.600S8.6 5.6 8 4z"/><path d="M8 14h8"/>'),   // a tour's jerseys
  team: I('<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.5"/><path d="M2.5 19c0-3.5 2.4-5.5 5.5-5.500s5.5 2 5.5 5.500M15.5 14c3.3-.3 6 1.5 6 5"/>'),
  streak: I('<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4M8.5 15l2.5 2.5 4.5-4.5"/>'),   // days and weeks in a row
  workout: I('<path d="M3 20h4v-6h4V7h4v9h4v4"/><path d="M3 20h18"/>'),   // its steps
  gauge: I('<path d="M4 18a9 9 0 1 1 16 0"/><path d="M12 14l4-5"/><circle cx="12" cy="14" r="1.4"/>'),   // the FTP test
  medal: I('<circle cx="12" cy="15" r="5"/><path d="M9 10L6 3h4l2 5 2-5h4l-3 7"/>'),
};

let box = null;
function host() {
  if (box?.isConnected) return box;
  box = document.createElement('div');
  box.className = 'ach-toasts'; box.setAttribute('aria-live', 'polite');
  document.body.append(box);
  return box;
}

/** Show an achievement unlocked: { name, description, icon, and its xp or criteria (how big it is) }. */
export function achievementToast(a = {}) {
  const h = host();
  while (h.childElementCount >= ACH_TOAST.max) h.firstElementChild.remove();
  const card = document.createElement('div');
  card.className = 'ach-toast';
  card.innerHTML = `<span class="ach-ic">${ACH_ICONS[a.icon] || ACH_ICONS.medal}</span><span><small>Achievement unlocked</small><b>${escapeHtml(inUnits(a.name))}</b>${a.description ? `<em>${escapeHtml(inUnits(a.description))}</em>` : ''}</span>`;
  h.append(card);
  sound.cue(achievementXp(a) >= ACH_TOAST.bigXp ? 'achievement-big' : 'achievement');   // [1.32.0] (several at once: once)
  requestAnimationFrame(() => card.classList.add('on'));
  setTimeout(() => { card.classList.remove('on'); setTimeout(() => card.remove(), 400); }, ACH_TOAST.showS * 1000);
  return card;
}
