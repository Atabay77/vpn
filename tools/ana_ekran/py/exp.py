import numpy as np, os
from PIL import Image, ImageFilter
from concurrent.futures import ThreadPoolExecutor as TP
O='../page/i/'
def day(a):
    n,o,sz,q=a; i=Image.open(f'../r/{n}.png').convert('RGBA'); i=i.resize((sz,sz),Image.LANCZOS) if i.width!=sz else i
    bg=Image.new('RGB',i.size,(40,80,150)); bg.paste(i,(0,0),i); bg.save(O+o,quality=q,method=6); return o,os.path.getsize(O+o)
def feather(a):
    n,o,sz,q=a; i=Image.open(f'../r/{n}.png').convert('RGBA').resize((sz,sz),Image.LANCZOS); y,x=np.mgrid[0:sz,0:sz]; r=np.hypot(x-sz/2+.5,y-sz/2+.5)/(sz/2); t=np.clip((r-.52)/.46,0,1); f=1-t*t*(3-2*t); al=np.asarray(i.getchannel('A'),dtype=np.float32)*f; i.putalpha(Image.fromarray(al.astype(np.uint8))); i.save(O+o,quality=q,alpha_quality=60,method=6); return o,os.path.getsize(O+o)
def li(a):
    n,o,sz,q=a; i=Image.open(f'../r/{n}.png').resize((sz,sz),Image.LANCZOS); al=np.asarray(i.getchannel('A'),dtype=np.float32); al=np.where(al<5,0,al); i.putalpha(Image.fromarray(al.astype(np.uint8))); i.save(O+o,quality=q,alpha_quality=62,method=6); return o,os.path.getsize(O+o)
J=[(day,('A_day','ad.webp',1240,78)),(day,('B_day','bd.webp',1240,78)),(li,('A_li','al.webp',1080,60)),(li,('B_li','bl.webp',1080,60)),(feather,('M_day','md.webp',860,74)),(feather,('C_day','cd.webp',860,74)),(li,('M_li','ml.webp',700,55))]
with TP(4) as e: print(list(e.map(lambda j:j[0](j[1]),J)))
