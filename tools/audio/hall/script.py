# A[time][trend]: the caller. B[trend][gap]: the ex-racer. Every pairing has to make sense.
A={
'early':{'up':["Early in the hour, and the power is climbing already!","Oh, that's a bold move this soon! The pace is going up!"],
 'steady':["Settling in nicely now, and that rhythm looks smooth.","Nothing flashy, just lap after lap at the same speed."],
 'down':["The pace has slipped a touch, and it's still early.","Just easing off there. A small dip in the power."]},
'middle':{'up':["Look at this! Right in the middle of the hour, and the power is going up!","Here comes a lift, just when the hall had gone quiet!"],
 'steady':["Deep into the hour now, and the pace has barely moved.","This is the lonely part, and our rider is still right on it."],
 'down':["The power is dropping, and you can see the shoulders start to rock.","This is where the hour bites. The speed is coming down."]},
'late':{'up':["They're going again! With the finish in sight, the pace is going up!","Listen to this place! The power is climbing, and every seat is empty!"],
 'steady':["Holding on! Into the last ten minutes, and still holding on!","The clock is running down, and the pace will not break!"],
 'down':["The legs are going! It's slipping, and the hall can feel it!","It's hurting now! The speed is falling, and there are minutes to go!"]}}
B={
'up':{'ahead':["Already up on the best hour, and stretching it. Keep that smooth, don't force it.","That's time in the bank. Now breathe, and hold it right there."],
 'level':["Dead level with the best hour, so this could be the move that breaks it.","Nothing in it at all. A few more watts, and the line goes green."],
 'behind':["Behind the best hour, but look, the gap is coming down. Bit by bit, no panic.","That's how you close a gap. Not all at once, just a little every lap."]},
'steady':{'ahead':["Ahead of the best hour, and not wasting a thing. That is lovely riding.","Up on the record pace, and the pedals are still turning circles. Perfect."],
 'level':["Level with the best hour. It's a coin toss, and I'd back the rider who stays calm.","You couldn't slide a sheet of paper between this ride and the best one."],
 'behind':["A little behind the best hour. No need to chase, just lift it one or two watts.","It's a small gap. Find a few seconds a lap, and it's gone."]},
'down':{'ahead':["Still ahead of the best hour, so there's no need to panic. Settle, then build it back.","That lead was earned for a moment like this. Shoulders down, find the rhythm."],
 'level':["Level for now, but it won't stay that way. One gear easier, and spin it back up.","Forget the clock for a lap. Just get the legs turning, and the speed will come."],
 'behind':["The best hour is moving away, but this ride isn't over. Win the next lap, only the next lap.","Everyone has this patch. The good ones ride through it, and it does pass."]}}
X={ # set pieces: who, text, lift 0-3
'start1':('A',"Sixty minutes. One rider. And the whole hall is holding its breath.",0),
'start2':('B',"The first five minutes will feel easy. That's the trap.",0),
'start3':('A',"And they're away!",3),
'tun1':('A',"Into the tunnel... and listen to them on the other side!",2),
'mid1':('B',"It's gone quiet. Just the boards, and the breathing. This is where the hour is won.",0),
'ten':('A',"Ten minutes to go!",2),
'fin1':('A',"Sixty seconds! Sixty seconds left on the clock, and nobody in this building is sitting down!",3),
'fin2':('B',"There's nothing left to save now. Everything, on the boards, right now!",2),
'fin3':('A',"Out of the tunnel for the last time! Ahead of the best hour! It's going to happen!",3),
'fin4':('A',"That's the hour! That is the hour! And it's a new best!",3),
'fin5':('B',"I've got goosebumps. What a ride. Now breathe, you've earned it.",0)}
