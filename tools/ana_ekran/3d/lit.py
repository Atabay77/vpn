import numpy as np
from PIL import Image, ImageFilter
off=np.asarray(Image.open('../r/brooch_off_900.png').convert('RGBA'),dtype=np.float32)/255; on=np.asarray(Image.open('../r/brooch_on_900.png').convert('RGBA'),dtype=np.float32)/255
N=900; F=3.06; g=(np.arange(N)+.5)/N*F-F/2; X,Y=np.meshgrid(g,-g); r=np.hypot(X,Y); th=np.arctan2(Y,X)
RS=1.2175; best=np.full_like(r,9.); lu=np.zeros_like(r); lv=np.zeros_like(r)
for i in range(24):
    a=np.pi/2-i*2*np.pi/24; cx,cy=RS*np.cos(a),RS*np.sin(a); u=(X-cx)*np.cos(a)+(Y-cy)*np.sin(a); v=-(X-cx)*np.sin(a)+(Y-cy)*np.cos(a); d=np.hypot(u,v); m=d<best; best[m]=d[m]; lu[m]=u[m]; lv[m]=v[m]
# taş maskesi: OFF resminde kırmızı (R>>G) pikseller, delik doldurma ve yumuşatma
R,G,B=off[...,0],off[...,1],off[...,2]
red=((R>.16)&(G<R*.42)&(best<.135)); im=Image.fromarray((red*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)); M=np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),dtype=np.float32)/255; M*=np.clip((.150-best)/.02,0,1)
L=(off[...,:3]*np.array([.45,.45,.10])).sum(-1); print('taş ışık',np.percentile(L[M>.9],[2,25,50,75,98]).round(3),'maske oranı',round(float((M>.5).mean()),4))
# köz: içten yanan akik — alt/orta sarı, kenar koyu kırmızı, üstteki parlama durur
e=np.sqrt((lu/.118)**2+(lv/.098)**2); core=np.clip(1-e,0,1); up=(Y-np.where(True,0,0)); sy=-(np.sin(th)*lu+np.cos(th)*lv)   # ekranda aşağı yön
t=np.clip(.12+1.05*core**.85+sy*3.0,0,1); stops=np.array([0,.25,.5,.75,1.]); cols=np.array([[.42,.030,.004],[.86,.13,.012],[1.0,.33,.030],[1.0,.60,.12],[1.0,.86,.42]])
glow=np.stack([np.interp(t,stops,cols[:,k]) for k in range(3)],-1); hl=np.clip((np.minimum(np.minimum(R,G),B)-.10)/.35,0,1)[...,None]; stone=glow*(1-hl)+(glow*.25+.75)*hl
out=on.copy(); base=out[...,:3]; base0=off[...,:3]
ringm=np.clip((r-.985)/.02,0,1)[...,None]                      # dış halka: OFF altını (pembe sızıntı yok) + turuncu ışık
halo=np.asarray(Image.fromarray((np.clip(M,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(13)),dtype=np.float32)/255
lumg=base0.mean(-1,keepdims=True); gold=base0*(1+halo[...,None]*np.array([1.05,.62,.18]))+halo[...,None]*np.array([.30,.085,.0])*(.35+lumg)
rgb=base*(1-ringm)+np.clip(gold,0,1)*ringm; rgb=rgb*(1-M[...,None])+stone*M[...,None]
out[...,:3]=np.clip(rgb,0,1); Image.fromarray((out*255+.5).astype(np.uint8)).save('../r/brooch_lit_900.png')
W=Image.new('RGB',(1840,920),(6,10,34))
for i,n in enumerate(['off','lit']):
    c=Image.new('RGBA',(900,900),(6,10,34,255)); c.alpha_composite(Image.open(f'../r/brooch_{n}_900.png').convert('RGBA')); W.paste(c.convert('RGB'),(10+i*920,10))
W.save('../r/t_br.png')
