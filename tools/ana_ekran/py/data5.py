import json, math, base64, numpy as np, os
from PIL import Image, ImageFilter, ImageDraw
exec(open('geo5.py').read().split("out={}")[0])
geo=json.load(open('../r/geo5.json')); em=json.load(open('../r/emit.json'))
# ülke çokgenleri (derece): en büyük parça
LLP={}; ALLP={}
IDS={'tm':'795','de':'276','tr':'792','nl':'528','fi':'246','fr':'250','pl':'616','se':'752'}
for g in T['objects']['countries']['geometries']:
    for k,v in IDS.items():
        if str(g.get('id')).zfill(3)==v:
            R=[ring(p[0]) for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']])]; ar=lambda q:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1])))
            q=max(R,key=ar); h=len(q)//2; s=simp(q[:h+1],.16)[:-1]+simp(q[h:],.16); LLP[k]=[[round(a,1),round(b,1)] for a,b in s[:-1]]; ALLP[k]=q
print({k:len(v) for k,v in LLP.items()})
# kara: Fibonacci noktaları (N) → bit dizisi
W=np.asarray(Image.open('../../v4/npm/package/example/img/earth-water.png').convert('L').resize((4096,2048)),dtype=np.float32)/255; land=W<.5
N=15000; i=np.arange(N); y=1-2*(i+.5)/N; lat=np.degrees(np.arcsin(y)); lon=((i*137.50776405)%360); lon=np.where(lon>180,lon-360,lon)
L=land[np.clip(((90-lat)/180*2048).astype(int),0,2047),np.clip(((lon+180)/360*4096).astype(int),0,4095)]&(lat>-60); print('kara nokta',int(L.sum()))
bits=np.packbits(L.astype(np.uint8)); b64=base64.b64encode(bits.tobytes()).decode()
def inside(q,x,y):
    c=False; j=len(q)-1
    for i in range(len(q)):
        a,b=q[i],q[j]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: c=not c
        j=i
    return c
def grid(k,st):
    q=ALLP[k]; xs,ys=zip(*q); o=[]; r=0; la=min(ys)
    while la<max(ys):
        dx=st/max(.2,math.cos(math.radians(la))); lo=min(xs)+(dx/2 if r%2 else 0)
        while lo<max(xs):
            if inside(q,lo,la): o.append([round(lo,1),round(la,1)])
            lo+=dx
        la+=st*.87; r+=1
    return o
D={'tm':grid('tm',1.05),'de':grid('de',1.05),'tr':grid('tr',1.15)}; print({k:len(v) for k,v in D.items()})
# işaretli ülkelerin içindeki genel noktaları çıkar
for k in('tm','de','tr'):
    for n in np.nonzero(L)[0]:
        if inside(ALLP[k],lon[n],lat[n]): L[n]=False
b64=base64.b64encode(np.packbits(L.astype(np.uint8)).tobytes()).decode()
js='const GEO='+json.dumps(geo,separators=(',',':'))+';\nconst LL='+json.dumps(LLP,separators=(',',':'))+';\nconst CITY='+json.dumps({k:[v[1],v[0]] for k,v in LL.items()},separators=(',',':'))+';\nconst DOT={n:%d,b:"%s",h:%s};\nconst EMIT=%s;\n'%(N,b64,json.dumps(D,separators=(',',':')),json.dumps(em,separators=(',',':')))
open('../src/data.js','w').write(js); print(len(js)//1024,'KB')
# cam küre dokuları: kara uzaklık alanı + ışıklar
from math import pi
S=Image.fromarray((land*255).astype(np.uint8)).resize((2048,1024),Image.LANCZOS); a=np.asarray(S,dtype=np.float32)/255; acc=np.zeros_like(a)
for s,w in((1.2,.42),(3,.33),(7,.25)): acc+=w*np.asarray(S.filter(ImageFilter.GaussianBlur(s)),dtype=np.float32)/255
Image.fromarray((np.clip(acc,0,1)*255).astype(np.uint8)).save('../page/i/ld.webp',quality=82,method=6)
Image.MAX_IMAGE_PIXELS=None; n=Image.open('../tex/night.png').convert('L').resize((2048,1024),Image.LANCZOS); v=np.asarray(n,dtype=np.float32)/255; bl=np.asarray(n.filter(ImageFilter.GaussianBlur(9)),dtype=np.float32)/255; v=np.clip(v-bl*1.02-.05,0,1)*3.4; v[:int(1024*(90-68)/180)]=0
Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8)).save('../page/i/nl2.webp',quality=60,method=6); print(os.path.getsize('../page/i/ld.webp'),os.path.getsize('../page/i/nl2.webp'))
