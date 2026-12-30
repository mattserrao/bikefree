# Round 3. (text, energy, gap): gap is the seconds after the line before it; below zero, they cut in.
import script2_r2 as R
A={('early','up'):("Oh, hello! Hello! There's a kick! There is a kick from our rider, and it's early for that, Hugh!",.8,0),
('early','steady'):("Round they come again, and honestly, Hugh, you could set your watch by this.",.45,0),
('early','down'):("Hm. Now, the power's come down a touch there, Hugh. Anything to worry about?",.4,0),
('middle','up'):("Wait, wait, wait, look at this! Look at this! Half an hour in, and the power is going up!",.9,0),
('middle','steady'):("Another lap, another one just like it. It's gone very quiet in here, hasn't it?",.35,0),
('middle','down'):("Oh, that one hurt. That one really hurt, you can see it, the shoulders are starting to rock.",.6,0),
('late','up'):("They're going again! They are going again! Oh my word, Hugh, where has this come from? Look at that speed!",1,0),
('late','steady'):("Under ten minutes, and the pace has not budged! It has not budged! How are they doing this?",.85,0),
('late','down'):("Oh no. Oh no, no, no, it's slipping! The speed is coming down, and there's still time on that clock!",.9,0)}
A2={'up':("Listen to them! Listen to this place! They can see it, Hugh, they can all see it!",1,-.45),
'steady':("You make it sound easy, Hugh!",.55,.1),'down':("Come on! Come on, dig in, dig in!",.9,-.25)}
CHAT={'open':[("Good evening, and welcome to the velodrome! It is loud, it is hot, and there is not a spare seat in the house!",.85,0),None,("Sixty minutes, Hugh. One rider, one bike, and that clock up there. What is going through your head?",.5,.2),None,("Here we go, here we go! Three! Two! One! And they're away!",1,-.1)],
'tunnel':[("Oh, I love this bit. Into the tunnel they go, and it all goes quiet...",.45,0),None,("And bang! Out they come! Listen to that!",1,0)],
'lonely':[("Halfway, Hugh. Halfway. What does it feel like, halfway?",.4,0),None,("So what do you do? Do you count the laps?",.45,.25),None,("Go on, then. What was the song?",.5,.1),None],
'legs':[("So what are we looking for now, Hugh? What tells you somebody's in trouble?",.45,0),None,("And what about these hands?",.45,.2),None],
'last':[("Ten minutes! Ten minutes left on that clock, and they are getting to their feet in here! Every single one of them!",1,0),None,("What about you, Hugh? Could you stand it?",.55,.15),None],
'chase':[("The gap's coming down! Hugh, the gap is coming down!",.9,0),('B',"It is, it is. Four seconds.",.6,-.2),("Three! It was four, now it's three!",1,-.15),('B',"Don't rush it. Don't rush it now.",.55,-.15),("Two! Two seconds! Oh, this place is going absolutely wild!",1,-.3),('B',"One more push. Just one more push!",.8,-.35),("Yes! They've got it! They are ahead of their best! I do not believe what I'm seeing!",1,-.2)]}
FIN={'f1':("One minute! One minute left! I can hardly hear myself think!",1,0),'f3':("Into the tunnel, one last time...",.6,0),'f4':("Here they come! Here they come! Ahead of their best! They're going to do it, Hugh! They are going to do it!",1,0),'f6':("Yes! Yes! That's the hour! That is the hour! They've done it! They have done it!",1,0),'f8':("Oh, look at them. Look at them. Nothing left, not a thing. Hugh, are you crying?",.55,0)}
FINB={'f2':("Empty it! There's nothing to save it for now! Empty it!",.9,0),'f5':("Go on! Go on, go on, go on!",1,-.4),'f7':(R.FIN['f7'][1],.6,0),'f9':(R.FIN['f9'][1],.35,0)}
def lines(): # name, who, text, energy, gap, new recording?
  for (w,d),(t,e,g) in A.items(): yield f'A-{w}-{d}','A',t,e,g,1
  for (d,p),(t,e) in R.B.items(): yield f'B-{d}-{p}','B',t,e,-.15 if d=='up' else .15,0
  for d,(t,e,g) in A2.items(): yield f'A2-{d}','A',t,e,g,1
  for d,(t,e) in R.B2.items(): yield f'B2-{d}','B',t,e,-.1 if d=='up' else .1,0
  for k,L in CHAT.items():
    for i,q in enumerate(L):
      if q is None: _,t,e=R.CHAT[k][1][i]; yield f'{k}-{i}','B',t,e,.15,0
      elif q[0]=='B': yield f'{k}-{i}','B',*q[1:],1
      else: yield f'{k}-{i}','A',*q,1
  for k,(t,e,g) in FIN.items(): yield k,'A',t,e,g,1
  for k,(t,e,g) in FINB.items(): yield k,'B',t,e,g,int(k in('f2','f5'))
if __name__=='__main__': L=[l for l in lines() if l[5]]; print(len(L),sum(len(l[2]) for l in L)/17,'s new')
