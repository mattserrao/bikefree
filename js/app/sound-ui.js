// [1.32.0] The menu's music and the events' sounds, wired to the app (the player: js/sound.js; the settings: Settings › Sound).
// The music plays on the menu screens and fades as a ride loads; the events play in a ride (and on the menu: an achievement
// that comes with saving one). The rest are asked for where they happen: js/app/race-ui.js (the countdown, the finish),
// segments-ui.js (a segment's start, a PB), ach-toast.js, xp-ui.js (a level up), velodrome-ui.js and race-ui.js (the last lap).
// (Part of the app: js/app.js imports every module in js/app/.)
import { sound } from '../sound.js';
import { log, session, settings } from './core.js';

sound.onError = (err) => log('app', `Sound: ${err?.message || err}`, 'debug');
export function applySound() { sound.configure(settings); }
applySound();

// a click, tap or key lets the browser play sound; it stays wired, as a phone can stop the audio (a call, the lock screen)
const wake = () => sound.unlock();
for (const ev of ['pointerup', 'click', 'keydown', 'touchend']) addEventListener(ev, wake, { passive: true, capture: true });
document.addEventListener('visibilitychange', () => sound.setHidden(document.hidden));

sound.menuStart();   // (heard from the first click, tap or key)
document.addEventListener('bf:ride-open', () => { sound.menuStop(); sound.preload(); });
document.addEventListener('bf:ride-closed', () => sound.menuStart());

// the end of a route (or the finish you set on it); a race's own finish is in race-ui.js, the same moment: heard once
session.addEventListener('routeFinished', () => sound.cue('finish'));
session.addEventListener('routeGoal', () => sound.cue('finish'));
