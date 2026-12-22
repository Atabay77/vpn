import sys,time; sys.path.insert(0,sys.path[0]); from studio import *
name,res,smp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); t=time.time()
E={'n':((.05,.13,.85),(.10,.18,.5)),'d':((.01,.42,.36),(.4,.62,1.0)),'s':((.55,.06,.01),(.6,.45,.55)),'on':((.02,.62,.20),(.16,.3,.45))}[name]
reset(res,smp); cam(lens=36*15/3.0,dist=15.0); studio(E[1])
G=gold(rough=.13,color=(1.0,.70,.32)); R=1.30
en,b,_,_=principled('enamel',Base_Color=E[0],Roughness=.12,Coat_Weight=1.0,Coat_Roughness=.02)
if name=='on': b.inputs['Emission Color'].default_value=(.05,1,.35,1); b.inputs['Emission Strength'].default_value=.55
iv,_,_,_=principled('pearl',Base_Color=(1,.95,.86),Roughness=.18,Coat_Weight=1.0)
torus(R,.0085,0,G,seg=720,mseg=16)
def diamond(s,y0,y1,mat,bev,cx,cz,ang):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(s*math.sqrt(2),y1-y0,s*math.sqrt(2)); o.rotation_euler=(0,-(ang+math.pi/4),0); o.location=(cx,(y0+y1)/2,cz)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=5; o.data.materials.append(mat); smooth(o); return o
def frame(s,w,cx,cz,ang,y):
    P=[(s*math.cos(ang+k*math.pi/2)+cx,0,s*math.sin(ang+k*math.pi/2)+cz) for k in range(4)]; return curve([P],w,G,cyclic=True,res=6,y=y)
for i in range(8):
    a=math.pi/2+i*math.pi/4; cx,cz=R*math.cos(a),R*math.sin(a)
    diamond(.112,-.012,.03,G,.010,cx,cz,a); diamond(.080,-.040,.0,en,.014,cx,cz,a); frame(.108,.0125,cx,cz,a,-.022)
    o=sphere(.026,loc=(cx,-.040,cz),seg=32,mat=iv)
    for s in(-1,1):
        q=a+s*.118; sphere(.017,loc=(R*math.cos(q),0,R*math.sin(q)),seg=24,mat=G)
render(f'../r/ring_{name}_{res}.png'); print('OK ring',name,round(time.time()-t,1))
