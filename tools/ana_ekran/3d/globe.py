import numpy as np, sys, time
from PIL import Image, ImageFilter
D='../npm/package/example/img/'; t=time.time()
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-9,None)**(1/2.4)-.055)
def load(f,w=None,l=False):
    im=Image.open(D+f).convert('L' if l else 'RGB'); 
    if w: im=im.resize((w,w//2),Image.LANCZOS)
    return np.asarray(im,dtype=np.float32)/255
day=lin(load('earth-blue-marble.jpg')); _ni=Image.open(D+'earth-night.jpg').convert('L'); _nb=_ni.resize((1024,512),Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)).resize((4096,2048),Image.BICUBIC); night=np.clip(np.asarray(_ni,dtype=np.float32)/255-np.asarray(_nb,dtype=np.float32)/255*1.02-.035,0,1)[...,None]*2.6; water=load('earth-water.png',2048,True)
topo=np.asarray(Image.open(D+'earth-topology.png').convert('L').filter(ImageFilter.GaussianBlur(1.1)),dtype=np.float32)/255
def samp(T,lat,lon):
    H,W=T.shape[:2]; x=(lon/(2*np.pi)+.5)*W-.5; y=(.5-lat/np.pi)*H-.5; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=(x-x0)[...,None]; fy=(y-y0)[...,None]
    g=lambda i,j:T[np.clip(j,0,H-1),i%W].reshape(*i.shape,-1); return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
PW,PH=1080,1935
def globe(ph,mode,sc):
    """mode big: fotoğraf uzayı (PW x satır aralığı); mini: kare"""
    global LAT0,LON0
    if mode=='big': LAT0,LON0=np.radians(20),np.radians(36); R,cx,cy=516.,540.,917.; x0,x1,y0,y1=0,PW,318,1066
    else: LAT0,LON0=np.radians(33),np.radians(36); R,cx,cy=100.,112.,112.; x0,x1,y0,y1=0,224,0,224
    ss=2; W=int((x1-x0)*sc)*ss; H=int((y1-y0)*sc)*ss; px=x0+(np.arange(W)+.5)/W*(x1-x0); py=y0+(np.arange(H)+.5)/H*(y1-y0); QX,QY=np.meshgrid(px,py); X=(QX-cx)/R; Y=-(QY-cy)/R; PXR=R*sc*ss
    r=np.hypot(X,Y); ins=r<1; Z=np.sqrt(np.clip(1-r*r,0,1)); s0,c0=np.sin(LAT0),np.cos(LAT0); yy=Y*c0+Z*s0; zz=-Y*s0+Z*c0; lat=np.arcsin(np.clip(yy,-1,1)); lon=LON0+np.arctan2(X,zz); lon=(lon+np.pi)%(2*np.pi)-np.pi
    d=1/1400; hx=samp(topo,lat,lon+d*2)[...,0]-samp(topo,lat,lon-d*2)[...,0]; hy=samp(topo,lat+d*2,lon)[...,0]-samp(topo,lat-d*2,lon)[...,0]
    w=np.clip((samp(water,lat,lon)[...,0]-.35)/.3,0,1); dl=lon-LON0
    e=np.stack([np.cos(dl),np.sin(LAT0)*np.sin(dl),-np.sin(dl)*c0],-1); nn=np.stack([-np.sin(lat)*np.sin(dl),c0*np.cos(lat)+s0*np.sin(lat)*np.cos(dl),s0*np.cos(lat)-c0*np.sin(lat)*np.cos(dl)],-1)
    n0=np.stack([X,Y,Z],-1); k=2.4; n=n0-(k*hx)[...,None]*e-(k*hy)[...,None]*nn; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
    C=samp(day,lat,lon); land=C*np.array([1.30,1.24,1.20]); sea=C*np.array([.45,.75,.95])+np.array([.001,.008,.026]); C=land*(1-w[...,None])+sea*w[...,None]
    L=np.array({'n':(-.80,.52,-.05),'d':(-.45,.62,.64),'s':(.84,.02,.42)}[ph]); L=L/np.linalg.norm(L); nl=(n*L).sum(-1); nl0=(n0*L).sum(-1); Hh=L+np.array([0,0,1.]); Hh/=np.linalg.norm(Hh); sp=np.clip((n0*Hh).sum(-1),0,1); fr=np.clip(1-Z,0,1)
    nt=samp(night,lat,lon); lum=np.clip(nt[...,0],0,1.6)*(1-w); bl=np.asarray(Image.fromarray((np.clip(lum,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.0075*PXR)),dtype=np.float32)/255; bl2=np.asarray(Image.fromarray((np.clip(lum*1.5,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.03*PXR)),dtype=np.float32)/255
    city=(np.clip(lum,0,1)**1.15)[...,None]*np.array([2.1,1.36,.62])*1.7+bl[...,None]*np.array([1.0,.52,.15])*.95+bl2[...,None]*np.array([.9,.36,.08])*.35
    if ph=='n':
        lit=np.clip(nl,0,1)[...,None]; col=C*lit*np.array([.40,.66,1.2])*.55+C*np.array([.040,.070,.150])*.85+np.array([.0012,.0035,.012])+city*1.15; rim=np.array([.17,.45,1.0]); a_l=.30+.70*np.clip(nl0*1.1+.45,0,1); inn=1.0
    elif ph=='d':
        lit=np.clip(nl*.90+.12,0,1)[...,None]; col=C*lit*1.95+C*.08; col+=(sp**70*.35*w)[...,None]; rim=np.array([.42,.70,1.0]); a_l=.35+.65*np.clip(nl0+.45,0,1); inn=.95
    else:
        lit=np.clip(nl*1.05,0,1)[...,None]; warm=np.clip(1-nl0*1.6,0,1)[...,None]; col=C*lit*(np.array([1.25,1.02,.86])*(1-warm)+np.array([1.8,.80,.34])*warm)*1.9+C*np.array([.055,.065,.13])+city*np.clip(.30-nl0*2.6,0,1)[...,None]*.9
        col+=(sp**50*.5*w)[...,None]*np.array([1,.70,.40]); rim=np.array([1.0,.60,.32]); a_l=np.clip(nl0*1.1+.34,.05,1); inn=.95
    col+=((fr**2.7)*a_l*inn)[...,None]*rim
    halo=np.exp(-np.clip(r-1,0,None)/.024)*.60+np.exp(-np.clip(r-1,0,None)/.075)*.22; ux=np.stack([X/(r+1e-9),Y/(r+1e-9),0*X],-1); hl=np.clip((ux*L).sum(-1)*(1.1 if ph=='s' else 1)+(.32 if ph=='s' else .5),.04 if ph=='s' else .28,1); halo=np.clip(halo*hl,0,1)
    if mode!='big': halo*=np.clip((1.12-r)/.10,0,1)
    aa=np.clip((1-r)*PXR+.5,0,1); A=aa+(1-aa)*halo; RGB=(col*aa[...,None]+rim*((1-aa)*halo)[...,None])/np.clip(A,1e-4,None)[...,None]; RGB=RGB/(1+RGB*.16)*1.10
    if mode=='big':
        hz=np.load(f'../r/hz_{ph}.npy'); hh=np.interp(px,np.arange(1080),hz)[None,:]; A=A*np.clip((hh-QY)/2.2,0,1)
        g0,g1,mx={'n':(720,1060,.62),'d':(560,1050,.93),'s':(610,1050,.90)}[ph]; t=np.clip((QY-g0)/(g1-g0),0,1); A=A*(1-mx*(t*t*(3-2*t)))
        if ph=='s': ds=np.hypot((QX-899)*.9,(QY-1056)); A=A*np.clip((ds-70)/330,0,1)**.8
        if ph=='d': A=A*.97
    out=np.dstack([srgb(np.clip(RGB,0,1)),A]); pm=out; pm[...,:3]*=pm[...,3:]; h,wd=H//ss,W//ss; pm=pm.reshape(h,ss,wd,ss,4).mean((1,3)); pm[...,:3]/=np.clip(pm[...,3:],1e-4,None)
    Image.fromarray((np.clip(pm,0,1)*255+.5).astype(np.uint8)).save(f'../r/{mode}_{ph}.png'); print('OK',mode,ph,(wd,h),round(time.time()-t0,1))
if __name__=='__main__':
    t0=time.time(); mode=sys.argv[1]; sc=float(sys.argv[2])
    for p in sys.argv[3:]: globe(p,mode,sc)
