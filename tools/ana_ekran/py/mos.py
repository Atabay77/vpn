import numpy as np, sys, os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as TP
Image.MAX_IMAGE_PIXELS=None
B='../../v4/gibs/t/'
def mos(d,z,ext):
    # GIBS 512'lik karolar: z=3 -> 5120x2560, z=4 -> 10240x5120
    W,H={3:(10,5),4:(20,10)}[z]; M=Image.new('RGB',(W*512,H*512))
    def g(c):
        x,y=c; return x,y,Image.open(f'{B}{d}/{y}_{x}.{ext}').convert('RGB')
    with TP(8) as e:
        for x,y,i in e.map(g,[(x,y) for y in range(H) for x in range(W)]): M.paste(i,(x*512,y*512))
    return M
if __name__=='__main__':
    d=mos('BlueMarble_ShadedRelief_Bathymetry_-_4',4,'jpeg'); d.save('../tex/day.png',compress_level=1); print(d.size)
    n=mos('VIIRS_Black_Marble_2016-01-01_4',4,'png'); n.save('../tex/night.png',compress_level=1); print(n.size)
