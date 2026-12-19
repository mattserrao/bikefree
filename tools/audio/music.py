import sys,soundfile as sf,numpy as np
from synth import *
CY=V+I+'Suspended Cymbal 1/';CJ=V+I+'Cajon/';SH=V+I+'Shaker, Small/';BD=V+'Membranophones/Struck Membranophones/Bass Drum 1/';FD=V+'Membranophones/Struck Membranophones/Frame Drum/';TI=V+'Membranophones/Struck Membranophones/Timpani 1/';CL=V+I+'Claps/'
def line(s,ins,start,mel,**k):
    b=start
    for nt,d in mel:
        if nt: s.n(ins,nt,b,d*.97,**k)
        b+=d
def first_light():
    s=Song(74,112,3)     # 28 bars of 4/4
    A=[('D2 A2','D3 F#3 A3 E4'),('F#1 F#2','D3 A3 D4 E4'),('G1 D2','G2 B2 D3 F#3'),('G1 D2','B2 D3 A3 B3'),('B1 F#2','D3 F#3 A3 D4'),('A1 E2','C#3 E3 A3 B3'),('G1 D2','B2 D3 F#3 A3'),('A1 E2','D3 E3 A3 D4')]
    B=[('B1 F#2','D3 F#3 A3 C#4'),('G1 D2','B2 D3 G3 B3'),('F#1 D2','A2 D3 F#3 A3'),('A1 E2','C#3 E3 A3 C#4'),('B1 F#2','D3 F#3 B3 D4'),('G1 D2','B2 D3 G3 B3'),('E1 B1','G2 B2 D3 F#3'),('A1 E2','D3 E3 A3 C#4')]
    E=[A[2],A[1],('E1 B1','G2 B2 D3 G3'),A[7]]
    bars=A+B+A+E
    mA=[('F#5',3),('A5',1),('E5',3),('D5',1),('B4',2),('D5',2),('A4',4),('F#5',2),('B5',1),('A5',1),('E5',3),('D5',1),('D5',2),('B4',2),('E5',4)]
    mC=[('F#5',3),('A5',1),('E5',3),('D5',1),('B4',2),('D5',2),('F#5',4),('F#5',2),('B5',1),('D6',1),('C#6',3),('A5',1),('B5',2),('F#5',2),('E5',4)]
    for i,(lo,hi) in enumerate(bars):
        b=i*4; full=16<=i<24; mid=8<=i<16; quiet=i<4 or i>=24
        l=lo.split(); h=hi.split(); s.n('piano',l[0],b,3.9,.34+.1*full,.95,-.15); s.n('piano',l[1],b+.5,3.4,.26+.08*full,.8,-.1)
        pat=[1.,1.5,2.,2.5,3.,3.5]; seq=[0,1,2,3,2,1]
        for k,(p,q) in enumerate(zip(pat,seq)):
            if quiet and k in(1,5): continue
            s.n('piano',h[q],b+p,1.6,.22+.07*(full or mid)+.03*(k==0),.8,.05+.06*q)
        if mid or full:
            s.n('cbs',l[0] if nm(l[0])>30 else nm(l[0])+12,b,3.9,.4,.42 if mid else .55,.12)
            for j,x in enumerate(h[:3]): s.n('vla',nm(x)+(12 if nm(x)<50 else 0),b,4.1,.3,.22 if mid else .34,.3-.1*j)
        if full:
            for j,x in enumerate(h[1:3]): s.n('vln',nm(x)+12,b,4.1,.3,.24,-.35)
        if i in(8,12,16,20): 
            for j,x in enumerate(h+[nm(q)+12 for q in h]): s.n('harp',x,b-1+j*.125 if i>8 else b+j*.16,3,.4,.42,-.35+.08*j)
        if mid and i%2: s.n('harp',nm(h[3])+12,b+2,2,.35,.4,-.35); s.n('harp',nm(h[2])+12,b+3,2,.3,.4,-.3)
    line(s,'piano',0,mA,vel=.5,g=1.05,pan=.12)
    line(s,'vlc',32,[('D4',3),('C#4',1),('B3',4),('A3',2),('D4',2),('E4',4),('F#4',3),('E4',1),('D4',4),('B3',2),('D4',2),('C#4',4)],vel=.55,g=.85,pan=.2)
    line(s,'piano',48+.0,[(None,2),('A5',1),('B5',1),(None,2),('F#5',2)],vel=.36,g=.8,pan=.2)
    line(s,'vln',64,mC,vel=.55,g=.6,pan=-.28); line(s,'fl',64,mC,vel=.5,g=.34,pan=.18); line(s,'piano',64,mC,vel=.42,g=.7,pan=.1)
    for i in range(16,24,2): s.n('hn',nm(bars[i][1].split()[0]),i*4,7.8,.35,.3,.35)
    line(s,'piano',96,[('B4',2),('D5',2),('A4',4),('G4',2),('B4',2),('A4',4)],vel=.4,g=.95,pan=.12)
    s.hit(CY+'susCymb1_cresc_4s.wav',64-4/s.b,.22,-.2,.4)
    return s.mix(3.2,1.1)
