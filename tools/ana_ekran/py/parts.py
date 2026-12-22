import numpy as np, json, base64
from PIL import Image, ImageFilter, ImageDraw
A='../../../android/app/src/main/assets/ui/img/'; rs=np.random.RandomState(7); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# 1) krater ön kenarı + öndeki alevler (dünyanın önünde kalacak kısım)
N=np.asarray(Image.open(A+'bg3_n.jpg').convert('RGB'),dtype=np.float32); H,W=N.shape[:2]
P=[(0,1362),(30,1388),(58,1420),(64,1452),(90,1482),(140,1497),(190,1512),(230,1531),(290,1537),(350,1552),(372,1561),(440,1571),(458,1556),(480,1563),(520,1559),(560,1551),(620,1553),(660,1549),(700,1553),(760,1556),(800,1546),(840,1536),(880,1526),(930,1521),(950,1491),(980,1471),(992,1437),(1040,1426),(1080,1396)]
m=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in P]+[(W*2,H*2),(0,H*2)],fill=255); rim=np.asarray(m.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)),dtype=np.float32)/255
yy=np.mgrid[0:H,0:W][0]; fl=sm(N[...,1],118,205)*sm(yy,1395,1470); al=np.maximum(rim,fl*.96); mk=Image.fromarray((al*255).astype(np.uint8)).resize((540,968),Image.LANCZOS)
o=Image.new('RGBA',mk.size,(255,255,255,0)); o.putalpha(mk); o.save('../page/i/mk.webp',quality=60,alpha_quality=70,method=6)
# 2) yılbaşı kesimi
ny=Image.open('../r/ny_mat.png'); o=Image.new('RGBA',ny.size,(255,255,255,0)); o.putalpha(ny); o.save('../page/i/mny.webp',quality=60,alpha_quality=80,method=6)
# 3) tutulma düğmesi
def nz(th,k,seed):
    r=np.random.RandomState(seed); o=0
    for i in range(k): f=[3,5,9,14,23,37,58,91][i]; o=o+np.sin(th*f+r.rand()*6.28)*(.62**i)
    return o/2.2
def ecl(cols,seed,amp=1.0,sz=520,R=150):
    s=sz*2; q=np.arange(s)+.5-s/2; X,Y=np.meshgrid(q/2,q/2); r=np.hypot(X,Y); th=np.arctan2(Y,X); d=np.clip(r-R,0,None); n=nz(th+.0012*d,8,seed); n2=nz(th*1.0+2,8,seed+5)
    I=np.exp(-d/5)*1.9+np.exp(-d/(20+8*n))*(.78+.34*n)+np.exp(-d/(46+16*n2))*(.30+.20*n2); I*=amp; I*=np.clip((sz/2-r)/38,0,1)**1.3; I=np.clip(I,0,None)
    c0,c1,c2,c3=[np.array(c) for c in cols]; t=np.clip(I,0,2.4)[...,None]; col=np.where(t>1.15,c1+(c0-c1)*np.clip((t-1.15)/.9,0,1),np.where(t>.45,c2+(c1-c2)*((t-.45)/.70),c3+(c2-c3)*(t/.45))); a=1-np.exp(-I*1.7)
    ins=np.clip(R-r+.5,0,1); v=np.clip(.5-Y/(2*R),0,1)[...,None]; body=np.array([.020,.028,.052])*(1-v)+np.array([.075,.095,.150])*v; e=np.clip((R-r)/R,0,1); edge=np.exp(-e*R/3.2)[...,None]*c1*.75+np.exp(-e*R/14)[...,None]*c2*.34; b=np.clip(body+edge*(.55+.45*np.clip(Y/R*.5+.6,0,1))[...,None],0,1)
    A_=ins+(1-ins)*a; C=(b*ins[...,None]+col*((1-ins)*a)[...,None])/np.clip(A_,1e-4,None)[...,None]; o=np.dstack([np.clip(C,0,1),A_]); o[...,:3]*=o[...,3:]; o=o.reshape(sz,2,sz,2,4).mean((1,3)); o[...,:3]/=np.clip(o[...,3:],1e-4,None); return Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8))
