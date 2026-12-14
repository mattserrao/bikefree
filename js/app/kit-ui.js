// The rider's kit in the app ([rider kit, 13 Dec 2026], owner: "competing KM18 you earn a Colombia national jersey.
// Completion of routes, races, xp should all contribute to earning new kit"). Owner's answers: jersey, shorts, frame and
// wheels; earned by route finishes (their achievements), races, XP levels, achievements and segment bests; past rides
// count; the picker in the profile with the rider turning in 3D, locked items greyed with how to earn them; a "New kit
// unlocked" card on the summary with a button to wear it.
//   - what's earned: js/kit/catalog.js unlockedKit, from the saved XP total, achievements and XP awards (the data layer)
//   - what's worn: the choice per rider (localStorage), cleaned against what's earned, resolved to colours and handed to
//     the worlds (js/kit/current.js setPlayerKit → js/world/rider.js setKit)
// (Part of the app: js/app.js imports it.)
import { KIT_ITEMS, KIT_BY_ID, KIT_SLOTS, DEFAULT_KIT, EARNABLE, kitFacts, unlockedKit, cleanChoice, resolveKit, newlyUnlocked } from '../kit/catalog.js';
import { setPlayerKit, playerKit } from '../kit/current.js';
import { levelFor } from '../xp.js';
import { dataStore } from '../data/index.js';
import { $, log, profiles, escapeHtml } from './core.js';

const userId = () => profiles.active?.id || 'local';
const KEY = (u) => `bikefree.kit.${u}`;

// ---------- the choice (per rider, on this device) ----------
function storedChoice(u = userId()) {
  try { return { ...DEFAULT_KIT, ...JSON.parse(localStorage.getItem(KEY(u)) || '{}') }; } catch { return { ...DEFAULT_KIT }; }
}
function storeChoice(c, u = userId()) {
  try { localStorage.setItem(KEY(u), JSON.stringify(c)); } catch { /* private mode: worn for this visit only */ }
}

// ---------- what's earned ----------
/** The rider's facts from the data layer; extra: { xp, award } — a ride not yet saved, counted as if it were (the summary). */
async function facts(extra = null) {
  const ds = dataStore(), u = userId();
  const [xp, achievements, awards] = await Promise.all([
    ds.getXp(u).catch(() => ({ xp: 0 })), ds.getAchievements(u).catch(() => []), ds.getXpAwards ? ds.getXpAwards(u).catch(() => []) : [],
  ]);
  const total = (xp?.xp || 0) + (extra?.xp || 0);
  return kitFacts({ level: levelFor(total).level, achievements, awards: extra?.award ? [...awards, extra.award] : awards });
}

let unlocked = new Set(KIT_ITEMS.filter((i) => i.unlock.some((r) => r.type === 'default' || r.type === 'free')).map((i) => i.id));
let choice = cleanChoice(storedChoice(), unlocked);

/** Work out what's earned and dress the rider in the (cleaned) choice. Called at start, on a rider change, after a ride. */
export async function refreshKit() {
  try { unlocked = unlockedKit(await facts()); } catch (err) { log('app', `Kit: ${err?.message || err}`, 'debug'); }
  choice = cleanChoice(storedChoice(), unlocked);
  setPlayerKit(resolveKit(choice));
  renderProfileKit();
  return unlocked;
}

