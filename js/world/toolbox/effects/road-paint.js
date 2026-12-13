// Toolbox: spray paint on the road (user, 7 Dec 2026: "add item to cycling decor: logos or slogans spray painted on the
// ground") — what fans leave on a race's climbs: names and cheers, hearts, polka dots, arrows, bikes, a club's ring.
// Fictional words and generic symbols only (no sponsors, no trademarks, no real riders).
//
//   const P = roadPaint();                        // the atlas (one canvas texture, 4 × 8 cells of 256 × 128 px)
//   P.place(B, p, dir, k, { w, h })               // a quad on the road at p (x, y, z), its foot toward the riders coming
//                                                 // up `dir` (unit x, z), atlas cell k; B: a MeshBuilder with uvs
//   new THREE.Mesh(B.geometry(), P.material())    // one draw for every mark
//
// The look: each mark sprayed — the strokes laid down in several soft, offset passes (a can's fuzzy edge), a scatter of
// overspray specks round them and a few drips; whites, yellows, reds, blues and an orange, the paint a little faded.
// The cells are drawn once at load (a canvas); a map's own words (`words`) take the slogan cells.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { litMaterial } from '../materials/lit.js';

export const PAINT_COLS = 4, PAINT_ROWS = 8;
const CW = 256, CH = 128;
const COLORS = ['#f4f2ea', '#f2c12e', '#e0332e', '#2f6fd0', '#f08a24', '#f4f2ea', '#f4f2ea', '#f2c12e'];
/** The default marks: 20 slogans, 12 symbols. A word list replaces the slogans (a map's fans' names). */
export const PAINT_WORDS = ['ALLEZ !', 'VAS-Y', 'ALLEZ ALLEZ', 'COURAGE', 'HOP HOP', 'BRAVO', 'GO GO GO', 'FORZA', 'ALLEZ LÉA',
  'VAS-Y PAPA', 'ALLEZ TOM', 'ANNA ♥', 'PLUS QUE 1 KM', 'DANSE !', 'ON Y VA', 'ATTAQUE !', 'ALLEZ JULES', 'BELLE ÉTAPE', 'MERCI !', 'TOUS À FOND'];
export const PAINT_LOGOS = ['heart', 'polka', 'chevrons', 'bike', 'star', 'ring', 'arrow', 'smile', 'bolt', 'wheel', 'hearts', 'dots'];

const canvasOf = (w, h) => (typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h })
  : typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : null);

/** A small seeded sequence (the atlas comes out the same every load). */
function seq(seed) { let s = seed >>> 0 || 1; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

/** The symbols' paths, drawn into a cell centred at (0, 0), about 100 px tall. */
function logo(g, kind, col, r) {
  g.fillStyle = col; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round';
  const heart = (x, y, s) => { g.beginPath(); g.moveTo(x, y + s * .35); g.bezierCurveTo(x - s * .9, y - s * .3, x - s * .45, y - s * .95, x, y - s * .45); g.bezierCurveTo(x + s * .45, y - s * .95, x + s * .9, y - s * .3, x, y + s * .35); g.fill(); };
  if (kind === 'heart') heart(0, 10, 90);
  else if (kind === 'hearts') { heart(-55, 8, 55); heart(0, 0, 70); heart(55, 8, 55); }
  else if (kind === 'polka') { g.lineWidth = 7; g.beginPath(); g.arc(0, 0, 50, 0, 6.283); g.stroke(); for (let i = 0; i < 9; i++) { const a = i * 2.4, d = 14 + (i % 3) * 13; g.beginPath(); g.arc(Math.cos(a) * d, Math.sin(a) * d, 7, 0, 6.283); g.fill(); } }
  else if (kind === 'dots') { for (let i = -2; i <= 2; i++) for (let j = -1; j <= 1; j++) { g.beginPath(); g.arc(i * 38 + (j & 1) * 19, j * 34, 11, 0, 6.283); g.fill(); } }
  else if (kind === 'chevrons') { g.lineWidth = 16; for (let i = -1; i <= 1; i++) { g.beginPath(); g.moveTo(-28 + i * 42, -40); g.lineTo(i * 42 + 6, 0); g.lineTo(-28 + i * 42, 40); g.stroke(); } }
  else if (kind === 'arrow') { g.lineWidth = 16; g.beginPath(); g.moveTo(-85, 0); g.lineTo(55, 0); g.stroke(); g.beginPath(); g.moveTo(85, 0); g.lineTo(40, -38); g.lineTo(40, 38); g.closePath(); g.fill(); }
  else if (kind === 'bike') {
    g.lineWidth = 7; for (const x of [-48, 48]) { g.beginPath(); g.arc(x, 18, 30, 0, 6.283); g.stroke(); }
    g.beginPath(); g.moveTo(-48, 18); g.lineTo(-12, -22); g.lineTo(34, -22); g.lineTo(48, 18); g.moveTo(-12, -22); g.lineTo(2, 18); g.lineTo(34, -22);
    g.moveTo(-18, -34); g.lineTo(-4, -34); g.moveTo(30, -34); g.lineTo(40, -34); g.stroke();
  } else if (kind === 'wheel') { g.lineWidth = 7; g.beginPath(); g.arc(0, 0, 48, 0, 6.283); g.stroke(); for (let i = 0; i < 8; i++) { const a = i * .785; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * 48, Math.sin(a) * 48); g.stroke(); } }
  else if (kind === 'star') { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, d = i % 2 ? 22 : 55; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * d, Math.sin(a) * d); } g.closePath(); g.fill(); }
  else if (kind === 'ring') {   // a club's ring: "VC" in a circle (a fictional vélo-club)
    g.lineWidth = 8; g.beginPath(); g.arc(0, 0, 52, 0, 6.283); g.stroke(); g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 40, 0, 6.283); g.stroke();
    g.font = 'bold 44px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('VC', 0, 3);
  } else if (kind === 'smile') { g.lineWidth = 8; g.beginPath(); g.arc(0, 0, 50, 0, 6.283); g.stroke(); g.beginPath(); g.arc(0, 4, 30, .3, Math.PI - .3); g.stroke(); for (const x of [-18, 18]) { g.beginPath(); g.arc(x, -15, 7, 0, 6.283); g.fill(); } }
  else if (kind === 'bolt') { g.beginPath(); g.moveTo(-10, -55); g.lineTo(30, -55); g.lineTo(8, -8); g.lineTo(34, -8); g.lineTo(-22, 58); g.lineTo(-4, 6); g.lineTo(-30, 6); g.closePath(); g.fill(); }
  else { g.beginPath(); g.arc(0, 0, 40 + r() * 10, 0, 6.283); g.fill(); }
}

