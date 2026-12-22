import sys,time; sys.path.insert(0,sys.path[0]); from studio import *
name,res,smp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); t=time.time()
C={'n':dict(a=(.16,.36,1.0),b=(.018,.055,.42),c=(.004,.010,.10),sky=(.10,.18,.5)),
   'd':dict(a=(.06,.72,.62),b=(.005,.21,.19),c=(.001,.05,.055),sky=(.4,.62,1.0)),
   's':dict(a=(1.0,.20,.035),b=(.40,.030,.007),c=(.075,.006,.003),sky=(.6,.45,.55)),
   'on':dict(a=(.12,.95,.42),b=(.008,.33,.12),c=(.001,.075,.03),sky=(.16,.3,.45))}[name]
reset(res,smp); cam(lens=36*15/2.2,dist=15.0); studio(C['sky'])
G=gold(rough=.12,color=(1.0,.70,.32)); G2=gold('gold2',rough=.24,color=(1.0,.68,.30))
R=.84
lathe(round_profile([(R-.02,.12),(R-.02,-.06,.012),(R+.012,-.085,.012),(R+.03,-.085,.01),(R+.034,-.055,.008),(R+.074,-.055,.008),(R+.080,-.115,.02),(R+.120,-.115,.03),(R+.165,-.02,.04),(R+.165,.10,.02),(R+.02,.16)],.012,6),720,G)
NB=108
bm=sphere(.0225,seg=24,mat=G2); bm.location=((R+.054),-.062,0)
for i in range(1,NB):
    o=bpy.data.objects.new('b',bm.data); a=2*math.pi*i/NB; o.location=((R+.054)*math.cos(a),-.062,(R+.054)*math.sin(a)); coll(o)
m,b,n,l=principled('dial',Metallic=1.0,Anisotropic=.8)
r,a=radial(n,l); sc=n.new('ShaderNodeMath'); sc.operation='DIVIDE'; sc.inputs[1].default_value=R; l.new(r,sc.inputs[0])
l.new(ramp(n,l,sc.outputs[0],[(0,C['a']),(1,C['c']),(.66,C['b'])]),b.inputs['Base Color'])
tg=n.new('ShaderNodeTangent'); tg.direction_type='RADIAL'; tg.axis='Y'; l.new(tg.outputs[0],b.inputs['Tangent'])
am=n.new('ShaderNodeMath'); am.operation='MULTIPLY'; am.inputs[1].default_value=30; l.new(a,am.inputs[0]); ns=n.new('ShaderNodeTexNoise'); ns.noise_dimensions='1D'; ns.inputs['Scale'].default_value=3; ns.inputs['Detail'].default_value=6; l.new(am.outputs[0],ns.inputs['W'])
rm=n.new('ShaderNodeMapRange'); rm.inputs['To Min'].default_value=.20; rm.inputs['To Max'].default_value=.44; l.new(ns.outputs[0],rm.inputs['Value']); l.new(rm.outputs[0],b.inputs['Roughness'])
bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.01; l.new(ns.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
em=n.new('ShaderNodeMapRange'); em.interpolation_type='SMOOTHSTEP'; em.inputs['From Min'].default_value=.95; em.inputs['From Max'].default_value=0; em.inputs['To Max'].default_value=.42 if name=='on' else .10; l.new(sc.outputs[0],em.inputs['Value']); l.new(em.outputs[0],b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value=(*C['a'],1)
lathe([(0,.05)]+[(R*k/40,.05+.07*(k/40)**3) for k in range(1,41)],360,m)
iv=gold('icon',rough=.20,color=(1,.92,.76)); bi=iv.node_tree.nodes['Principled BSDF']
bi.inputs['Emission Color'].default_value=(.75,1,.82,1) if name=='on' else (1,.90,.70,1); bi.inputs['Emission Strength'].default_value=1.0 if name=='on' else .32
curve(power_pts(.285,35,96,.395,.09),.036,iv,res=8,y=.0)
f=dome_y(R-.02,.25); rr=R-.02
_NG=1

render(f'../r/dialA_{name}_{res}.png'); print('OK',name,round(time.time()-t,1))
