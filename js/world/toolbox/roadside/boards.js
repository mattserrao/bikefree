// Road boards: the small roadside signs of a European road, all drawn into one texture atlas and merged into
// two draws (the boards and their posts), however many there are. Kinds:
//   "bend"     a numbered hairpin (Alpe d'Huez: "Virage n° 7", the altitude and the stage winners' names)
//   "town"     the town entry sign (white, red border, the name in capitals); "townEnd" adds the red bar
//   "col"      a pass summit (the col's name and altitude)
//   "info"     any short text board
// A board's lettering faces the rider who comes, its posts stand behind it; "front": false turns it round. ("front": true and "postBehind", in many scenes, ask for what is now the rule.)
// Placed by distance and side like every roadside kit. Portable: a scene's "boards" list.
//
//   "boards": [ { "atM": 120781, "kind": "bend", "number": 7, "alt": 1390, "lines": ["Gianni Bugno 1990"], "side": "left" },
//               { "atM": 33000, "kind": "town", "title": "Saint-Étienne-en-Dévoluy" } ]
import * as THREE from '../../../../vendor/three.js';
import { roadFrame } from './details.js';

const SW = 256, SH = 128, COLS = 8;
const SIZE = { warn: [.8, .8, 1.55], limit: [.62, .62, 1.75], ruta: [.5, .56, 1.7], bend: [1.05, .66, 1.75], town: [1.4, .6, 1.5], townEnd: [1.4, .6, 1.5], col: [1.6, .8, 1.8], info: [1.4, .7, 1.6] };   // width, height, height of the board's foot

