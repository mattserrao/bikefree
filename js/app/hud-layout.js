// The ride HUD's layout helpers: the minimap sits just above the power bar and elevation profile, whatever their
// height (the power bar's size setting, a phone's full-width bar), and the turn prompt / pills just under the top row
// on a phone. Sets CSS variables on the HUD: --hud-bottom-h, --hud-top-h. (Part of the app: js/app.js imports it.)
const hud = document.querySelector('#rideScreen .hud');
const bottom = hud?.querySelector('.hud-bottom'), tl = hud?.querySelector('.hud-tl'), tr = hud?.querySelector('.hud-right');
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
