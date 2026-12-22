// The ride HUD's layout helpers: the minimap sits just above the power bar and elevation profile, whatever their
// height (the power bar's size setting, a phone's full-width bar), and the turn prompt / pills just under the top row
// on a phone. Sets CSS variables on the HUD: --hud-bottom-h, --hud-top-h. (Part of the app: js/app.js imports it.)
//
// [mobile quality, 21 Dec 2026] (owner's iPhone screenshot: the race over the KOM's banner, the buttons over the riders, the
// distance to go shown twice) a phone held upright gets one column at the top — the numbers with the grade as a fourth, then
// the race and the segment as a line each, then small chips — the buttons at the lower right, what's ahead under the profile.
// The same elements are moved between their places as the screen turns, so every module goes on writing to its own.
const hud = document.querySelector('#rideScreen .hud');
const bottom = hud?.querySelector('.hud-bottom'), tl = hud?.querySelector('.hud-tl'), tr = hud?.querySelector('.hud-right');
/** A phone held upright (css/style.css: the same width). */
const upright = globalThis.matchMedia?.('(max-width: 600px)');
if (hud && upright?.addEventListener) {
  const $ = (s) => hud.querySelector(s), top = $('.hud-top');
  const moves = [   // [what, its place on a phone]; its own place is a comment left where it was
    [$('.tr-main'), () => tl.append($('.tr-main'))],
    [$('#hudRows'), () => bottom.append($('#hudRows'))],
    [$('#hRace'), () => top.prepend($('#hRace'))],
    [$('#hKom'), () => $('#hRace').after($('#hKom'))],
    [$('#hTurn'), () => $('#hKom').after($('#hTurn'))],
    [$('#emoteMenu'), () => hud.append($('#emoteMenu'))],
    [$('.hud-buttons'), () => hud.append($('.hud-buttons'))],
  ].filter(([el]) => el).map(([el, go]) => { const mark = document.createComment(''); el.before(mark); return { el, go, mark }; });
  const place = () => { hud.classList.toggle('upright', upright.matches); for (const m of moves) { if (upright.matches) m.go(); else m.mark.after(m.el); } };
  upright.addEventListener('change', place); place();
  // a tap opens the race's whole panel, or the demo's speed slider; another closes it
  $('#hRace')?.addEventListener('click', () => $('#hRace').classList.toggle('open'));
  $('#hDemo')?.addEventListener('click', (e) => { if (!e.target.closest('input')) $('#hDemo').classList.toggle('open'); });
}
if (hud && bottom && 'ResizeObserver' in window) {
  const set = () => {
    hud.style.setProperty('--hud-bottom-h', `${Math.round(bottom.getBoundingClientRect().height)}px`);
    document.documentElement.style.setProperty('--ride-bottom-h', `${Math.round(bottom.getBoundingClientRect().height)}px`);   // ([1.4.0] the messages over it)
    // ([1.4.0] owner: "aligned bottom row" — the power bar's bottom edge from the screen's: the minimap's bottom sits there)
    const strip = bottom.querySelector('.strip');
    if (strip?.offsetParent) {
      hud.style.setProperty('--hud-strip-bottom', `${Math.round(hud.getBoundingClientRect().bottom - strip.getBoundingClientRect().bottom)}px`);
      document.documentElement.style.setProperty('--ride-strip-top', `${Math.round(innerHeight - strip.getBoundingClientRect().top)}px`);   // (the messages just over it)
    }
    const top = Math.max(tl?.getBoundingClientRect().bottom || 0, 0) - hud.getBoundingClientRect().top;
    hud.style.setProperty('--hud-tl-bottom', `${Math.round(top)}px`);
    hud.style.setProperty('--hud-tr-bottom', `${Math.round((tr?.getBoundingClientRect().bottom || 0) - hud.getBoundingClientRect().top)}px`);
  };
  const ro = new ResizeObserver(set);
  for (const el of [hud, bottom, tl, tr, bottom.querySelector('.strip')]) if (el) ro.observe(el);
  set();
}
