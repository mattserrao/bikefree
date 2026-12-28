// The pause menu's Graphics panel (user, 23 Nov 2026: "in pausing an app, allow for change to graphics (both desktop
// and mobile same menus)"): scenery detail, time of day, weather, camera, minimap and power bar size, applied at once
// and saved (the same settings as the Settings dialog). Filled each time the pause overlay opens.
// (Part of the app: js/app.js imports it.)
import { saveSettings, hideDesktopOnlyOptions } from '../settings.js';
import { maxResScale } from '../world/tiers.js';
hideDesktopOnlyOptions();
import { $, settings, log } from './core.js';
import { applyHudPrefs, world } from './ride-screen.js';

const TIMES = [['auto', "Route's default"], ['morning', 'Morning'], ['midday', 'Midday'], ['golden', 'Golden hour'], ['night', 'Night']];
const WEATHER = [['clear', 'Clear'], ['marine', 'Marine layer'], ['clouds', 'Clouds'], ['rain', 'Rain']];
const QUALITY_LABEL = { low: 'Light', balanced: 'Balanced', high: 'High' };

function options(select, list, value) {
  select.replaceChildren(...list.map(([v, label]) => { const o = document.createElement('option'); o.value = v; o.textContent = label; return o; }));
  select.value = list.some(([v]) => v === value) ? value : list[0][0];
}

function fill() {
  $('pQuality').value = settings.worldQuality;
  // the times and weathers the world being ridden offers (CNY, SKAN: one fixed golden hour — no menu)
  const times = world?.timeOptions?.() || null;
  const tList = times ? [['auto', "Route's default"], ...times.map((t) => [t.key, t.label])] : TIMES;
  $('pTimeBox').hidden = !!times && times.length <= 1;
  options($('pTime'), tList, settings.worldTime || 'auto');
  const weathers = world?.weatherOptions?.() || [];
  $('pWeatherBox').hidden = !!world && weathers.length <= 1;
  options($('pWeather'), weathers.length ? weathers.map((w) => [w.key, w.label]) : WEATHER, world?.weatherKey ?? settings.worldWeather ?? 'clear');
  $('pCamera').value = settings.camera || 'close';
  $('pMinimapOn').checked = settings.minimap !== 'off';
  $('pMinimap').value = settings.minimap !== 'off' ? settings.minimap : (settings.minimapView || 'follow');
  $('pMinimap').disabled = settings.minimap === 'off';
  $('pHudSize').value = settings.hudSize;
  const g = settings.gfx;
  $('pFps').value = String(g.fps); $('pBattery').value = g.battery; $('pDistance').value = String(g.distance); $('pTrees').value = String(g.trees);
  $('pShadows').checked = g.shadows; $('pAtmos').checked = g.atmosphere; $('pVerge').checked = g.verge; $('pLife').checked = g.life; $('pPost').checked = g.post !== false;
  $('pTaa').checked = !!g.taa; $('pMotionBlur').checked = g.motionBlur !== false; $('pArena').checked = !!g.arena; $('pFlashes').checked = g.flashes !== false;   // ([render wave 4])
  // ([res, 4 Dec] user: "allow forced resolution selection (drop down menu, toggle to disable auto-resolution)")
  $('pAutoRes').checked = g.autoRes !== false; resOptions(g.res ?? 1); $('pRes').disabled = g.autoRes !== false;
  note();
}

/** [res, 14 Dec] (user: "allow users to go above 100% if their monitor supports it") 100 % is at most 1920 × 1080
 *  (render-core.js basePixelRatio); the choices above it only up to this screen's own pixels — on a 1080p monitor none.
 *  A saved choice this screen can't reach shows as the highest it can. */
function resOptions(res) {
  const max = maxResScale(settings.worldQuality) + .01, sel = $('pRes');
  for (const o of sel.options) o.hidden = o.disabled = Number(o.value) > max;
  const ok = [...sel.options].filter((o) => !o.hidden).map((o) => Number(o.value));
  sel.value = String(ok.includes(res) ? res : Math.max(...ok.filter((v) => v <= Math.max(res, 1))));
}

