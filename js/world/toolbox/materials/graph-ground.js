// The graph maps' ground (js/world/graph-world.js): its vertex colour (grass, cut slopes, river bed) under the city's
// land cover from a texture of codes, the desert's layered rock, the ground's small relief, a hero area's singletrack
// and big trees' roots, the PBR turf. [review 27 Nov] W13: moved out of graph-world.js as a pure factory, its cache
// key and generated shader unchanged byte for byte (test/world-materials.test.mjs); patches through patchShader.
import * as THREE from '../../../../vendor/three.js';
import { litMaterial } from './lit.js';
import { PBR_GLSL, PBR_NORMAL_GLSL, GROUND_PBR, ROCK_PBR, PBR_HEX } from './pbr-sets.js';
import { SURFACE, SURFACE_SUN, SURFACE_GLSL, SURFACE_A, SURFACE_A_ON } from './surface-detail.js';
import { GROUND_LOOK } from './road-look.js';
import { CANOPY, CANOPY_GLSL } from '../atmosphere/canopy-shade.js';
import { CLOUD_T, GW_NOISE_GLSL, patch } from './graph-road.js';
import { LAVA } from '../effects/lava-clock.js';   // ([7 Dec] the volcano's eruption cycle: the lava lake's glow)
import { patchShader } from '../core/shader-patch.js';   // ([cdb polish] the default look's softer crags)
/** [test ride 28 Nov] farm-kit.js cropGrow: how well a crop stands here (~0.7–1.15), the 3D rows and the ground alike. */
const CROP_GROW_GLSL = 'float cropGrow(vec2 p) { return .62 + .5 * (gwN(p * .025 + 1.3) * .7 + gwN(p * .11 + 5.1) * .3); }\n';

const ROOTS_N = 24;
// ([5 Dec, Long Valley's Pic des Brumes] the snow over the ground: groundMaterial's snow option, appended to its
//  fragment only when it's on — the other maps' programs stay as they were)
// ([road edges, 8 Dec] the photo look's bare rock on the steep banks and crags; [10 Dec, audit] the default look too
//  where a map asks (profile.cliffRock: Long Valley — the Pont des Aigles' gorge wall was a blank pale cut-slope face)
const CLIFF_ROCK_GLSL = `
          {
            // [road edges, 8 Dec] (user: "rocky … stones and rock cutbanks") the steepest banks bare: past ~45° the grass
            // gives way, in ragged patches, to layered rock — the cut slopes beside the roads, a crag on a hillside
            // ([flashing] the slope from the mesh's smooth normal, not the pixel's facet: far off, facets a pixel wide made
            //  the rock come and go from one frame to the next)
            float rD = length(vGW - cameraPosition), rF = 1. - smoothstep(80., 260., rD);
            vec3 gn = normalize(inverseTransformDirection(vNormal, viewMatrix));
            // ([perf pass] the noise only where the slope could reach bare rock: the wanders add at most .06 + .025 + .08,
            //  so under .05 of steepness bare is 0 whatever they read — the same picture, three noises fewer on the flat)
            if (1. - abs(gn.y) > .05) {
            float stp = 1. - abs(gn.y) + (gwN(vGW.xz * .35 + 2.) - .5) * .12 * mix(.4, 1., rF) + (gwN(vGW.xz * 1.6) - .5) * .05 * rF;
            float bare = smoothstep(.22, .32, stp + (gwN(vGW.xz * .06 + 31.) - .5) * .16);   // (outcrops: patchy, not every steep slope)
            if (bare > 0.) {
              float lay = mix(.5, gwN(vec2(vGW.y * 1.4 + gwN(vGW.xz * .08) * 3., (vGW.x + vGW.z) * .05)), mix(.3, 1., rF));
              vec3 rk = vec3(.47, .46, .43) * (.5 + .75 * lay) * (.8 + .4 * mix(.5, gwN(vGW.xz * 3.3 + vGW.y), rF));
              float crk = 1. - smoothstep(.0, .035, abs(gwN(vec2(vGW.y * 2.6, (vGW.x - vGW.z) * .7)) - .5));   // (joints and ledges)
              rk *= 1. - .55 * crk * rF;
              rk = mix(rk, rk * vec3(.8, .9, .7), smoothstep(.6, .75, gwN(vGW.xz * 1.1 + 5.)) * .6);   // (lichen and moss)
              diffuseColor.rgb = mix(diffuseColor.rgb, pow(rk, vec3(2.2)), bare * .95);
            }
            }
          }
`;
// ([cdb polish, 11 Dec] review item 24, "grey rectangular blotches on the hillside above Route de la Brume": the default
//  look's crags (profile.cliffRock) only on the steeper ground, and ringed by a band of earth and scree, so an outcrop sits in
//  the slope instead of a grey patch laid on the grass; the photo look keeps its own)
const CLIFF_ROCK_SOFT_GLSL = patchShader(CLIFF_ROCK_GLSL, 'float bare = smoothstep(.22, .32, stp + (gwN(vGW.xz * .06 + 31.) - .5) * .16);', `float bare = smoothstep(.29, .4, stp + (gwN(vGW.xz * .06 + 31.) - .5) * .16);
            float scree = smoothstep(.2, .3, stp + (gwN(vGW.xz * .06 + 31.) - .5) * .16) * (1. - bare);
            diffuseColor.rgb = mix(diffuseColor.rgb, pow(vec3(.44, .39, .31) * (.85 + .3 * gwN(vGW.xz * 2.1)), vec3(2.2)), scree * .45);`, 'replace');
