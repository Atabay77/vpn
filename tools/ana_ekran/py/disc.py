import numpy as np, sys, time
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS=None
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,None)**(1/2.4)-.055)
G=lambda a,s: np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)),dtype=np.float32)/255
def samp(T,lat,lon):
    H,W=T.shape[:2]; x=(lon/(2*np.pi)+.5)*W-.5; y=(.5-lat/np.pi)*H-.5; x0=np.floor(x).astype(np.int32); y0=np.floor(y).astype(np.int32); fx=(x-x0).astype(np.float32)[...,None]; fy=(y-y0).astype(np.float32)[...,None]
    g=lambda i,j:T[np.clip(j,0,H-1),i%W].reshape(*i.shape,-1).astype(np.float32); return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
class Tex:
    def __init__(s,need):
        s.day=np.asarray(Image.open('../tex/day.png'),dtype=np.uint8) if 'day' in need else None
        if 'night' in need:
            n=Image.open('../tex/night.png').convert('RGB'); n=n.resize((8192,4096),Image.LANCZOS); a=np.asarray(n,dtype=np.float32)/255; L=a@np.array([.5,.4,.1],dtype=np.float32)
            b=np.asarray(Image.fromarray((L*255).astype(np.uint8)).resize((1024,512),Image.LANCZOS).filter(ImageFilter.GaussianBlur(8)).resize((8192,4096),Image.BICUBIC),dtype=np.float32)/255
            s.night=np.clip(L-b*1.02-.045,0,1)[...,None]
        if 'cloud' in need:
            c=np.asarray(Image.open('../r/cl_2024-05-29.png'),dtype=np.float32)/255; t=np.clip((c-.20)/.72,0,1); s.cloud=(t*t*(3-2*t))[...,None]
        s.water=(np.asarray(Image.open('../../v4/npm/package/example/img/earth-water.png').convert('L').resize((4096,2048)),dtype=np.float32)/255)[...,None]