/** What a scenery-detail change does now, and what waits for the next ride (a renderer's anti-aliasing is fixed). */
function note() {
  const arena = world?.velodromeWorld && (world.slow || world.asked !== !!settings.gfx.arena);   // ([velodrome broadcast, 28 Dec 2026] its materials and screens are made with the hall)
  const started = world?.startQuality ?? world?.qualityKey;
  const el = $('pGfxNote');
  el.hidden = !arena && (!started || started === settings.worldQuality); if (arena) { el.textContent = world.slow ? 'The broadcast picture was eased because frames ran slow.' : 'The velodrome’s broadcast picture changes on your next ride.'; return; }
  el.textContent = `Draw distance and sharpness change now. Anti-aliasing and ground detail switch to ${QUALITY_LABEL[settings.worldQuality]} on your next ride.`;
}

function save(what) { saveSettings(settings); log('app', `Pause menu: ${what}`); }

$('pQuality').addEventListener('change', (e) => {
  if (world && world.startQuality == null) world.startQuality = world.qualityKey;
  settings.worldQuality = e.target.value; world?.setQuality(settings.worldQuality); save(`scenery detail ${settings.worldQuality}`); note();
  resOptions(settings.gfx.res ?? 1);   // ([res, 14 Dec] the tier's pixel ratio sets what 100 % is, and so how far above it goes)
});
$('pTime').addEventListener('change', (e) => { settings.worldTime = e.target.value; world?.setTimeOfDay(settings.worldTime); save(`time ${settings.worldTime}`); });
$('pWeather').addEventListener('change', (e) => { settings.worldWeather = e.target.value; world?.setWeather(settings.worldWeather); save(`weather ${settings.worldWeather}`); });
$('pCamera').addEventListener('change', (e) => { settings.camera = e.target.value; world?.setCamera?.(settings.camera); save(`camera ${settings.camera}`); });
const setMap = () => {
  const on = $('pMinimapOn').checked;
  settings.minimapView = $('pMinimap').value;
  settings.minimap = on ? settings.minimapView : 'off';
  $('pMinimap').disabled = !on;
  applyHudPrefs(); save(`minimap ${settings.minimap}`);
};
$('pMinimapOn').addEventListener('change', setMap);
$('pMinimap').addEventListener('change', setMap);
$('pHudSize').addEventListener('change', (e) => { settings.hudSize = e.target.value; applyHudPrefs(); save(`power bar ${settings.hudSize}`); });

// the finer settings (laptops): applied at once, saved
const setGfx = () => {
  settings.gfx = { fps: Number($('pFps').value), battery: $('pBattery').value, distance: Number($('pDistance').value), trees: Number($('pTrees').value),
    shadows: $('pShadows').checked, atmosphere: $('pAtmos').checked, verge: $('pVerge').checked, life: $('pLife').checked, post: $('pPost').checked, taa: $('pTaa').checked, motionBlur: $('pMotionBlur').checked,
    arena: $('pArena').checked, flashes: $('pFlashes').checked, autoRes: $('pAutoRes').checked, res: Number($('pRes').value) };
  $('pRes').disabled = settings.gfx.autoRes;
  world?.setGfx?.(settings.gfx); note(); save(`graphics ${JSON.stringify(settings.gfx)}`);
};
for (const id of ['pFps', 'pBattery', 'pDistance', 'pTrees', 'pShadows', 'pAtmos', 'pVerge', 'pLife', 'pPost', 'pTaa', 'pMotionBlur', 'pArena', 'pFlashes', 'pAutoRes', 'pRes']) $(id).addEventListener('change', setGfx);

// fill it whenever the overlay opens
const overlay = $('pauseOverlay');
new MutationObserver(() => { if (!overlay.hidden) fill(); }).observe(overlay, { attributes: true, attributeFilter: ['hidden'] });

export { fill as fillPauseGraphics };