b0=ecl([(1,.97,.86),(1,.80,.42),(1,.46,.10),(.72,.16,.02)],3); b1=ecl([(.95,1,.98),(.52,1,.77),(.10,.86,.50),(.02,.42,.34)],11,1.06)
b0.save('../page/i/bt0.webp',quality=86,alpha_quality=90,method=6); b1.save('../page/i/bt1.webp',quality=86,alpha_quality=90,method=6)
# 4) uzay: yıldızlar
s=(780,1688); S=np.zeros((s[1],s[0],3),np.float32); yy,xx=np.mgrid[0:s[1],0:s[0]].astype(np.float32)
low=lambda k,sd:np.asarray(Image.fromarray((np.random.RandomState(sd).rand(k*2,k)*255).astype(np.uint8)).resize(s,Image.BICUBIC),dtype=np.float32)/255
neb=(low(5,1)*.5+low(11,2)*.3+low(23,3)*.2); band=np.exp(-(((xx-390)*.62+(yy-700)*.36)/250)**2); S+=np.array([.006,.011,.030]); S+=(np.clip(neb-.36,0,1)*band)[...,None]*np.array([.085,.10,.19])
L=np.zeros((s[1],s[0]),np.float32)
for n,b in((3400,.34),(900,.70),(190,1.0)):
    x=rs.randint(1,s[0]-1,n); y=rs.randint(1,s[1]-1,n); keep=rs.rand(n)<(.45+.9*band[y,x]); np.maximum.at(L,(y[keep],x[keep]),(b*(.55+.45*rs.rand(n)))[keep])
Ls=np.asarray(Image.fromarray((np.clip(L,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.62)),dtype=np.float32)/255; Lb=np.asarray(Image.fromarray((np.where(L>.7,L,0)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.4)),dtype=np.float32)/255
S+=np.clip(Ls*3.1+Lb*3.2,0,1)[...,None]*np.array([.90,.95,1.0]); Image.fromarray((np.clip(S,0,1)*255).astype(np.uint8)).save('../page/i/sp.webp',quality=80,method=6)
# 5) kıvılcımların çıkış noktaları: gerçek alev / süs ışığı pikselleri (binde)
def pts(a,cond,n):
    y,x=np.nonzero(cond); i=rs.choice(len(x),n,replace=False); return [[int(x[k]/a.shape[1]*1000),int(y[k]/a.shape[0]*1000)] for k in i]
ny=np.asarray(Image.open(A+'ny_n.jpg').convert('RGB'),dtype=np.float32); h2,w2=ny.shape[:2]; yn,xn=np.mgrid[0:h2,0:w2]; al2=np.asarray(Image.open('../r/ny_mat.png'),dtype=np.float32)
E={'d':pts(N,(N[...,1]>205)&(yy.shape is not None)&(np.mgrid[0:H,0:W][0]>1215),420),'y':pts(ny,(ny[...,0]>225)&(ny[...,1]>185)&(ny[...,2]<190)&(xn>w2*.2)&(xn<w2*.8)&(yn>h2*.19)&(yn<h2*.80),420)}; json.dump(E,open('../r/emit.json','w'),separators=(',',':'))
# ufuk rengi
for p,f in(('n','bg3_n.jpg'),('d','bg3_d.jpg'),('s','bg3_s.jpg')):
    a=np.asarray(Image.open(A+f).convert('RGB'),dtype=np.float32); print(p,[a[y-14:y+14,100:980].reshape(-1,3).mean(0).round().astype(int).tolist() for y in(560,760,900,1000,1036)])
for p in 'nds':
    a=np.asarray(Image.open(A+f'ny_{p}.jpg').convert('RGB'),dtype=np.float32); print('ny',p,[a[y-6:y+6,20:200].reshape(-1,3).mean(0).round().astype(int).tolist() for y in(300,450,600,680)])
W2=Image.new('RGB',(1560,540),(30,22,18)); W2.paste(b0,(10,10),b0); W2.paste(b1,(530,10),b1); W2.paste(Image.open('../page/i/sp.webp').resize((240,520)),(1070,10)); g=Image.new('RGB',(290,520),(0,0,0)); g.paste(mk.resize((290,520)),(0,0)); W2.paste(g,(1320-50,10)); W2.save('../r/t_parts.png')
def ringb(im,sz=520,R=150):
    a=np.asarray(im,dtype=np.float32).copy(); q=np.arange(sz)+.5-sz/2; X,Y=np.meshgrid(q,q); r=np.hypot(X,Y); e=np.clip((R-r)/R,0,1); ina=np.clip(np.exp(-e*R/7)*.95+.40*np.clip(1-r/(R*.95),0,1)**.55+.10,0,1); w=np.clip(R-r+.5,0,1); a[...,3]=a[...,3]*(1-w)+255*ina*w; return Image.fromarray(a.astype(np.uint8))
ringb(b0).save('../page/i/rg0.webp',quality=84,alpha_quality=88,method=6); ringb(b1).save('../page/i/rg1.webp',quality=84,alpha_quality=88,method=6)
