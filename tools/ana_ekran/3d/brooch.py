import sys,time; sys.path.insert(0,sys.path[0]); from studio import *
name,res,smp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); t=time.time(); ON=name=='on'
reset(res,smp,exposure=.28); cam(lens=36*15/3.06,dist=15.0); studio((.30,.32,.44),RIM=False)
G=gold(rough=.13,color=(1.0,.71,.34)); GB=gold('goldb',rough=.22,color=(1.0,.72,.34),bump=.12,scale=40); GW=gold('goldw',rough=.16,color=(1.0,.76,.40))
Y0=.10
# taban + kenar
lathe(round_profile([(1.02,.05),(1.05,-.015,.01),(1.085,-.015,.01),(1.10,.02,.01),(1.335,.02,.01),(1.35,-.03,.012),(1.385,-.03,.012),(1.40,.02,.01),(1.455,.03,.02),(1.455,.10,.02),(1.30,.16)],.012,5),720,G)
lathe([(1.095,.012),(1.34,.012)],360,GB)
# dış granül
def beads(R,r,N,y,mat,off=0):
    b0=sphere(r,seg=20,mat=mat)
    for i in range(N):
        a=2*math.pi*(i+off)/N; p=(R*math.cos(a),y,R*math.sin(a))
        if i==0: b0.location=p
        else: o=bpy.data.objects.new('b',b0.data); o.location=p; coll(o)
beads(1.462,.040,84,.045,G); beads(1.367,.0165,150,-.035,GW)
# 24 akik
def stone(nm,col,glow,k):
    m,b,n,l=principled(nm,Base_Color=col,Roughness=.06,IOR=1.54,Transmission_Weight=.35,Coat_Weight=1.0,Coat_Roughness=.0,Subsurface_Weight=.0)
    if k: b.inputs['Emission Color'].default_value=(*glow,1); b.inputs['Emission Strength'].default_value=k
    return m,b,n,l
st,bs,ns_,ls_=stone('akik',(.62,.030,.006) if not ON else (.80,.05,.008),(1,.20,.02),0)
if ON:
    gg=ns_.new('ShaderNodeNewGeometry'); sz=ns_.new('ShaderNodeSeparateXYZ'); ls_.new(gg.outputs['Normal'],sz.inputs[0]); mr0=ns_.new('ShaderNodeMapRange'); mr0.interpolation_type='SMOOTHSTEP'; mr0.inputs['From Min'].default_value=.85; mr0.inputs['From Max'].default_value=-.75; ls_.new(sz.outputs['Z'],mr0.inputs['Value'])
    ls_.new(ramp(ns_,ls_,mr0.outputs[0],[(0,(1,.075,.0)),(1,(1,.60,.06)),(.5,(1,.24,.006))]),bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=1.0; bs.inputs['Coat Weight'].default_value=.25; bs.inputs['Coat Roughness'].default_value=.12; bs.inputs['Transmission Weight'].default_value=0; bs.inputs['Specular IOR Level'].default_value=.25; bs.inputs['Roughness'].default_value=.3
s0=None; be=None; N=24; RS=1.2175
for i in range(N):
    a=math.pi/2+2*math.pi*i/N; p=(RS*math.cos(a),.015,RS*math.sin(a)); rot=(0,-(a-math.pi/2),0)
    if i==0:
        s0=sphere(1,seg=48,mat=st,scale=(.094,.075,.106)); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        be=curve([[(.104*math.cos(q),0,.117*math.sin(q)) for q in [2*math.pi*k/48 for k in range(48)]]],.0135,G,cyclic=True,res=5)
        s0.location=p; s0.rotation_euler=rot; be.location=(p[0],-.004,p[2]); be.rotation_euler=rot
    else:
        for o0,y in((s0,p[1]),(be,-.004)):
            o=bpy.data.objects.new('s',o0.data); o.location=(p[0],y,p[2]); o.rotation_euler=rot; coll(o)
# aradaki küçük altın noktalar
for R2 in(1.115,1.32): beads(R2,.0125,24,.0,GW,off=.5)
# telkâri kuşak: koyu mine zemin + goçak
dk,_,_,_=principled('mine',Base_Color=(.010,.022,.020),Roughness=.22,Coat_Weight=1.0,Coat_Roughness=.03)
lathe([(.60,.045),(1.03,.045)],360,dk)
def cr(P,n=10):
    P=[P[0]]+P+[P[-1]]; o=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t0=k/n; a,b,c,d=P[i-1],P[i],P[i+1],P[i+2]
            o.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*t0+(2*a[j]-5*b[j]+4*c[j]-d[j])*t0*t0+(-a[j]+3*b[j]-3*c[j]+d[j])*t0**3) for j in(0,1)))
    return o+[P[-2]]
