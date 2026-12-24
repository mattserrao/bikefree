#!/bin/bash
# [shimanami treatment, 24 Dec 2026] The islands' houses, garden walls and fields stood on the ground the game draws (the relief it adds is not in the baked grid). Run after houses.py; it rewrites houses.json: heights from the running game;
# what would stand on a slope, far under the road or high over it goes.      bash tools/shimanami/seat.sh
cd "$(dirname "$0")/../.."; O=$(mktemp -d)
node tools/showcase/rshoot.mjs shimanami $O/a.jpg:s=23500 --size 320x180 --eval 'post:(async()=>{const J=await(await fetch("/tools/shimanami/houses.json")).json(),h=(x,z)=>w.terrain.landscape.heightAt(x,z),T=w.terrain.heightAt(1,1),r=(a)=>Math.round(a*100)/100,at=(s,l)=>{const p=w.at(s,l);return p};const box=(x,z,yaw,W,D,F)=>{const a=yaw*Math.PI/180,n=[-Math.sin(a),-Math.cos(a)],e=[-n[1],n[0]],o=[];for(const u of[-.5,0,.5])for(const v of[F,0,-.5*D,-D])o.push([v===F?1:0,r(w.terrain.heightAt(x+e[0]*u*W+n[0]*v,z+e[1]*u*W+n[1]*v))]);return o};return {houses:J.houses.map(q=>[box(q[1],q[2],q[3],9,8,4),r(w.at(q[5],0).y)]),walls:J.walls.map(q=>{const a=q[2]*Math.PI/180,e=[Math.cos(a),-Math.sin(a)];return [-1.5,0,1.5].map(u=>r(w.terrain.heightAt(q[0]+e[0]*u,q[1]+e[1]*u)))}),fields:J.fields.map(([s,d])=>[-11,0,11].flatMap(u=>[11,17.5,24].map(l=>{const p=w.at(s+u,d*l);return r(w.terrain.heightAt(p.x,p.z))})))}})()' > $O/log.txt 2>&1
python3 - $O/log.txt <<'P'
import json,re,sys
t=open(sys.argv[1]).read(); H=json.loads(re.search(r'eval (\{.*\})',t).group(1)); p='tools/shimanami/houses.json'; J=json.load(open(p)); out=[]; d=[]
for q,(b,road) in zip(J['houses'],H['houses']):
    g=[h for f,h in b if not f]; f=[h for k,h in b if k]; y=min(max(g),min(g)+.7)
    if max(g)-min(g)>1.5 or y-min(f)>1.0 or not road-1.6<y<road+4.5: continue
    d.append(y-q[4]); q[4]=round(y+.02,2); out.append(q)
K={(round(q[1]),round(q[2])) for q in out}
walls=[]
for q,h in zip(J['walls'],H['walls']):
    if max(h)-min(h)>.45: continue
    near=min(((q[0]-a[1])**2+(q[1]-a[2])**2,a[4]) for a in out)
    if near[0]>150 or abs(near[1]-min(h))>1.0: continue
    q[3]=round(min(h),2); walls.append(q)
F=[f for f,h in zip(J['fields'],H['fields']) if max(h)-min(h)<.8]
print(len(J['houses']),'->',len(out),'houses,',len(J['walls']),'->',len(walls),'walls,',len(J['fields']),'->',len(F),'fields; moved by',round(min(d),2),'to',round(max(d),2)); json.dump({'houses':out,'fields':F,'walls':walls},open(p,'w'),separators=(',',':'))
P
