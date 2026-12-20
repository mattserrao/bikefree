import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from cues import *
from music import FD
def ch(s,names,b,d,v=.65,hn=.5,st=.42,o=12):
    for x in names: s.n('hn',x,b,d,v,hn,.1,.003); s.n('vln',nm(x)+o,b,d,v,st,-.3,.003); s.n('vla',x,b,d,v,st,.3,.003)
def gliss(s,b,a='D4 E4 F#4 A4 B4 D5 E5 F#5 A5 B5 D6',st=.09,g=.5):
    for j,x in enumerate(a.split()): s.n('harp',x,b+j*st,3,.55,g,-.5+.1*j,.002)
def ach_small(s): s.n('vibes','A4',0,1.5,.55,.8,-.1,0); s.n('vibes','D5',.3,2.5,.65,1,.1,0); s.n('glock','A5',.3,2,.4,.22,.2,0)
def ach_big(s):
    for i,x in enumerate('D4 F#4 A4 D5'.split()): s.n('vibes',x,i*.33,3,.6,.8,-.2+.1*i,.002)
    ch(s,['G3','B3','D4'],1.33,1.3,.55,.4,.35); ch(s,['A3','D4','F#4'],2.67,4,.7,.5,.45); s.n('cbs','G1',1.33,1.3,.6,.8); s.n('cbs','D2',2.67,4,.65,.9); gliss(s,2.4); s.n('glock','D6',2.67,3,.5,.35,.15,0); s.hit(CY+'susCymb1_hit_mp1.wav',2.67,.2,0,.4,4)
def kit(s):
    for i,x in enumerate('D5 F#5 A5 D5 F#5 A5 D6'.split()): s.n('mar',x,i*.2,.5,.45+.06*i,.9,-.3+.1*i,0)
    for x in('D5','A5'): s.n('chime',x,1.2,4,.55,.5,0,0)
    s.n('glock','F#6',1.2,3,.5,.3,.2,0); s.n('kal','D5',1.2,2,.6,.5,0,0)
def seg_done(s): s.n('vibes','E5',0,1.5,.5,.9,.1,0); s.n('vibes','D5',.33,1.5,.5,.9,0,0); s.n('vibes','A4',.67,2.5,.5,.9,-.1,0)
def kom(s):
    for b,x in((0,'A4'),(.33,'A4'),(.67,'D5'),(1.33,'F#5')): s.n('tpt',x,b,.3 if b<.6 else .6 if b<1 else 3,.6,.55,.05,.002)
    ch(s,['F#3','A3','D4'],.67,.6,.65,.5,.3); ch(s,['A3','D4','F#4'],1.33,3,.75,.55,.45); s.n('cbs','D2',1.33,3,.7,1); gliss(s,1.1); s.hit(BD+'BDrumNew_hit_v5_rr1*.wav',1.33,.5,0,.3); s.hit(CY+'susCymb1_hit_f1.wav',1.33,.2,0,.4,4)
def attack(s):
    for i in range(12):
        a=i in(0,3,6,8,10); s.n('cspi','D3',i*.25,.3,.8 if a else .45,.9,.2,.002); s.n('cspi','D2',i*.25,.3,.7 if a else .4,.7,-.1,.002)
        if a: s.hit(FD+'HDrumL_Hit_v3_rr*.wav',i*.25,.42,0,.25)
    for x in('D4','F4','A4'): s.n('hn',x,1.5,.4,.75,.6,.1,.002); s.n('hn',x,2.5,1.4,.85,.7,.1,.002)
def lastkm(s):
    for b in(0,2): s.n('chime','D5',b,4,.7,1,0,0); s.n('chime','A5',b,4,.5,.5,.1,0)
    for i,b in enumerate((0,.5,1,1.5,2,2.25,2.5,2.75,3,3.25,3.5,3.75)): s.hit(FD+'HDrumL_Hit_v2_rr*.wav',b,.2+.025*i,0,.3)
    s.hit(BD+'BDrumNew_hit_v5_rr1*.wav',4,.6,0,.35); s.n('hn','D4',2,2,.5,.5,.1); s.n('hn','A4',4,2.5,.7,.6,.1); s.n('hn','D4',4,2.5,.7,.5,.1)
def fan(s,b,o=0,v=.7):
    for d,x,l in((0,'D4',.3),(.33,'D4',.3),(.67,'D4',.3),(1,'A4',.95),(2,'F#4',.6),(2.67,'A4',.3),(3,'D5',3)): s.n('tpt',nm(x)+o,b+d,l,v,.62,.05,.002)
def win(s):
    fan(s,0); ch(s,['F#3','A3','D4'],1,1,.7); ch(s,['G3','B3','D4'],2,.9,.7); ch(s,['A3','D4','F#4'],3,5,.8,.6,.5)
    for b,x,d in((1,'D2',1),(2,'G1',.9),(3,'D2',5)): s.n('cbs',x,b,d,.75,1)
    for b in(1,2,3): s.hit(BD+'BDrumNew_hit_v5_rr*.wav',b,.5,0,.3)
    s.hit(CY+'susCymb1_hit_f1.wav',3,.28,0,.4,4); gliss(s,3,g=.6)