function drawBoard(ctx, x, y, b) {
  const W = SW, H = SH, k = b.kind;
  ctx.save(); ctx.translate(x, y);
  // [km18 realism, 13 Dec] shaped signs (cut out on the board's alpha): "warn" a yellow diamond (Colombia's SP signs;
  // b.symbol 'descent' — the truck on a steep slope — or 'curveL' / 'curveR'), "limit" a round speed limit (b.number), "ruta" the
  // national road's shield (b.number). Drawn in a square at the cell's left; the board quad takes that square only.
  if (k === 'warn' || k === 'limit' || k === 'ruta') {
    const S = H, c = S / 2;
    if (k === 'warn') {
      ctx.fillStyle = '#16161a'; ctx.beginPath(); ctx.moveTo(c, 2); ctx.lineTo(S - 2, c); ctx.lineTo(c, S - 2); ctx.lineTo(2, c); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#f2c418'; ctx.beginPath(); ctx.moveTo(c, 9); ctx.lineTo(S - 9, c); ctx.lineTo(c, S - 9); ctx.lineTo(9, c); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#16161a';
      if (b.symbol === 'descent') {
        ctx.beginPath(); ctx.moveTo(30, 82); ctx.lineTo(98, 82); ctx.lineTo(98, 58); ctx.closePath(); ctx.fill();   // the slope
        ctx.save(); ctx.translate(58, 62); ctx.rotate(-.33); ctx.fillRect(-16, -14, 26, 13); ctx.fillRect(12, -10, 10, 9);   // the truck
        ctx.beginPath(); ctx.arc(-9, 1, 4, 0, 7); ctx.arc(14, 1, 4, 0, 7); ctx.fill(); ctx.restore();
        ctx.font = 'bold 15px sans-serif'; ctx.textAlign = 'center'; ctx.fillText(b.label || '', 70, 100);
      } else {
        const d = b.symbol === 'curveL' ? -1 : 1;
        ctx.lineWidth = 10; ctx.strokeStyle = '#16161a'; ctx.beginPath(); ctx.moveTo(c, 96); ctx.lineTo(c, 66); ctx.quadraticCurveTo(c, 44, c + d * 20, 36); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(c + d * 30, 30); ctx.lineTo(c + d * 12, 26); ctx.lineTo(c + d * 20, 46); ctx.closePath(); ctx.fill();
      }
    } else if (k === 'limit') {
      ctx.fillStyle = '#f7f6f1'; ctx.beginPath(); ctx.arc(c, c, c - 2, 0, 7); ctx.fill();
      ctx.lineWidth = 12; ctx.strokeStyle = '#d02a24'; ctx.beginPath(); ctx.arc(c, c, c - 9, 0, 7); ctx.stroke();
      ctx.fillStyle = '#16161a'; ctx.textAlign = 'center'; ctx.font = 'bold 48px sans-serif'; ctx.fillText(String(b.number ?? ''), c, c + 2);
    } else {
      ctx.fillStyle = '#f7f6f1'; ctx.beginPath(); ctx.moveTo(10, 8); ctx.lineTo(S - 10, 8); ctx.lineTo(S - 10, 70); ctx.quadraticCurveTo(S - 14, 108, c, S - 4); ctx.quadraticCurveTo(14, 108, 10, 70); ctx.closePath(); ctx.fill();
      ctx.lineWidth = 5; ctx.strokeStyle = '#16161a'; ctx.stroke();
      ctx.fillStyle = '#16161a'; ctx.textAlign = 'center'; ctx.font = 'bold 42px sans-serif'; ctx.fillText(String(b.number ?? ''), c, 60);
    }
    ctx.restore(); return;
  }
  ctx.fillStyle = '#f7f6f1'; ctx.fillRect(0, 0, W, H);
  ctx.textBaseline = 'middle';
  if (k === 'bend') {
    ctx.strokeStyle = '#1f4fa3'; ctx.lineWidth = 6; ctx.strokeRect(5, 5, W - 10, H - 10);
    ctx.fillStyle = '#1f4fa3'; ctx.textAlign = 'center';
    ctx.font = 'bold 64px sans-serif'; ctx.fillText(String(b.number ?? ''), 52, 58);
    ctx.font = 'bold 13px sans-serif'; ctx.fillText('VIRAGE', 52, 100);
    ctx.textAlign = 'left';
    ctx.font = 'bold 16px sans-serif'; ctx.fillText(b.alt ? `Alt. ${b.alt} m` : '', 100, 26);
    ctx.font = '600 14px sans-serif';
    (b.lines || []).slice(0, 4).forEach((l, i) => ctx.fillText(l, 100, 52 + i * 20, W - 110));
  } else if (b.style === 'co' && (k === 'town' || k === 'col' || k === 'info')) {
    // [km18, 12 Dec] Colombia's informational signs (INVÍAS): white letters and border on green; heights in m.s.n.m.
    ctx.fillStyle = '#1d6b3a'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#f4f4ee'; ctx.lineWidth = 5; ctx.strokeRect(7, 7, W - 14, H - 14);
    ctx.fillStyle = '#f4f4ee'; ctx.textAlign = 'center';
    const name = k === 'town' ? (b.title || '').toUpperCase() : (b.title || '');
    ctx.font = `bold ${name.length > 18 ? 19 : name.length > 12 ? 24 : 28}px sans-serif`;
    const two = k === 'col' || (b.lines || []).length;
    ctx.fillText(name, W / 2, two ? 46 : H / 2, W - 30);
    ctx.font = '600 17px sans-serif';
    if (k === 'col') ctx.fillText(b.alt ? `${b.alt.toLocaleString('es-CO')} m.s.n.m.` : '', W / 2, 86);
    else (b.lines || []).slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, 80 + i * 20, W - 26));
  } else if (b.style === 'jp') {
    // [japan, 16 Dec] Japan's signs: white on blue, the name in Japanese over its romanised line (title '今治|Imabari'); "col" (a height): white on brown
    ctx.fillStyle = k === 'col' ? '#6a4630' : '#1d4f9a'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#f7f6f1'; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14);
    ctx.fillStyle = '#f7f6f1'; ctx.textAlign = 'center';
    const [ja, en] = (b.title || '').split('|'), L = [en, ...(k === 'col' ? [b.alt ? `標高 ${b.alt.toLocaleString('en')} m` : ''] : b.lines || [])].filter(Boolean), F = "'Hiragino Sans', 'Yu Gothic', 'Noto Sans JP', 'Noto Sans CJK JP', sans-serif";
    ctx.font = `bold ${ja.length > 12 ? 20 : ja.length > 7 ? 26 : 34}px ${F}`; ctx.fillText(ja, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28);
    ctx.font = `600 ${L.length > 2 ? 15 : 18}px ${F}`; L.slice(0, 3).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * (L.length > 2 ? 20 : 25), W - 26));
  } else if (b.style === 'ch' || b.style === 'at') {
    // [alps, 17 Dec] Switzerland and Austria: main-road signs white on blue; a town's name, Swiss white on blue, Austrian black on white in a blue
    // frame; "col" (a pass, a height): white on brown
    const at = b.style === 'at' && k === 'town', bg = k === 'col' ? '#6b4426' : at ? '#f7f6f1' : '#1f4fa0', fg = at ? '#16181a' : '#f7f6f1'; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = at ? '#1f4fa0' : fg; ctx.lineWidth = at ? 12 : 4; ctx.strokeRect(8, 8, W - 16, H - 16); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en')} m` : ''] : b.lines || []).filter(Boolean);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 34);
    ctx.font = '600 18px sans-serif'; L.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 30));
  } else if (b.style === 'no') {
    // [norway, 17 Dec] Norway's signs: black on yellow (directions, sights), a town's name black on white; "col" (a height): white on brown
    const bg = k === 'col' ? '#6b4426' : k === 'town' ? '#f7f6f1' : '#f4c518', fg = k === 'col' ? '#f7f6f1' : '#16181a'; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = fg; ctx.lineWidth = 5; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en')} moh` : ''] : b.lines || []).filter(Boolean);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28);
    ctx.font = '600 18px sans-serif'; L.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 26));
  } else if (b.style === 'us') {
    // [iconic, 17 Dec] a United States national park's signs: white on brown, feet for the height ("town": white on green)
    const bg = k === 'town' ? '#1c6b42' : '#5a3a22', fg = '#f7f4ea'; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H); ctx.strokeStyle = fg; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `Elevation ${Math.round(b.alt * 3.28084).toLocaleString('en')} ft` : '', ...(b.lines || [])] : b.lines || []).filter(Boolean).slice(0, 2);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28); ctx.font = '600 18px sans-serif'; L.forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 26));
  } else if (b.style === 'tw') {
    // [iconic, 17 Dec] Taiwan's signs, Chinese over English ("中文|English"): white on green; white on brown for a sight or a pass
    const bg = k === 'col' ? '#6b3f22' : '#0f6a48', fg = '#f7f6f1', [zh, en] = (b.title || '').includes('|') ? b.title.split('|') : ['', b.title || '']; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H); ctx.strokeStyle = fg; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en')} m` : '', ...(b.lines || [])] : b.lines || []).filter(Boolean).slice(0, 1), n = (zh ? 1 : 0) + 1 + L.length, y0 = H / 2 - (n - 1) * 16;
    if (zh) { ctx.font = `bold ${zh.length > 8 ? 24 : 32}px 'PingFang TC', 'Noto Sans TC', 'Noto Sans CJK TC', 'Microsoft JhengHei', sans-serif`; ctx.fillText(zh, W / 2, y0, W - 28); } ctx.font = `bold ${en.length > 18 ? 18 : en.length > 12 ? 21 : 25}px sans-serif`; ctx.fillText(en, W / 2, y0 + (zh ? 33 : 0), W - 28); ctx.font = '600 18px sans-serif'; L.forEach((l) => ctx.fillText(l, W / 2, y0 + (n - 1) * 32, W - 26));
  } else if (b.style === 'im') {
    // [iconic, 17 Dec] the Isle of Man's signs, like Britain's: black on white (a town, a corner), white on green (the road on), white on brown (a sight, a top); feet for the height
    const bg = k === 'col' ? '#6b3f22' : k === 'town' ? '#f7f6f1' : '#0e5f45', fg = k === 'town' ? '#16181a' : '#f7f6f1'; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H); ctx.strokeStyle = fg; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `${Math.round(b.alt * 3.28084).toLocaleString('en')} ft · ${b.alt} m` : '', ...(b.lines || [])] : b.lines || []).filter(Boolean).slice(0, 2);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28); ctx.font = '600 18px sans-serif'; L.forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 26));
  } else if (b.style === 'ma' || b.style === 'ae') {   // (ae: the Emirates, the same with white on green)
    // [morocco, 17 Dec] Morocco's signs, Arabic over French ("العربية|Français"): white on blue (directions), black on white in a red edge (a town), white on brown (a sight, a pass)
    const bg = k === 'col' ? '#6b4426' : k === 'town' ? '#f7f6f1' : b.style === 'ae' ? '#0f6a48' : '#1f55a0', fg = k === 'town' ? '#16181a' : '#f7f6f1', [ar, fr] = (b.title || '').includes('|') ? b.title.split('|') : ['', b.title || '']; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = k === 'town' ? (b.style === 'ae' ? '#0f6a48' : '#c1272d') : fg; ctx.lineWidth = k === 'town' ? 8 : 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en').replace(',', ' ')} m` : '', ...(b.lines || [])] : b.lines || []).filter(Boolean).slice(0, 1), n = (ar ? 1 : 0) + 1 + L.length, y0 = H / 2 - (n - 1) * 17;
    if (ar) { ctx.font = `bold ${ar.length > 16 ? 22 : 28}px sans-serif`; ctx.fillText(ar, W / 2, y0, W - 28); } ctx.font = `bold ${fr.length > 18 ? 20 : fr.length > 12 ? 24 : 29}px sans-serif`; ctx.fillText(fr, W / 2, y0 + (ar ? 34 : 0), W - 28);
    ctx.font = '600 18px sans-serif'; L.forEach((l) => ctx.fillText(l, W / 2, y0 + (n - 1) * 33, W - 26));
  } else if (b.style === 'au') {
    // [australia, 17 Dec] Australia's signs: white on green (towns, distances); "col" (a sight): white on brown; "info": black on white
    const bg = k === 'col' ? '#6b4426' : k === 'town' ? '#0f6b45' : '#f7f6f1', fg = k === 'info' ? '#16181a' : '#f7f6f1'; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = fg; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en')} m` : '', ...(b.lines || [])] : b.lines || []).filter(Boolean);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28);
    ctx.font = '600 18px sans-serif'; L.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 26));
  } else if (b.style === 'za') {
    // [south africa, 17 Dec] South Africa's signs: white on green, a yellow edge (directions); a town's name black on white; "col" (a pass, a sight): white on brown
    const bg = k === 'col' ? '#6b4426' : k === 'town' ? '#f7f6f1' : '#0f6b45', fg = k === 'town' ? '#16181a' : '#f7f6f1'; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = k === 'town' ? fg : k === 'col' ? fg : '#f2c21e'; ctx.lineWidth = 5; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = fg;
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en')} m` : '', ...(b.lines || [])] : b.lines || []).filter(Boolean);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28);
    ctx.font = '600 18px sans-serif'; L.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 26));
  } else if (b.style === 'pat') {
    // [patagonia, 18 Dec] Chile's and Argentina's signs: white on green (towns, distances); "col" (a sight, a height): white on brown wood; "info": white on blue
    ctx.fillStyle = k === 'col' ? '#5f3f28' : k === 'town' ? '#17694a' : '#1d4f86'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#f7f6f1'; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = '#f7f6f1';
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('es')} m` : '', ...(b.lines || [])] : b.lines || []).filter(Boolean);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28);
    ctx.font = '600 18px sans-serif'; L.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 26));
  } else if (b.style === 'nz') {
    // [new zealand, 16 Dec] New Zealand's signs: white on green (towns, distances); "col" (a height) and places: white on brown
    ctx.fillStyle = k === 'col' ? '#6b4426' : k === 'town' ? '#0f6b45' : '#14558c'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#f7f6f1'; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center'; ctx.fillStyle = '#f7f6f1';
    const t = b.title || '', L = (k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en')} m` : ''] : b.lines || []).filter(Boolean);
    ctx.font = `bold ${t.length > 20 ? 19 : t.length > 13 ? 24 : 31}px sans-serif`; ctx.fillText(t, W / 2, L.length ? (L.length > 1 ? 38 : 46) : H / 2, W - 28);
    ctx.font = '600 18px sans-serif'; L.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 68 : 86) + i * 25, W - 26));
  } else if (b.style === 'gr') {
    // [greece, 16 Dec] Greece's signs: yellow Greek over white Latin on blue (title 'Φηρά|Fira'); "col" (a height): white on brown
    ctx.fillStyle = k === 'col' ? '#6a4630' : '#1c4f94'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#f7f6f1'; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.textAlign = 'center';
    const [el, en] = (b.title || '').split('|'), L = [en, ...(k === 'col' ? [b.alt ? `${b.alt.toLocaleString('en')} m` : ''] : b.lines || [])].filter(Boolean);
    ctx.fillStyle = k === 'col' ? '#f7f6f1' : '#f5d23c'; ctx.font = `bold ${el.length > 18 ? 18 : el.length > 12 ? 23 : 29}px sans-serif`; ctx.fillText(el, W / 2, L.length ? (L.length > 1 ? 36 : 46) : H / 2, W - 28);
    ctx.fillStyle = '#f7f6f1'; ctx.font = `600 ${L.length > 2 ? 15 : 18}px sans-serif`; L.slice(0, 3).forEach((l, i) => ctx.fillText(l, W / 2, (L.length > 1 ? 66 : 86) + i * (L.length > 2 ? 20 : 25), W - 26));
  } else if (b.style === 'me' || b.style === 'lk') {
    // [new regions 2, 22 Dec 2026] Montenegro: white on brown for a sight, a pass and a numbered bend, yellow for a town; Sri Lanka: white on green, a town white with a black border
    const me = b.style === 'me', town = k === 'town', bg = town ? (me ? '#f2c230' : '#f7f6f1') : me ? '#6a3f26' : '#1a6a44', fg = town ? '#16161a' : '#f7f6f1'; ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H); ctx.strokeStyle = fg; ctx.lineWidth = 5; ctx.strokeRect(7, 7, W - 14, H - 14); ctx.fillStyle = fg; ctx.textAlign = 'center';
    const name = b.title || '', lines = k === 'col' ? [b.alt ? `${b.alt} m` : ''] : b.lines || [], num = b.number != null; ctx.font = `bold ${num ? 64 : name.length > 20 ? 19 : name.length > 13 ? 24 : 32}px sans-serif`;
    if (num) { ctx.fillText(String(b.number), W * .27, H / 2 + 2); ctx.font = 'bold 27px sans-serif'; ctx.fillText(name, W * .68, 46, W * .5); ctx.font = '600 23px sans-serif'; ctx.fillText(lines[0] || '', W * .68, 84); }
    else { ctx.fillText(name, W / 2, lines.length ? 44 : H / 2, W - 28); ctx.font = '600 20px sans-serif'; lines.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, 80 + i * 22, W - 26)); }
  } else if (b.style === 'it') {
    // [italy, 15 Dec] Italian signs: the town's white board with its thin black border (the name in black, upper and lower
    // case), "tornante" (a hairpin's number and height, white on brown), "col" (a pass: white on brown), "info" (white on
    // blue, a provincial road's), "sterrato" (a race's gravel sector: its number of stars)
    const brown = k === 'bend' || k === 'col', blue = k === 'info', bg = brown ? '#6a3f26' : blue ? '#1d4f91' : '#f7f6f1', fg = brown || blue ? '#f7f6f1' : '#16161a';
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = fg; ctx.lineWidth = 4; ctx.strokeRect(6, 6, W - 12, H - 12);
    ctx.fillStyle = fg; ctx.textAlign = 'center';
    const name = k === 'bend' ? `Tornante ${b.number ?? ''}` : b.title || '', lines = k === 'bend' ? [`m ${b.alt ?? ''} s.l.m.`] : k === 'col' ? [b.alt ? `m ${b.alt} s.l.m.` : ''] : b.lines || [];
    ctx.font = `bold ${name.length > 20 ? 18 : name.length > 13 ? 24 : 30}px sans-serif`;
    ctx.fillText(name, W / 2, lines.length ? 44 : H / 2, W - 28);
    ctx.font = '600 17px sans-serif'; lines.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, 80 + i * 21, W - 26));
    if (k === 'townEnd') { ctx.strokeStyle = '#d02a24'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(18, H - 16); ctx.lineTo(W - 18, 16); ctx.stroke(); }
  } else if (k === 'town' || k === 'townEnd') {
    ctx.strokeStyle = '#d02a24'; ctx.lineWidth = 9; ctx.strokeRect(8, 8, W - 16, H - 16);
    ctx.fillStyle = '#16161a'; ctx.textAlign = 'center';
    const name = (b.title || '').toUpperCase();
    ctx.font = `bold ${name.length > 18 ? 18 : name.length > 12 ? 24 : 30}px sans-serif`;
    ctx.fillText(name, W / 2, H / 2, W - 34);
    if (k === 'townEnd') { ctx.strokeStyle = '#d02a24'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(20, H - 18); ctx.lineTo(W - 20, 18); ctx.stroke(); }
  } else if (k === 'col') {
    ctx.fillStyle = '#6b4a2e'; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#f2ead8'; ctx.lineWidth = 4; ctx.strokeRect(7, 7, W - 14, H - 14);
    ctx.fillStyle = '#f2ead8'; ctx.textAlign = 'center';
    ctx.font = 'bold 22px sans-serif'; ctx.fillText((b.title || '').toUpperCase(), W / 2, 46, W - 30);
    ctx.font = '600 18px sans-serif'; ctx.fillText(b.alt ? `Altitude ${b.alt} m` : '', W / 2, 84);
  } else {
    ctx.strokeStyle = '#1f4fa3'; ctx.lineWidth = 5; ctx.strokeRect(5, 5, W - 10, H - 10);
    ctx.fillStyle = '#1f2a3a'; ctx.textAlign = 'center';
    ctx.font = 'bold 22px sans-serif'; ctx.fillText(b.title || '', W / 2, 44, W - 26);
    ctx.font = '600 15px sans-serif'; (b.lines || []).slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, 78 + i * 20, W - 26));
  }
  ctx.restore();
}

