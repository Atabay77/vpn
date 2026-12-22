from lib3d import *
def studio(sky, k=1.0, fire=1.0, RIM=True):
    world([(-1,(.42*fire,.15*fire,.035*fire)),(-.35,(.34*fire,.12*fire,.03*fire)),(-.04,(.06,.045,.04)),(.10,tuple(.10+x*.25 for x in sky)),(1,tuple(.16+x*.55 for x in sky))],.95*k)
    softbox((0,-4.6,7.2),(0,0,.1),15,3.6,(1,.985,.96),6.6*k,soft=.8)      # üst geniş ışık -> hilal parlama
    softbox((-7.5,-4.6,2.6),(0,0,0),2.0,7.0,(1,.97,.92),4.2*k,soft=.85)     # sol şerit
    softbox((7.8,-3.2,1.6),(0,0,0),1.4,7.5,(.86,.93,1),4.4*k,soft=.85)      # sağ şerit
    softbox((0,-3.4,-6.4),(0,0,0),9,3.0,(1,.38,.07),7.5*fire,soft=.9)       # Derweze ateşi alttan
    softbox((0,-15,-1.0),(0,0,0),9,9,(1,.95,.9),.32*k,soft=.95)             # önden zayıf dolgu
    if RIM: softbox((0,-1.2,9.5),(0,0,0),12,3.2,(1,.90,.70),9.0*k,soft=.9)       # üst kenar altını
