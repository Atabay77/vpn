import sys; sys.path.insert(0,'.'); exec(open('disc.py').read().split("if __name__")[0])
# B görünüşü: enlem 30, boylam 41. Derweze'nin diskteki yeri (R birimi)
LA,LO=np.radians(40.2525),np.radians(58.4396); a0,o0=np.radians(30),np.radians(41); DX=np.cos(LA)*np.sin(LO-o0); DY=np.cos(a0)*np.sin(LA)-np.sin(a0)*np.cos(LA)*np.cos(LO-o0); print('derweze',round(float(DX),4),round(float(DY),4))
CL=[(39.5,59,13,.06),(50,13,13,.10),(40,17,13,.0),(45,33,9,.25),(33,20,9,.0),(24,36,8,.1)]
z6=None
def p6():
    # seviye 6: 80x40 karo, 40960x20480; sütun 50..56, satır 9..13
    M=Image.new('RGB',(7*512,5*512))
    for y in range(9,14):
        for x in range(50,57): M.paste(Image.open(f'../../v4/gibs/t/BlueMarble_ShadedRelief_Bathymetry_-_6/{y}_{x}.jpeg'),((x-50)*512,(y-9)*512))
    A=np.asarray(M,dtype=np.uint8); W=40960; H=20480
    def f(lat,lon):
        x=(lon/(2*np.pi)+.5)*W-.5-50*512; y=(.5-lat/np.pi)*H-.5-9*512; x0=np.floor(x).astype(np.int32); y0=np.floor(y).astype(np.int32); fx=(x-x0).astype(np.float32)[...,None]; fy=(y-y0).astype(np.float32)[...,None]
        g=lambda i,j:A[np.clip(j,0,A.shape[0]-1),np.clip(i,0,A.shape[1]-1)].astype(np.float32); return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
    return f
w=sys.argv[1]
if w in('Ad','Bd'): T=Tex(['day','cloud']); v=(20,36) if w[0]=='A' else (30,41); disc(T,'day',1240,*v,clear=CL).save(f'../r/{w[0]}_day.png')
if w=='md': T=Tex(['day','cloud']); disc(T,'day',900,30,41,clear=CL,win=(DX,DY,.30)).save('../r/M_day.png')
if w=='mn': T=Tex(['day','night','cloud']); disc(T,'night',900,30,41,win=(DX,DY,.30)).save('../r/M_night.png')
if w=='cd': T=Tex(['day','cloud']); disc(T,'day',900,30,41,clear=CL,cl=0,win=(DX,DY,.058),patch=p6()).save('../r/C_day.png')
print(w)
