import numpy as np, json, math, base64
from PIL import Image, ImageFilter
# bulut katmanı (saydamlık dokusu)
def fb(w,h,seed,base=3):
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); a=1; s=0; f=base
    for _ in range(7):
        n=Image.fromarray((r.rand(max(2,int(f*h/w)),f)*255).astype(np.uint8)).resize((w,h),Image.BICUBIC).filter(ImageFilter.GaussianBlur(w/f*.28)); o+=a*np.asarray(n,dtype=np.float32)/255; s+=a; a*=.55; f*=2
        if f>w: break
    return o/s
w,h=480,1100; n=fb(w,h,5); y=np.linspace(0,1,h)[:,None]; pr=np.clip(np.minimum(y/.30,(1-y)/.30),0,1); pr=pr*pr*(3-2*pr); a=np.clip((n-.5)*2.6+.5+(pr-.5)*2.0,0,1); a=a*a*(3-2*a)*np.clip(pr*3,0,1)
o=Image.new('RGBA',(w,h),(255,255,255,0)); o.putalpha(Image.fromarray((a*255).astype(np.uint8))); o.save('../page/i/pf.webp',quality=40,alpha_quality=85,method=6)
# Türkmenistan sınırı, yakın ölçek (ρ=1800 px/R, Derweze merkez)
src=open('geo5.py').read().split("ID={")[0]; exec(src)
A0,O0=math.radians(30),math.radians(41)
def pj(lon,lat):
    l,p=math.radians(lon)-O0,math.radians(lat); return math.cos(p)*math.sin(l),math.cos(A0)*math.sin(p)-math.sin(A0)*math.cos(p)*math.cos(l)
dx,dy=pj(58.4396,40.2525); ax,ay=pj(58.38,37.95); print('derweze',dx,dy,'asgabat',round((ax-dx)*1800,1),round(-(ay-dy)*1800,1))
for g in T['objects']['countries']['geometries']:
    if str(g.get('id')).zfill(3)=='795':
        q=max([ring(p[0]) for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])],key=len); q=[((x-dx)*1800,-(y-dy)*1800) for x,y in (pj(*c) for c in q)]; hh=len(q)//2; s=simp(q[:hh+1],.35)[:-1]+simp(q[hh:],.35); d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in s[:-1])+'Z'; xs,ys=zip(*q); print(len(s),'nokta',min(xs),max(xs),min(ys),max(ys))
dat=open('../src/data.js').read().split('const TMH=')[0]; open('../src/data.js','w').write(dat+'const TMH='+json.dumps(d)+';\n')
b=lambda f:'data:image/webp;base64,'+base64.b64encode(open('../page/i/'+f,'rb').read()).decode()
open('../src/mask.css','w').write(''.join([f'[data-ph={p}].d1>.fg{{--m:url({b(f"hz_{p}.webp")})}}\n' for p in 'nds']+[f'.d2>.fg{{--m:url({b("mk.webp")})}}\n',f'.scr[data-ny="1"]>.fg{{--m:url({b("mnx.webp")})}}\n',f'.d3 .pf{{--m:url({b("pf.webp")})}}\n']))
W=Image.new('RGB',(900,560),(30,60,120)); i=Image.open('../page/i/pf.webp'); W.paste(i.resize((244,560)),(0,0),i.resize((244,560)))
for k,p in enumerate('dn'): j=Image.open(f'../page/i/p_{p}.webp').convert('RGBA').resize((280,550)); W.paste(j,(260+k*300,5),j)
W.save('../r/t_misc.png')