export class Boards {
  constructor(parent, route, index, boards = []) {
    this.group = new THREE.Group(); this.group.name = 'Road boards'; parent.add(this.group);
    const list = boards.filter((b) => b.atM <= (route.turnS || route.total));
    if (!list.length) return;
    const rows = Math.ceil(list.length / COLS);
    const canvas = document.createElement('canvas'); canvas.width = SW * COLS; canvas.height = SH * Math.max(1, 2 ** Math.ceil(Math.log2(rows)));
    const ctx = canvas.getContext('2d');
    const pos = [], uv = [], nor = [], idx = [], post = [], postIdx = [];
    const H = canvas.height;
    list.forEach((b, n) => {
      const cx = (n % COLS) * SW, cy = Math.floor(n / COLS) * SH;
      drawBoard(ctx, cx, cy, b);
      const [w, h, foot] = SIZE[b.kind] || SIZE.info;
      const side = b.side === 'left' ? -1 : 1;
      const { position: p, forward: f } = roadFrame(route, index, b.atM, side * (b.lateralM ?? 4.9));
      // facing the oncoming rider: the board's front looks back along the road
      const own = b.front === false ? 1 : -1;   // [shared faults, 27 Dec 2026] the lettering looks at the coming rider unless the scene says "front": false; it was the other way round, and 285 boards showed him their blank back.
      const fx = -f.x * own, fz = -f.z * own, L = Math.hypot(fx, fz) || 1, nx = fx / L, nz = fz / L, rx = -nz, rz = nx;
      const y0 = p.y + foot, y1 = y0 + h;
      const c = [[-w / 2, y0], [w / 2, y0], [w / 2, y1], [-w / 2, y1]].map(([a, y]) => [p.x + rx * a, y, p.z + rz * a]);
      const shaped = b.kind === 'warn' || b.kind === 'limit' || b.kind === 'ruta';   // (their square, the cell's left half)
      const u0 = cx / canvas.width, u1 = (cx + (shaped ? SH : SW)) / canvas.width, v1 = 1 - cy / H, v0 = 1 - (cy + SH) / H;
      const base = pos.length / 3;
      for (const [v, t] of [[c[0], [u0, v0]], [c[1], [u1, v0]], [c[2], [u1, v1]], [c[3], [u0, v1]]]) { pos.push(...v); uv.push(...t); nor.push(nx * own, 0, nz * own); }
      idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
      // the back of the board (plain), so it isn't invisible from behind
      const back = pos.length / 3;
      for (const v of [c[1], c[0], c[3], c[2]]) { pos.push(v[0] - nx * .03, v[1], v[2] - nz * .03); uv.push(u0 + 2 / canvas.width, v0 + 2 / H); nor.push(-nx * own, 0, -nz * own); }
      idx.push(back, back + 1, back + 2, back, back + 2, back + 3);
      // posts: one (small boards) or two
      for (const a of w > 1.2 ? [-w / 2 + .12, w / 2 - .12] : [0]) {
        const off = .05 * own, px = p.x + rx * a - nx * off, pz = p.z + rz * a - nz * off, s = .035, pb = post.length / 3;
        for (const [ox, oz] of [[-s, -s], [s, -s], [s, s], [-s, s]]) { post.push(px + ox, p.y - .2, pz + oz, px + ox, y1 - .05, pz + oz); }
        for (let e = 0; e < 4; e++) { const a0 = pb + e * 2, a1 = pb + ((e + 1) % 4) * 2; postIdx.push(a0, a1, a1 + 1, a0, a1 + 1, a0 + 1); }
      }
    });
    const tex = new THREE.CanvasTexture(canvas); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeBoundingSphere();
    this.mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex, roughness: .6, alphaTest: .5 }));   // ([km18 realism] the shaped signs cut out)
    this.mesh.name = `Road boards (${list.length})`; this.mesh.castShadow = true; this.mesh.receiveShadow = true; this.mesh.userData.sign = true;
    const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(post, 3)); pg.setIndex(postIdx); pg.computeVertexNormals();
    this.posts = new THREE.Mesh(pg, new THREE.MeshStandardMaterial({ color: '#9aa0a5', roughness: .5, metalness: .4, side: THREE.DoubleSide }));
    this.posts.name = 'Road board posts'; this.posts.castShadow = true;
    this.group.add(this.mesh, this.posts);
    this.count = list.length;
  }

  dispose() {
    if (!this.mesh) return;
    this.mesh.geometry.dispose(); this.mesh.material.map.dispose(); this.mesh.material.dispose();
    this.posts.geometry.dispose(); this.posts.material.dispose(); this.group.removeFromParent();
  }
}
