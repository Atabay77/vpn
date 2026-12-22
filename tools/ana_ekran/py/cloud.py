import numpy as np, glob, os, sys
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor as TP
from mos import mos, B
D=sorted(os.path.basename(p)[len('VIIRS_SNPP_CorrectedReflectance_TrueColor_'):-2] for p in glob.glob(B+'VIIRS_SNPP_CorrectedReflectance_TrueColor_*_3') if len(os.listdir(p))==50)
print(D)
def ld(d): return np.asarray(mos(f'VIIRS_SNPP_CorrectedReflectance_TrueColor_{d}_3',3,'jpg').resize((4096,2048),Image.LANCZOS),dtype=np.uint8)
with TP(4) as e: A=np.stack(list(e.map(ld,D)))
# karanlık (veri yok) pikselleri dışla: siyah = boş
mn=A.min(-1); empty=mn<3
S=np.sort(np.where(empty,255,mn),0); base=S[1].astype(np.float32)   # ikinci en karanlık gün = bulutsuz yüzey
np.save('../r/base.npy',base.astype(np.uint8))
W=[]
for k,d in enumerate(D):
    m=mn[k].astype(np.float32); c=np.clip((m-base-10)/np.clip(235-base,40,None),0,1); c[empty[k]]=0; Image.fromarray((c*255).astype(np.uint8)).save(f'../r/cl_{d}.png')
    x0,x1,y0,y1=[int(v) for v in ((180-25)/360*4096,(180+95)/360*4096,(90-72)/180*2048,(90+10)/180*2048)]
    i=Image.fromarray((c[y0:y1,x0:x1]*255).astype(np.uint8)); i=i.resize((560,round(i.height*560/i.width))); ImageDraw.Draw(i).text((6,4),d,fill=255); W.append(i)
h=W[0].height; S=Image.new('L',(560*4,h*3))
for k,i in enumerate(W): S.paste(i,((k%4)*560,(k//4)*h))
S.save('../r/clouds_sheet.png'); print(S.size)
