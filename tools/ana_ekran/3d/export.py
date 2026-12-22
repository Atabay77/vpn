import os,shutil
from PIL import Image
P='../page/i/'; A='/home/user/vpn/android/app/src/main/assets/ui/img/'
def web(src,dst,size=None,q=88,**k):
    im=Image.open(src).convert('RGBA')
    if size: im=im.resize(size if isinstance(size,tuple) else (size,size),Image.LANCZOS)
    im.save(P+dst,'WEBP',quality=q,method=6,alpha_quality=92,**k); print(dst,im.size,os.path.getsize(P+dst)//1024,'KB')
for n in 'n d s on'.split(): web(f'../r/dialP_{n}_720.png',f'dial_{n}.webp',600,88); web(f'../r/ring_{n}_780.png',f'ring_{n}.webp',760,88); web(f'../r/miniP_{n}_200.png',f'btn_{n}.webp',160,90)
web('../r/brooch_off_900.png','br_off.webp',860,84); web('../r/brooch_lit_900.png','br_on.webp',860,84)
for p in 'nds': web(f'../r/big_{p}.png',f'earth_{p}.webp',None,80); web(f'../r/mini_{p}.png',f'globe_{p}.webp',240,86)
for p in 'nds': shutil.copy(A+f'bg3_{p}.jpg',P+f'bg_{p}.jpg')
for f in 'de fi fr nl pl ru se tm tr'.split(): shutil.copy(f'../../ui/u3/i/{f}.svg',P+f+'.svg')
for f in ('b1.webp','logo.webp'): shutil.copy('../../ui/u3/i/'+f,P+f)
