// The colour grade and key light (user, 25 Nov 2026 — the Zwift reference: "saturated warm palette, strong sun/shade
// contrast, bright sky through gaps, slight glow"):
//   grade   the base curve (Neutral since render wave 1; was ACES), then a grade in the tone mapping itself (renderer.toneMapping = CustomToneMapping), so every path
//           gets it — the plain canvas (phones, Balanced) and the post pass's composite (desktop High) alike, and the
//           tree cards' own shader: saturation, an S-curve of contrast in display space, a warm tint, a little lift
//   light   the sun and the sky light scaled (sun ×, sky ×): a stronger key against a softer fill — the shade reads
//           as shade, the sun as sun; exposure ×
// Options: { saturation: 1.15, contrast: .16, warm: .4, lift: .015, sun: 1.12, sky: .9, exposure: 1,
//            shadows: [r, g, b], highlights: [r, g, b], split: .5 }. Shader only.
//   split toning (fidelity plan step 4, "the LUT grade" — analytic, so no 3D texture and no extra pass): the shadows
//   tinted one way, the highlights another, by luminance (e.g. Out West: violet shade, amber light — a moody desert)
import * as THREE from '../../../../vendor/three.js';
import { gradeFor } from '../atmosphere/post.js';

const ORIG = THREE.ShaderChunk.tonemapping_pars_fragment;
const DEFAULT = 'vec3 CustomToneMapping( vec3 color ) { return color; }';
const f = (v) => Number(v).toFixed(4);
// [render wave 1, V2] the curve under the grade: Khronos PBR Neutral (user, 29 Nov: "Use neutral"), or ACES Filmic /
// AgX with ?tone=aces|agx (render-core.js toneMappingFor reads the same key for the maps without a grade)
const TONE = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('tone'); } catch { return null; } })();
const BASE = TONE === 'agx' ? 'AgXToneMapping' : TONE === 'aces' ? 'ACESFilmicToneMapping' : 'NeutralToneMapping';
const BASE_ENUM = TONE === 'agx' ? THREE.AgXToneMapping : TONE === 'aces' ? THREE.ACESFilmicToneMapping : THREE.NeutralToneMapping;

/** [render wave 3, V9] Neutral's retune of an ACES-era grade (× the grade's saturation and exposure). */
export const NEUTRAL_RETUNE = { exposure: 1.22, saturation: .88 };
/**
 * [vivid, 29 Nov] The Zwift look (user: "the vibe we're going for is Zwift", a reference screenshot): bright
 * yellow-lime greens and deep blacks. On every map's grade: foliage and warm colours more saturated (greys, sky and
 * stone left be), greens turned a little toward yellow, more S-curve contrast, the black lift mostly gone.
 */
export const VIVID = { foliage: .3, lime: .22, contrast: .1, lift: .35 };

/** [mobile quality, 21 Dec 2026] What the laptop's post pass does to the finished picture (post.js buildGradeLUT: white balance,
 *  lift / gain, contrast, saturation, split toning), as the same sums in the tone mapping: phones have no post pass, and their
 *  sky and roads came out colder and flatter than the laptop's. Its exposure (1.25, eased by the auto exposure) as ×1.15. */
export const PHONE_EXPOSURE = 1.15;
function phoneChunk(p) {
  const v3 = (a) => `vec3( ${a.map(f).join(', ')} )`, wb = [1 + p.temperature * .5 + p.tint * .1, 1 - p.tint * .3, 1 - p.temperature * .5 + p.tint * .1].map((v) => v ** (1 / 2.2));
  const half = (a) => a.map((v) => (v - .5) * p.split * .35);
  return `
    { g = clamp( g * ${v3(wb)}, 0., 1. ); g = g * ${v3(p.gain)} + ${v3(p.lift)} * ( 1. - g );
      vec3 lo = .5 * pow( 2. * clamp( g, 0., .5 ), vec3( ${f(p.contrast)} ) ), hi = 1. - .5 * pow( 2. * ( 1. - clamp( g, .5, 1. ) ), vec3( ${f(p.contrast)} ) );
      g = mix( lo, hi, step( .5, g ) );
      float pl = dot( g, vec3( .2126, .7152, .0722 ) ); g = mix( vec3( pl ), g, ${f(p.saturation)} );
      g += ${v3(half(p.shadows))} * ( 1. - pl ) * ( 1. - pl ) + ${v3(half(p.highlights))} * pl * pl; }`;
}

