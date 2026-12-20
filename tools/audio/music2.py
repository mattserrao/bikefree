import sys; from music import *
A=[('D2','D3 F#3 A3 E4'),('F#1','D3 A3 D4 E4'),('G1','G3 B3 D4 F#4'),('G1','B3 D4 A4 B4'),('B1','D3 F#3 A3 D4'),('A1','C#3 E3 A3 B3'),('G1','B3 D4 F#4 A4'),('A1','D3 E3 A3 D4')]
B=[('B1','D3 F#3 A3 C#4'),('G1','D3 G3 B3 D4'),('D2','D3 F#3 A3 D4'),('A1','C#3 E3 A3 C#4'),('B1','D3 F#3 B3 D4'),('G1','D3 G3 B3 D4'),('E1','E3 G3 B3 F#4'),('A1','D3 E3 A3 C#4')]
mA=[('F#5',3),('A5',1),('E5',3),('D5',1),('B4',2),('D5',2),('A4',4),('F#5',2),('B5',1),('A5',1),('E5',3),('D5',1),('D5',2),('B4',2),('E5',4)]
mC=mA[:6]+[('F#5',4),('F#5',2),('B5',1),('D6',1),('C#6',3),('A5',1),('B5',2),('F#5',2),('E5',4)]
mB=[('D4',3),('C#4',1),('B3',4),('A3',2),('D4',2),('E4',4),('F#4',3),('E4',1),('D4',4),('B3',2),('D4',2),('C#4',4)]
oct=lambda m,o:[(nm(n)+o if n else n,d) for n,d in m]
def light_quiet():      # piano and harp only, lots of air
    s=Song(68,96,11)
    for i,(lo,hi) in enumerate(A+B+A):
        b=i*4;h=hi.split(); s.n('piano',lo if nm(lo)>30 else nm(lo)+12,b,4,.32,.9,-.15)
        src='harp' if 8<=i<16 else 'piano'
        for p,q in((1,0),(1.5,1),(2,2),(3,3)) if i%2==0 else ((1,1),(2,2),(2.5,3)): s.n(src,nm(h[q])+(12 if src=='harp' and nm(h[q])<57 else 0),b+p,2.5,.27,.8 if src=='piano' else .7,-.2+.12*q)
    line(s,'piano',0,mA,vel=.46,g=1.05,pan=.12); line(s,'piano',32,oct(mB,12),vel=.42,g=1.,pan=.1); line(s,'piano',64,mC,vel=.48,g=1.05,pan=.12); line(s,'chime',64,[(n,d) if d>1 else (None,d) for n,d in mC],vel=.3,g=.16,pan=-.2)
    return s.mix(3.6,1.15)
def beat(s,i,l,clap=False):
    b=i*4
    for j in range(8): s.hit(SH+('Mid_ShakerDouble_Down_rr*.wav' if j%2==0 else 'Mid_ShakerDouble_Up_rr*.wav'),b+j*.5,(.15 if j%2 else .09)*l,.35,.12,.25)
    for j,h1,g in((0,'1_f',.5),(1.75,'1_mp',.24),(2.5,'1_f',.36),(1,'3_mp',.22),(3,'3_f',.3)): s.hit(CJ+f'Cajon_hit{h1}_rr*.wav',b+j,g*l,-.06,.16)
    if clap: s.hit(CL+'Clap_rr*.wav',b+3,.12,.15,.4)
