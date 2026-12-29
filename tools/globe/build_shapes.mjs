// The menu globe's country shapes (js/globe/globe.js): Natural Earth 1:50m borders (world-atlas 2.0.2, public domain),
// simplified, each region the menu lists cut out as a plate of its own, everything else one piece of land.
//   npm i --no-save world-atlas@2.0.2 earcut@3 topojson-client@3 topojson-simplify@3
//   node tools/globe/build_shapes.mjs [land.json]      → routes/globe/shapes.bin.gz  (land.json: the outlines, for build_relief.py)
// A new region: its countries' ISO numbers in R (keyed as REGION_NAMES in js/app/route-browser.js), a box in B when it has
// far-off islands to leave out. The regions planned so far are in already.
import fs from 'node:fs';
import zlib from 'node:zlib';
import earcut,{flatten} from 'earcut';import {presimplify,simplify} from 'topojson-simplify';import {feature,mesh} from 'topojson-client';
let w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
w=simplify(presimplify(w),0.0012);
const w1=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-110m.json'));
const F=feature(w,w.objects.countries).features.filter(f=>f.id!=='010').concat(feature(w1,w1.objects.countries).features.filter(f=>f.id==='010'));
const R={us:['840'],iceland:['352'],eafrica:['404','646'],brazil:['076'],france:['250'],italy:['380'],spain:['724'],japan:['392'],colombia:['170'],andes:['604','068'],
 nz:['554'],vietnam:['704'],morocco:['504'],patagonia:['152','032'],australia:['036'],norway:['578'],alps:['756','040'],britain:['826'],safrica:['710'],greece:['300'],taiwan:['158'],mannin:['833'],belgium:['056'],romania:['642'],canada:['124'],pakistan:['586'],kyrgyzstan:['417'],srilanka:['144'],emirates:['784'],montenegro:['499'],egypt:['818'],mexico:['484']};
const box={greece:[19,34,30,42.5],france:[-6,41,10,52],spain:[-10,35.5,5,44.5],norway:[4,57,32,72],nz:[165,-48,180,-34],britain:[-9,49,3,61.5],safrica:[15,-36,34,-21],patagonia:[-80,-57,-53,-17],australia:[110,-45,155,-10]};
const of=Object.fromEntries(Object.entries(R).flatMap(([k,l])=>l.map(i=>[i,k])));
const unwrap=r=>{const o=[r[0].slice()];for(let i=1;i<r.length;i++){let x=r[i][0],p=o[i-1][0];while(x-p>180)x-=360;while(x-p<-180)x+=360;o.push([x,r[i][1]])}
 const e=o[o.length-1][0]-o[0][0];if(Math.abs(e)>300)o.push([o[o.length-1][0],-90],[o[0][0],-90],o[0].slice());return o};
const polys={};const put=(k,p)=>(polys[k]??=[]).push(p);
const area=r=>{let a=0;for(let i=0,j=r.length-1;i<r.length;j=i++)a+=(r[j][0]-r[i][0])*(r[j][1]+r[i][1]);return Math.abs(a/2)};
for(const f of F){const k=of[f.id];const P=f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates;
 for(const p of P){if(area(unwrap(p[0]))<(k?0.008:0.02))continue;const c=p[0].reduce((s,q)=>[s[0]+q[0]/p[0].length,s[1]+q[1]/p[0].length],[0,0]);const b=box[k];
  if(k==='spain'&&c[0]<-13&&c[0]>-19&&c[1]<30){put('canaries',p);continue}   // ([new regions] the Canary Islands too)
  if(k==='us'&&c[0]<-154&&c[0]>-161&&c[1]>18&&c[1]<23){put('hawaii',p);continue}   // ([iconic] Hawaii is a region of its own on the menu)
  put(k&&(!b||(c[0]>b[0]&&c[0]<b[2]&&c[1]>b[1]&&c[1]<b[3]))?k:'land',p);}}
