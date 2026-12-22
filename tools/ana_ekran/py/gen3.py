import sys; sys.path.insert(0,'.'); exec(open('disc.py').read().split("if __name__")[0])
# şehir ışıkları: saydam zemin (yalnız ışık)
def lights(T,N,lat0,lon0,ss=2,win=None,gain=1.0):
    LAT0,LON0=np.radians(lat0),np.radians(lon0); M=N*ss; R=M/2-ss
    if win: R=M/2/win[2]; X,Y=np.meshgrid((win[0]+(np.arange(M)+.5-M/2)/R).astype(np.float32),(win[1]-(np.arange(M)+.5-M/2)/R).astype(np.float32))
    else: q=(np.arange(M)+.5-M/2)/R; X,Y=np.meshgrid(q.astype(np.float32),-q.astype(np.float32))
    r=np.hypot(X,Y); Z=np.sqrt(np.clip(1-r*r,0,1)); s0,c0=np.sin(LAT0),np.cos(LAT0); yy=Y*c0+Z*s0; zz=-Y*s0+Z*c0; lat=np.arcsin(np.clip(yy,-1,1)); lon=LON0+np.arctan2(X,zz); lon=(lon+np.pi)%(2*np.pi)-np.pi
    w=np.clip((samp(T.water,lat,lon)[...,0]-.35)/.3,0,1); hi=np.clip((np.degrees(lat)-66)/6,0,1); l=np.clip(samp(T.night,lat,lon)[...,0]*(1-w*.85)*(1-hi)*2.6*gain,0,1)*(r<.997); PX=R if not win else M/2/.30*.5
    b1=G(l,.0048*PX); b2=G(np.clip(l*1.4,0,1),.020*PX); col=(l**1.1)[...,None]*np.array([2.6,2.05,1.25])+b1[...,None]*np.array([1.35,.74,.24])*.95+b2[...,None]*np.array([1.0,.42,.10])*.34
    o=col.reshape(N,ss,N,ss,3).mean((1,3)); m=o.max(-1); a=1-np.exp(-m*1.55); c=o/np.clip(m,1e-5,None)[...,None]; wh=np.clip((m-.8)/1.6,0,1)[...,None]; c=c*(1-wh)+np.array([1,.95,.82])*wh
    return Image.fromarray((np.dstack([srgb(np.clip(c,0,1)),np.clip(a,0,1)])*255+.5).astype(np.uint8))
w=sys.argv[1]; T=Tex(['night'])
if w=='A': lights(T,1240,20,36).save('../r/A_li.png')
if w=='B': lights(T,1240,30,41).save('../r/B_li.png')
if w=='M': lights(T,900,30,41,win=(.2287,.1955,.30)).save('../r/M_li.png')
print(w)