def open_road():
    s=Song(106,144,5)    # 36 bars
    P=[('A1','A3 C#4 E4 B4'),('G#1','G#3 B3 E4 B4'),('F#1','F#3 A3 C#4 E4'),('D1','F#3 A3 D4 E4')]; Q=[P[0],('E1','G#3 B3 E4 F#4'),P[3],('D1','A3 D4 E4 F#4')]
    R=[('F#1','F#3 A3 C#4 E4'),('D1','F#3 A3 D4 E4'),('A1','A3 C#4 E4 B4'),('E1','G#3 B3 E4 F#4')]
    form=[P,P,P,Q,R,R,P,Q,P]
    for i in range(36):
        sec,k=divmod(i,4); bs,h=form[sec][k]; h=h.split(); b=i*4; bd=sec in(4,); lv=[.55,.75,.9,1,.7,.95,1,1,.55][sec]
        for j in range(16):
            q=[0,2,1,3,2,1,0,2,3,1,2,0,1,3,2,1][j]; acc=j%16 in(0,3,6,10,12)
            if not acc and (sec in(0,8) and j%2): continue
            s.n('mar',h[q],b+j*.25,.6,(.5 if acc else .26)*(.8+.25*lv),.66,-.3+.05*q,.004)
        for j,q in((0,3),(1.5,2),(2.5,3),(3.5,1)):
            if sec!=4: s.n('kal',nm(h[q])+12,b+j,1.5,.5*lv+.1,.42,.35,.006)
        if sec>=1:
            for j,d,v in((0,1.4,.75),(1.5,.9,.5),(2.5,1.3,.6)): s.n('pizz',nm(bs)+(12 if nm(bs)<28 else 0)+(7 if j==2.5 and k%2 else 0),b+j,d,v,.82*lv,0)
        if sec>=2 and sec!=8:
            for j in range(8): s.hit(SH+('Mid_ShakerDouble_Down_rr*.wav' if j%2==0 else 'Mid_ShakerDouble_Up_rr*.wav'),b+j*.5,(.2 if j%2 else .13)*lv,.4,.12,.25)
            if not bd:
                for j,h1,g in((0,'1_f',.5),(1.5,'1_mp',.3),(2.5,'1_f',.42),(1,'3_mp',.26),(3,'3_f',.36),(3.75,'3_p',.15)): s.hit(CJ+f'Cajon_hit{h1}_rr*.wav',b+j,g*lv,-.08,.14)
        if sec in(3,5,6,7):
            for j in(1,3): s.hit(CL+'Clap_rr*.wav',b+j,.16,.15,.4)
        if sec>=3 and sec!=8:
            for j,x in enumerate(h[:3]): s.n('vla',x,b,4.05,.35,.26*lv,.25-.15*j)
            s.n('vlc',nm(bs)+12,b,4.05,.35,.3*lv,.1)
        if sec in(6,7): 
            for x in h[1:3]: s.n('vln',nm(x)+12,b,4.05,.4,.27,-.35)
    hook=[('C#5',1.5),('E5',.5),('F#5',1),('E5',1),('B4',2.5),('C#5',.5),('E5',1),('C#5',1.5),('A4',.5),('B4',1),('C#5',1),('A4',4)]
    hk2=[('C#5',1.5),('E5',.5),('F#5',1),('A5',1),('G#5',2.5),('F#5',.5),('E5',1),('F#5',1.5),('E5',.5),('D5',1),('E5',1),('A4',4)]
    br=[('A5',3),('G#5',1),('F#5',4),('E5',3),('C#5',1),('B4',4)]
    for b,m,i,g in((16,hook,'vibes',1),(32,hook,'vibes',1.1),(48,hk2,'vibes',1.1),(64,br,'fl',.62),(80,br,'fl',.6),(96,hook,'vibes',1.1),(112,hk2,'vibes',1.15),(96,hook,'fl',.36),(112,hk2,'fl',.4)): line(s,i,b,m,vel=.62,g=g,pan=.1 if i=='vibes' else -.12)
    for b in(64,96,128): s.hit(CY+'susCymb1_cresc_2s.wav',b-2/s.b,.16,.2,.4)
    return s.mix(1.9,.85)
