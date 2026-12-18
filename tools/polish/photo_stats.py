"""What a route photo measures (tools/polish/shoot.mjs's 800 × 450 stills). Every number is compared with the same number
on Côte des Brumes' photos, taken with the same renderer, so a software renderer's colours are no excuse either way.

  detail     how much is going on beside the road (edges per pixel left and right of it, below the skyline)
  flat       share of the picture, sky and road left out, in blank patches with nothing in them
  depth      how different the far, middle and near bands are in light and colour: layers read as distance
  colour     how colourful it is (Hasler and Süsstrunk's measure)
  loud       share of pixels in a raw, very strong warm colour (the rider left out)
  dark       share of the picture almost black
"""
import numpy as np
from PIL import Image

KEYS = ('detail', 'flat', 'depth', 'colour', 'loud', 'dark')


def stats(path):
    im = Image.open(path).convert('RGB').resize((800, 450)); a = np.asarray(im).astype(np.int32); H, W, _ = a.shape
    lum = (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) // 1000
    mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
    yy, xx = np.mgrid[0:H, 0:W]
    rider = (abs(xx - W / 2) < 62) & (yy > 150) & (yy < 405)
    # the road: a wedge from the vanishing point down to the bottom corners' inside
    road = (yy > 160) & (abs(xx - W / 2) < (yy - 130) * 1.15 + 10)
    grad = np.zeros((H, W)); grad[:, 1:] += abs(np.diff(lum, axis=1)); grad[1:] += abs(np.diff(lum, axis=0))
    # the sky: smooth pixels joined to the top of their column
    smooth = grad < 14; sky = np.cumprod(smooth, axis=0).astype(bool) & (lum > 60)
    land = ~sky & ~road & ~rider
    side = land & (yy > 130) & (yy < 400)
    B = 25; bl = grad[:H // B * B, :W // B * B].reshape(H // B, B, W // B, B).mean((1, 3)); lb = land[:H // B * B, :W // B * B].reshape(H // B, B, W // B, B).mean((1, 3)) > .7
    band = lambda lo, hi: a[land & (yy >= lo) & (yy < hi)].mean(0) if (land & (yy >= lo) & (yy < hi)).sum() > 200 else None
    bands = [b for b in (band(60, 160), band(160, 250), band(250, 430)) if b is not None]
    rg = (a[..., 0] - a[..., 1])[land]; yb = ((a[..., 0] + a[..., 1]) / 2 - a[..., 2])[land]
    warm = (a[..., 0] >= mx) & (sat > .78) & (mx > 185) & ~rider
    return dict(detail=float(grad[side].mean()) if side.any() else 0., flat=float((bl[lb] < 5).mean()) if lb.any() else 0.,
                depth=float(np.mean([np.linalg.norm(bands[i] - bands[i + 1]) for i in range(len(bands) - 1)])) if len(bands) > 1 else 0.,
                colour=float(np.hypot(rg.std(), yb.std()) + .3 * np.hypot(rg.mean(), yb.mean())) if land.any() else 0.,
                loud=float(warm[~road].mean()), dark=float((lum[~rider] < 14).mean()))


def against(s, ref):
    """0–100: how near each number is to the quality bar's own range (ref: { key: (low, high) }): inside it 100. Only the
    bad side counts: too little detail, depth or colour; too much flat, loud or dark."""
    out = {}
    for k in KEYS:
        lo, hi = ref[k]; span = max(hi - lo, {'detail': 3, 'flat': .08, 'depth': 8, 'colour': 8, 'loud': .006, 'dark': .05}[k])
        miss = max(0, lo - s[k]) if k in ('detail', 'depth', 'colour') else max(0, s[k] - hi)
        out[k] = round(max(0, 100 - 60 * miss / span))
    return out
