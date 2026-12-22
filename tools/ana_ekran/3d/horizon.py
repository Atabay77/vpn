import numpy as np; from PIL import Image
A='/home/user/vpn/android/app/src/main/assets/ui/img/'
for p,f in (('n','bg3_n.jpg'),('d','bg3_d.jpg'),('s','bg3_s.jpg')):
    a=np.asarray(Image.open(A+f).convert('RGB'),dtype=np.float32); a0,a1=1010,1110; k=5
    cs=np.cumsum(a,0); up=(cs[a0:a1]-cs[a0-k:a1-k])/k; dn=(cs[a0+k:a1+k]-cs[a0:a1])/k; d=np.abs(up-dn)*np.array([.6,.8,1.4]); d=d.sum(-1)
    ys=d.argmax(0)+a0+1; w=31; pad=np.pad(ys,(w//2,w//2),mode='edge'); med=np.array([np.median(pad[i:i+w]) for i in range(1080)]); sm=np.convolve(np.pad(med,(6,6),mode='edge'),np.ones(13)/13,'valid')
    np.save(f'../r/hz_{p}.npy',sm); print(p,[int(sm[i]) for i in range(0,1080,90)],'min/max',int(sm.min()),int(sm.max()))
    for nm,y0,y1 in(('durum',384,452),('ust',84,150),('alt',700,830)):
        q=a[int(y0/844*1935):int(y1/844*1935),93:987].reshape(-1,3).mean(0); print('  ',nm,q.astype(int))
