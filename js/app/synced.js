// [1.30.0] What a sync brought down, shown in place (owner: "there is a refresh bug on the main page shortly after it loads
// it refreshes once": the page used to reload itself at start whenever another device had changed anything). The settings and
// the rider are read again, and whatever draws from the saved records is drawn again: the home, the kit, XP, the tours; the
// routes and workouts lists only when one of your own came or went. Never during a ride (js/app/account-ui.js syncNow).
import { loadSettings } from '../settings.js';
import { settings, session, log } from './core.js';
import { worldSound } from '../world/toolbox/core/sound.js';
import { applyHudPrefs } from './ride-screen.js';
import { renderRouteCards, refreshRouteList, selectedRouteId } from './routes-menu.js';
import { renderWorkoutList, refreshWorkoutList } from './workouts-ui.js';
import { useActiveProfile } from './profiles-ui.js';
import { refreshXp } from './xp-ui.js';

export async function applySynced(r = {}) {
  if (session.hasRide) return;
  const units = settings.units;
  Object.assign(settings, loadSettings());
  useActiveProfile();   // (the rider's weight and FTP, the kit, the profile card)
  worldSound.setEnabled(settings.worldSound !== false);
  applyHudPrefs();
  refreshXp();
  if (r.library) { await refreshRouteList(selectedRouteId); await refreshWorkoutList(); } else if (units !== settings.units) { renderRouteCards(); renderWorkoutList(); }
  document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:synced'));
  document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:home'));
  log('sync', 'Shown in place: what changed on your other devices', 'debug');
}
