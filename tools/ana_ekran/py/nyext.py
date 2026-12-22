# Yılbaşı fotoğrafının göğünü yukarı uzatır: 756x1344 -> 756x1750 (1080x2500 birim); ağaç maskesi de aynı boya getirilir
from PIL import Image,ImageFilter,ImageDraw
import numpy as np,os
from concurrent.futures import ProcessPoolExecutor
I='../page/i/'; EXT=406
def one(p):
    a=Image.open(I+f'ny_{p}.jpg').convert('RGB'); W,H=a.size; A=np.asarray(a).astype(np.float32)
    rows=np.clip(np.linspace(0,188,EXT),0,188); lo=rows.astype(int); f=(rows-lo)[:,None,None]
    src=A[lo]*(1-f)+A[np.minimum(lo+1,H-1)]*f                       # dikişten yukarı doğru, yumuşak gerilmiş yansıma
    im=Image.fromarray(np.clip(src,0,255).astype(np.uint8)).transpose(Image.FLIP_LEFT_RIGHT)
    noflip=Image.fromarray(np.clip(src,0,255).astype(np.uint8))
    pad=lambda x,s:Image.fromarray(np.pad(np.asarray(x),((90,90),(90,90),(0,0)),'reflect')).filter(ImageFilter.GaussianBlur(s)).crop((90,90,90+W,90+EXT))
    b1=np.asarray(pad(noflip,9)).astype(np.float32); b2=np.asarray(pad(im,34)).astype(np.float32); s0=src
    y=np.arange(EXT)[:,None,None]/EXT; st=lambda v,a,b:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
    w1=st(y,.0,.10); w2=st(y,.10,.62); e=s0*(1-w1)+b1*w1; e=e*(1-w2)+b2*w2
    e*=1-{'n':.35,'s':.26,'d':.16}[p]*y; r=np.random.default_rng(5); e+=r.normal(0,1.1,e.shape)
    E=Image.fromarray(np.clip(e[::-1],0,255).astype(np.uint8)); L=Image.new('L',(W*3,EXT*3),0); d=ImageDraw.Draw(L)
    for _ in range(95 if p=='n' else 80):
        x,yy=r.integers(0,W*3),r.integers(0,EXT*3); q=r.random(); R=1.2+2.6*q**3; d.ellipse((x-R,yy-R,x+R,yy+R),fill=int(70+120*r.random()))
    L=L.resize((W,EXT),Image.LANCZOS); E.paste((235,240,250),(0,0),L)
    o=Image.new('RGB',(W,H+EXT)); o.paste(E,(0,0)); o.paste(a,(0,EXT)); o.save(I+f'nx_{p}.jpg',quality=80,optimize=True,progressive=True); return p,o.size,os.path.getsize(I+f'nx_{p}.jpg')
if __name__=='__main__':
    with ProcessPoolExecutor(3) as x: print(list(x.map(one,'nsd')))
    m=Image.open(I+'mny.webp').convert('RGBA'); k=m.size[0]/756; M=Image.new('RGBA',(m.size[0],round(1750*k)),(0,0,0,0)); M.paste(m,(0,M.size[1]-m.size[1])); M.save(I+'mnx.webp',quality=60,alpha_quality=80,method=6); print(m.size,M.size,os.path.getsize(I+'mnx.webp'))
    S=Image.new('RGB',(3*510+20,1180),(80,80,80)); [S.paste(Image.open(I+f'nx_{p}.jpg').resize((510,1180)),(k*520,0)) for k,p in enumerate('nsd')]; S.save('../r/nx.png')