def jersey(s):
    gliss(s,0,'A3 B3 D4 E4 F#4 A4 B4 D5 E5 F#5 A5 B5 D6',.1,.6); ch(s,['G3','B3','D4'],0,1.4,.5,.3,.4); ch(s,['A3','D4','F#4'],1.4,4,.7,.5,.5); s.n('cbs','G1',0,1.4,.5,.8); s.n('cbs','D2',1.4,4,.65,.9); s.n('tpt','A4',1.4,3.5,.5,.4,.05); s.n('glock','F#6',1.4,3,.5,.3,.2,0); s.hit(CY+'susCymb1_hit_mp1.wav',1.4,.2,0,.4,4)
def pod(s):     # 16 s under the podium scene
    C=[('D2','F#3 A3 D4'),('G1','G3 B3 D4'),('B1','F#3 B3 D4'),('A1','E3 A3 C#4'),('G1','G3 B3 D4'),('D2','F#3 A3 D4'),('E2','G3 B3 E4'),('A1','E3 A3 C#4')]
    for i,(lo,h) in enumerate(C+[C[0]]):
        b=i*4*.9; d=3.6 if i<8 else 6; h=h.split(); ch(s,h,b,d,.6,.36,.36); s.n('cbs',lo,b,d,.65,.85); s.hit(BD+'BDrumNew_hit_v3_rr*.wav',b,.42,0,.3)
        if i<8:
            for j in range(8): s.n('vspi',nm(h[j%3])+12,b+j*.45,.3,.5 if j%2==0 else .32,.35,-.3,.003); s.hit(FD+'HDrumS_HitMuted_v2_rr*.wav',b+j*.45,.12+.06*(j%4==0),.2,.2)
    b=0
    for x,d in(('A4',2),('D5',1),('E5',1),('D5',3),('B4',1),('F#5',2),('D5',2),('C#5',4),('B4',2),('D5',1),('E5',1),('F#5',3),('A4',1),('G5',2),('F#5',1),('D5',1),('E5',4),('D5',5)): s.n('tpt',x,b*.9,d*.88,.62,.5,.05,.004); s.n('fl',nm(x)+12,b*.9,d*.88,.5,.25,.2,.004); b+=d
    s.hit(CY+'susCymb1_hit_f1.wav',0,.2,0,.4,4); s.hit(CY+'susCymb1_hit_f1.wav',28.8,.28,0,.4,4); gliss(s,28.6,g=.6)
def tour(s):
    P=[(0,'Bb1',['F3','Bb3','D4'],1.9),(2,'C2',['G3','C4','E4'],1.9),(4,'D2',['F#3','A3','D4'],1.9),(6,'Bb1',['F3','Bb3','D4'],1.4),(7.5,'C2',['G3','C4','E4'],1.4),(9,'D2',['A3','D4','F#4'],6)]
    for b,lo,h,d in P: ch(s,h,b,d,.8,.6,.5); s.n('cbs',lo,b,d,.8,1.05); s.n('vlc',nm(lo)+12,b,d,.7,.6,.2); s.hit(BD+'BDrumNew_hit_v5_rr*.wav',b,.55,0,.3); s.hit(CY+'susCymb1_hit_f1.wav',b,.14 if b<9 else .32,0,.4,4)
    for b,x,d in((0,'D5',1.4),(1.5,'F5',.4),(2,'E5',1.4),(3.5,'C5',.4),(4,'D5',1),(5,'A4',.9),(6,'F5',1.4),(7.5,'G5',1.4),(9,'A5',5)): s.n('tpt',x,b,d,.75,.62,.05,.003); s.n('vln',x,b,d,.7,.5,-.3,.003)
    for i in range(36): s.n('cspi',['Bb2','C3','D3','Bb2','C3'][min(4,0 if i<8 else 1 if i<16 else 2 if i<24 else 3 if i<30 else 4)],i*.25,.3,.6 if i%4==0 else .4,.55,.2,.003)
    gliss(s,8.8,g=.7)
def work_up(s): s.n('chime','D5',0,1.5,.6,1,0,0); s.n('chime','A5',.4,2.5,.7,1,0,0); s.n('mar','D5',0,.4,.6,.6,0,0); s.n('mar','A5',.4,.4,.7,.6,0,0)
def work_down(s): s.n('chime','A5',0,1.5,.6,1,0,0); s.n('chime','D5',.4,2.5,.55,1,0,0); s.n('mar','A5',0,.4,.5,.5,0,0); s.n('mar','D5',.4,.4,.45,.5,0,0)
def work_done(s):
    for i,x in enumerate('D4 A4 D5 F#5'.split()): s.n('mar',x,i*.3,.8,.65,1,-.2+.1*i,0); s.n('vibes',x,i*.3,4,.55,.7,-.2+.1*i,0)
    for x in('D3','A3'): s.n('piano',x,.9,4,.5,.8,-.1,0)
    s.n('chime','A5',1.2,4,.55,.6,.1,0); 
    for x in('F#4','A4'): s.n('vla',x,.9,3,.45,.35,.2)
M={'ach_small':(ach_small,.45,10),'ach_big':(ach_big,.65,14),'kit':(kit,.5,10),'seg_done':(seg_done,.45,10),'kom':(kom,.68,12),'attack':(attack,.65,12),'lastkm':(lastkm,.62,16),'win':(win,.75,18),'podium':(pod,.65,44),'jersey':(jersey,.62,14),'tour_win':(tour,.78,26),'work_up':(work_up,.5,10),'work_down':(work_down,.45,10),'work_done':(work_done,.55,10)}
if __name__=='__main__':
    for k,(f,p,n) in M.items(): y=c(n,f,peak=p); sf.write(f'out/cue_{k}.wav',y,SR); print(k,round(len(y)/SR,2),loud(y)[0] if len(y)>SR else '')
