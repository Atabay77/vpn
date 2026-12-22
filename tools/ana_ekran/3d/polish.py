# Kadran parlatma: temiz cam hilali + eşit altın çerçeve. girdi r/dialA_{n}_720.png -> r/dialP_{n}_720.png
import sys; import numpy as np; from PIL import Image
from numpy import clip
def ss(a,b,x): t=clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
RAMP=np.array([[0,14,6,2],[.10,52,22,4],[.24,122,60,12],[.40,190,116,34],[.58,232,174,80],[.76,252,218,146],[1,255,249,230]],float)
def gold(L): return np.stack([np.interp(L,RAMP[:,0],RAMP[:,i]) for i in (1,2,3)],-1)/255
def run(src,dst,name,RG=.805,mini=False):
    im=np.asarray(Image.open(src).convert('RGBA')).astype(float)/255; h,w=im.shape[:2]; al=im[...,3]
    ys,xs=np.where(al>.5); cx,cy,R=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,(xs.max()-xs.min()+1)/2
    Y,X=np.mgrid[0:h,0:w]; x=(X-cx)/R; y=(cy-Y)/R; r=np.hypot(x,y); th=np.degrees(np.arctan2(x,y))  # 0=üst, saat yönü
    a=np.where(al>.01,1/np.maximum(al,.01),0)[...,None]; c=im[...,:3]
    # --- altın çerçeve
    L=c@np.array([.30,.59,.11]); ring=ss(RG+.012,RG+.040,r)
    con=lambda t0,s: np.exp(-(((th-t0+180)%360-180)/s)**2)
    m=.50+1.05*con(-36,22)+.42*con(16,12)+.80*con(146,20)+.34*con(-112,16)+.22*con(78,13)+.20*con(-168,14)
    out=ss(.925,.945,r); Lb=clip((L-.05)*1.22,0,1)**.92
    Lo=clip((.27+.62*L)*m,0,1); Lr=Lb*(1-out)+Lo*out
    g=gold(Lr); lit=ss(.55,.95,Lr)[...,None]
    c=c*(1-ring[...,None])+g*ring[...,None]
    # --- cam: kubbede yansıyan üst ışık ve alttan ateş
    rg=clip(r/RG,0,1); s=np.sin(np.radians(33.9)); nx,ny=x/RG*s,y/RG*s; nz=np.sqrt(clip(1-nx*nx-ny*ny,0,1)); rx,ry,rz=2*nz*nx,2*nz*ny,2*nz*nz-1
    el=np.degrees(np.arctan2(ry,rz)); az=np.degrees(np.arctan2(rx,np.hypot(ry,rz))); inn=1-ss(RG-.012,RG+.004,r)
    top=ss(45,63,el)**1.25*(1-ss(63.5,66.5,el))*(1-ss(14,50,abs(az)))
    veil=ss(-10,50,el)*(1-ss(46,66,abs(az)))*.045
    left=(ss(52,61,-az)*(1-ss(62.5,66,-az))*(1-ss(6,40,abs(el-10))))+.55*(ss(54,61,az)*(1-ss(62.5,66,az))*(1-ss(6,34,abs(el-4))))
    bot=ss(48,63,-el)**1.3*(1-ss(63.5,66.5,-el))*(1-ss(14,48,abs(az)))
    W=np.array([1,.99,.965]); F=np.array([1,.56,.18]); 
    k={'n':(.76,.24,.74),'d':(.80,.24,.46),'s':(.76,.22,.74),'on':(.80,.24,.36)}[name]; Fc=F if name!='on' else np.array([.80,1,.62])
    T=np.array({'n':(.36,.56,1),'d':(.36,.95,.86),'s':(1,.58,.36),'on':(.46,1,.66)}[name]); tt=ss(.05,.80,top)[...,None]
    li=(top*k[0])[...,None]*(T+(W-T)*tt)+(veil+left*k[1])[...,None]*(T*.75+W*.25)+(bot*k[2])[...,None]*Fc
    c=1-(1-c)*(1-clip(li*inn[...,None],0,1))
    Image.fromarray((clip(np.dstack([c,al]),0,1)*255+.5).astype('uint8')).save(dst)
def mini(n):
    im=np.asarray(Image.open(f'../r/mini_btn_{n}_200.png').convert('RGBA')).astype(float)/255; h,w=im.shape[:2]; al=im[...,3]; c=im[...,:3]*1
    ys,xs=np.where(al>.5); cx,cy,R=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,(xs.max()-xs.min()+1)/2; RG=.835
    Y,X=np.mgrid[0:h,0:w]; x=(X-cx)/R; y=(cy-Y)/R; r=np.hypot(x,y); th=np.degrees(np.arctan2(x,y))
    fl=c[::-1]*.86; b=(ss(.02,.55,-y)*(1-ss(RG-.03,RG-.005,r))*.8)[...,None]; c=c*(1-b)+fl*b
    con=lambda t0,s: np.exp(-(((th-t0+180)%360-180)/s)**2)
    m=.62+.80*con(-36,26)+.34*con(16,14)+.62*con(146,24)+.28*con(-112,18)+.16*con(78,14)
    L=c@np.array([.30,.59,.11]); ring=ss(RG-.004,RG+.02,r)[...,None]; c=c*(1-ring)+gold(clip((.10+1.02*L)*m,0,1))*ring
    s=np.sin(np.radians(33.9)); ny=y/RG*s; nx=x/RG*s; nz=np.sqrt(clip(1-nx*nx-ny*ny,0,1)); ry,rz,rx=2*nz*ny,2*nz*nz-1,2*nz*nx
    el=np.degrees(np.arctan2(ry,rz)); az=np.degrees(np.arctan2(rx,np.hypot(ry,rz)))
    top=ss(38,60,el)*(1-ss(61,66,el))*(1-ss(16,50,abs(az)))*(1-ss(RG-.03,RG,r))
    T=np.array({'n':(.50,.66,1),'d':(.50,.98,.90),'s':(1,.68,.48),'on':(.6,1,.75)}[n]); c=1-(1-c)*(1-clip((top*.50)[...,None]*T,0,1))
    Image.fromarray((clip(np.dstack([c,al]),0,1)*255+.5).astype('uint8')).save(f'../r/miniP_{n}_200.png')
if __name__=='__main__':
    for n in sys.argv[1:]: run(f'../r/dialA_{n}_720.png',f'../r/dialP_{n}_720.png',n); mini(n)