/** The grade's GLSL (a CustomToneMapping that runs the base curve first). */
function gradeChunk({ saturation = 1.15, contrast = .16, warm = .4, lift = .015, shadows = null, highlights = null, split = .5, phone = null } = {}) {
  const v3 = (a) => `vec3( ${a.map(f).join(', ')} )`;
  const tone = shadows || highlights ? `{ float sl = smoothstep( .0, ${f(split)}, l ), sh = 1. - sl;
    g *= mix( vec3( 1. ), ${v3(shadows || [1, 1, 1])}, sh * .9 ) * mix( vec3( 1. ), ${v3(highlights || [1, 1, 1])}, sl * smoothstep( ${f(split)}, 1., l + .3 ) ); }` : '';
  return /* glsl */`vec3 CustomToneMapping( vec3 color ) {
    vec3 c = ${BASE}( color );
    float l = dot( c, vec3( .2126, .7152, .0722 ) );
    c = max( vec3( 0. ), mix( vec3( l ), c, ${f(saturation)} ) );
    { // ([vivid] foliage and warm colours: those above blue — not the sky, greys or stone; greens toward lime)
      float fol = smoothstep( .0, .1, max( c.g, c.r ) - c.b ) * smoothstep( .02, .12, max( c.r, max( c.g, c.b ) ) - min( c.r, min( c.g, c.b ) ) );
      c = max( vec3( 0. ), mix( vec3( l ), c, 1. + ${f(VIVID.foliage)} * fol ) );
      float gr = smoothstep( .0, .06, c.g - max( c.r, c.b ) );
      c.r += ( c.g - c.r ) * ${f(VIVID.lime)} * gr;
    }
    vec3 g = pow( c, vec3( 1. / 2.2 ) );
    g = mix( g, g * g * ( 3. - 2. * g ), ${f(contrast)} );
    g = g * ( 1. - ${f(lift)} ) + ${f(lift)};
    g *= 1. + ${f(warm)} * vec3( .035, .008, -.045 ) * smoothstep( .15, .9, l + .2 );
    ${tone}${phone ? phoneChunk(phone) : ''}
    return clamp( pow( max( g, vec3( 0. ) ), vec3( 2.2 ) ), 0., 1. );
  }`;
}

export const grade = {
  install(world, opts = {}) {
    const r = world.renderer; if (!r) return {};
    // [render wave 3, V9] the grades were tuned on ACES, which darkens and desaturates; under Neutral (render wave 1)
    // the same grade came out ~14 % darker and ~40 % more saturated on every map (measured 29 Nov, CNY, SKAN, NYC, PGH,
    // Out West). Retuned for Neutral: a little more exposure, the saturation brought back toward what each grade was
    // tuned to (opts.neutral: a map's own { exposure, saturation } factors — Out West's photo-calibrated grade the most)
    if (BASE === 'NeutralToneMapping') {
      const n = { ...NEUTRAL_RETUNE, ...(opts.neutral || {}) };
      opts = { ...opts, saturation: (opts.saturation ?? 1.15) * n.saturation, exposure: (opts.exposure ?? 1) * n.exposure };
    }
    opts = { ...opts, contrast: (opts.contrast ?? .16) + VIVID.contrast, lift: (opts.lift ?? .015) * VIVID.lift };   // ([vivid])
    // ([mobile quality] the scene's own time and grade, as drawFrame gives them to the post pass)
    const sc = world.route?.scene;
    if (world.phoneGrade) opts = { ...opts, exposure: (opts.exposure ?? 1) * PHONE_EXPOSURE, phone: gradeFor(world.baked?.time || 'midday', sc?.grade || sc?.sky?.grade) };
    THREE.ShaderChunk.tonemapping_pars_fragment = ORIG.replace(DEFAULT, gradeChunk(opts));
    r.toneMapping = THREE.CustomToneMapping;
    world.lightTune = { sun: opts.sun ?? 1.12, sky: opts.sky ?? .9, exposure: opts.exposure ?? 1 };
    return {
      setVisible(v) { r.toneMapping = v ? THREE.CustomToneMapping : BASE_ENUM; },
      dispose() { THREE.ShaderChunk.tonemapping_pars_fragment = ORIG; },
    };
  },
};
