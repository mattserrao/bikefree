// [1.4.0] Achievement pop-ups (owner: "Achievement unlocks: need to linger 2x as long … bigger card with its icon"): a card
// at the top centre with the achievement's icon, its name and what it was for, on screen 14 s (twice the 7 s toast);
// several at once stack (up to three; the oldest goes first).
// (Part of the app: js/app.js imports every module in js/app/.)
import { escapeHtml } from './core.js';

export const ACH_TOAST = { showS: 14, max: 3 };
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

/** Show an achievement unlocked: { name, description, icon }. */
export function achievementToast(a = {}) {
  const h = host();
  while (h.childElementCount >= ACH_TOAST.max) h.firstElementChild.remove();
  const card = document.createElement('div');
  card.className = 'ach-toast';
  card.innerHTML = `<span class="ach-ic">${ACH_ICONS[a.icon] || ACH_ICONS.medal}</span><span><small>Achievement unlocked</small><b>${escapeHtml(a.name || '')}</b>${a.description ? `<em>${escapeHtml(a.description)}</em>` : ''}</span>`;
  h.append(card);
  requestAnimationFrame(() => card.classList.add('on'));
  setTimeout(() => { card.classList.remove('on'); setTimeout(() => card.remove(), 400); }, ACH_TOAST.showS * 1000);
  return card;
}
