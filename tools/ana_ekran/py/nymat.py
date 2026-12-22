import numpy as np
from PIL import Image, ImageFilter, ImageDraw
A='../../../android/app/src/main/assets/ui/img/'; I={p:np.asarray(Image.open(A+f'ny_{p}.jpg').convert('RGB'),dtype=np.float32) for p in 'nsd'}; H,W=I['n'].shape[:2]
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# gökyüzü modeli: üst + yan bölgelerdeki kesin gökyüzü piksellerinden 2. derece yüzey
def model(a,deg=3):
    u,v=xx/W-.5,yy/H; sel=np.zeros((H,W),bool); sel[0:200]=1; sel[:620,:200]=1; sel[:560,W-190:]=1; sel[200:320,:300]=1; sel[200:320,W-290:]=1
    B=[u**i*v**j for i in range(deg+1) for j in range(deg+1-i)]; X=np.stack([b[sel] for b in B],1); o=[]
    for c in range(3):
        y=a[...,c][sel]; k,*_=np.linalg.lstsq(X,y,rcond=None); r=np.abs(X@k-y); g=r<np.percentile(r,85); k,*_=np.linalg.lstsq(X[g],y[g],rcond=None); o.append(sum(kk*b for kk,b in zip(k,B)))
    return np.stack(o,-1)
def std(a,n=5):
    f=lambda x:np.asarray(Image.fromarray(np.clip(x,0,255).astype(np.float32)).filter(ImageFilter.BoxBlur(n)),dtype=np.float32) if 0 else box(x,n)
    m=f(a); return np.sqrt(np.clip(f(a*a)-m*m,0,None))
def box(x,n):
    k=2*n+1; p=np.pad(x,n,mode='edge'); c=np.cumsum(np.cumsum(np.pad(p,((1,0),(1,0))),0),1); return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])/(k*k)
sureN=(std(I['n'].mean(-1).astype(np.float64))<3.2)&(I['n'][...,2]-I['n'][...,0]>12)&(I['n'].mean(-1)<92)
sureD=(std(I['d'].mean(-1).astype(np.float64))<4.5)&(I['d'].mean(-1)>150)&(I['d'][...,2]-I['d'][...,0]>-6)
SURE=sureN&sureD&(yy<int(1130/1935*H))
Image.fromarray((SURE*255).astype(np.uint8)).save('../r/ny_sure.png')
def model(a,deg=5):
    u,v=xx/W-.5,yy/H-.3; B=[u**i*v**j for i in range(deg+1) for j in range(deg+1-i)]; sel=SURE; X=np.stack([b[sel] for b in B],1)[::3]; o=[]
    for c in range(3):
        y=a[...,c][sel][::3]; k,*_=np.linalg.lstsq(X,y,rcond=None); r=np.abs(X@k-y); g=r<np.percentile(r,90); k,*_=np.linalg.lstsq(X[g],y[g],rcond=None); o.append(sum(kk*b for kk,b in zip(k,B)))
    return np.stack(o,-1)
mn=model(I['n']); dn=I['n']-mn; warm=dn[...,0]*.6+dn[...,1]*.5-dn[...,2]*.15; fN=np.maximum(sm(warm,14,46),sm(-(I['n'][...,2]-mn[...,2]),16,40))
md=model(I['d']); L=I['d'].mean(-1); Lm=md.mean(-1); fD=sm(Lm-L,16,52); chroma=I['d'][...,2]-I['d'][...,0]; 
ms_=model(I['s']); jd=np.sqrt((((I['n']-mn)/15)**2).mean(-1)+(((I['d']-md)/19)**2).mean(-1)+(((I['s']-ms_)/21)**2).mean(-1)); low=yy>int(820/1935*H); fJ=sm(jd,1.25,2.6)
a=np.where(low,fJ,np.clip(np.maximum(fN,fD),0,1)); a=np.where(SURE,np.minimum(a,.0),a)
# yıldız: halesi değil, ışıklı çizgisi ön planda
st=np.hypot((xx/W*1080-540)/92,(yy/H*1935-392)/92)<1; a=np.where((st&(yy/H*1935<462))|((np.abs(xx/W*1080-540)<62)&(yy/H*1935>=440)&(yy/H*1935<512)),sm(warm,46,110),a)
# yalnız ağaca / yere bağlı parça: kar taneleri ve yıldızlar gitsin
b=(a>.42); from collections import deque
lab=np.zeros((H,W),np.uint8); q=deque([(H-1,x) for x in range(0,W,4)]+[(int(1100/1935*H*1.0),W//2)]); 
for y,x in q: lab[y,x]=1
bd=np.asarray(Image.fromarray((b*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)))>0
while q:
    y,x=q.popleft()
    for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
        Y,X=y+dy,x+dx
        if 0<=Y<H and 0<=X<W and not lab[Y,X] and bd[Y,X]: lab[Y,X]=1; q.append((Y,X))
# içteki delikler (ağaç gövdesi): dışarıdan erişilemeyen boşlukları doldur, ama ağaç dallarının arasındaki gökyüzü kalsın (küçük delik = dolu)
out=np.zeros((H,W),np.uint8); q=deque([(0,x) for x in range(W)]); 
for y,x in q: out[y,x]=1
free=~(lab>0)
while q:
    y,x=q.popleft()
    for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
        Y,X=y+dy,x+dx
        if 0<=Y<H and 0<=X<W and not out[Y,X] and free[Y,X]: out[Y,X]=1; q.append((Y,X))
solid=1-out; al=np.where(solid>0,np.maximum(a,(np.asarray(Image.fromarray((solid*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)))>0)*1.0),0)
al=np.asarray(Image.fromarray((np.clip(al,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)),dtype=np.float32)/255
al[int(1010/1935*H):][...]=np.maximum(al[int(1010/1935*H):],sm(yy[int(1010/1935*H):],int(1010/1935*H),int(1120/1935*H)))
Image.fromarray((al*255).astype(np.uint8)).save('../r/ny_mat.png'); print('ön plan oranı',round(float((al>.5).mean()),3))
# deneme: pembe zemin üstüne
S=Image.new('RGB',(W*3,H))
for k,p in enumerate('nsd'):
    bg=np.array([255,0,160]) if p!='n' else np.array([40,220,255]); c=I[p]*al[...,None]+bg*(1-al[...,None]); S.paste(Image.fromarray(c.astype(np.uint8)),(k*W,0))
S.crop((0,150,W*3,1000)).save('../r/ny_mat_t.png')
