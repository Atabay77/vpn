# küçük yuvarlak düğme: altın bilezik + mine (ikon HTML'de çizilir)
import sys,time; sys.path.insert(0,sys.path[0]); from studio import *
name,res,smp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); t=time.time()
C={'n':dict(a=(.10,.22,.72),b=(.016,.045,.30),c=(.004,.010,.085),sky=(.10,.18,.5)),
   'd':dict(a=(.04,.50,.46),b=(.005,.18,.17),c=(.001,.05,.055),sky=(.4,.62,1.0)),
   's':dict(a=(.72,.13,.025),b=(.28,.022,.006),c=(.06,.005,.003),sky=(.6,.45,.55)),
   'on':dict(a=(.10,.80,.36),b=(.008,.30,.11),c=(.001,.075,.03),sky=(.16,.3,.45))}[name]
reset(res,smp); cam(lens=36*15/2.2,dist=15.0); studio(C['sky'])
G=gold(rough=.13,color=(1.0,.70,.32)); G2=gold('gold2',rough=.24,color=(1.0,.68,.30)); R=.86
lathe(round_profile([(R-.02,.12),(R-.02,-.05,.012),(R+.014,-.085,.014),(R+.036,-.085,.012),(R+.044,-.045,.01),(R+.072,-.045,.01),(R+.082,-.105,.02),(R+.118,-.105,.03),(R+.165,-.02,.04),(R+.165,.10,.02),(R+.02,.16)],.012,6),480,G)
m,b,n,l=principled('mine',Metallic=.0,Roughness=.18,Coat_Weight=1.0,Coat_Roughness=.03)
r,a=radial(n,l); sc=n.new('ShaderNodeMath'); sc.operation='DIVIDE'; sc.inputs[1].default_value=R; l.new(r,sc.inputs[0])
l.new(ramp(n,l,sc.outputs[0],[(0,C['a']),(1,C['c']),(.62,C['b'])]),b.inputs['Base Color'])
f=dome_y(R-.02,.16); rr=R-.02
lathe([(0,f(0))]+[(rr*math.sin(k/60*math.pi/2),f(rr*math.sin(k/60*math.pi/2))) for k in range(1,61)],240,m)
render(f'../r/mini_btn_{name}_{res}.png'); print('OK mini',name,round(time.time()-t,1))