def light_pulse():      # same tune, gently moving: plucked strings and vibraphone
    s=Song(92,128,12)
    for i,(lo,hi) in enumerate(A+B+A+A):
        b=i*4;h=hi.split();sec=i//8
        for j in range(8):
            q=[0,2,1,3,2,1,3,2][j]; s.n('piano',nm(h[q])+(12 if nm(h[q])<55 else 0),b+j*.5,.9,(.42 if j in(0,3,6) else .27),.62,-.15+.06*q)
            if sec>0 and j in(0,3,6): s.n('vapi',nm(h[[0,2,1][j//3]])+(12 if nm(h[0])<55 else 0),b+j*.5,.5,.5,.45,.35)
        for j,d,v in((0,1.4,.6),(1.5,.9,.4),(3,.9,.45)): s.n('pizz',nm(lo)+(12 if nm(lo)<29 else 0),b+j,d,v,.75 if sec else .5,0)
        if sec>=2 or sec==1:
            for j,x in enumerate(h[:3]): s.n('vla',nm(x)+(12 if nm(x)<50 else 0),b,4.1,.35,.22,.25-.1*j)
        if sec==2 or sec==3 and i<28: beat(s,i,.7)
    line(s,'vibes',0,mA,vel=.55,g=.9,pan=.1); line(s,'cl',32,oct(mB,12),vel=.5,g=.5,pan=-.1); line(s,'vibes',64,mC,vel=.6,g=.95,pan=.1); line(s,'fl',64,mC,vel=.5,g=.38,pan=-.15); line(s,'vibes',96,mA,vel=.5,g=.85,pan=.1)
    return s.mix(2.4,.95)
def light_groove():     # same tune over hand percussion
    s=Song(100,128,13)
    for i,(lo,hi) in enumerate(A+B+A+A):
        b=i*4;h=hi.split();sec=i//8;l=[.7,.85,1,.75][sec]
        for j in range(16):
            acc=j in(0,3,6,10,12)
            if sec in(0,3) and not acc and j%2: continue
            s.n('mar',nm(h[[0,2,1,3,2,1,0,2,3,1,2,0,1,3,2,1][j]])+(12 if nm(h[0])<52 else 0),b+j*.25,.6,(.48 if acc else .25)*(.8+.2*l),.5,-.3,.004)
        for j in(0,1.5,3): s.n('piano',h[[0,2,3][int(j/1.5)]],b+j,1.6,.36,.7,.1)
        for j,d,v in((0,1.4,.7),(1.5,.9,.5),(2.5,1.3,.55)): s.n('pizz',nm(lo)+(12 if nm(lo)<29 else 0),b+j,d,v,.85*l,0)
        if i>=4 and i<30: beat(s,i,l,sec==2)
        if sec in(1,2):
            for j,x in enumerate(h[:3]): s.n('vla',nm(x)+(12 if nm(x)<50 else 0),b,4.1,.4,.27,.25-.1*j)
        if sec==2:
            for x in h[1:3]: s.n('vln',nm(x)+12,b,4.1,.4,.22,-.35)
    line(s,'piano',0,mA,vel=.55,g=1.1,pan=.1); line(s,'vlc',32,mB,vel=.6,g=.95,pan=.2); line(s,'vibes',64,mC,vel=.62,g=.95,pan=.1); line(s,'fl',64,mC,vel=.55,g=.45,pan=-.15); line(s,'piano',96,mA,vel=.5,g=1.,pan=.1)
    s.hit(CY+'susCymb1_cresc_2s.wav',64-2/s.b,.16,.2,.4); return s.mix(2.0,.9)
def coast_road():       # new: 6/8, sunny; a beat here is an eighth note
    s=Song(204,288,14)  # 48 bars of 6
    P=[('G1','G3 B3 D4'),('D2','F#3 A3 D4'),('E2','G3 B3 E4'),('C2','G3 C4 E4')];Q=[P[0],P[1],P[3],('D2','A3 D4 F#4')];R=[('E2','G3 B3 E4'),('B1','F#3 B3 D4'),('C2','G3 C4 E4'),('D2','A3 D4 F#4')]
    form=[P,Q,P,Q,R,R,P,Q,R,P,Q,P]
    for i in range(48):
        sec,k=divmod(i,4);lo,h=form[sec][k];h=h.split();b=i*6;l=[.6,.65,.85,.9,.8,.9,1,1,.8,1,.9,.5][sec]
        for j in range(6): s.n('harp',nm(h[[0,1,2,1,2,1][j]])+(12 if j in(2,4) else 0),b+j,2.2,(.5 if j%3==0 else .33),.62,-.3+.06*j,.01)
        s.n('pizz',lo,b,2.5,.65,.75*l,0); s.n('pizz',nm(lo)+7,b+3,2,.45,.6*l,0)
        if sec>=2 and sec!=11:
            for j in(2,5): s.n('vapi',h[1],b+j,1,.45,.4*l,.35); s.n('vapi',h[2],b+j,1,.45,.35*l,.3)
            for j in range(6): s.hit(SH+('Mid_ShakerDouble_Down_rr*.wav' if j%3==0 else 'Mid_ShakerDouble_Up_rr*.wav'),b+j,(.12 if j%3==0 else .07)*l,.4,.12,.22)
            s.hit(FD+'HDrumL_Hit_v2_rr*.wav',b,.2*l,0,.2); s.hit(FD+'HDrumS_Hit_v2_rr*.wav',b+3,.14*l,.1,.2)
        if sec in(4,5,6,7,8,9,10):
            for j,x in enumerate(h): s.n('vla',x,b,6.1,.4,.24*l,.2-.1*j)
        if sec in(6,7,9): 
            for x in h[1:]: s.n('vln',nm(x)+12,b,6.1,.4,.2*l,-.35)
    t1=[('D5',3),('B4',2),('D5',1),('A4',5),('B4',1),('G4',3),('B4',2),('D5',1),('E5',6),('D5',3),('B4',2),('D5',1),('A4',3),('F#4',3),('G4',3),('A4',2),('B4',1),('A4',6)]
    t2=[('E5',3),('G5',2),('F#5',1),('D5',5),('B4',1),('C5',3),('E5',2),('D5',1),('A4',6),('E5',3),('G5',2),('A5',1),('F#5',5),('D5',1),('E5',3),('D5',2),('B4',1),('D5',6)]
    for b,m,i,g in((48,t1,'fl',.6),(96,t2,'cl',.62),(144,t1,'fl',.6),(144,t1,'vibes',.6),(192,R and t2[:9],'cl',.6),(216,t1,'fl',.6),(216,t1,'vln',.4)): line(s,i,b,m,vel=.58,g=g,pan=.1 if i!='vln' else -.3)
    return s.mix(2.2,.95)
def high_pass():        # new: big and slow, Grand Depart's calmer brother
    s=Song(88,120,15)   # 30 bars
    P=[('D2','F3 A3 D4'),('Bb1','F3 Bb3 D4'),('F2','F3 A3 C4'),('C2','E3 G3 C4')];Q=[('Bb1','F3 Bb3 D4'),('C2','E3 G3 C4'),('D2','F3 A3 D4'),('D2','F3 A3 E4')]
    ch=P+P+Q+P+Q+P+Q+[('Bb1','F3 Bb3 D4'),('C2','E3 G3 C4')]
    for i,(lo,h) in enumerate(ch):
        b=i*4;h=h.split();l=.5 if i<4 or i>=28 else .7 if i<12 else 1 if 16<=i<24 else .85
        for j in range(8): s.n('piano',nm(h[[0,1,2,1,2,1,0,1][j]])+(12 if j in(2,4) else 0),b+j*.5,1.4,.34+.12*(j==0),.62,-.15+.04*j)
        s.n('piano',lo,b,3.9,.42,.8,-.1)
        if i>=4: s.n('cbs',lo,b,3.95,.5,.55*l,.1); s.n('vlc',nm(lo)+12,b,4.05,.45,.36*l,.2)
        if i>=8 and i<28:
            for j,x in enumerate(h): s.n('vla',x,b,4.1,.45,.28*l,.25-.1*j)
        if 16<=i<28:
            for x in h[1:]: s.n('vln',nm(x)+12,b,4.1,.5,.22*l,-.35)
        if 12<=i<28: s.hit(BD+'BDrumNew_hit_v3_rr*.wav',b,.42*l,0,.35); s.hit(FD+'HDrumL_Hit_v2_rr*.wav',b+2.5,.24*l,-.1,.35); s.hit(FD+'HDrumL_Hit_v2_rr*.wav',b+3,.18*l,-.1,.35)
    th=[('A4',3),('D5',1),('Bb4',2),('A4',2),('C5',3),('A4',1),('G4',4)]; t2=[('D5',2),('F5',2),('E5',2),('C5',2),('D5',6),('A4',2)]
    line(s,'vlc',16,oct(th,-12),vel=.6,g=.9,pan=.2); line(s,'piano',32,t2,vel=.5,g=1,pan=.1); line(s,'hn',48,oct(th,-12),vel=.65,g=.6,pan=.1); line(s,'hn',64,oct(t2,-12),vel=.72,g=.72,pan=.1); line(s,'vln',64,t2,vel=.6,g=.6,pan=-.3); line(s,'hn',80,oct(th,-12),vel=.75,g=.75,pan=.1); line(s,'vln',80,th,vel=.6,g=.62,pan=-.3); line(s,'fl',96,t2,vel=.55,g=.5,pan=.1); line(s,'piano',96,t2,vel=.45,g=.8,pan=.1)
    for b,c in((48,'4s'),(64,'4s')): s.hit(CY+f'susCymb1_cresc_{c}.wav',b-4/s.b,.24,-.2,.4)
    return s.mix(3.2,1.05)
if __name__=='__main__':
    for f in (sys.argv[1:] or ['light_quiet','light_pulse','light_groove','coast_road','high_pass']):
        y=globals()[f](); sf.write(f'out/{f}.wav',y,SR); print(f,round(len(y)/SR,2),loud(y))
