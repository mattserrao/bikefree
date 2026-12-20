"""Round four: five variations on Good Legs (music3.py), each changing one thing."""
from music3 import *
P=[('D2','F#3 A3 D4'),('D2','G3 B3 D4'),('B1','F#3 B3 D4'),('G1','G3 B3 E4')]
T1=([('A4',3),('B4',1),('D5',4),('F#5',3),('E5',1),('D5',4)],[('A4',3),('B4',1),('D5',4),('E5',2),('F#5',2),('D5',4)])
T2=([('D5',1.5),('E5',.5),('F#5',2),('G5',2),('F#5',2),('D5',3),('E5',1),('B4',4)],[('D5',1.5),('E5',.5),('F#5',2),('G5',2),('B5',2),('F#5',3),('D5',1),('E5',4)])
def legs(bpm=112,ib=6,tune=T1,lead=(('piano',.46,.85,.1),('chime',.3,.12,-.15)),drum=1.,bass=1.,shk=1.,big=0,harp=.42,pl=.62,counter=False,seed=23,lufs=-20):
    def pluck(s,b,h,l,full):
        h=h.split()
        for j in range(8):
            if not full and j%2: continue
            q=[0,2,1,2,0,2,1,2][j]; s.n('vapi',nm(h[q])+12,b+j*.5,.5,(.55 if j%4==0 else .38)*l,pl,.3-.2*q,.004)
            if j in(0,3,6): s.n('harp',nm(h[q])+12,b+j*.5,1.5,.38*l,harp,-.3,.005)
    def intro(s):
        for i in range(ib):
            lo,h=P[([0,1,0,1,2,3] if ib==6 else [0,0,1,0,1,2,3])[i]]; pluck(s,i*4,h,.75+.05*i,i>=2)
            for j in(0,2): s.hit(BD+'BDrumNew_hit_v3_rr*.wav',i*4+j,(.14+.03*i)*(1 if j==0 else .7)*drum,0,.2)
            if i>=ib-2: s.n('pizz',low(lo),i*4,3,.5,.65*bass,0); pads(s,i*4,h.split(),.6); shake(s,i*4,.5*shk)
        swell(s,ib*4,.1+.08*big)
        if big:
            for j in range(8): s.hit(FD+'HDrumL_Hit_v2_rr*.wav',ib*4-4+j*.5,.05+.025*j,0,.3)
    def body(s):
        for i in range(32):
            lo,h=P[i%4];b=i*4;sec=i//8;l=[.9 if not big else 1,1,.82,1][sec]; pluck(s,b,h,l,True)
            for j in range(4): s.hit(BD+'BDrumNew_hit_v3_rr*.wav',b+j,(.3 if j%2==0 else .2)*l*drum,0,.15)
            for j in range(8): s.n('pizz',low(lo),b+j*.5,.45,(.55 if j%4==0 else .36),.5*l*bass,0,.004)
            shake(s,b,.9*l*shk); pads(s,b,h.split(),.85*l*(1+.25*big),hi=sec in(1,3) or big and sec==0)
            if shk and (sec in(1,3) or big and sec==0): clap(s,b,.7+.4*big)
            if sec in(1,3) or big and sec==0: s.n('hn',h.split()[0],b,4,.35+.12*big,.22+.16*big,.15)
            if big and i in(0,8,24): s.hit(CY+'susCymb1_hit_mp1.wav',b,.14,-.2,.4,3)
            if counter and sec>0: s.n('vlc',['D4','B3','F#3','G3'][i%4],b,4,.5,.6,.15)
        if tune:
            for b,m in((0,tune[0]),(16,tune[1]),(32,tune[0]),(48,tune[1]),(96,tune[0]),(112,tune[1])):
                for ins,v,g,p in lead: line(s,ins,b,m,vel=v,g=g,pan=p)
    return render(bpm,ib,32,intro,body,2.0,.9,lufs,seed)
V={'legs_quick':dict(bpm=122,ib=7,lead=(('vibes',.5,.6,.1),('piano',.4,.6,0)),seed=31),
 'legs_soft':dict(drum=.3,bass=.75,shk=0,harp=.8,pl=.5,lead=(('vibes',.42,.6,.1),),seed=32,lufs=-21),
 'legs_lift':dict(big=1,seed=33),
 'legs_tune':dict(bpm=114,tune=T2,seed=34),
 'legs_bare':dict(tune=None,counter=True,seed=35)}
if __name__=='__main__':
    J={}
    for f,k in V.items():
        y,i=legs(**k); sf.write(f'out/{f}.wav',y,SR); J[f]=i; s,e=int(round(i['start']*SR)),int(round(i['end']*SR)); m=y.mean(1); X=np.abs(np.fft.rfft(m))**2;fr=np.fft.rfftfreq(len(m),1/SR);T=X.sum()
        print(f,{a:round(b,1) for a,b in i.items()},loud(y),'loop',round(float(np.abs(y[s:s+SR]-y[e:e+SR]).max()),4),'4s',[round(20*np.log10(np.sqrt((m[t*SR:(t+4)*SR]**2).mean()))) for t in range(0,72,4)],'bands',[round(10*np.log10(X[(fr>=p)&(fr<q)].sum()/T)) for p,q in((30,80),(80,200),(200,500),(500,1200),(1200,3000),(3000,7000))])
    json.dump(J,open('out/m4.json','w'))
