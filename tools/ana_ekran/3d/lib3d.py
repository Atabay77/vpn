import bpy, math, os
from mathutils import Vector, Matrix
def reset(res=400, samples=48, exposure=0.0, look='None', view='Khronos PBR Neutral'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=0.02
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=14; c.transmission_bounces=12; c.glossy_bounces=6; c.transparent_max_bounces=16; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=res; s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'
    s.view_settings.view_transform=view; s.view_settings.look=look; s.view_settings.exposure=exposure
    return s
def coll(o): bpy.context.scene.collection.objects.link(o); return o
def cam(ortho=None, dist=12, lens=100, x=0,z=0, elev=0):
    d=bpy.data.cameras.new('cam'); o=coll(bpy.data.objects.new('cam',d)); e=math.radians(elev)
    o.location=(x,-dist*math.cos(e),z+dist*math.sin(e)); o.rotation_euler=(math.radians(90)-e,0,0)
    if ortho: d.type='ORTHO'; d.ortho_scale=ortho
    else: d.lens=lens
    bpy.context.scene.camera=o; return o
def nodes(m):
    m.use_nodes=True; return m.node_tree.nodes, m.node_tree.links
def world(stops, strength=1.0):
    """stops: [(z -1..1, (r,g,b))]"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; n,l=nodes(w); n.clear()
    tc=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); cr=n.new('ShaderNodeValToRGB'); bg=n.new('ShaderNodeBackground'); out=n.new('ShaderNodeOutputWorld')
    mr.inputs['From Min'].default_value=-1; mr.inputs['From Max'].default_value=1
    l.new(tc.outputs['Generated'],sx.inputs[0]); l.new(sx.outputs['Z'],mr.inputs['Value']); l.new(mr.outputs['Result'],cr.inputs['Fac']); l.new(cr.outputs['Color'],bg.inputs['Color']); l.new(bg.outputs[0],out.inputs[0])
    bg.inputs['Strength'].default_value=strength
    e=cr.color_ramp.elements
    for i,(p,c) in enumerate(stops):
        el=e[i] if i<len(e) and i<2 else e.new(0.5)
        el.position=(p+1)/2; el.color=(*c,1)
    return w
def principled(name, **k):
    m=bpy.data.materials.new(name); n,l=nodes(m); b=n.get('Principled BSDF') or n.new('ShaderNodeBsdfPrincipled')
    if not any(x.type=='OUTPUT_MATERIAL' for x in n):
        o=n.new('ShaderNodeOutputMaterial'); l.new(b.outputs[0],o.inputs[0])
    for kk,v in k.items():
        kk=kk.replace('_',' ')
        for i in b.inputs:
            if i.name.lower()==kk.lower():
                i.default_value=(*v,1) if isinstance(v,(tuple,list)) and len(v)==3 and i.type=='RGBA' else v
    return m,b,n,l
def softbox(loc, look, w, h, color=(1,1,1), strength=10, soft=0.35, round_=0.15, visible_cam=False):
    me=bpy.data.meshes.new('sb'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    uv=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    o=coll(bpy.data.objects.new('sb',me)); o.location=loc; d=Vector(look)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    m=bpy.data.materials.new('sb'); n,l=nodes(m); n.clear(); em=n.new('ShaderNodeEmission'); out=n.new('ShaderNodeOutputMaterial'); tr=n.new('ShaderNodeBsdfTransparent'); mix=n.new('ShaderNodeMixShader')
    uvn=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeVectorMath'); mp.operation='SUBTRACT'; mp.inputs[1].default_value=(.5,.5,0); ab=n.new('ShaderNodeVectorMath'); ab.operation='ABSOLUTE'
    l.new(uvn.outputs['UV'],mp.inputs[0]); l.new(mp.outputs[0],ab.inputs[0]); sp=n.new('ShaderNodeSeparateXYZ'); l.new(ab.outputs[0],sp.inputs[0])
    def edge(sock):
        r=n.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Min'].default_value=.5; r.inputs['From Max'].default_value=.5-soft*.5; l.new(sock,r.inputs['Value']); return r.outputs['Result']
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(edge(sp.outputs['X']),mu.inputs[0]); l.new(edge(sp.outputs['Y']),mu.inputs[1])
    em.inputs['Color'].default_value=(*color,1); em.inputs['Strength'].default_value=strength
    l.new(mu.outputs[0],mix.inputs[0]); l.new(tr.outputs[0],mix.inputs[1]); l.new(em.outputs[0],mix.inputs[2]); l.new(mix.outputs[0],out.inputs[0]); me.materials.append(m)
    o.visible_camera=visible_cam; o.visible_shadow=False; return o
def smooth(o): 
    for p in o.data.polygons: p.use_smooth=True
def sphere(r=1, loc=(0,0,0), seg=128, mat=None, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg//2); o=bpy.context.object; o.scale=scale; smooth(o)
    if mat: o.data.materials.append(mat)
    return o
def torus(R, r, y=0, mat=None, seg=256, mseg=32):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=mseg, location=(0,y,0), rotation=(math.pi/2,0,0)); o=bpy.context.object; smooth(o)
    if mat: o.data.materials.append(mat)
    return o
def curve(pts_list, bevel, mat=None, cyclic=False, res=4, y=0.0, extrude=0):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=bevel; c.bevel_resolution=res; c.use_fill_caps=True; c.extrude=extrude
    for pts in pts_list:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1)
        for p,q in zip(s.points,pts): p.co=(*q,1)
        s.use_cyclic_u=cyclic
    o=coll(bpy.data.objects.new('c',c)); o.location=(0,y,0)
    if mat: c.materials.append(mat)
    return o
def power_pts(R=0.36, gap=38, n=72, top=0.47, bot=0.06, f=None):
    """güç simgesi: yay + çubuk; f(x,z)->y yüzey"""
    f=f or (lambda x,z:0); a0=math.radians(90+gap); a1=math.radians(90-gap+360)
    arc=[(R*math.cos(a0+(a1-a0)*i/n),0,R*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    bar=[(0,0,bot+(top-bot)*i/12) for i in range(13)]
    return [[(x,f(x,z),z) for x,_,z in arc],[(x,f(x,z),z) for x,_,z in bar]]
def render(path):
    s=bpy.context.scene; s.render.filepath=path; bpy.ops.render.render(write_still=True)
import bmesh
def round_profile(pts, r=.01, n=5):
    """(r,y) kırık çizgi -> köşeleri yuvarlanmış"""
    out=[pts[0]]
    for i in range(1,len(pts)-1):
        a,b,c=[Vector((*p,)) for p in (pts[i-1],pts[i],pts[i+1])]; rr=pts[i][2] if len(pts[i])>2 else r
        a=Vector(a[:2]);b=Vector(b[:2]);c=Vector(c[:2]); u=(a-b); v=(c-b); d=min(rr,u.length*.49,v.length*.49)
        p0=b+u.normalized()*d; p2=b+v.normalized()*d
        for k in range(n+1):
            t=k/n; q=(1-t)**2*p0+2*t*(1-t)*b+t*t*p2; out.append((q.x,q.y))
    out.append(pts[-1][:2]); return out
def lathe(profile, seg=256, mat=None, flute=None, close=False):
    """flute=(n,amp,rmin): r>rmin noktalar n diş ile dalgalanır"""
    vs=[];fs=[];P=len(profile)
    for i in range(seg):
        t=2*math.pi*i/seg
        for r,y in profile:
            if flute and r>flute[2]: r=r*(1+flute[1]*math.cos(flute[0]*t))
            vs.append((r*math.cos(t),y,r*math.sin(t)))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(P-1 if not close else P):
            k2=(k+1)%P; fs.append((i*P+k,j*P+k,j*P+k2,i*P+k2))
    me=bpy.data.meshes.new('lathe'); me.from_pydata(vs,[],fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=coll(bpy.data.objects.new('lathe',me)); smooth(o)
    if mat: me.materials.append(mat)
    return o
def dome_y(R,h):
    """kubbe: yarıçap R, yükseklik h; f(r)->ön yüzey y (negatif = öne)"""
    Rs=(R*R+h*h)/(2*h); return lambda r:-(math.sqrt(max(0,Rs*Rs-r*r))-(Rs-h))
def gold(name='gold', rough=.18, color=(1.0,.70,.32), bump=0.0, scale=60):
    m,b,n,l=principled(name,Base_Color=color,Metallic=1.0,Roughness=rough)
    if bump:
        tc=n.new('ShaderNodeTexCoord'); ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=scale; ns.inputs['Detail'].default_value=4; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
        l.new(tc.outputs['Object'],ns.inputs['Vector']); l.new(ns.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def radial(n,l):
    """-> (r soketi, açı soketi)"""
    geo=n.new('ShaderNodeNewGeometry'); s=n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'],s.inputs[0])
    c=n.new('ShaderNodeCombineXYZ'); l.new(s.outputs['X'],c.inputs['X']); l.new(s.outputs['Z'],c.inputs['Y']); L=n.new('ShaderNodeVectorMath'); L.operation='LENGTH'; l.new(c.outputs[0],L.inputs[0])
    a=n.new('ShaderNodeMath'); a.operation='ARCTAN2'; l.new(s.outputs['Z'],a.inputs[0]); l.new(s.outputs['X'],a.inputs[1]); return L.outputs['Value'],a.outputs[0]
def ramp(n,l,sock,stops,interp='EASE'):
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation=interp; e=r.color_ramp.elements
    for i,(p,c) in enumerate(stops):
        el=e[i] if i<2 else e.new(.5); el.position=p; el.color=(*c,1)
    l.new(sock,r.inputs['Fac']); return r.outputs['Color']