def grand_depart():
    s=Song(116,160,8)    # 40 bars
    P=[('D2','D3 F3 A3 E4'),('Bb1','D3 F3 Bb3 F4'),('F2','C3 F3 A3 G4'),('C2','C3 E3 G3 E4')]; Q=[('G1','D3 G3 Bb3 F4'),('Bb1','D3 F3 Bb3 F4'),('D2','D3 F3 A3 E4'),('A1','C#3 E3 A3 E4')]; M=[('Bb1','D3 F3 Bb3 F4'),('C2','C3 E3 G3 E4'),('F2','C3 F3 A3 C4'),('F2','C3 F3 A3 G4')]
    form=[P,P,P,P,Q,M,P,P,M,P]; lev=[.45,.55,.7,.8,.65,.9,1,1,.95,.5]
    for i in range(40):
        sec,k=divmod(i,4); bs,h=form[sec][k]; h=h.split(); b=i*4; l=lev[sec]
        if sec!=4:
            for j in range(16):
                acc=j in(0,3,6,8,11,14)
                if sec in(0,9) and not acc: continue
                s.n('cspi',nm(h[0]) if j%4 else nm(h[0])-0,b+j*.25,.3,(.62 if acc else .3)*(.6+.4*l),.62,.25,.004)
                if sec>=2 and sec!=9: s.n('vspi',nm(h[[2,1,2,3,2,1,3,2][j%8]])+12,b+j*.25,.3,(.55 if acc else .28)*(.6+.4*l),.36,-.3,.004)
        for j in range(8): 
            if sec<2 or sec in(4,9): s.n('piano',nm(h[[0,2,1,2,3,2,1,2][j]])+12,b+j*.5,1.2,.36+.1*(j%4==0),.6,-.1+.04*j)
        if sec>=1 and sec!=9: s.n('cbs',bs,b,3.9,.55,.62*l,.1); s.n('vlc',nm(bs)+12,b,4,.5,.4*l,.18)
        if sec>=3 and sec!=9:
            for j,x in enumerate(h[:3]): s.n('vla',x,b,4.05,.5,.3*l,.3-.12*j); 
        if sec>=5 and sec!=9:
            for x in h[1:]: s.n('vln',nm(x)+12,b,4.05,.55,.23*l,-.35)
        if sec>=2 and sec not in(4,9):
            s.hit(BD+'BDrumNew_hit_v[35]_rr*.wav',b,.55*l,0,.3)
            for j,g in((1.5,.26),(3,.36),(3.5,.2)): s.hit(FD+'HDrumL_Hit_v2_rr*.wav',b+j,g*l,-.1,.3)
            if sec>=5:
                for j in range(8): s.hit(FD+'HDrumS_HitMuted_v2_rr*.wav',b+j*.5,(.10+.1*(j%2))*l,.3,.2)
    th=[('D4',1.5),('F4',.5),('A4',2),('Bb4',1.5),('A4',.5),('F4',2),('G4',1.5),('A4',.5),('C5',2),('G4',4)]
    t2=[('D4',1.5),('F4',.5),('A4',2),('D5',1.5),('C5',.5),('Bb4',2),('A4',1.5),('Bb4',.5),('C5',2),('G4',3),('A4',1)]
    qd=[('Bb4',3),('A4',1),('F4',4),('E4',3),('F4',1),('E4',4)]; up=[('F4',2),('Bb4',2),('G4',2),('C5',2),('A4',6),('C5',2)]
    for b,m,i,g,v,o in((32,th,'hn',.62,.5,0),(48,t2,'hn',.7,.6,0),(64,qd,'fl',.5,.6,12),(64,qd,'vlc',.5,.5,0),(80,up,'hn',.7,.6,0),(96,t2,'hn',.75,.75,0),(112,t2,'hn',.75,.8,0),(96,t2,'vln',.55,.7,12),(112,t2,'vln',.6,.8,12),(128,up,'hn',.72,.75,0),(128,up,'vln',.55,.75,12)):
        line(s,i,b,[(nm(n)+o if n else n,d) for n,d in m],vel=v,g=g,pan={'hn':.15,'vln':-.3,'fl':.1,'vlc':.2}[i])
    for b,c,g in((32,'4s',.2),(80,'4s',.26),(96,'4s',.34),(128,'2s',.28)): s.hit(CY+f'susCymb1_cresc_{c}.wav',b-float(c[:-1])/s.b,g,-.2,.4)
    for b in(80,96,112,128): s.hit(CY+'susCymb1_hit_f1.wav',b,.2,-.25,.5,4); 
    return s.mix(2.8,1.)
if __name__=='__main__':
    for f in (sys.argv[1:] or ['first_light','open_road','grand_depart']):
        y=globals()[f](); sf.write(f'out/{f}.wav',y,SR); print(f,len(y)/SR,loud(y),'seam',np.abs(y[0]-y[-1]).max())