M=[[(0,-.02),(0,.30),(0,.62)],
   [(0,.60),(.05,.84),(.20,.97),(.34,.84),(.35,.64),(.245,.54),(.165,.63),(.20,.745)],
   [(0,.30),(.09,.40),(.235,.36),(.33,.20),(.28,.07),(.18,.10),(.185,.205)],
   [(.5,-.02),(.5,.16),(.452,.30),(.5,.44),(.548,.30),(.5,.16)],
   [(.5,.60),(.455,.76),(.5,.94),(.545,.76),(.5,.60)]]
r0,r1=.655,1.005; REP=12; W=[]; W2=[]
for i in range(REP):
    th=math.pi/2+2*math.pi*i/REP
    def P(u,v): a=th+u*2*math.pi/REP*.98; r=r0+(r1-r0)*v; return (r*math.cos(a),0,r*math.sin(a))
    for k,s in enumerate(M):
        c=cr(s); 
        for sg in((1,) if k in(0,3,4) else (1,-1)): (W if k<3 else W2).append([P(sg*u,v) for u,v in c])
curve(W,.0145,GW,res=4,y=.028); curve(W2,.0105,GW,res=4,y=.030)
for i in range(REP):
    th=math.pi/2+2*math.pi*i/REP; r=r0+(r1-r0)*.90; sphere(.021,loc=(r*math.cos(th),.02,r*math.sin(th)),seg=24,mat=GW)
# orta yuva + dişler
R=.60
lathe(round_profile([(R-.03,.10),(R-.03,-.03,.01),(R-.004,-.075,.012),(R+.018,-.075,.012),(R+.030,-.03,.01),(R+.058,-.03,.01),(R+.066,.05)],.01,5),720,G)
beads(R+.044,.0165,72,-.038,GW)
# orta taş
C=(.50,.022,.004) if not ON else (.010,.42,.14); GL=(.92,.085,.010) if not ON else (.08,1,.36)
m,b,n,l=stone('orta',C,GL,1); b.inputs['Transmission Weight'].default_value=0; r,a=radial(n,l); q=n.new('ShaderNodeMath'); q.operation='DIVIDE'; q.inputs[1].default_value=R; l.new(r,q.inputs[0])
l.new(ramp(n,l,q.outputs[0],[(0,tuple(min(1,x*1.5+.01) for x in C)),(1,tuple(x*.16 for x in C)),(.7,tuple(x*.62 for x in C))]),b.inputs['Base Color'])
geo=n.new('ShaderNodeNewGeometry'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'],sp.inputs[0]); mz=n.new('ShaderNodeMapRange'); mz.interpolation_type='SMOOTHSTEP'; mz.inputs['From Min'].default_value=.35; mz.inputs['From Max'].default_value=-.55; mz.inputs['To Min'].default_value=.10 if not ON else .45; mz.inputs['To Max'].default_value=.50 if not ON else 1.0; l.new(sp.outputs['Z'],mz.inputs['Value'])
fr=n.new('ShaderNodeMapRange'); fr.interpolation_type='SMOOTHSTEP'; fr.inputs['From Min'].default_value=1.0; fr.inputs['From Max'].default_value=.45; l.new(q.outputs[0],fr.inputs['Value']); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(mz.outputs[0],mm.inputs[0]); l.new(fr.outputs[0],mm.inputs[1]); l.new(mm.outputs[0],b.inputs['Emission Strength'])
rr=R-.028; f=dome_y(rr,.20)
lathe([(0,f(0)-.03)]+[(rr*math.sin(k/72*math.pi/2),f(rr*math.sin(k/72*math.pi/2))-.03) for k in range(1,73)],360,m)
iv=gold('icon',rough=.18,color=(1,.84,.54)); bi=iv.node_tree.nodes['Principled BSDF']; bi.inputs['Emission Color'].default_value=(1,.86,.58,1) if not ON else (.9,1,.88,1); bi.inputs['Emission Strength'].default_value=.22 if not ON else 1.0
g=lambda x,z:f(math.hypot(x,z))-.03
curve(power_pts(.212,35,96,.292,.068,g),.026,iv,res=8)
render(f'../r/brooch_{name}_{res}.png'); print('OK brooch',name,round(time.time()-t,1))
