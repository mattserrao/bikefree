from lib import *; import json; from script2 import lines
def mic(a,e): # a broadcast microphone close up: body, light compression, no added edge
  x=filt(up(a),75); x=peakeq(x,190,3,.8); x=peakeq(x,420,1,1); x=peakeq(x,3000,.5+1.5*e,.8); x=filt(x,None,11000,1)
  v=np.sqrt(np.convolve(x**2,np.ones(1440)/1440,'same'))+1e-5; g=np.minimum(2.5,(v/v.max()+.03)**-.32); return x*np.convolve(g,np.ones(1440)/1440,'same')
