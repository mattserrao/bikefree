// The settings dialog, and redrawing the charts on resize or a theme change.
// (Part of the app: js/app.js imports every module in js/app/.)
import { saveSettings, KG_PER_LB, isPhone } from '../settings.js';
import { sound } from '../sound.js';
import { applySound } from './sound-ui.js';
import { applyHallSound } from './hall-sound-ui.js';
import { $, log, settings, session, imperial } from './core.js';
import { chosen, showPane } from './route-options.js';
import { renderPreview } from './preview.js';
import { redrawMinimap, applyHudPrefs } from './ride-screen.js';
import { redrawRideProfile, renderHud, renderDiag } from './hud.js';
import { renderRouteCards, drawThumbs } from './routes-menu.js';
import { renderWorkoutList } from './workouts-ui.js';
import { renderProfile } from './profiles-ui.js';
import { fillPauseGraphics } from './pause-graphics.js';   // [1.1.0] its Graphics tab

// ---------- Settings dialog ----------
const dlg = $('settings');
const form = dlg.querySelector('form');
// [1.1.0] (owner: menu clarity) Settings in tabs — Ride, Display, Graphics, Sound, Advanced — each change applied and saved
// at once (no Save). The Graphics tab is the pause card's graphics (js/app/pause-graphics.js): one set of controls, opened
// from the pause card's "Graphics & settings" too.
function fillSettings() {
  const imp = imperial();
  const f = form.elements;
  f.theme.value = window.BFTheme?.pref() || 'system';
  f.units.value = settings.units;
  f.bike.value = +(imp ? settings.bikeKg / KG_PER_LB : settings.bikeKg).toFixed(1);
  f.shiftMode.value = settings.shiftMode;
  f.difficulty.value = settings.difficulty;
  $('diffOut').textContent = `${settings.difficulty}%`;
  f.realRatio.value = settings.realRatio;
  f.haptics.checked = settings.haptics;
  f.leftShiftsBoth.checked = !!settings.leftShiftsBoth;
  f.cobbleShake.checked = !!settings.cobbleShake;
  if (f.engine) { f.engine.value = settings.engine === 'classic' ? 'classic' : 'new'; f.engine.closest('label').hidden = isPhone(); }   // [engine]
  if (f.phoneEngine) { f.phoneEngine.checked = !!settings.phoneEngine; $('phoneEngineWrap').hidden = !isPhone(); }
  for (const k of ['sound', 'menuMusic', 'eventSounds', 'hallSound', 'commentary']) f[k].checked = settings[k] !== false;
  for (const k of ['menuMusicVol', 'eventVol', 'hallVol', 'commentaryVol']) f[k].value = settings[k];
  soundRows();
  f.kmMarkers.checked = settings.kmMarkers !== false;
  f.hillFeel.value = String(settings.hillFeel ?? 50);
  f.startGear.value = settings.startGear;
  for (const el of dlg.querySelectorAll('.u-weight')) el.textContent = imp ? 'lb' : 'kg';
  fillPauseGraphics();
}
form.elements.difficulty.addEventListener('input', (e) => { $('diffOut').textContent = `${e.target.value}%`; });
/** [1.32.0] Sound: a volume is dimmed while its sound is off. */
function soundRows() {
  const f = form.elements, all = f.sound.checked;
  f.menuMusic.disabled = f.eventSounds.disabled = f.hallSound.disabled = f.commentary.disabled = !all;
  f.menuMusicVol.disabled = !all || !f.menuMusic.checked;
  f.eventVol.disabled = !all || !f.eventSounds.checked;
  f.hallVol.disabled = !all || !f.hallSound.checked;
  f.commentaryVol.disabled = !all || !f.commentary.checked;
}
// (heard while you drag; saved on release, with the form's other changes)
for (const k of ['menuMusicVol', 'eventVol']) form.elements[k].addEventListener('input', (e) => sound.configure({ [k]: Number(e.target.value) }));
for (const k of ['hallVol', 'commentaryVol']) form.elements[k].addEventListener('input', (e) => applyHallSound({ [k]: Number(e.target.value) }));
function showSetTab(t) {
  for (const b of dlg.querySelectorAll('[data-stab]')) { const on = b.dataset.stab === t; b.classList.toggle('on', on); b.setAttribute('aria-selected', String(on)); }
  for (const p of dlg.querySelectorAll('[data-spane]')) p.hidden = p.dataset.spane !== t;
}
dlg.querySelector('.set-tabs').addEventListener('click', (e) => { const b = e.target.closest('[data-stab]'); if (b) showSetTab(b.dataset.stab); });
/** Open the settings (on a tab: 'graphics' from the pause card). */
export function openSettings(tab = 'ride') { fillSettings(); showSetTab(tab); dlg.showModal(); renderDiag(); }
$('settingsBtn').addEventListener('click', () => openSettings());
// what the form's own fields hold, applied and saved at once (the Graphics tab saves its own: pause-graphics.js)
const OWN = new Set(['theme', 'units', 'bike', 'shiftMode', 'difficulty', 'realRatio', 'haptics', 'leftShiftsBoth', 'cobbleShake', 'engine', 'sound', 'menuMusic', 'menuMusicVol', 'eventSounds', 'eventVol', 'hallSound', 'hallVol', 'commentary', 'commentaryVol', 'kmMarkers', 'hillFeel', 'startGear']);
function apply(name) {
  const f = form.elements;
  if (name === 'units') {
    const toImp = f.units.value === 'imperial';
    f.bike.value = +(toImp ? f.bike.value / KG_PER_LB : f.bike.value * KG_PER_LB).toFixed(1);
    for (const el of dlg.querySelectorAll('.u-weight')) el.textContent = toImp ? 'lb' : 'kg';
  }
  const imp = f.units.value === 'imperial';
  const kg = (v) => (imp ? Number(v) * KG_PER_LB : Number(v));
  Object.assign(settings, {
    units: f.units.value,
    bikeKg: kg(f.bike.value) || settings.bikeKg,
    shiftMode: f.shiftMode.value,
    difficulty: Number(f.difficulty.value),
    realRatio: Math.max(0, Number(f.realRatio.value) || 0),
    haptics: f.haptics.checked,
    leftShiftsBoth: f.leftShiftsBoth.checked,
    cobbleShake: f.cobbleShake.checked,
    engine: f.engine?.value === 'classic' ? 'classic' : 'new',
    phoneEngine: !!f.phoneEngine?.checked,
    sound: f.sound.checked,
    menuMusic: f.menuMusic.checked,
    menuMusicVol: Number(f.menuMusicVol.value),
    eventSounds: f.eventSounds.checked,
    eventVol: Number(f.eventVol.value),
    hallSound: f.hallSound.checked,
    hallVol: Number(f.hallVol.value),
    commentary: f.commentary.checked,
    commentaryVol: Number(f.commentaryVol.value),
    kmMarkers: f.kmMarkers.checked,
    hillFeel: Number(f.hillFeel.value) || 50,
    startGear: Math.min(24, Math.max(1, Math.round(Number(f.startGear.value) || 12))),
  });
  saveSettings(settings);
  if (name === 'theme') window.BFTheme?.set(f.theme.value);
  session.settingsChanged();
  applySound(); applyHallSound(); soundRows();
  if (name === 'sound' && settings.sound) sound.unlock();   // (turned on by this very click)
  if (name === 'eventVol' || (name === 'eventSounds' && settings.eventSounds)) sound.cue('segment');   // (how loud that is)
  applyHudPrefs();
  if (name === 'units') { renderRouteCards(); renderWorkoutList(); renderProfile(); showPane(chosen); }
  log('app', `Setting: ${name} (${settings.shiftMode.toUpperCase()} shifting, difficulty ${settings.difficulty}%, hill feel ${settings.hillFeel}%)`);
}
form.addEventListener('change', (e) => { const n = e.target.name; if (n && OWN.has(n)) apply(n); });
dlg.addEventListener('close', () => { renderRouteCards(); showPane(chosen); });   // (the menu drawn again with whatever changed)
// the pause card: its "Graphics & settings" opens them on Graphics; Controls unfolds the keys
$('pSettingsBtn').addEventListener('click', () => openSettings('graphics'));
$('pControlsBtn').addEventListener('click', () => { const c = $('pControls'); c.hidden = !c.hidden; $('pControlsBtn').setAttribute('aria-expanded', String(!c.hidden)); for (const el of c.querySelectorAll('.bf-only')) el.hidden = !settings.bugFinder; });

window.addEventListener('resize', () => { renderPreview(); drawThumbs(); redrawRideProfile(); redrawMinimap(); });
window.addEventListener('beforeunload', (e) => {
  if (session.hasRide) { e.preventDefault(); e.returnValue = ''; }
});

// Light / dark: charts are drawn on canvases, so redraw them when the appearance changes (incl. macOS switching).
window.BFTheme?.onChange(() => { renderPreview(); drawThumbs(); redrawRideProfile(); redrawMinimap(); renderHud(); });