const SNOW_GLSL = `
        {
          vec2 bxA = smoothstep(uSnowBox.xy, uSnowBox.xy + 400., vGW.xz), bxB = 1. - smoothstep(uSnowBox.zw - 400., uSnowBox.zw, vGW.xz);
          float inb = bxA.x * bxA.y * bxB.x * bxB.y;
          if (inb > 0.) {
            // (the slope from the interpolated normal: the faces' own normals made the far ground's big cells a checker)
            float upN = normalize(vSnN).y;
            float slope = 1. - clamp(upN, 0., 1.);
            // (the line wanders: drifts down the gullies, bare tongues up the spurs, a few metres of grain near)
            float y = vGW.y + (gwN(vGW.xz * .004) - .5) * 160. + (gwN(vGW.xz * .031) - .5) * 50. + (gwN(vGW.xz * .23) - .5) * 6.;
            // (soft thresholds, wandered by noise: the far ground's 24 m cells' normals made hard ones a checker)
            float sl = slope + (gwN(vGW.xz * .013 + 2.) - .5) * .3 + (gwN(vGW.xz * .071 + 5.) - .5) * .16;   // ([6 Dec] a finer wander too: the cells' traces at the line)
            float rock = smoothstep(uSnow.z, uSnow.z + 180., y) * smoothstep(.22, .72, sl);
            vec3 rockC = pow(mix(vec3(.40, .39, .37), vec3(.56, .54, .51), gwN(vGW.xz * .07 + vec2(0., vGW.y * .06))), vec3(2.2));
            diffuseColor.rgb = mix(diffuseColor.rgb, rockC, rock * inb * .85);
            float snow = smoothstep(uSnow.x, uSnow.y, y) * (1. - smoothstep(.3, .85, sl + (gwN(vGW.xz * .09) - .5) * .12));
            vec3 snowC = pow(mix(vec3(.78, .83, .9), vec3(.95, .96, .98), gwN(vGW.xz * .05) * .7 + upN * .3), vec3(2.2));
            // ([cdb polish, 11 Dec] review item 43, "snow slopes blank white with stretched streaks": the wind's drifts in
            //  long soft bands, the steeper faces bluer (the sky in the shade), old grey snow in the hollows, and rock ribs
            //  showing through on the steep ground — the white no longer one sheet that merges with the sky)
            float wdr = gwN(vec2(dot(vGW.xz, vec2(.8, .6)) * .021, dot(vGW.xz, vec2(-.6, .8)) * .0065) + 9.);
            snowC *= .88 + .14 * wdr;
            snowC = mix(snowC, pow(vec3(.66, .74, .86), vec3(2.2)), smoothstep(.12, .5, slope) * .55);
            snowC = mix(snowC, pow(vec3(.72, .73, .74), vec3(2.2)), smoothstep(.62, .78, gwN(vGW.xz * .011 + 17.)) * .35);
            float ribs = smoothstep(.56, .64, gwN(vec2(vGW.x * .045, vGW.z * .011) + vGW.y * .012)) * smoothstep(.14, .38, sl);
            snowC = mix(snowC, rockC * .8, ribs * .75);
            diffuseColor.rgb = mix(diffuseColor.rgb, snowC, snow * inb);
            bfPbrW *= 1. - snow * inb;
          }
        }
`;
// ([7 Dec, Long Valley's Île de Braise] the volcanic island's ground: groundMaterial's volcanic option, appended like the
//  snow only when it's on. uVolc: the island's centre (x, z) and half axes; uVolcAx: its axes' unit vectors (major, minor);
//  uCone: the cone's axis (x, z), its crest's radius and its foot's. Black sand on the beach, ash and old basalt on the shelf
//  with heath in the hollows, the cone's flank in grey ash and scoria, tongues of young lava down it — near black, ropy,
//  their cracks glowing — and the crater's floor a lava lake that moves.)
// (the cells' seams: F2 − F1 of a jittered grid, 3 × 3 — the crust's plates)
const VCRACK_GLSL = `float vCrack(vec2 p) {
  vec2 i = floor(p); vec2 f = p - i; float d1 = 8., d2 = 8.;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); vec2 o = vec2(gwH(i + g), gwH(i + g + 17.)); float d = length(g + o - f); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
  return d2 - d1; }
`;
const VOLC_GLSL = `
        {
          vec2 vd = vGW.xz - uVolc.xy;
          float vr = length(vec2(dot(vd, uVolcAx.xy), dot(vd, uVolcAx.zw)) / uVolc.zw);
          float inI = 1. - smoothstep(1.05, 1.12, vr);   // (on past the shore: the 24 m land cells' pale sand must not show at the waterline)
          if (inI > 0.) {
            vec2 cd = vGW.xz - uCone.xy; float rc = length(cd), ang = atan(cd.y, cd.x);
            float n1 = gwN(vGW.xz * .018), n2 = gwN(vGW.xz * .13 + 3.), n3 = gwN(vGW.xz * .6 + 9.);
            vec3 ash = pow(mix(vec3(.30, .28, .27), vec3(.42, .39, .36), n1 * .7 + n3 * .3), vec3(2.2));
            vec3 basalt = pow(mix(vec3(.13, .125, .13), vec3(.24, .22, .21), n2 * .6 + n3 * .4), vec3(2.2));
            vec3 scoria = pow(mix(vec3(.30, .16, .12), vec3(.40, .24, .17), n2), vec3(2.2));
            float cone = 1. - smoothstep(uCone.w * .9, uCone.w * 1.08, rc);
            // the shelf: old basalt and ash, heath kept in the hollows (the land cover's own green, faded) — the older north
            // ([cdb polish, 11 Dec] review item 41, "a flat disc, plain bare grey-green": more heath in drifts and the old
            //  basalt's dark flows across the shelf, so the island has a pattern from the causeway)
            float heath = smoothstep(.45, .66, gwN(vGW.xz * .012 + 7.)) * (1. - cone) * smoothstep(.97, .8, vr);
            vec3 g = mix(basalt, ash, smoothstep(.35, .65, n1));
            g = mix(g, scoria, cone * smoothstep(.55, .8, gwN(vGW.xz * .03 + 11.)) * .7);
            vec3 col = mix(g, diffuseColor.rgb * .8, heath * .75);
            float flow = smoothstep(.58, .66, gwN(vec2(ang * 3.1 + 2., rc * .0022) + 21.)) * (1. - cone) * smoothstep(.95, .7, vr);
            col = mix(col, basalt * .8, flow * .7);
            // the beach: black sand, wet and darker at the water
            float beach = smoothstep(.9, .975, vr);
            col = mix(col, pow(vec3(.11, .105, .1) + .04 * n3, vec3(2.2)) * mix(1., .7, smoothstep(.985, 1., vr)), beach);
            // young lava: tongues down the flank from the crest (polar noise: long down the slope, narrow across it)
            float tongue = smoothstep(.6, .7, gwN(vec2(ang * 5.3, rc * .0035) + 4.)) * smoothstep(uCone.z * .9, uCone.z * 1.15, rc) * (1. - smoothstep(uCone.w * .85, uCone.w * 1.25, rc));
            vec3 lava = pow(vec3(.07, .065, .065) + .05 * gwN(vGW.xz * 1.9) * vec3(1., .9, .85), vec3(2.2));
            col = mix(col, lava, tongue);
            // ([7 Dec, pass 2] the crust as plates — a cell pattern, seams between them — not noise veins)
            // the crater: its bowl's floor a lava lake — crust plates drifting, the glow in the seams and the open patches
            float lake = 1. - smoothstep(uCone.z * .55, uCone.z * .72, rc);
            vec2 lq = vGW.xz * .16 + vec2(uCloudT * .006, -uCloudT * .004);
            float lseam = 1. - smoothstep(.03, .14, vCrack(lq));
            float open_ = smoothstep(.62, .75, gwN(vGW.xz * .035 + vec2(uCloudT * .002)));
            float crust = (1. - lseam) * (1. - open_);
            col = mix(col, mix(pow(vec3(.55, .12, .03), vec3(2.2)), pow(vec3(.10, .07, .06), vec3(2.2)), crust), lake);
            diffuseColor.rgb = mix(diffuseColor.rgb, col, inI);
            bfPbrW *= 1. - inI * .7;
            // the glow: the lake's seams and open lava (with the eruption's pulse), the upper tongues' seams, faintly
            // ([8 Dec, pass 3] the flank's glow: a few thin broken streaks down the young lava — the cell seams read as a net)
            float stq = gwN(vec2(ang * 38. + gwN(vGW.xz * .05) * 1.5, rc * .012) + 21.);
            float streak = smoothstep(.72, .75, stq) * (1. - smoothstep(.76, .79, stq)) * smoothstep(.5, .65, gwN(vGW.xz * .04 + 31.));
            float glowT = tongue * streak * (1. - smoothstep(uCone.z * 1.3, uCone.w * .7, rc)) * .45;
            totalEmissiveRadiance += vec3(1., .32, .06) * (lake * (1. - crust) * 2.2 * uLavaPulse + glowT) * inI;
          }
        }
`;
// ([7 Dec, Long Valley's Landes des Brumes] the moor: groundMaterial's moor option, appended only when it's on. uMoor:
//  its centre (x, z) and half axes; uMoorAx: the axes' unit vectors. Over the grass inside it: heather in purple and
//  rust, gold gorse patches, brown bracken, the bog's wet green in the hollows — patchy, by noise, fading at its edge.)
const MOOR_GLSL = `
        {
          vec2 md = vGW.xz - uMoor.xy;
          float mr = length(vec2(dot(md, uMoorAx.xy), dot(md, uMoorAx.zw)) / uMoor.zw);
          float inM = 1. - smoothstep(.82, 1.05, mr + (gwN(vGW.xz * .004 + 9.) - .5) * .25);
          if (inM > 0.) {
            float m1 = gwN(vGW.xz * .011 + 41.), m2 = gwN(vGW.xz * .05 + 3.), m3 = gwN(vGW.xz * .4 + 7.);
            vec3 heather = pow(mix(vec3(.34, .27, .31), vec3(.41, .32, .36), m3), vec3(2.2));   // (muted: heather reads purple-brown, not violet)
            vec3 rust = pow(vec3(.42, .30, .22) + .05 * m3, vec3(2.2));
            vec3 gorse = pow(mix(vec3(.50, .47, .20), vec3(.58, .52, .22), m3), vec3(2.2));
            vec3 bracken = pow(vec3(.45, .34, .20) + .04 * m3, vec3(2.2));
            vec3 bog = pow(vec3(.30, .38, .22) + .04 * m3, vec3(2.2));
            vec3 c = mix(heather, rust, smoothstep(.45, .7, m1));
            c = mix(c, bracken, smoothstep(.6, .75, m2) * .8);
            c = mix(c, gorse, smoothstep(.8, .9, gwN(vGW.xz * .08 + 17.)) * smoothstep(.4, .6, gwN(vGW.xz * .011 + 5.)) * .6);   // (small clumps, in some parts of the moor only)
            c = mix(c, bog, smoothstep(.7, .85, gwN(vGW.xz * .02 + 29.)) * .7);
            // ([cdb polish, 11 Dec] review item 47, "bare brown hills with a stripe of grass": the moor's own grasses in
            //  broad drifts (moor grass green and straw), the heather a touch more purple in bloom, and near the camera its
            //  clumps — dark crowns, lit tops — so the hills read as moorland, not bare earth)
            vec3 mgrass = pow(mix(vec3(.40, .45, .26), vec3(.55, .52, .33), m3), vec3(2.2));
            c = mix(c, mgrass, smoothstep(.38, .62, gwN(vGW.xz * .007 + 61.)) * .55);
            c = mix(c, pow(vec3(.43, .30, .42), vec3(2.2)), smoothstep(.62, .8, gwN(vGW.xz * .03 + 77.)) * (1. - smoothstep(.45, .7, m1)) * .45);
            float mcD = 1. - smoothstep(40., 110., length(vGW - cameraPosition));
            if (mcD > 0.) { vec2 mq = vGW.xz * 2.2, mf = floor(mq); float mr2 = length(fract(mq) - .5 - (vec2(gwH(mf + 3.), gwH(mf + 5.)) - .5) * .4); c *= mix(1., .78 + .4 * smoothstep(.45, .15, mr2) * gwH(mf + 9.), mcD * .8); }
            float w = inM * smoothstep(.0, .3, vLandW + .3) * .85;
            diffuseColor.rgb = mix(diffuseColor.rgb, c, w);
          }
        }
`;
// ([9 Dec, Long Valley's north shore desert] groundMaterial's sands option, appended only when it's on. uDesP: the
//  desert's outline (local x, z; its sea side pushed out over the water, so the sand runs to the surf), uDesN its count,
//  uDesBox its bounds; uDesF: x the feather (m), y the dunes' wind (rad, the crests' run from +x toward −z), zw the
//  coast's line (a point on it) for the redder Namib sand along the shore; uDesO: the oasis (x, z, the green's half axes).
//  Golden erg sand with patches of red, the shore's dunes orange-red, wind ripples near the camera (across the wind),
//  the lee faces smoother and shaded, damp sand at the waterline, the steep faces bare banded sandstone — red and cream
//  layers by height — and the oasis's green left as the land cover has it.)
const SANDS_GLSL = `
        {
          // ([10 Dec look plan 1.4] the outline from the relief texture's B channel when it's in — a signed distance, one
          //  read — else the outline's edges walked per pixel as before)
          float dIn = -1e5; vec4 rl = vec4(.5, .5, 0., 0.);
          #ifdef DESRELIEF
          if (uDesRelOn > .5) {
            vec2 ruv = (vGW.xz - uDesRB.xy) / (uDesRB.zw - uDesRB.xy);
            if (ruv.x > 0. && ruv.x < 1. && ruv.y > 0. && ruv.y < 1.) { rl = texture2D(uDesRel, ruv); dIn = rl.b > .002 ? (rl.b - .4) * 2000. : -1e5; }
          } else
          #endif
          if (vGW.x > uDesBox.x - 900. && vGW.x < uDesBox.z + 900. && vGW.z > uDesBox.y - 900. && vGW.z < uDesBox.w + 900.) {
            dIn = 1e5; bool inP = false;
            for (int i = 0; i < 14; i++) {
              if (float(i) >= uDesN) break;
              int j = int(mod(float(i) + 1., uDesN));
              vec2 a = uDesP[i], b = uDesP[j], e = b - a, w = vGW.xz - a;
              float t = clamp(dot(w, e) / max(dot(e, e), 1e-3), 0., 1.);
              dIn = min(dIn, length(w - e * t));
              if (((a.y > vGW.z) != (b.y > vGW.z)) && (vGW.x < a.x + (vGW.z - a.y) * e.x / e.y)) inP = !inP;
            }
            if (!inP) dIn = -dIn;
          }
          float inD = smoothstep(0., uDesF.x, dIn + (gwN(vGW.xz * .004 + 3.) - .5) * 160.);
          vec2 od = (vGW.xz - uDesO.xy) / uDesO.zw; float oas = 1. - smoothstep(.75, 1.1, length(od) + (gwN(vGW.xz * .03) - .5) * .25);
          inD *= 1. - oas;
          // ([10 Dec] the mountains at the desert's back — the massif, the box's rim — keep their own ground above ~170 m)
          inD *= 1. - smoothstep(150., 210., vGW.y) * smoothstep(700., 1100., abs(vGW.x - uDesF.z));
          // ([10 Dec look plan 5] beyond the outline on the east side, the massif's foot: its steep faces the same banded red
          //  rock, its gentler slopes dry scrub, fading out ~780 m out and above ~300 m — not a smooth grey wall behind the sand)
          float rimW = (1. - inD) * smoothstep(-780., -60., dIn) * smoothstep(1500., 2200., abs(vGW.x - uDesF.z)) * (1. - smoothstep(520., 680., vGW.y));
          if (rimW > 0.) {
            vec3 fr = normalize(vDsN);   // ([cdb polish, 11 Dec] the smooth normal: the facet's broke the bands at every triangle)
            float sl = 1. - fr.y, m3 = gwN(vGW.xz * .21 + 7.);
            float yr = vGW.y + (gwN(vGW.xz * .02) - .5) * 14. + (gwN(vGW.xz * .004 + 9.) - .5) * 30.;
            float th = .7 + .6 * gwN(vGW.xz * .003 + 13.);   // ([10 Dec, desert pass 3] beds thickening, thinning, pinching out)
            float b1 = sin(yr * .55 * th) * .5 + .5, b2 = sin(yr * 2.1 / th + 1.3) * .5 + .5;
            b1 = mix(b1, .5, smoothstep(.62, .8, gwN(vec2(vGW.y * .05, dot(vGW.xz, vec2(.004, .003))) + 5.)) * .7);
            vec3 rk = mix(vec3(.56, .29, .18), vec3(.82, .66, .5), smoothstep(.3, .8, b1) * (.6 + .4 * m3));
            rk = mix(rk, vec3(.66, .4, .25), smoothstep(.6, .9, b2) * .5) * (.86 + .14 * b2);
            vec3 dr = mix(vec3(.6, .54, .39), vec3(.49, .48, .33), smoothstep(.35, .7, gwN(vGW.xz * .05 + 3.))) * (.9 + .2 * m3);
            float rkW = smoothstep(.1, .3, sl + (gwN(vGW.xz * .017 + 4.) - .5) * .1);
            // (vertical joints and talus streaks down the faces)
            float jn = gwN(vec2(dot(vGW.xz, vec2(.7, .7)) * .12, vGW.y * .02) + 3.), jt = (1. - smoothstep(.0, .05, abs(jn - .5))) * .35 + smoothstep(.65, .85, gwN(vec2(dot(vGW.xz, vec2(.7, -.7)) * .06, vGW.y * .008))) * .18;
            rk *= 1. - jt;
            diffuseColor.rgb = mix(diffuseColor.rgb, pow(mix(dr, rk, rkW), vec3(2.2)), rimW * mix(.75, .95, rkW));
          }
          if (inD > 0.) {
            float cam = length(vGW - cameraPosition);
            // ([10 Dec look plan 2.1] the dunes' fine relief (5 m: the sharp brinks, the slip faces the 24 m mesh rounds
            //  off) into the light: the texture's slope, as a world gradient for normal_fragment_maps)
            vec2 rg = (rl.rg - .5) * 1.6; rg.y *= uDesRS;
            bfDesG = -vec3(rg.x, 0., rg.y) * inD;
            // ([cdb polish, 11 Dec] review item 1, "dune slopes drawn as giant flat triangles with colour streaks": the slope
            //  — and with it the rock bands, the slip faces' shade and the ripples' fade — from the mesh's smooth normal, not
            //  the 24 m triangle's own (each triangle had taken its own colour))
            vec3 fn = normalize(vDsN); if (fn.y < 0.) fn = -fn;
            fn = normalize(fn - vec3(rg.x, 0., rg.y) * .8);
            float slope = 1. - fn.y;
            vec2 wd = vec2(cos(uDesF.y), -sin(uDesF.y));               // (along the crests)
            vec2 across = vec2(-wd.y, wd.x);
            float lee = clamp(dot(fn.xz, across), 0., 1.);            // (the face turned down-wind)
            float n1 = gwN(vGW.xz * .0021 + 11.), n2 = gwN(vGW.xz * .017 + 4.), n3 = gwN(vGW.xz * .21 + 7.);
            // ([10 Dec look plan 1.1] the colour: three sands mixed over 1-3 km — golden, a pale bleached sand, a darker
            //  ochre — less saturated than before (it had read orange and synthetic); the red only in the shore's band
            //  (user: "golden with red shore bands"), a few faint inland streaks)
            float nb = gwN(vGW.xz * .00045 + 31.), nc = gwN(vGW.xz * .0011 + 47.);
            vec3 gold = mix(vec3(.78, .69, .54), vec3(.85, .76, .61), n2 * .6 + n3 * .4);
            vec3 pale = vec3(.87, .83, .74) + .025 * n3;
            vec3 ochre = mix(vec3(.71, .59, .45), vec3(.76, .64, .48), n3);
            vec3 red = mix(vec3(.73, .52, .39), vec3(.79, .59, .45), n3);
            vec2 cd = vGW.xz - uDesF.zw; float shoreD = abs(cd.x);
            vec3 sand = mix(gold, pale, smoothstep(.45, .8, nb) * .7);
            sand = mix(sand, ochre, smoothstep(.5, .78, nc) * .6);
            float band = smoothstep(.35, .65, sin(dot(vGW.xz, vec2(.0021, .0047)) + n1 * 3.) * .5 + .5);   // (the shore's bands)
            float redW = clamp(smoothstep(650., 180., shoreD) * (.45 + .4 * band) + smoothstep(.7, .85, n1) * .2, 0., .8);
            sand = mix(sand, red, redW);
            // ([10 Dec, desert pass 3] the reg: flats of dark, wind-varnished gravel here and there inland, its pebbles near
            //  the camera; and pale wind streaks, long tails along the wind)
            float flatW = 1. - smoothstep(.04, .12, slope);
            float regW = smoothstep(.6, .72, gwN(vGW.xz * .0017 + 51.)) * flatW * (1. - redW) * smoothstep(400., 900., shoreD) * (1. - rl.a);
            vec3 reg = mix(vec3(.52, .42, .32), vec3(.6, .5, .38), n3);
            #ifndef LOWQ
            // ([cdb polish, 11 Dec] review item 4, "a paving-stone texture either side of the track": the pebbles round and
            //  scattered, not a grid of 16 cm squares; fainter)
            if (regW > 0. && cam < 70.) { vec2 pq = vGW.xz * 6., pc = floor(pq); float pr = length(fract(pq) - .5 - (vec2(gwH(pc + 11.), gwH(pc + 13.)) - .5) * .4) * (.8 + .5 * gwH(pc + 5.));
              reg = mix(reg, vec3(.36, .29, .22) * (.8 + .4 * gwH(pc + 7.)), step(.72, gwH(pc + 3.)) * (1. - smoothstep(.16, .26, pr)) * .45 * (1. - smoothstep(25., 60., cam))); }
            #endif
            sand = mix(sand, reg, regW * .85);
            float streak = gwN(vec2(dot(vGW.xz, wd) * .0035, dot(vGW.xz, across) * .045) + 61.);
            sand = mix(sand, pale * 1.02, smoothstep(.62, .8, streak) * .3 * flatW * (1. - regW));
            // the slip faces: smoother, a touch darker; the brinks a little lighter (the relief's crest, A)
            sand *= 1. - .08 * lee * smoothstep(.12, .35, slope);
            sand *= 1. + .07 * rl.a * (1. - smoothstep(200., 900., cam));
            // ([10 Dec look plan 1.2] wind ripples: two scales (1.2 m and 0.35 m), their heading swinging ±25° from place to
            //  place and their bands warped, their strength wandering; into the light (a low sun picks them out), only a
            //  faint shade in the colour; none on the slip faces, faded by ~120 m and where they'd alias)
            #ifndef LOWQ
            float rN = 1. - smoothstep(30., 120., cam);
            if (rN > 0.) {
              float ra = (gwN(vGW.xz * .006 + 13.) - .5) * .9;
              vec2 ax = vec2(across.x * cos(ra) - across.y * sin(ra), across.x * sin(ra) + across.y * cos(ra));
              float warp = gwN(vGW.xz * .07) * 6. + gwN(vGW.xz * .31 + 5.) * 1.4;
              float p1 = dot(vGW.xz, ax) * 5.24 + warp, p2 = dot(vGW.xz, ax) * 17.95 + warp * 2.1 + gwN(vGW.xz * 1.1) * 2.;
              float aa1 = 1. - clamp(fwidth(p1) * .4, 0., 1.), aa2 = (1. - clamp(fwidth(p2) * .4, 0., 1.)) * (1. - smoothstep(10., 28., cam));
              float st = (.45 + .55 * smoothstep(.3, .7, gwN(vGW.xz * .045 + 19.))) * rN * (1. - lee * .9) * (1. - smoothstep(.25, .4, slope)) * (1. - regW);
              // (an asymmetric ripple: a gentle stoss, a steeper lee — the derivative of sin(p) + .3 sin(2p))
              float d1 = (cos(p1) + .6 * cos(2. * p1)) * aa1 * .085, d2 = (cos(p2) + .6 * cos(2. * p2)) * aa2 * .05;
              bfDesG -= vec3(ax.x, 0., ax.y) * (d1 + d2) * st * inD;
              sand *= 1. - .035 * (sin(p1) * .5 + .5) * aa1 * st;
            }
            #endif
            // damp sand at the water's edge
            sand = mix(sand, sand * vec3(.62, .58, .55), smoothstep(2.2, .7, vGW.y) * smoothstep(-.5, .4, vGW.y));
            // the steep faces: bare sandstone in bands (red and cream layers wandering a little in height)
            float yb = vGW.y + (gwN(vGW.xz * .02) - .5) * 12. + (gwN(vGW.xz * .004 + 9.) - .5) * 24.;
            float thk = .7 + .6 * gwN(vGW.xz * .003 + 13.);   // ([10 Dec, desert pass 3] beds thickening, thinning, pinching out)
            float bnd = sin(yb * .55 * thk) * .5 + .5, band2 = sin(yb * 2.1 / thk + 1.3) * .5 + .5;
            bnd = mix(bnd, .5, smoothstep(.62, .8, gwN(vec2(vGW.y * .05, dot(vGW.xz, vec2(.004, .003))) + 5.)) * .7);
            vec3 rock = mix(vec3(.56, .29, .18), vec3(.84, .68, .5), smoothstep(.3, .8, bnd) * (.6 + .4 * n3));
            rock = mix(rock, vec3(.66, .4, .25), smoothstep(.6, .9, band2) * .5);
            rock *= .86 + .14 * band2;
            float jnt = gwN(vec2(dot(vGW.xz, vec2(.7, .7)) * .12, vGW.y * .02) + 3.);
            rock *= 1. - (1. - smoothstep(.0, .05, abs(jnt - .5))) * .3 - smoothstep(.65, .85, gwN(vec2(dot(vGW.xz, vec2(.7, -.7)) * .06, vGW.y * .008))) * .15;   // (joints, talus streaks)
            float rockW = smoothstep(.4, .58, slope + (n2 - .5) * .12);
            // ([10 Dec] the desert's rim: the hills it meets read as banded red rock where they rise, not as smooth sand walls)
            rockW = max(rockW, smoothstep(.08, .24, slope + (n2 - .5) * .08) * (1. - smoothstep(.45, .9, inD)));
            //  (and the high ground at its back — the escarpment, the massif's foot — the same, away from the shore's dunes)
            rockW = max(rockW, smoothstep(.07, .2, slope + (n2 - .5) * .08) * smoothstep(55., 95., vGW.y) * smoothstep(700., 1100., shoreD));
            // ([10 Dec look plan 5.2] the escarpment's fans: sand and gravel, darker and coarser, below the rock)
            float fanW = smoothstep(40., 70., vGW.y) * smoothstep(1500., 2600., shoreD) * (1. - rockW) * smoothstep(.02, .1, slope);
            sand = mix(sand, mix(vec3(.6, .45, .32), vec3(.7, .55, .4), n3) * (.9 + .2 * gwN(vGW.xz * 1.3)), fanW * .7);
            vec3 col = pow(mix(sand, rock, rockW), vec3(2.2));
            // the heat haze: on the flats far off at a grazing look, a pale shimmering sheen (the mirage's false water)
            vec3 vd = normalize(vGW - cameraPosition);
            float graze = smoothstep(.962, .996, 1. - abs(vd.y)) * smoothstep(200., 700., cam) * (1. - rockW) * (1. - smoothstep(.05, .2, slope));   // ([10 Dec] a little stronger: seen on the flats)
            float shim = .55 + .45 * gwN(vec2(vGW.x * .012 + uCloudT * .05, vGW.z * .05 - uCloudT * .02));
            col = mix(col, pow(vec3(.80, .84, .90), vec3(2.2)), graze * shim * .72);
            // ([10 Dec look plan 5.2] the edge band inside the outline: dry scrub ground (tan grass, olive brush, bare earth)
            //  under the sand's fade — not the land cover's grey the desert's own cells carry)
            vec3 dry = mix(vec3(.62, .56, .40), vec3(.50, .49, .33), smoothstep(.35, .7, gwN(vGW.xz * .05 + 3.))) * (.9 + .2 * n3);
            diffuseColor.rgb = mix(diffuseColor.rgb, pow(dry, vec3(2.2)), smoothstep(0., 90., dIn) * (1. - oas) * (1. - inD));
            diffuseColor.rgb = mix(diffuseColor.rgb, col, inD);
            bfPbrW *= 1. - inD;
          }
          // ([10 Dec, desert pass 3] the oasis's pool: dark wet mud a hand's breadth above the water, greener just above)
          if (oas > 0.) {
            float wet = smoothstep(uDesLv + 1.1, uDesLv + .15, vGW.y) * oas;
            diffuseColor.rgb = mix(diffuseColor.rgb, pow(vec3(.33, .29, .21) * (.9 + .2 * gwN(vGW.xz * .7)), vec3(2.2)), wet * .85);
            diffuseColor.rgb *= mix(vec3(1.), vec3(.86, 1.06, .82), smoothstep(uDesLv + 3., uDesLv + 1.1, vGW.y) * (1. - wet) * oas * .7);
          }
        }
`;
// [tester feedback 29 Nov] the covers' colours as a function (bfLand: a cover's code → its colour, or −1: the ground's
// own), so an edge can blend two of them
const LAND_FN = `
vec3 bfLand(float k, float n) {
          vec3 lc = vec3(-1.);
          if (k < .5) lc = mix(vec3(.43, .42, .4), vec3(.52, .5, .47), n);                   // paved: lots, yards of the works
          #ifdef DESERT
          // ([11 Dec, map review] Out West's lawns and parks: dry, sun-bleached grass over the sand, a watered patch now and
          //  then — not CNY's green)
          else if (k < 1.5) lc = mix(mix(vec3(.58, .54, .4), vec3(.64, .59, .44), n), vec3(.46, .49, .32), smoothstep(.62, .8, gwN(vGW.xz * .02 + 3.)) * .6);
          #else
          else if (k < 1.5) lc = mix(vec3(.38, .52, .24), vec3(.47, .6, .3), n) * (1. - .16 * smoothstep(.62, .8, gwN(vGW.xz * .025 + 3.)));   // grass, parks (darker damp hollows)
          #endif
          else if (k < 2.5) {
            // the woods' floor (user, 23 Nov: "areas under trees should be more brown dirt, with leaf litter texture"):
            // brown earth under last year's leaves, patches of moss, a light scatter of this fall's colour
            lc = mix(vec3(.29, .22, .14), vec3(.39, .3, .19), n);
            lc = mix(lc, vec3(.27, .31, .17), smoothstep(.6, .78, gwN(vGW.xz * .08 + 31.)) * .75);
            #ifndef LOWQ
            lc *= .86 + .26 * gwN(vGW.xz * 4.3);
            vec2 lq = mat2(.82, -.57, .57, .82) * vGW.xz * 5. + (vec2(gwN(vGW.xz * 1.7), gwN(vGW.xz * 1.7 + 7.)) - .5) * 1.6, lf = floor(lq);
            float lr = length(fract(lq) - .5 + (vec2(gwH(lf + 2.), gwH(lf + 3.)) - .5) * .3);
            lc = mix(lc, mix(vec3(.6, .3, .12), vec3(.7, .55, .2), gwH(lf + 5.)), step(.93, gwH(lf + 13.)) * (1. - smoothstep(.18, .3, lr)) * .55);
            lc = mix(lc, vec3(.2, .15, .1), step(.95, gwH(floor(vGW.xz * 3.) + 71.)) * .4);   // (a dark twig, a damp hollow)
            lc *= 1. + .45 * smoothstep(.72, .8, gwN(vGW.xz * .45 + 17.)) * smoothstep(.4, .6, gwN(vGW.xz * .07 + 5.));   // (dappled sun through the crowns)
            #endif
          }
          else if (k < 3.5 && k > 2.5) lc = mix(vec3(.17, .31, .38), vec3(.22, .37, .44), n);  // water: a canal or a pond at its own level (CNY's Erie Canal; PGH's rivers are under the water plane anyway)
          else if (k < 4.5 && k > 3.5) lc = vec3(.42, .4, .36);                               // under a building
          #ifdef DESERT
          else if (k < 5.5 && k > 4.5) lc = mix(vec3(.84, .67, .54), vec3(.9, .74, .6), n) * (.92 + .12 * sin(dot(vGW.xz, vec2(.8, .6)) * .35 + gwN(vGW.xz * .05) * 6.));   // the Coral Pink dunes: ripples (calibrated 27 Nov: pale coral, chroma ~24, hue ~68°, as photographed)
          #else
          else if (k < 5.5 && k > 4.5) lc = vec3(.66, .6, .46);                               // sand, bare rock
          #endif
          else if (k < 6.5 && k > 5.5) lc = mix(vec3(.62, .59, .54), vec3(.68, .65, .6), n);  // plaza
          else if (k < 7.5 && k > 6.5) lc = mix(vec3(.3, .42, .22), vec3(.38, .44, .25), n);  // beyond: suburbs and hills
          else if (k > 7.5 && k < 8.5) {
            #ifdef DESERT
            lc = mix(mix(vec3(.6, .56, .43), vec3(.66, .6, .46), n), vec3(.47, .5, .33), smoothstep(.6, .78, gwN(vGW.xz * .03 + 11.)) * .55);   // ([11 Dec] Out West's yards: dry grass and gravel, a watered lawn here and there)
            #else
            lc = mix(vec3(.4, .54, .27), vec3(.5, .58, .33), n);  // yards: lawns
            #endif
          }
          else if (k > 9.5 && k < 10.5) {
            // crops (a rural map's WorldCover cropland, SKAN): field by field — corn, soybeans, a hay cutting, wheat
            // stubble, a ploughed field — each a ~150 m patch, with its rows
            vec2 fc = floor((vGW.xz + (vec2(gwN(vGW.xz * .004), gwN(vGW.xz * .004 + 9.)) - .5) * 130. + (vec2(gwN(vGW.xz * .013 + 4.), gwN(vGW.xz * .013 + 7.)) - .5) * 26.) / vec2(165., 120.));
            float f = gwH(fc + 7.3), g = gwH(fc - 2.7);   // ([test ride 28 Nov] each field's rows its own way: farm-kit.js skanCrop)
            vec3 c1 = f < .3 ? vec3(.31, .42, .17) : f < .48 ? vec3(.42, .5, .21) : f < .62 ? vec3(.36, .47, .19) : f < .78 ? vec3(.6, .55, .33) : vec3(.47, .4, .28);
            #ifdef LOWQ
            lc = c1 * (.93 + .12 * n);
            #else
            float a = g * 3.1416, rq = dot(vGW.xz, vec2(cos(a), sin(a))) * 2.4, row = mix(sin(rq), 0., clamp(fwidth(rq) * .5, 0., 1.));
            float grow = cropGrow(vGW.xz);   // ([test ride 28 Nov] patchy stands, as the 3D rows: farm-kit.js cropGrow)
            lc = c1 * (.92 + .1 * n) * (1. + row * (f < .62 ? .07 : .04)) * mix(1., .84 + .2 * grow, step(f, .48)) * (.93 + .14 * gwN(vGW.xz * .0035 + fc));
            #endif
          }
          else if (k > 10.5 && k < 11.5) {
            // pasture and hay: brighter grass, a mown field's swaths here and there
            float f = gwH(floor((vGW.xz + (vec2(gwN(vGW.xz * .004 + 3.), gwN(vGW.xz * .004 + 5.)) - .5) * 90.) / vec2(150., 130.)) - 4.1);
            lc = mix(vec3(.41, .54, .24), vec3(.49, .58, .29), n) * (f > .72 ? 1.05 : f < .25 ? .93 : 1.);
            #ifndef LOWQ
            if (f > .82) lc *= 1. + .025 * sin(dot(vGW.xz, f > .91 ? vec2(1., 0.) : vec2(0., 1.)) * 1.1);
            #endif
          }
          else if (k > 11.5 && k < 12.5) lc = mix(vec3(.3, .37, .2), vec3(.4, .42, .25), n);  // wetland: sedge and brush
          else if (k > 19.5 && k < 27.5) {
            // CNY's fields (tools/pgh_city.py "the country"): crop rows along the field's long axis (20-23 corn, 24-27
            // grain stubble; the code's last two bits the rows' heading, 0 east-west … 3 north-west), faded to their
            // mean far off so they don't shimmer
            float dIx = mod(k - 20., 4.), a = dIx * .7853982, ns = sign(uLandBox.y - uLandBox.w);
            vec2 rowN = vec2(-ns * sin(a), cos(a));   // across the rows (world x, z; the rows run (cos a, ns sin a), ns: north's sign in z)
            float corn = step(k, 23.5), per = mix(.55, .9, corn), q = dot(vGW.xz, rowN) / per;
            float fw = fwidth(q), row = mix(.5 + .5 * sin(q * 6.2831853), .5, clamp(fw * 1.6, 0., 1.));
            float field = gwN(vGW.xz * .013 + k * 3.1);   // a field's own shade (and the swaths of a mower)
            float swath = mix(.5 + .5 * sin(dot(vGW.xz, rowN) * .785), .5, clamp(fwidth(dot(vGW.xz, rowN) * .125) * 1.6, 0., 1.));
            vec3 leaf = mix(vec3(.2, .38, .1), vec3(.3, .47, .13), field), soil = vec3(.38, .3, .2);
            vec3 stub = mix(vec3(.76, .62, .34), vec3(.84, .72, .42), field), stubD = vec3(.6, .49, .3);
            // ([test ride 28 Nov] "too precisely uniform": a patchy stand — thin, soil showing, where it's wet or poor
            //  (cropGrow, as the 3D rows) — the field's tone drifting across it, and a combine's tramlines in the stubble)
            float grow = cropGrow(vGW.xz), tone = .9 + .18 * gwN(vGW.xz * .0035 + k * 1.7);
            float tq = dot(vGW.xz, rowN) / 18., tram = smoothstep(.94, 1., abs(fract(tq) - .5) * 2.) * (1. - clamp(fwidth(tq) * 8., 0., 1.));
            lc = corn > .5 ? mix(soil, leaf, (.55 + .45 * row) * clamp(grow, .55, 1.05)) * (.94 + n * .12) * tone
                           : mix(stubD, stub, row * .6 + swath * .4) * (.95 + n * .1) * tone * (1. - .12 * tram) * (.92 + .1 * grow);
          }
          else if (k < 28.5 && k > 27.5) {
            // hay and pasture: mottled grass, mown in broad lighter swaths
            float sw = .5 + .5 * sin(vGW.x * .45 + gwN(vGW.xz * .02) * 9.);
            sw = mix(sw, .5, clamp(fwidth(vGW.x * .45) * .6, 0., 1.));
            lc = mix(vec3(.5, .58, .26), vec3(.64, .66, .32), n * .6 + sw * .4);
          }
          else if (k < 29.5 && k > 28.5) lc = mix(vec3(.5, .43, .32), vec3(.6, .53, .41), n * .7 + gwN(vGW.xz * .09) * .3);   // farmyard: gravel and packed earth
          else if ((k > 29.5 && k < 31.5) || (k > 32.5 && k < 33.5)) {
            // an old-growth hero area's floor (user, 24 Nov, with photos of a golden beech–maple stand): a thick carpet of
            // this fall's leaves — gold, tan, orange, a few still green — over last year's brown; twigs; lit in long bars
            // of low sun between the trunks' shadows (the golden-hour sun from the west-south-west: the bars run along it);
            // the blowdown greener with its brambles and seedlings
            float blow = step(32.5, k);
            lc = mix(vec3(.5, .34, .15), vec3(.62, .45, .2), n);
            lc = mix(lc, vec3(.36, .25, .13), smoothstep(.6, .8, gwN(vGW.xz * .05 + 11.)) * .4);   // last year's brown, where the new fall is thin
            lc = mix(lc, vec3(.3, .33, .15), blow * smoothstep(.45, .7, gwN(vGW.xz * .08 + 3.)) * .5);
            // (on Low too — phones' default: the floor was a flat orange there, user 24 Nov: "Full detail on Low too")
            lc *= .86 + .26 * gwN(vGW.xz * 3.7);
            for (int q = 0; q < 3; q++) {
              float sc = q == 0 ? 3.6 : q == 1 ? 6.3 : 10.1;
              vec2 lq = mat2(.82, -.57, .57, .82) * vGW.xz * sc + (vec2(gwN(vGW.xz * 1.3 + float(q) * 5.), gwN(vGW.xz * 1.3 + 7.)) - .5) * 1.8, lf = floor(lq);
              float lr = length(fract(lq) - .5 + (vec2(gwH(lf + 2.), gwH(lf + 3.)) - .5) * .35), hl = gwH(lf + 5. + float(q) * 9.);
              vec3 leaf = hl < .3 ? vec3(.86, .6, .18) : hl < .55 ? vec3(.8, .48, .14) : hl < .75 ? vec3(.66, .5, .28) : hl < .9 ? vec3(.5, .32, .16) : vec3(.5, .52, .2);
              lc = mix(lc, leaf, step(.55 - float(q) * .08, gwH(lf + 13.)) * (1. - smoothstep(.2, .34, lr)) * .7);
            }
            vec2 tw = mat2(.6, -.8, .8, .6) * vGW.xz; float tl = abs(fract(tw.x * .9 + gwN(tw * .4) * 2.) - .5);
            lc = mix(lc, vec3(.2, .13, .08), step(.97, gwH(floor(vec2(tw.x * .9, tw.y * 3.)) + 41.)) * (1. - smoothstep(.0, .05, tl)) * .7);   // twigs
            // the sun in bars between the trunks' long shadows (along the sun's azimuth, 250°: local (−.94, .34))
            vec2 sunA = vec2(-.94, .34), sunP = vec2(.34, .94);
            float bar = gwN(vec2(dot(vGW.xz, sunP) * .42, dot(vGW.xz, sunA) * .018 + 5.)) * .7 + gwN(vec2(dot(vGW.xz, sunP) * 1.1, dot(vGW.xz, sunA) * .05)) * .3;
            lc *= mix(.62, 1.12, smoothstep(.42, .58, bar));
            lc *= mix(.92, 1.05, blow);
          }
          else if (k > 31.5 && k < 32.5) {
            // the hero area's old fields under the tall grass (user, 24 Nov: "Ground color in meadows should be trampled
            // straw/grass color"): last year's grass laid flat — pale straw and tan, matted in swirls, a little green
            // coming through at the foot, darker hollows where it's thick
            float comb = gwN(vec2(dot(vGW.xz, vec2(.94, .34)) * .5, dot(vGW.xz, vec2(-.34, .94)) * 4.));
            float swirl = gwN(vGW.xz * .21 + vec2(comb * 1.5));
            lc = mix(vec3(.6, .52, .33), vec3(.74, .66, .44), n * .5 + swirl * .5);
            lc = mix(lc, vec3(.5, .52, .3), smoothstep(.62, .82, gwN(vGW.xz * .05 + 4.)) * .3);
            lc *= .88 + .16 * comb;
            // the tall grass's own colour along the trail where its 3D clumps have faded out (past ~25–40 m: old-growth.js
            // GRASS_FADE — user, 24 Nov: "Fixed tiles + grow-in + floor blend"): the hay tops seen from above, combed by
            // the wind, so the field reads as grass all the way out and a clump grows up out of its own colour
            if (vTread > 10. && vTread < 69.) {
              float gtd = abs(vTread - 50.), gcd = length(vGW - cameraPosition);
              float tallG = smoothstep(.7, 1.3, gtd) * (1. - smoothstep(7.5, 9.5, gtd)) * smoothstep(18., 34., gcd);
              vec3 tops = mix(vec3(.6, .5, .3), vec3(.72, .62, .4), gwN(vGW.xz * 1.7) * .6 + comb * .4) * (.86 + .2 * gwN(vec2(dot(vGW.xz, vec2(.94, .34)) * 3., dot(vGW.xz, vec2(-.34, .94)) * .4)));
              lc = mix(lc, tops, tallG * .85);
            }
            lc *= .9 + .18 * gwN(vec2(dot(vGW.xz, vec2(.7, .7)) * 3.5, dot(vGW.xz, vec2(-.7, .7)) * .6));   // the matted blades' streaks
          }
          #ifdef NYGRASS
          // the rural maps in early fall (user, 22 Nov: "grass + farms need to improve"): corn gone tan, soybeans gold,
          // and the grass close by with blades in it — lawns mown in stripes, pastures and hay tufted, with dry patches
          if (k > 19.5 && k < 23.5) lc = mix(lc, lc.g > .3 ? vec3(.5, .46, .25) : lc, .55);
          if (k > 9.5 && k < 10.5) {
            vec2 fc = floor((vGW.xz + (vec2(gwN(vGW.xz * .004), gwN(vGW.xz * .004 + 9.)) - .5) * 130. + (vec2(gwN(vGW.xz * .013 + 4.), gwN(vGW.xz * .013 + 7.)) - .5) * 26.) / vec2(165., 120.));
            float f = gwH(fc + 7.3);
            if (f < .3) lc = mix(lc, vec3(.5, .46, .25), .6); else if (f < .48) lc = mix(lc, vec3(.62, .55, .24), .7);
          }
          bool grassy = (k > .5 && k < 1.5) || (k > 6.5 && k < 8.5) || (k > 10.5 && k < 11.5) || (k > 27.5 && k < 28.5);
          if (lc.x >= 0. && grassy) {
            float gd = 1. - smoothstep(.02, .16, max(fwidth(vGW.x), fwidth(vGW.z)));   // near: blades; far: their mean
            float bl = gwN(vGW.xz * 7.3) * .55 + gwN(vGW.xz * 21.) * .45;
            lc *= 1. + (bl - .5) * .28 * gd;
            float dry = smoothstep(.62, .8, gwN(vGW.xz * .045 + 13.)) * (k > 7.5 && k < 8.5 ? .35 : 1.);
            lc = mix(lc, vec3(.6, .57, .34), dry * .45);                                   // dry, gone-over patches
            if (k > 7.5 && k < 8.5) { vec2 yc = floor(vGW.xz / 30.); float ya = gwH(yc + 3.) * 3.1416; lc *= 1. + .07 * sign(sin(dot(vGW.xz, vec2(cos(ya), sin(ya))) * 3.4)) * gd * step(.25, gwH(yc + 4.)); }   // a lawn's mown stripes, each yard its own way
            if (k > 10.5 && k < 11.5 || k > 27.5) lc = mix(lc, lc * vec3(1.05, .98, .85), smoothstep(.55, .75, gwN(vGW.xz * .5)) * .5);   // tussocks, seed heads
          }
          #endif
          return lc;
}
`;   // a hero area's big trees whose roots the ground draws (uRoots)