def disc(T,kind,N,lat0,lon0,L=(-.42,.55,.72),ss=2,cl=1.0,clear=None,amb=.10,win=None,patch=None):
    """N: çıktı kenarı (piksel), disk kenara 1px kala biter. RGBA uint8 döner"""
    LAT0,LON0=np.radians(lat0),np.radians(lon0); M=N*ss; R=M/2-ss; q=(np.arange(M)+.5-M/2)/R
    if win: R=M/2/win[2]; X,Y=np.meshgrid((win[0]+(np.arange(M)+.5-M/2)/R).astype(np.float32),(win[1]-(np.arange(M)+.5-M/2)/R).astype(np.float32))
    else: X,Y=np.meshgrid(q.astype(np.float32),-q.astype(np.float32))
    r=np.hypot(X,Y); Z=np.sqrt(np.clip(1-r*r,0,1)); s0,c0=np.sin(LAT0),np.cos(LAT0); yy=Y*c0+Z*s0; zz=-Y*s0+Z*c0; lat=np.arcsin(np.clip(yy,-1,1)); lon=LON0+np.arctan2(X,zz); lon=(lon+np.pi)%(2*np.pi)-np.pi
    w=np.clip((samp(T.water,lat,lon)[...,0]-.35)/.3,0,1); n0=np.stack([X,Y,Z],-1); L=np.array(L,dtype=np.float32); L/=np.linalg.norm(L); nl=np.clip((n0*L).sum(-1),-1,1); fr=1-Z
    if kind=='day':
        C=lin((patch(lat,lon) if patch else samp(T.day,lat,lon))/255); g=C.mean(-1,keepdims=True); land=np.clip(g+(C-g)*1.02,0,1)*np.array([1.10,1.08,1.05]); sea=C*np.array([.42,.80,1.10])+np.array([.0005,.006,.022]); col=land*(1-w[...,None])+sea*w[...,None]
        k=samp(T.cloud,lat,lon)[...,0]; ks=samp(T.cloud,np.clip(lat-.010,-1.55,1.55),lon+.010)[...,0]
        if clear:
            f=np.ones_like(k)
            for (la,lo,rad,mn) in clear:
                d=np.arccos(np.clip(np.sin(lat)*np.sin(np.radians(la))+np.cos(lat)*np.cos(np.radians(la))*np.cos(lon-np.radians(lo)),-1,1)); t=np.clip((np.degrees(d)-rad*.55)/(rad*.9),0,1); f=np.minimum(f,mn+(1-mn)*t*t*(3-2*t))
            k=k*f; ks=ks*f
        k=np.clip(k*cl,0,1); col=col*(1-.42*np.clip(ks-k,0,1))[...,None]
        lit=np.clip(nl*.92+.08,0,1)**.92; H=L+np.array([0,0,1.]); H/=np.linalg.norm(H); sp=np.clip((n0*H).sum(-1),0,1)
        col=col*(lit*2.15+amb*.35)[...,None]+(sp**26*.045*w*(1-k)*np.clip(nl*2,0,1))[...,None]*np.array([.75,.90,1.0])
        cw=(np.array([1.0,1.0,1.02])*(lit*.98+amb*.25)[...,None]); col=col*(1-k*.94)[...,None]+cw*(k*.94)[...,None]
        # hava: kenara doğru mavi pus + ince parlak çizgi
        hz=np.clip(fr,0,1); a1=(hz**2.2)*.62; at=np.array([.20,.46,1.0])*np.clip(nl*1.25+.22,.0,1)[...,None]; col=col*(1-a1)[...,None]+at*a1[...,None]; col+=(hz**7)[...,None]*np.array([.35,.66,1.0])*np.clip(nl*1.3+.35,.05,1)[...,None]*.75
        col=col/(1+col*.18)*1.12
    elif kind=='night':
        nt=samp(T.night,lat,lon)[...,0]*(1-w*.85); l=np.clip(nt*2.5,0,1); PX=R; b1=G(l,.006*PX); b2=G(np.clip(l*1.5,0,1),.026*PX); C=lin(samp(T.day,lat,lon)/255); g=C.mean(-1,keepdims=True); base=(g*.55+C*.45)*np.array([.045,.080,.165])*1.15; base=base*(1-w[...,None])+np.array([.0012,.0042,.0135])*w[...,None]
        k=samp(T.cloud,lat,lon)[...,0]*.5; base=base*(1-k*.5)[...,None]+np.array([.020,.034,.066])*(k*.55)[...,None]
        col=base*(.55+.45*Z)[...,None]+(l**1.12)[...,None]*np.array([2.2,1.46,.70])*1.55*(1-k*.6)[...,None]+b1[...,None]*np.array([1.0,.55,.18])*.80+b2[...,None]*np.array([.9,.38,.09])*.30
        hz=np.clip(fr,0,1); col+=((hz**3.0)*.50)[...,None]*np.array([.10,.30,.85]); col+=((hz**9)*.55)[...,None]*np.array([.25,.55,1.0]); col=col/(1+col*.25)*1.12
    aa=np.clip((1-r)*R+.5,0,1); o=np.dstack([srgb(np.clip(col,0,1)),aa]).astype(np.float32); o[...,:3]*=o[...,3:]; o=o.reshape(N,ss,N,ss,4).mean((1,3)); o[...,:3]/=np.clip(o[...,3:],1e-4,None)
    return Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    t=time.time(); T=Tex(['day','night','cloud']); print('doku',round(time.time()-t,1)); CL=[(39.5,59,12,.10),(50,14,13,.35),(41,36,10,.45)]
    disc(T,'day',900,20,36,clear=CL).save('../r/t_day20.png'); print(round(time.time()-t,1)); disc(T,'night',900,20,36).save('../r/t_night20.png'); print(round(time.time()-t,1)); disc(T,'day',900,33,38,clear=CL).save('../r/t_day33.png'); print(round(time.time()-t,1))
    a=[Image.open(f'../r/{n}.png') for n in('t_day20','t_night20','t_day33')]; W=Image.new('RGB',(2720,920),(6,9,24)); [W.paste(i,(10+k*905,10),i) for k,i in enumerate(a)]; W.save('../r/t_disc.png')
