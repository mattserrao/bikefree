# Round 2. Dana calls the race. Hugh used to ride it. (text, energy 0-1). They talk to each other, not at the rider.
A={('early','up'):("Oh, hello! There's a little kick from our rider, and it's early for that, Hugh!",.6),
('early','steady'):("Round they come again, and honestly, you could set your watch by this.",.4),
('early','down'):("Hm. The power's come down a touch there, Hugh. Anything to worry about?",.35),
('middle','up'):("Wait, wait, look at this! Half an hour in, and the power is going up!",.75),
('middle','steady'):("Another lap, another one just like it. It is quiet in here now, isn't it?",.3),
('middle','down'):("Oh, and that one hurt. You can see it. The shoulders are starting to rock.",.45),
('late','up'):("They're going again! Oh my word, Hugh, where has this come from?",.85),
('late','steady'):("Under ten minutes now, and the pace has not budged! Not one bit!",.7),
('late','down'):("Oh no, it's slipping. The speed is coming down, and there's still time on that clock!",.7)}
B={('up','ahead'):("Well, they're already ahead of their best hour, so this is just greedy. I love it.",.45),
('up','level'):("They're dead level with their best hour, Dana. This is the move. This could be the one that does it.",.5),
('up','behind'):("They're behind their best hour, and they know it. And look, that gap's coming down already.",.5),
('steady','ahead'):("And that's ahead of their best hour, you know. They're not even making a fuss about it.",.35),
('steady','level'):("Do you know what's silly? After all that riding, they're dead level with their best hour. There's nothing in it.",.45),
('steady','behind'):("They're a little bit behind their best. It's not a disaster. Two or three watts, that's all it needs.",.35),
('down','ahead'):("No, no, don't panic. They're still ahead of their best hour. That's what the cushion is for.",.4),
('down','level'):("It's level with their best, for now. So they've got to stop this quickly. Easier gear, get the legs spinning.",.45),
('down','behind'):("Yeah, and they were already behind. So forget the hour. Just win the next lap. That's all I'd be saying.",.45)}
A2={'up':("And the crowd have noticed! Listen to that!",.75),'steady':("You make it sound easy, Hugh.",.35),'down':("Come on. Come on, dig in.",.5)}
B2={'up':("Just don't sprint. Please, don't sprint.",.4),'steady':("Oh, it's horrible. It's absolutely horrible. But it looks lovely.",.45),'down':("It passes. I promise you, it does pass. You've just got to still be pedaling when it does.",.4)}
CHAT={
'open':('Before the start',[('A',"Good evening, and welcome to the velodrome! It is loud, it is warm, and there is not a spare seat in the house.",.6),('B',"And there's one very nervous person down there on the start line.",.35),('A',"Sixty minutes, Hugh. Just you, the bike, and that clock. What's going through your head?",.45),('B',"Honestly? Why did I agree to this?",.4),('A',"Here we go! Three, two, one... and they're away!",.85)]),
'tunnel':('The tunnel',[('A',"I love this bit. Into the tunnel they go, and it all goes quiet.",.45),('B',"It's the only rest you get, you know. Three seconds where nobody's looking at you.",.35),('A',"And then... bang! Out they come!",.8)]),
'lonely':('Minute 30',[('A',"Halfway, Hugh. How does it feel at halfway?",.35),('B',"Lonely. It's a funny thing to say with all these people here, but it's lonely.",.3),('A',"What do you do? Do you count the laps?",.35),('B',"Never count the laps. I used to sing. Very badly, in my head, the same song for an hour.",.4),('A',"Go on, then. What was the song?",.4),('B',"I'm not telling you that on air.",.45)]),
'legs':('Talking tactics',[('A',"So what are we looking for now? What tells you somebody's in trouble?",.4),('B',"Watch the hands. When the hands start moving about, the legs have already gone.",.35),('A',"And what about these hands?",.35),('B',"Still as a statue. That is a good sign. That's a very good sign.",.45)]),
'last':('Ten minutes left',[('A',"Ten minutes! Ten minutes left on the clock, and they are getting to their feet in here!",.8),('B',"This is where you find out, Dana. Everybody's tired. It's about who can stand it.",.5),('A',"Could you stand it, Hugh?",.45),('B',"I'm struggling just watching!",.6)])}
FIN={'f1':('A',"One minute! One minute left, and I can hardly hear myself think!",.85),'f2':('B',"Empty it! There's nothing to save it for now! Empty it!",.8),'f3':('A',"Into the tunnel, one last time...",.55),'f4':('A',"And here they come! Ahead of their best! They're going to do it, Hugh! They're going to do it!",.9),'f5':('B',"Go on! Go on, go on, go on!",.9),'f6':('A',"Yes! That's it! That's the hour! They've done it!",.95),'f7':('B',"Oh, that is wonderful. That is absolutely wonderful.",.6),'f8':('A',"Look at them. Nothing left. Not a thing. Hugh, are you crying?",.45),'f9':('B',"It's dusty in here.",.35)}
def lines():
  for (w,d),(t,e) in A.items(): yield f'A-{w}-{d}','A',t,e
  for (d,g),(t,e) in B.items(): yield f'B-{d}-{g}','B',t,e
  for d,(t,e) in A2.items(): yield f'A2-{d}','A',t,e
  for d,(t,e) in B2.items(): yield f'B2-{d}','B',t,e
  for k,(r,t,e) in FIN.items(): yield k,r,t,e
  for k,(_,L) in CHAT.items():
    for i,(r,t,e) in enumerate(L): yield f'{k}-{i}',r,t,e
if __name__=='__main__': L=list(lines()); print(len(L),sum(len(t) for _,_,t,_ in L)/15,'s')