/**
 * The ground: its vertex colour (grass, cut slopes, river bed), and over it the city's land cover (aLandW: how much)
 * from a texture of codes (js/world/graph-city.js LAND): paved lots and yards, lawns and parks, the woods' floor,
 * plazas, sand — with a little noise in the edges so they aren't the grid's. low (Light, phones): one noise for the
 * land cover's shading, no wobble on its edges; rural: the upstate grass; soft: the covers' edges only wander;
 * desert: the red-rock covers and layered cliffs. m.userData.land: its land-cover and root uniforms (set per world).
 */
/** … opts (10 Dec, Long Valley's desert): { relief: the desert's own variant — the relief texture read (DESRELIEF), the turf
 *  set not (its two texture units: the ground stays within the 16 an Apple GPU or ANGLE gives a shader); shareU: another
 *  ground material's uniforms (the land map, the outline) shared, so what the world sets on one reaches both }. */
export function groundMaterial(low = false, rural = false, soft = false, desert = false, leanFar = false, snow = null, volc = null, moor = null, photo = false, sands = null, opts = {}) {
  const m = litMaterial({ vertexColors: true }, 'ground');
  m.defines = {};
  if (soft) m.defines.SOFTCOVER = '';   // (NYC: the covers' edges only wander — no scatter of grains, read as a blocky stipple)
  if (low) m.defines.LOWQ = '';
  if (rural) m.defines.NYGRASS = '';
  if (desert) m.defines.DESERT = '';   // (Out West: the red-rock covers, 40–42)
  if (leanFar) m.defines.LEANFAR = '';
  // ([5 Dec, Long Valley's Pic des Brumes] profile.snow: snow over the ground above its line — patchy at the line, whole
  //  by fullM, slid off the steep faces — and bare grey rock on the steep faces above rockM; only inside its box (local
  //  metres, faded 400 m in from the edge), so the rest of the map's high country stays as it is)
  if (snow) m.defines.SNOW = '';   // ([lean light, 4 Dec] the covers' edge blend near only: profile.lean.ground)
  if (volc) m.defines.VOLC = '';   // ([7 Dec] profile.volcanic: Long Valley's Île de Braise)
  if (moor) m.defines.MOOR = '';
  if (sands) m.defines.SANDS = '';   // ([9 Dec] profile.desertShore: Long Valley's north shore desert)
  if (sands && opts.relief) { m.defines.DESRELIEF = ''; m.defines.NOTURF = ''; }
  if (photo) m.defines.PHOTO = '';   // ([photo look, 8 Dec] ?look=photo: a meadow's clumps and shade over the grass covers, far as near)   // ([7 Dec] profile.moor: Long Valley's Landes des Brumes)
  const blank = new THREE.DataTexture(new Uint8Array([1]), 1, 1, THREE.RedFormat); blank.needsUpdate = true;
  const U = { uLand: { value: blank }, uLandBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uLandOn: { value: 0 },
    // a hero area's big trees near the camera (old-growth.js): x, z, trunk radius, seed — their root tops and bare soil
    uRoots: { value: Array.from({ length: ROOTS_N }, () => new THREE.Vector4()) }, uRootN: { value: 0 } };
  if (snow) { U.uSnow = { value: new THREE.Vector4(snow.lineM, snow.fullM, snow.rockM, 0) }; U.uSnowBox = { value: new THREE.Vector4(...snow.box) }; }
  if (moor) { U.uMoor = { value: new THREE.Vector4(...moor.c, ...moor.ab) }; U.uMoorAx = { value: new THREE.Vector4(...moor.ax) }; }
  if (sands) { U.uDesP = { value: sands.poly.map(([x, z]) => new THREE.Vector2(x, z)).concat(Array.from({ length: Math.max(0, 14 - sands.poly.length) }, () => new THREE.Vector2())) }; U.uDesN = { value: Math.min(14, sands.poly.length) }; U.uDesBox = { value: new THREE.Vector4(...sands.box) }; U.uDesF = { value: new THREE.Vector4(sands.feather, sands.wind, ...sands.coast) }; U.uDesO = { value: new THREE.Vector4(...sands.oasis) }; }
  if (sands) { U.uDesLv = { value: sands.poolLevel ?? -100 }; U.uDesRel = { value: blank }; U.uDesRelOn = { value: 0 }; U.uDesRB = { value: new THREE.Vector4(0, 0, 1, 1) }; U.uDesRS = { value: 1 }; }   // ([10 Dec] the relief texture: graph-world.js loads it)
  if (volc) { U.uLavaPulse = LAVA.pulse; U.uVolc = { value: new THREE.Vector4(...volc.c, ...volc.ab) }; U.uVolcAx = { value: new THREE.Vector4(...volc.ax) }; U.uCone = { value: new THREE.Vector4(...volc.cone) }; }
  // ([sky and atmosphere, 8 Dec] ?look=photo: where the map's trees stand — a coverage map the world keeps from its tree
  //  engine (graph-world.js _forestMap) — for the far canopy painted into the ground where the far tree cards thin out)
  //  ([Mac fix, 8 Dec] carried in the land map's G channel, not a texture of its own: Apple GPUs give a shader 16 texture
  //  units, and the ground had reached 19 — its reflections and shadows read the wrong textures: the sky on the land)
  if (opts.shareU) { for (const k of Object.keys(opts.shareU)) U[k] = opts.shareU[k]; for (const k of Object.keys(U)) if (!(k in opts.shareU)) opts.shareU[k] = U[k]; }
  m.userData.land = U;
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, U, CANOPY); shader.uniforms.uRkA = ROCK_PBR.albedo; shader.uniforms.uRkN = ROCK_PBR.nra; shader.uniforms.uRkOn = ROCK_PBR.on; shader.uniforms.uRkMean = ROCK_PBR.mean; shader.uniforms.uPbrA = GROUND_PBR.albedo; shader.uniforms.uPbrN = GROUND_PBR.nra; shader.uniforms.uPbrOn = GROUND_PBR.on; shader.uniforms.bfPbrHex = PBR_HEX; shader.uniforms.uPbrMean = GROUND_PBR.mean; shader.uniforms.uLitter = GROUND_LOOK.litter; shader.uniforms.uCloudT = CLOUD_T; shader.uniforms.uSurf = SURFACE; shader.uniforms.uSurfA = SURFACE_A; shader.uniforms.uSurfAOn = SURFACE_A_ON; shader.uniforms.uSurfSun = SURFACE_SUN;
    shader.vertexShader = patch(shader.vertexShader, ['#include <common>', 'attribute float aLandW; attribute float aTread; varying float vLandW; varying vec3 vGW; varying float vTread;'],
      ['#include <begin_vertex>', 'vLandW = aLandW; vTread = aTread; vGW = (modelMatrix * vec4(transformed, 1.)).xyz;']);
    if (m.defines.SNOW !== undefined) shader.vertexShader = patch(shader.vertexShader, ['#include <common>', 'varying vec3 vSnN;'], ['#include <begin_vertex>', 'vSnN = normalize(mat3(modelMatrix) * objectNormal);']);
    if (m.defines.SANDS !== undefined) shader.vertexShader = patch(shader.vertexShader, ['#include <common>', 'varying vec3 vDsN;'], ['#include <begin_vertex>', 'vDsN = normalize(mat3(modelMatrix) * objectNormal);']);   // ([cdb polish, 11 Dec] the desert's smooth normal)
    shader.fragmentShader = patch(shader.fragmentShader, ['#include <common>', 'uniform sampler2D uLand; uniform vec4 uLandBox; uniform float uLandOn; uniform float uCloudT; uniform vec4 uRoots[24]; uniform float uRootN; varying float vLandW;' + (m.defines.SNOW !== undefined ? ' uniform vec4 uSnow, uSnowBox; varying vec3 vSnN;' : '') + (m.defines.VOLC !== undefined ? ' uniform vec4 uVolc, uVolcAx, uCone; uniform float uLavaPulse;' : '') + (m.defines.MOOR !== undefined ? ' uniform vec4 uMoor, uMoorAx;' : '') + (m.defines.SANDS !== undefined ? ' varying vec3 vDsN; uniform vec2 uDesP[14]; uniform float uDesN; uniform vec4 uDesBox, uDesF, uDesO, uDesRB; uniform float uDesRelOn, uDesRS, uDesLv; vec3 bfDesG = vec3(0.);' + (m.defines.DESRELIEF !== undefined ? ' uniform sampler2D uDesRel;' : '') + '' : '') + ' varying vec3 vGW; varying float vTread;\nuniform sampler2D uPbrA, uPbrN; uniform float uPbrOn; uniform vec3 uPbrMean;\nuniform sampler2D uRkA, uRkN; uniform float uRkOn; uniform vec3 uRkMean;\nfloat bfPbrW = 0.; float bfPbrR = .95; vec3 bfPbrN = vec3(0., 0., 1.);\n' + GW_NOISE_GLSL + CROP_GROW_GLSL + SURFACE_GLSL + PBR_GLSL + (m.defines.LITTER !== undefined ? CANOPY_GLSL + '\nuniform float uLitter;\n' : '') + LAND_FN + (m.defines.VOLC !== undefined ? VCRACK_GLSL : '')],
      ['#include <roughnessmap_fragment>', 'roughnessFactor = mix(roughnessFactor, bfPbrR, bfPbrW);'],
      ['#include <emissivemap_fragment>', `        #if defined(DESERT) && !defined(LOWQ)
        {
          // [evidence 27 Nov] the cliffs as layered rock (the photos' buttes are beds of red and pale sandstone, ledges
          // and overhang shadows, varnish streaks — the 12.8 m ground read as smooth orange hills): per pixel on the steep
          // ground, beds ~2.6 m deep wandering with the land, each its own shade; a shadow line under each bed; streaks
          // down the face; the bed tops tilted up in the light. Fades with distance and where the beds get finer than a pixel.
          vec3 nW = normalize(cross(dFdx(vGW), dFdy(vGW))); if (nW.y < 0.) nW = -nW;
          float steep = smoothstep(.1, .3, 1. - nW.y);   // (25°–45° and steeper: the 12.8 m ground softens the real faces)
          if (steep > .001) {
            float camD = length(vGW - cameraPosition);
            float y = vGW.y + gwN(vGW.xz * .02) * 6. + gwN(vGW.xz * .11) * 1.2;
            float yb = y / 2.6, bedI = floor(yb), f = fract(yb);
            float aa = 1. - smoothstep(.25, .7, fwidth(yb));   // (beds finer than a pixel: their mean)
            float bed = gwH(vec2(bedI, 3.7));
            vec3 bc = bed < .62 ? vec3(.39, .125, .068) : bed < .9 ? vec3(.55, .3, .155) : vec3(.63, .53, .38);   // (linear: red sRGB 168/99/74, pale 196/148/110, white 208/192/165)
            bc *= .86 + .22 * gwH(vec2(bedI, 9.1));
            float ledge = smoothstep(0., .08, f) * (1. - smoothstep(.86, 1., f));
            float varn = smoothstep(.55, .85, gwN(vec2(dot(vGW.xz, vec2(.71, .71)) * .35, vGW.y * .025)));
            vec3 rock = bc * mix(1., mix(.62, 1., ledge), aa) * (1. - .3 * varn);
            float fade = 1. - smoothstep(1800., 4200., camD);
            vec3 mean = vec3(.43, .18, .09) * .9;
            diffuseColor.rgb = mix(diffuseColor.rgb, mix(mean, rock, aa), steep * mix(.5, .85, fade));
            float dfy = (smoothstep(0., .08, f) - smoothstep(.86, 1., f)) * aa;
            normal = normalize(normal + (viewMatrix * vec4(0., dfy * .55 * steep * fade, 0., 0.)).xyz);
          }
        }
        #endif`],
      ['#include <normal_fragment_maps>', `        ${PBR_NORMAL_GLSL}` + (m.defines.SANDS !== undefined ? `
        normal = normalize(normal + (viewMatrix * vec4(bfDesG, 0.)).xyz);   // ([10 Dec] the desert's fine relief and ripples (SANDS))` : '') + `
        #ifndef LOWQ
        {
          // the ground's small relief near the camera (the height grid is 12.8 m: hummocks, ruts and hollows of 1–6 m
          // in the light alone, no vertices — user, 24 Nov: "finer ground near the road")
          float rd = 1. - smoothstep(40., 160., length(vGW - cameraPosition));
          if (rd > 0.) {
            vec2 p = vGW.xz * .32; float e = .35;
            float h0 = gwN(p) + gwN(p * 2.7 + 7.) * .45, hx = gwN(p + vec2(e, 0.)) + gwN((p + vec2(e, 0.)) * 2.7 + 7.) * .45, hz = gwN(p + vec2(0., e)) + gwN((p + vec2(0., e)) * 2.7 + 7.) * .45;
            vec3 g = vec3(h0 - hx, 0., h0 - hz) * .55 * rd;
            normal = normalize(normal + (viewMatrix * vec4(g, 0.)).xyz);
          }
        }
        #endif`],
      ['#include <color_fragment>', `        int sdCh = 2;
        if (uLandOn > .5 && vLandW > .01) {
          vec2 size = uLandBox.zw - uLandBox.xy;
          #ifdef LOWQ
          vec2 uv = (vGW.xz - uLandBox.xy) / size;
          float k = floor(texture2D(uLand, uv).r * 255. + .5);
          float n = gwN(vGW.xz * .35);
          #else
          // the cover read through a wander (±3.5 m) and a scatter of grains (±3 m, 0.4 m grains): the edge between two
          // covers a ragged, feathered strip where each creeps into the other, not a 6 m staircase (user, 24 Nov)
          vec2 gr = floor(vGW.xz * 2.5);
          vec2 uv0 = (vGW.xz - uLandBox.xy) / size;
          // (an old-growth hero area's covers — dark litter beside bright hay — read the grains as a checker up close:
          //  there the edge only wanders, a soft ragged line, no scatter)
          // ([pixel reads, 4 Dec] the cover under the unwandered point read once: it was read twice, as kh and k0)
          float k0 = floor(texture2D(uLand, uv0).r * 255. + .5), grains = 0.;   // ([tester feedback 29 Nov] the scatter off: the covers blend instead)
          #ifdef SOFTCOVER
          grains = 0.;
          #endif
          // ([perf pass 2, 9 Dec] the fine wander (±1.5 m) eased out past 900–1400 m, where it's about a pixel, and read only
          //  short of that; the cover's fine tone (0.4 m) eased to its mean past 450–800 m, where it was below a pixel —
          //  only shimmer. The land blend was 1.5 ms of the user's 12.7 ms frame)
          float lD = length(vGW - cameraPosition), wF = 1. - smoothstep(900., 1400., lD), nF = 1. - smoothstep(450., 800., lD);
          vec2 fineW = wF > 0. ? (vec2(gwN(vGW.xz * .9 + 5.), gwN(vGW.xz * .9 + 23.)) - .5) * wF : vec2(0.);
          vec2 uv = uv0 + ((vec2(gwN(vGW.xz * .21), gwN(vGW.xz * .21 + 19.)) - .5) * 7. + fineW * (6. - grains) * .5 + (vec2(gwH(gr + 3.1), gwH(gr + 8.7)) - .5) * grains * (1. - smoothstep(60., 220., length(vGW - cameraPosition)))) / size;
          float k = floor(texture2D(uLand, uv).r * 255. + .5);
          // water isn't wobbled: a canal or a creek is only a few cells wide, and the wobble broke it into pools
          // (user, 22 Nov: "the water in the canal … is cutting out")
          if (k0 > 2.5 && k0 < 3.5) k = 3.; else if (k > 2.5 && k < 3.5) k = k0;
          float n = gwN(vGW.xz * .35) * .6 + (nF > 0. ? mix(.5, gwN(vGW.xz * 2.3), nF) : .5) * .4;
          #endif
          vec3 lc = bfLand(k, n);
          float cw = 1.;
          #ifndef LOWQ
          {
            // [tester feedback 29 Nov] "different patches are rough and have harsh transitions" (the Erie Canal; chose
            // soft blends at edges): where another cover lies within 3 m (eight taps round the wandered point), this one
            // blends into it — half and half on the line itself, nothing 3 m in — the blend's edge broken by a little
            // noise, so a change of cover is a 4–6 m feathered strip, not a hard ragged line (the scatter of grains is off)
            float kB = -1., cB = 0.;
            #ifdef LEANFAR
            // ([lean light, 4 Dec] a map's profile.lean.ground: the 3 m blend between covers only within ~520 m — past
            //  that it's a pixel or two wide, and its eight reads of the cover map ran on every far ground pixel)
            float cbD = length(vGW - cameraPosition);
            // ([pixel reads, 4 Dec] four taps round the point, not eight — the noise over the blend's edge was already
            //  most of its shape — and every map's blend near only, LEANFAR now the default)
            if ((k < 2.5 || k > 3.5) && cbD < 520.) for (int q = 0; q < 4; q++) {
            #else
            if (k < 2.5 || k > 3.5) for (int q = 0; q < 4; q++) {
            #endif
              float ang = float(q) * 1.5707963 + .39;
              float kq = floor(texture2D(uLand, uv + vec2(cos(ang), sin(ang)) * 3. / size).r * 255. + .5);
              if (abs(kq - k) > .5 && abs(kq - 3.) > .5) { if (kB < 0.) kB = kq; if (abs(kq - kB) < .5) cB += 1.; }
            }
            if (cB > 0.) {
              float wB = clamp(cB / 4. + (gwN(vGW.xz * .45 + 3.) - .5) * .3 + (gwN(vGW.xz * 1.9) - .5) * .12, 0., 1.);
              #ifdef LEANFAR
              wB *= 1. - smoothstep(380., 520., cbD);   // (eased out before the reads stop: no line where they do)
              #endif
              vec3 lb = bfLand(kB, n);
              if (lc.x >= 0. && lb.x >= 0.) lc = mix(lc, lb, wB);
              else if (lb.x >= 0.) { lc = lb; cw = wB; }
              else if (lc.x >= 0.) cw = 1. - wB;
            }
          }
          #endif
          #ifdef DESERT
          // [out-west] the red-rock covers (tools/pgh_city.py DESERT_LAND): the ground's own sand and sandstone show through
          // (lc stays unset) — pinyon-juniper duff a shade darker with needle litter, sage flats flecked grey-green, the
          // slickrock bare; the flecks fade to their mean off past ~150 m
          // the town's ground (43, WorldCover built-up — 27 Nov, from photos of Kanab: gravel lots, verges and dry lawns,
          // pale grey-tan with green where it's watered; albedo ~0.25–0.3, not the slickrock's pink sand)
          if (k > 42.5 && k < 43.5) {
            float fd = 1. - smoothstep(40., 160., length(vGW - cameraPosition));
            vec3 grav = mix(vec3(.62, .58, .5), vec3(.7, .66, .57), n), lawn = mix(vec3(.42, .48, .3), vec3(.5, .53, .34), n);
            vec3 tg = mix(grav, lawn, smoothstep(.55, .75, gwN(vGW.xz * .03 + 11.)) * .8);
            tg *= .9 + .2 * gwH(floor(vGW.xz * 3.)) * fd;
            diffuseColor.rgb = mix(diffuseColor.rgb, pow(tg, vec3(2.2)), vLandW * .92);
          }
          if (k > 39.5 && k < 42.5) {
            float fd = 1. - smoothstep(40., 160., length(vGW - cameraPosition));
            // (small round specks — pebbles, a tuft, a dark crust — on a 25 cm cell, not the square cells' checker)
            vec2 spq = vGW.xz * 4., spf = floor(spq);
            float sp = step(k < 40.5 ? .72 : k < 41.5 ? .8 : .94, gwH(spf + k)) * (1. - smoothstep(.18, .34, length(fract(spq) - .5 - (vec2(gwH(spf + 3.), gwH(spf + 7.)) - .5) * .3)));
            vec3 sage = pow(mix(vec3(.46, .5, .4), vec3(.56, .58, .46), n), vec3(2.2));
            diffuseColor.rgb *= mix(1., k < 40.5 ? .84 : k < 41.5 ? .95 : 1.04, vLandW);
            diffuseColor.rgb = mix(diffuseColor.rgb, k < 41.5 ? sage : diffuseColor.rgb * .7, sp * vLandW * mix(.06, .4, fd));
            if (k < 40.5) diffuseColor.rgb = mix(diffuseColor.rgb, pow(vec3(.36, .28, .2), vec3(2.2)), smoothstep(.6, .8, gwN(vGW.xz * .12 + 7.)) * .35 * vLandW);
            // [plants phase 3] biological soil crust on the undisturbed sand between the shrubs: dark, lumpy, in patches a
            // few metres across (pinnacled cyanobacteria and lichen — grey-black over the red), its lumps only up close
            float crust = smoothstep(.55, .72, gwN(vGW.xz * .18 + 31.)) * (k < 41.5 ? 1. : .4);
            float lump = mix(.75, gwN(vGW.xz * 6.) * .5 + gwH(floor(vGW.xz * 9.)) * .5, fd);
            diffuseColor.rgb = mix(diffuseColor.rgb, pow(vec3(.27, .24, .21), vec3(2.2)) * (.8 + .4 * lump), crust * .55 * vLandW);
          }
          #endif
          if ((k > 1.5 && k < 2.5) || (k > 29.5 && k < 31.5) || (k > 32.5 && k < 33.5)) sdCh = 1;   // (the woods' floor: stone dust and grit, not turf)
          // (the ground's tint carried into the cover is a ratio to the green ground's mean: on the desert's red sand it
          //  came out (1.4, .9, 1.4) — every lot and paved yard in Out West magenta [evidence 27 Nov, pixel probe: code 0,
          //  albedo (164, 123, 128)] — so the desert's covers keep their own colour)
          float tintOff = step(19.5, k) * .7;
          #ifdef DESERT
          tintOff = 1.;
          #endif
          if (lc.x >= 0.) diffuseColor.rgb = mix(diffuseColor.rgb, pow(lc, vec3(2.2)) * mix(clamp(diffuseColor.rgb / vec3(.25, .39, .14), .6, 1.4), vec3(1.), tintOff), vLandW * cw * (k > 19.5 || (k > 1.5 && k < 2.5) ? .95 : .85));   // (CNY's fields: their own colour, less of the ground's tint)
          #ifdef LITTER
          // [zwift-look] fall's leaves on the grass (leafLitter effect): thickest under the crowns (the canopy map near the
          // camera), a light scatter everywhere, drifts here and there; flecks near, their colour's mean farther off
          if ((k > .5 && k < 1.5) || (k > 7.5 && k < 8.5)) {
            vec2 lcn = bfCanopy(vGW);
            float ld = length(vGW - cameraPosition), ldet = 1. - smoothstep(15., 45., ld);
            float dens = uLitter * (.04 + .45 * lcn.y + .12 * smoothstep(.6, .85, gwN(vGW.xz * .035 + 3.)));
            vec3 lacc = vec3(0.); float lcov = 0.;
            for (int q = 0; q < 2; q++) {
              float sc = q == 0 ? 5.2 : 8.6;
              vec2 lq = mat2(.8, -.6, .6, .8) * vGW.xz * sc + float(q) * 3.7, lf = floor(lq);
              float lr = length(fract(lq) - .5 + (vec2(gwH(lf + 2.), gwH(lf + 3.)) - .5) * .3), hl = gwH(lf + 5. + float(q) * 9.);
              vec3 leaf = hl < .3 ? vec3(.7, .52, .18) : hl < .55 ? vec3(.66, .38, .14) : hl < .85 ? vec3(.55, .42, .24) : vec3(.56, .26, .12);
              float on = step(1. - dens * .5, gwH(lf + 13.)) * (1. - smoothstep(.16, .3, lr));
              lacc = mix(lacc, leaf, on); lcov = max(lcov, on);
            }
            vec3 lmean = pow(vec3(.66, .43, .17), vec3(2.2));
            diffuseColor.rgb = mix(diffuseColor.rgb, pow(lacc, vec3(2.2)) * (.8 + .3 * gwN(vGW.xz * 3.)), lcov * ldet * .9);
            diffuseColor.rgb = mix(diffuseColor.rgb, lmean, (1. - ldet) * dens * .12);
          }
          #endif${photo ? `
          // [photo look, 8 Dec] (user's reference photos) a meadow, not a painted lawn: the grass covers (lawn, yards,
          // pasture, woods' floor) broken into clumps and hollows — darker, cooler patches at three scales, so a hillside
          // a few hundred metres off still reads as rough grass — and the whole a deeper green
          #ifdef DESERT
          if (k > 1.5 && k < 2.5) {   // ([11 Dec] not on the desert's dry lawns and yards: the meadow's deeper green)
          #else
          if ((k > .5 && k < 2.5) || (k > 7.5 && k < 8.5) || (k > 10.5 && k < 11.5)) {
          #endif
            // ([flashing, 8 Dec] each scale of the pattern only as near as it can be drawn without shimmering: the fine ones
            //  fade to their mean with the distance — far off, a scale finer than a pixel flickered as the camera moved)
            float gD = length(vGW - cameraPosition), fF = 1. - smoothstep(60., 220., gD), fM = 1. - smoothstep(300., 900., gD);
            float mm = gwN(vGW.xz * .045 + 11.) * .45 + (fM > 0. ? mix(.5, gwN(vGW.xz * .19 + 4.), fM) : .5) * .35 + (fF > 0. ? mix(.5, gwN(vGW.xz * .9 + 8.), fF) : .5) * .2;   // ([perf pass] each scale's noise only where it shows: the same value where it doesn't)
            diffuseColor.rgb *= mix(vec3(.4, .45, .33), vec3(1., 1.03, .93), smoothstep(.2, .8, mm));
            // ([round 3] "sunlight on slopes": the long grass's own shade — a fine, dark stipple of hollows between the clumps,
            //  so a sunlit slope keeps a texture instead of going flat)
            diffuseColor.rgb *= mix(mix(.88, .62, 1. - smoothstep(25., 110., gD)), 1., smoothstep(.25, .6, gwN(vGW.xz * 2.7 + 3.) * .6 + gwN(vGW.xz * 7.3 + 1.) * .4));   // (the hollows: their mean shade far off)
          }
          // [flashing, 8 Dec] (user: the far mountains flashing — their woods drawn as thousands of tree cards a pixel or
          // two wide) past ~1.1 km the woods are painted into the ground instead: a canopy of dark crowns and lighter tops,
          // in patches at scales a far pixel can hold; the tree engine thins its cards out over the same band (thinFar)
          {
            float cD = length(vGW - cameraPosition), cF = smoothstep(900., 1500., cD);
            // ([sky and atmosphere] where the trees actually stand — the engine's own cover map — not only the woods' land:
            //  the Pic's conifers stand on grass and pasture too, and had gone bare when their far cards thinned out)
            // ([perf pass] the cover read only past 900 m, where the canopy shows)
            float cov = cF > 0. && uLandOn > .5 ? texture2D(uLand, (vGW.xz - uLandBox.xy) / (uLandBox.zw - uLandBox.xy)).g : 0.;
            cF *= smoothstep(.08, .45, cov);
            if (cF > 0.) {
              float cr = gwN(vGW.xz * .055 + 3.) * .6 + gwN(vGW.xz * .16 + 9.) * .4;
              vec3 can = mix(vec3(.028, .05, .02), vec3(.075, .12, .04), smoothstep(.3, .72, cr));
              diffuseColor.rgb = mix(diffuseColor.rgb, can, cF * .96);
            }
          }
${CLIFF_ROCK_GLSL}` : opts.cliffRock ? CLIFF_ROCK_SOFT_GLSL : ''}
        }
        // a hero area's singletrack, worn into the floor (old-growth.js: aTread = its signed distance from the line the
        // tires take, + 50; 0 on every other ground): user, 24 Nov — "Start with the ground material and almost overlay
        // wear from a bike passing over": the litter or straw packed down to earth along a ragged, wandering band, the
        // tire's own groove down its middle, leaves drifted back over it here and there
        if (vTread > 10.) {
          float td = vTread - 50.;
          float wob = (gwN(vGW.xz * .35) - .5) * .3 + (gwN(vGW.xz * 2.3) - .5) * .14;
          float ad = abs(td + wob * .35);
          float wear = 1. - smoothstep(.22, .62 + wob * .4, ad);
          float groove = 1. - smoothstep(.015, .08, abs(td + (gwN(vGW.xz * .6 + 7.) - .5) * .16));
          float drift = step(.86, gwH(floor(vGW.xz * 6.5) + 31.)) * (1. - wear * .6);
          // packed earth: darker and duller than the leaves or straw it's worn through, fine grit in it
          vec3 earth = pow(mix(vec3(.3, .22, .15), vec3(.4, .31, .21), gwN(vGW.xz * 4.) * .6 + gwN(vGW.xz * 19.) * .4), vec3(2.2));
          diffuseColor.rgb = mix(diffuseColor.rgb, earth, wear * (1. - drift) * .95);
          diffuseColor.rgb *= 1. - groove * wear * .25;
          // the leaves and straw pushed aside by the tires, banked a little lighter along the edges
          diffuseColor.rgb *= 1. + .14 * smoothstep(.45, .65, ad) * (1. - smoothstep(.7, 1.1, ad));
          // a big tree's foot (user, 24 Nov: "trees disturb the ground with their growth … the tops of exposed roots …
          // the ground swollen slightly near their base" → "Root tops breaking the litter", "Bare soil between roots"):
          // round each one near the camera, the tops of its roots running out through the leaves, bare earth between
          // them close in; the swelling itself is the skirt's (old-growth.js floorH)
          if (length(vGW.xz - cameraPosition.xz) < 110.) for (int i = 0; i < ${ROOTS_N}; i++) {   // (the trees round the camera only: no loop for the far floor)
            if (float(i) >= uRootN) break;
            vec4 f = uRoots[i]; vec2 dv = vGW.xz - f.xy; float r = length(dv) / f.z;
            if (r > 4.4) continue;
            float a = atan(dv.y, dv.x) + (.25 * sin(r * 1.7 + f.w) + (gwN(vGW.xz * 3.) - .5) * .35) * smoothstep(1.6, 3., r);   // (true to the 3D roots' bearings close in)
            float ridge = pow(abs(cos(a * 3. + f.w)), 10. + r * 4.) + .6 * pow(abs(cos(a * 5. + f.w * 1.7)), 26.) * (1. - smoothstep(1.8, 2.8, r));
            float reach = 1. - smoothstep(2.2, 3.6 + .7 * sin(a * 2. + f.w), r);
            float soil = (1. - smoothstep(1.7, 3.1 + .6 * gwN(vGW.xz * 1.3 + f.w), r)) * (1. - min(1., ridge));
            vec3 dirt = pow(mix(vec3(.24, .18, .13), vec3(.33, .25, .17), gwN(vGW.xz * 5.)), vec3(2.2));
            vec3 bark = pow(mix(vec3(.36, .31, .26), vec3(.45, .4, .34), gwN(vGW.xz * 9. + f.w)), vec3(2.2));
            diffuseColor.rgb = mix(diffuseColor.rgb, dirt, soil * .7 * (1. - step(.86, gwH(floor(vGW.xz * 6.5) + 31.))));
            diffuseColor.rgb = mix(diffuseColor.rgb, bark, min(1., ridge) * reach * .85);
            diffuseColor.rgb *= 1. - .18 * smoothstep(.5, 1.2, ridge) * reach * (1. - smoothstep(0., .9, abs(cos(a * 3. + f.w + .25))));
          }
        }
        #ifndef LOWQ
        // the ground's texture near the camera: turf, or the woods' floor's grit (user, 24 Nov — Zwift parity)
        diffuseColor.rgb *= surfaceDetail(vGW.xz, sdCh, sdCh == 1 ? 5. : 3., length(vGW - cameraPosition), sdCh == 1 ? .6 : .8);
        #ifndef NOTURF
        if (uPbrOn > .5 && sdCh == 2) {
          // [surfaces] the PBR turf on grass (hex-tiled, 2.5 m): clumps, dry patches, relief, as a ratio to its own mean so the
          // map's greens stay; it fades out by 45 m (the grass cards and the cover's colour carry it beyond)
          // ([lean light, 4 Dec] read only where it shows: past 45 m its weight is 0, and the 7 reads — two hex-tiled
          //  sets of three and the mean — had run on every ground pixel to the horizon; the picture is the same)
          float w = smoothstep(45., 18., length(vGW - cameraPosition));
          if (w > 0.) {
            PbrSample ps = pbrSurface(uPbrA, uPbrN, vGW.xz / 2.5);
            vec3 mean = max(uPbrMean.x >= 0. ? uPbrMean : textureLod(uPbrA, vec2(.5), 12.).rgb, vec3(.01));   // ([pixel reads] the set's mean, read back once)
            diffuseColor.rgb *= mix(vec3(1.), clamp(ps.albedo / mean, .4, 2.), w * .7) * mix(1., ps.ao, w * .8);
            bfPbrW = w * .8; bfPbrR = ps.roughness; bfPbrN = ps.normal;
          }
        }
        #endif
        if (uRkOn > .5) {
          // [fidelity2] the rock set on steep ground near the camera (cut slopes, bluffs, banks), in the face's own plane
          vec3 rn = normalize(cross(dFdx(vGW), dFdy(vGW)));
          float rw = smoothstep(.3, .55, 1. - abs(rn.y)) * smoothstep(60., 25., length(vGW - cameraPosition));
          if (rw > .01) {
            PbrSample rs = pbrSurface(uRkA, uRkN, (abs(rn.x) > abs(rn.z) ? vGW.zy : vGW.xy) / 3.2);
            vec3 rm = max(uRkMean.x >= 0. ? uRkMean : vec3(.3), vec3(.01));
            diffuseColor.rgb *= mix(vec3(1.), clamp(rs.albedo / rm, .4, 2.), rw * .8) * mix(1., rs.ao, rw * .8);
            bfPbrW = max(bfPbrW, rw * .85); bfPbrR = mix(bfPbrR, rs.roughness, rw); bfPbrN = normalize(mix(bfPbrN, rs.normal, rw));
          }
        }
        #else
        if (vTread > 10.) diffuseColor.rgb *= surfaceDetail(vGW.xz, sdCh, sdCh == 1 ? 5. : 3., length(vGW - cameraPosition), sdCh == 1 ? .6 : .8);   // (a hero area's floor: on Low too)
        #endif
        #ifdef NYGRASS
        diffuseColor.rgb *= 1. - .2 * smoothstep(.55, .75, gwN((vGW.xz + uCloudT * vec2(3., 1.2)) * .0025));   // a cloud's shadow drifting over (user, 23 Nov)
        #endif` + (m.defines.SNOW !== undefined ? SNOW_GLSL : '') + (m.defines.VOLC !== undefined ? VOLC_GLSL : '') + (m.defines.MOOR !== undefined ? MOOR_GLSL : '') + (m.defines.SANDS !== undefined ? SANDS_GLSL : '')]);
  };
  m.customProgramCacheKey = () => `pgh-ground-land-28${photo ? '-photo' : ''}${leanFar ? '-lf' : ''}${low ? '-low' : ''}${rural ? '-ny2' : ''}${desert ? '-desert' : ''}${snow ? '-snow' : ''}${volc ? '-volc' : ''}${moor ? '-moor' : ''}${sands ? '-sands' : ''}${opts.relief ? '-desrel' : ''}`;
  return m;
}