/** The atlas: slogan cells first (the words), then the symbols; each sprayed. */
// ([ascenso polish, 12 Dec] opts: inks — the cans' colours; clean — fewer, tighter passes, a heavier letter and less overspray:
//  legible from the saddle at a rider's low angle, where the soft passes and the specks ran together into a smear)
export function sprayAtlas(words = PAINT_WORDS, logos = PAINT_LOGOS, seed = 7, opts = {}) {
  const inks = opts.inks?.length ? opts.inks : COLORS, clean = !!opts.clean;
  const cv = canvasOf(CW * PAINT_COLS, CH * PAINT_ROWS), g = cv?.getContext?.('2d');
  if (!g) return null;
  const r = seq(seed), items = [...words.map((t) => ({ text: t })), ...logos.map((l) => ({ logo: l }))].slice(0, PAINT_COLS * PAINT_ROWS);
  g.clearRect(0, 0, cv.width, cv.height);
  items.forEach((it, k) => {
    const x0 = (k % PAINT_COLS) * CW, y0 = Math.floor(k / PAINT_COLS) * CH, col = inks[Math.floor(r() * inks.length)];
    g.save(); g.beginPath(); g.rect(x0 + 2, y0 + 2, CW - 4, CH - 4); g.clip();
    // the strokes: several soft passes, each a little off (a can's fuzzy edge)
    const draw = (dx, dy) => {
      g.save(); g.translate(x0 + CW / 2 + dx, y0 + CH / 2 + dy);
      if (it.text) {
        g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle';
        const wt = clean ? '900' : 'bold';
        let size = clean ? 86 : 74; g.font = `${wt} ${size}px sans-serif`;
        while (g.measureText(it.text).width > CW - 20 && size > 18) { size -= 4; g.font = `${wt} ${size}px sans-serif`; }
        g.rotate((r() - .5) * .08); g.fillText(it.text, 0, 4);
      } else { g.scale(.95, .95); logo(g, it.logo, col, r); }
      g.restore();
    };
    if (clean) { g.globalAlpha = .35; for (let p = 0; p < 2; p++) draw((r() - .5) * 2, (r() - .5) * 2); g.globalAlpha = 1; draw(0, 0); }
    else { g.globalAlpha = .28; for (let p = 0; p < 4; p++) draw((r() - .5) * 5, (r() - .5) * 5); g.globalAlpha = .9; draw(0, 0); }
    // overspray: specks round the marks, thicker near them (read from the cell's own paint)
    const img = g.getImageData(x0, y0, CW, CH), A = img.data;
    g.fillStyle = col;
    for (let s = 0; s < (clean ? 220 : 900); s++) {
      const x = Math.floor(r() * CW), y = Math.floor(r() * CH);
      let near = 0; for (const [dx, dy] of [[-6, 0], [6, 0], [0, -6], [0, 6]]) { const xi = x + dx, yi = y + dy; if (xi >= 0 && yi >= 0 && xi < CW && yi < CH && A[(yi * CW + xi) * 4 + 3] > 60) near++; }
      if (!near || r() > near / 4) continue;
      g.globalAlpha = .35 + r() * .4; g.fillRect(x0 + x, y0 + y, 1 + (r() < .3 ? 1 : 0), 1 + (r() < .3 ? 1 : 0));
    }
    // a few drips (down the cell: toward the riders, as the paint ran on the camber)
    g.globalAlpha = .7;
    for (let d = 0; d < (clean ? 1 : 3); d++) {
      const x = Math.floor(CW * (.2 + r() * .6));
      let y = CH - 1; while (y > 0 && A[(y * CW + x) * 4 + 3] < 90) y--;
      if (y < CH * .4) continue;
      const len = 6 + r() * 14; g.fillRect(x0 + x, y0 + y, 2, Math.min(len, CH - 3 - y));
    }
    g.restore();
  });
  g.globalAlpha = 1;
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

/** Cell k's uvs: [u0, v0, u1, v1] (the canvas's rows top down; flipY). */
export const paintCellUV = (k) => { const c = k % PAINT_COLS, r = Math.floor(k / PAINT_COLS); return [c / PAINT_COLS, 1 - (r + 1) / PAINT_ROWS, (c + 1) / PAINT_COLS, 1 - r / PAINT_ROWS]; };

/**
 * The road paint: its atlas, a placer and its material.
 *   words, logos   the marks (defaults above); cells: words first, then logos
 */
export function roadPaint({ words = PAINT_WORDS, logos = PAINT_LOGOS, seed = 7, inks = null, clean = false } = {}) {
  const n = Math.min(PAINT_COLS * PAINT_ROWS, words.length + logos.length), nWords = Math.min(words.length, n);
  let tex = null;
  return {
    count: n, words: nWords,
    /** A random cell: a slogan (share `wordShare`) or a symbol. */
    pick(rand, wordShare = .65) { return rand() < wordShare || nWords >= n ? Math.floor(rand() * nWords) : nWords + Math.floor(rand() * (n - nWords)); },
    /** The mark of cell k on the road: centred at p ({x, y, z}), its foot toward riders coming along dir ({x, z}, unit);
     *  w across the road, h along it (long letters read at a rider's low angle). */
    place(B, p, dir, k, { w = 3.2, h = 6.5, lift = .1 } = {}) {
      const nx = -dir.z, nz = dir.x, [u0, v0, u1, v1] = paintCellUV(k);
      const q = (a, b) => new THREE.Vector3(p.x + nx * a + dir.x * b, p.y + lift, p.z + nz * a + dir.z * b);
      B.quad(q(-w / 2, -h / 2), q(w / 2, -h / 2), q(w / 2, h / 2), q(-w / 2, h / 2), [u0, v0, u1, v0, u1, v1, u0, v1]);
    },
    /** The paint's material (one for every mark): its atlas, cut out round the strokes, a little rough. */
    material() {
      tex ||= sprayAtlas(words, logos, seed, { inks, clean });
      const m = litMaterial({ map: tex, alphaTest: clean ? .5 : .3, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, 'paint');
      // [13 Dec] clean paint keeps its coverage with distance: the mip levels average a stroke's alpha with the tarmac
      // round it, so past ~20 m the letters fell under the cut-out and the paint appeared only close to the rider (owner:
      // "road paint LOD is too close"). Alpha is raised by the mip level and sharpened to the cut (alpha-to-coverage style).
      if (clean) {
        m.onBeforeCompile = (sh) => {
          sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <alphatest_fragment>'), `{
            vec2 bfS = vec2(textureSize(map, 0)), bfDx = dFdx(vMapUv * bfS), bfDy = dFdy(vMapUv * bfS);
            float bfLod = max(0., .5 * log2(max(dot(bfDx, bfDx), dot(bfDy, bfDy))));
            diffuseColor.a *= 1. + bfLod * .45;
            diffuseColor.a = clamp((diffuseColor.a - .3) / max(fwidth(diffuseColor.a), 1e-4) + .5, 0., 1.);
          }
          #include <alphatest_fragment>`);
        };
        m.customProgramCacheKey = () => 'bf-road-paint-clean';
      }
      return m;
    },
    texture() { return (tex ||= sprayAtlas(words, logos, seed, { inks, clean })); },
  };
}
