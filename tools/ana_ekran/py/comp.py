import numpy as np, os
from PIL import Image, ImageFilter
from concurrent.futures import ThreadPoolExecutor as TP
O='../page/i/'; sm=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
def sun(lo,la): a=np.radians(30); d=np.radians(lo-41); e=np.radians(la); return np.array((np.cos(e)*np.sin(d),np.cos(a)*np.sin(e)-np.sin(a)*np.cos(e)*np.cos(d),np.sin(a)*np.sin(e)+np.cos(a)*np.cos(e)*np.cos(d)))
def nl(N,L):
    q=(np.arange(N)+.5-N/2)/(N/2-1); X,Y=np.meshgrid(q,-q); Z=np.sqrt(np.clip(1-X*X-Y*Y,0,1)); return X*L[0]+Y*L[1]+Z*L[2],Z,np.hypot(X,Y)
def comp(a):
    p,lo,la=a; D=np.asarray(Image.open(f'../r/B_day_{p}.png').convert('RGBA'),dtype=np.float32)/255; N=D.shape[0]; B=np.asarray(Image.open('../r/B_night.png').convert('RGBA').resize((N,N)),dtype=np.float32)/255; Li=np.asarray(Image.open('../r/B_li.png').resize((N,N)),dtype=np.float32)/255
    d,Z,r=nl(N,sun(lo,la)); m=sm((d+.10)/.26)[...,None]; dk=1-sm((d+.16)/.22)[...,None]
    base=B[...,:3]*.55+np.array([.010,.022,.060]); base=np.where(True,base,0); col=D[...,:3]*m+base*(1-m)*.62
    w=np.exp(-((d+.005)/.075)**2)[...,None]*.20*Z[...,None]; col=col*(1-w*.5)+np.array([1.0,.50,.20])*w*.62
    al=Li[...,3:]*dk; col=col*(1-al)+Li[...,:3]*al; im=Image.fromarray((np.clip(col,0,1)*255+.5).astype(np.uint8)); al=Image.fromarray((np.clip((1-r)*N/2,0,1)*255).astype(np.uint8)); q=im.copy(); q.putalpha(al); q.save(O+f'b_{p}.webp',quality=76,alpha_quality=90,method=6); q.save(f'../r/B_{p}.png'); return p,os.path.getsize(O+f'b_{p}.webp')
def dayd(_): q=Image.open('../r/B_day.png').convert('RGBA'); q.save(O+'b_d.webp',quality=76,alpha_quality=90,method=6); return os.path.getsize(O+'b_d.webp')
def patch(_):
    D=Image.open('../r/P_day.png').convert('RGB'); L=Image.open('../r/P_li.png').resize((1730,1730),Image.LANCZOS); x0,x1=(1730-880)//2,(1730+880)//2; D=D.crop((x0,0,x1,1730)); L=L.crop((x0,0,x1,1730)); h,w=1730,880
    yy,xx=np.mgrid[0:h,0:w]; f=np.minimum.reduce([xx/w,1-xx/w])/.17; g=np.minimum.reduce([yy/h,1-yy/h])/.10; A=sm(f)*sm(g)
    a=np.asarray(D,dtype=np.float32)/255; o=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); o.putalpha(Image.fromarray((A*255).astype(np.uint8))); o.save(O+'p_d.webp',quality=70,alpha_quality=95,method=6)
    l=np.asarray(L,dtype=np.float32)/255; gy=a.mean(-1,keepdims=True); n=(gy*.5+a*.5)*np.array([.130,.142,.190])*.80+np.array([.010,.012,.022]); n=n*(1-l[...,3:])+l[...,:3]*l[...,3:]; o=Image.fromarray((np.clip(n,0,1)*255).astype(np.uint8)); o.putalpha(Image.fromarray((A*255).astype(np.uint8))); o=o.resize((720,1416),Image.LANCZOS); o.save(O+'p_n.webp',quality=66,alpha_quality=95,method=6); return [os.path.getsize(O+x) for x in('p_d.webp','p_n.webp')]
def hz(p):
    h=np.load(f'../../v4/r/hz_{p}.npy'); r=np.load('../../v4/r/hz_n.npy'); d=np.median(h-r); h=np.where(np.abs(h-r-d)>4,r+d,h); h=np.array([np.median(np.pad(h,30,mode='edge')[i:i+61]) for i in range(1080)]); h=np.convolve(np.pad(h,8,mode='edge'),np.ones(17)/17,'valid'); yy=np.arange(1935)[:,None]; m=sm((yy-h[None,:]+3.5)/7); i=Image.fromarray((m*255).astype(np.uint8)).resize((540,968),Image.LANCZOS); o=Image.new('RGBA',i.size,(255,255,255,0)); o.putalpha(i); o.save(O+f'hz_{p}.webp',quality=50,alpha_quality=80,method=6); return os.path.getsize(O+f'hz_{p}.webp')
with TP(4) as e: a=[e.submit(comp,('n',-60,-4)),e.submit(comp,('s',-24,-6)),e.submit(patch,0),e.submit(dayd,0),e.submit(lambda:[hz(p) for p in 'nds'])]; print([x.result() for x in a])
W=Image.new('RGB',(2520,1000),(3,5,14))
for k,p in enumerate('ns'): i=Image.open(f'../r/B_{p}.png').resize((900,900),Image.LANCZOS); W.paste(i,(10+k*910,20),i)
for k,p in enumerate('dn'): i=Image.open(O+f'p_{p}.webp').convert('RGBA').resize((330,649),Image.LANCZOS); W.paste(i,(1835+k*340,20),i)
W.save('../r/t_comp.png')