// ---------- a swatch: the item drawn in CSS ----------
export function swatchCss(it) {
  if (!it) return '#333';
  if (it.slot === 'glasses') return it.color ? `linear-gradient(160deg, #fff6 0 20%, ${it.color} 45%, #0008)` : '#1b2230';
  if (it.slot === 'helmet' || it.slot === 'socks') return it.color || 'linear-gradient(135deg, #ff7a1a 0 50%, #1f2a44 50%)';   // ([home, 14 Dec] "Kit colours" / no socks)
  if (it.slot === 'shorts' || it.slot === 'wheels' || it.slot === 'skin') return it.color;
  if (it.slot === 'frame') return `linear-gradient(135deg, ${it.a} 0 62%, ${it.b} 62% 74%, ${it.a} 74%)`;
  const a = it.a, p = it.p || it.b, q = it.q || it.b;
  if (it.logo) return `url(models/logos/${it.logo}.png) center / 92% auto no-repeat, ${a}`;   // ([rider kit] a logo jersey)
  switch (it.pattern) {
    case 'bands3': return `linear-gradient(${a} 0 50%, ${p} 50% 75%, ${q} 75%)`;
    case 'hoops': return `repeating-linear-gradient(${a} 0 7px, ${p} 7px 14px)`;
    case 'polka': return `radial-gradient(circle, ${p} 0 3.5px, transparent 4px) 0 0 / 12px 12px, ${a}`;
    case 'sash': return `linear-gradient(135deg, ${a} 0 40%, ${p} 40% 58%, ${a} 58%)`;
    case 'panel': return `linear-gradient(90deg, ${a} 0 40%, ${p} 40% 60%, ${a} 60%)`;
    case 'rainbow': return `linear-gradient(${a} 0 30%, #0033a0 30% 38%, #b5050a 38% 46%, #111 46% 54%, #f2b300 54% 62%, #00702a 62% 70%, ${a} 70%)`;
    case 'fade': return `linear-gradient(${a}, ${p})`;
    default: return a;
  }
}

const earnedCount = () => EARNABLE.filter((i) => unlocked.has(i.id)).length;

/** [home, 14 Dec] what the rider wears and how much is earned (the home screen's kit card). */
/** [1.0.2] whether an item is earned (the home screen's next unlock). */
export const isUnlocked = (id) => unlocked.has(id);
export const kitNow = () => ({ jersey: KIT_BY_ID[choice.jersey], choice: { ...choice }, earned: earnedCount(), total: EARNABLE.length });
function renderProfileKit() {
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:home'));   // ([home, 14 Dec] the home screen's kit card)
  const sw = $('pdKitSw'), sum = $('pdKitSum');
  if (sw) sw.style.background = swatchCss(KIT_BY_ID[choice.jersey]);
  if (sum) sum.textContent = `${KIT_BY_ID[choice.jersey]?.name} · ${earnedCount()} of ${EARNABLE.length} earned`;
}

// ---------- the picker ----------
let slot = 'jersey', view = null;

function renderGrid() {
  const g = $('kitGrid'); if (!g) return;
  g.innerHTML = KIT_ITEMS.filter((i) => i.slot === slot).map((i) => {
    const got = unlocked.has(i.id), on = choice[slot] === i.id;
    return `<button type="button" class="kit-item${on ? ' on' : ''}${got ? '' : ' locked'}${i.slot === 'skin' ? ' skin' : ''}" data-id="${i.id}" title="${escapeHtml(got ? i.name : `${i.name} — ${i.how}`)}">` +
      `<span class="kit-sw" style="background:${swatchCss(i)}"></span><span>${escapeHtml(i.name)}</span>${got ? '' : `<span class="lock">🔒 ${escapeHtml(i.how)}</span>`}</button>`;
  }).join('');
  for (const t of $('kitTabs').querySelectorAll('button')) t.classList.toggle('on', t.dataset.slot === slot);
  const cur = KIT_BY_ID[choice[slot]];
  $('kitDetail').textContent = cur ? `Wearing: ${cur.name}` : '';
  $('kitCount').textContent = `${earnedCount()} of ${EARNABLE.length} earned`;
}

function pick(id) {
  const it = KIT_BY_ID[id]; if (!it) return;
  if (!unlocked.has(id)) { $('kitDetail').textContent = `${it.name}: ${it.how}.`; return; }
  choice = { ...choice, [it.slot]: id };
  storeChoice(choice);
  const kit = resolveKit(choice);
  setPlayerKit(kit); view?.setKit(kit);
  renderGrid(); renderProfileKit();
}