for(const k in polys)polys[k]=polys[k].map(p=>{const q=p.map(unwrap);for(const r of q.slice(1)){const d=Math.round((q[0][0][0]-r[0][0])/360)*360;r.forEach(a=>a[0]+=d)}return q});
for(const p of polys.land)if(p[0].some(a=>a[1]<-84)){const x=p[0].map(a=>a[0]);console.log('ant',p[0].length,Math.min(...x),Math.max(...x),area(p[0]))}
const V=[],I=[],meta={};
function tri(poly,maxD,v,idx){const d=flatten(poly);const t=earcut(d.vertices,d.holes,2);const base=v.length/2;for(const x of d.vertices)v.push(x);
 const mid=new Map();const m=(a,b)=>{const k=a<b?a+'_'+b:b+'_'+a;let i=mid.get(k);if(i==null){i=v.length/2;v.push((v[a*2]+v[b*2])/2,(v[a*2+1]+v[b*2+1])/2);mid.set(k,i)}return i};
 const L=(a,b)=>{const la=(v[a*2+1]+v[b*2+1])/2;return Math.hypot((v[a*2]-v[b*2])*Math.max(.15,Math.cos(la*Math.PI/180)),v[a*2+1]-v[b*2+1])};
 const st=[];for(let i=0;i<t.length;i+=3)st.push([t[i]+base,t[i+1]+base,t[i+2]+base]);
 while(st.length){const [a,b,c]=st.pop(),ab=L(a,b),bc=L(b,c),ca=L(c,a),M=Math.max(ab,bc,ca);
  if(M<=maxD){idx.push(a,b,c);continue}
  if(M===ab){const x=m(a,b);st.push([a,x,c],[x,b,c])}else if(M===bc){const x=m(b,c);st.push([a,b,x],[a,x,c])}else{const x=m(c,a);st.push([a,b,x],[x,b,c])}}}
// note: longest-edge bisection splits a shared edge only when it's over maxD, at its midpoint: the same on both sides
for(const [k,ps] of Object.entries(polys)){const v=[],i=[],rings=[];
 for(const p of ps){const s=v.length/2;tri(p,k==='land'?5:2.5,v,i);let o=s;for(const r of p){rings.push(o,r.length);o+=r.length}}
 let lo=[1e9,1e9],hi=[-1e9,-1e9],big=ps.reduce((a,b)=>area(a[0])>area(b[0])?a:b)[0];
 const c=big.reduce((s,q)=>[s[0]+q[0]/big.length,s[1]+q[1]/big.length],[0,0]);
 meta[k]={v0:V.length/2,vn:v.length/2,i0:I.length,in:i.length,rings,c};for(const x of v)V.push(x);for(const x of i)I.push(x)}
const B=mesh(w,w.objects.countries,(a,b)=>a!==b).coordinates;const bl=[];for(const l of B)for(let i=1;i<l.length;i++)if(Math.abs(l[i][0]-l[i-1][0])<90)bl.push(...l[i-1],...l[i]);
const q=a=>Int16Array.from(a,(x,i)=>Math.round(i%2?x/90*32767:x/360*32767));
const buf=Buffer.concat([Buffer.from(q(V).buffer),Buffer.from(q(bl).buffer),Buffer.from(Uint32Array.from(I).buffer)]);
// one file: [u32 the header's length][the header, JSON, padded to 4][points i16×2][borders i16×2][triangles u32×3]
const h=Buffer.from(JSON.stringify({nv:V.length/2,nb:bl.length/2,ni:I.length,parts:meta},(k,x)=>typeof x==='number'&&!Number.isInteger(x)?+x.toFixed(2):x));
const pad=Buffer.alloc((4-h.length%4)%4,32),len=Buffer.alloc(4);len.writeUInt32LE(h.length+pad.length);
fs.writeFileSync('routes/globe/shapes.bin.gz',zlib.gzipSync(Buffer.concat([len,h,pad,buf]),{level:9}));
console.log(V.length/2,bl.length/2,I.length/3,buf.length,Object.keys(meta).join());
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(Object.values(polys).flat()));