/** The rider turning in 3D on the picker's canvas: its own small renderer, made on open, disposed on close. */
async function openView(canvas) {
  const [THREE, { loadRider }] = await Promise.all([import('../../vendor/three.js'), import('../world/rider.js')]);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.setSize(canvas.clientWidth || 340, canvas.clientHeight || 340, false);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, .1, 50);
  cam.position.set(2.6, 1.35, 2.2); cam.lookAt(0, .78, 0);
  scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x3a3328, 1.6));
  const sun = new THREE.DirectionalLight(0xfff2dd, 2.4); sun.position.set(3, 5, 2); scene.add(sun);
  const back = new THREE.DirectionalLight(0x9fc4ff, .9); back.position.set(-3, 2, -3); scene.add(back);
  let rider = null, raf = 0, t0 = performance.now(), dead = false;
  const V = {
    setKit(k) { rider?.setKit(k); },
    dispose() { dead = true; cancelAnimationFrame(raf); if (rider) rider.dispose(); renderer.dispose(); },
  };
  view = V;
  try { rider = await loadRider(); } catch (err) { log('app', `Kit preview: ${err?.message || err}`, 'debug'); }
  if (dead) { rider?.dispose(); return V; }
  if (rider) { scene.add(rider.group); rider.setKit(playerKit() || resolveKit(choice)); }
  const fwd = new THREE.Vector3(), pos = new THREE.Vector3();
  const frame = (now) => {
    if (dead) return;
    raf = requestAnimationFrame(frame);
    const t = (now - t0) / 1000, a = t * .5;
    if (rider) rider.update(pos, fwd.set(Math.sin(a), 0, Math.cos(a)), t * 4, 6, 1 / 60);   // (turning slowly, pedalling)
    renderer.render(scene, cam);
  };
  raf = requestAnimationFrame(frame);
  return V;
}

$('pdKit')?.addEventListener('click', async () => {
  slot = 'jersey';
  renderGrid();
  $('kitDlg').showModal();
  refreshKit().then(renderGrid);
  if (!view) openView($('kitView')).catch((err) => log('app', `Kit preview: ${err?.message || err}`, 'debug'));
});
$('kitTabs')?.addEventListener('click', (e) => { const b = e.target.closest('button[data-slot]'); if (b) { slot = b.dataset.slot; renderGrid(); } });
$('kitGrid')?.addEventListener('click', (e) => { const b = e.target.closest('.kit-item'); if (b) pick(b.dataset.id); });
$('kitDlg')?.addEventListener('close', () => { view?.dispose(); view = null; });

// ---------- the summary's card ----------
/**
 * The summary: kit this ride earns (as if saved: its XP and award lines counted). Fills #sumKit with a card per new item
 * and a "Wear it" button; hidden when there's none (and for a demo ride, which earns nothing).
 */
export async function showKitUnlocks(award) {
  const el = $('sumKit'); if (!el) return;
  el.hidden = true; el.innerHTML = '';
  if (!award || award.demo) return;
  try {
    const before = unlockedKit(await facts()), after = unlockedKit(await facts({ xp: award.xp, award }));
    const fresh = newlyUnlocked(before, after);
    if (!fresh.length) return;
    el.innerHTML = `<b>New kit unlocked</b><small class="muted"> · yours once the ride is saved</small>` + fresh.map((i) =>
      `<div class="kit-new"><span class="kit-sw" style="background:${swatchCss(i)}"></span><b>${escapeHtml(i.name)}</b><button type="button" data-wear="${i.id}">Wear it</button></div>`).join('');
    el.hidden = false;
  } catch (err) { log('app', `Kit unlocks: ${err?.message || err}`, 'debug'); }
}
$('sumKit')?.addEventListener('click', (e) => {
  const b = e.target.closest('button[data-wear]'); if (!b) return;
  const it = KIT_BY_ID[b.dataset.wear]; if (!it) return;
  choice = { ...choice, [it.slot]: it.id };
  storeChoice(choice);   // (worn from now if the ride is saved; cleaned away again at the next refresh if it's discarded)
  unlocked.add(it.id);
  setPlayerKit(resolveKit(choice)); renderProfileKit();
  b.textContent = 'Wearing'; b.disabled = true;
});

export { KIT_SLOTS };
