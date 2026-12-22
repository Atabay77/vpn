import sys; sys.path.insert(0,'.'); exec(open('disc.py').read().split("if __name__")[0])
exec(open('gen3.py').read().split("w=sys.argv[1]")[0].split("exec(open('disc.py')")[1].split("\n",1)[1])
import os
CL=[(39.5,59,13,.06),(50,13,13,.10),(40,17,13,.0),(45,33,9,.25),(33,20,9,.0),(24,36,8,.1)]
def p6():
    X0,X1,Y0,Y1=50,58,7,15; M=Image.new('RGB',((X1-X0+1)*512,(Y1-Y0+1)*512))
    for y in range(Y0,Y1+1):
        for x in range(X0,X1+1): M.paste(Image.open(f'../../v4/gibs/t/BlueMarble_ShadedRelief_Bathymetry_-_6/{y}_{x}.jpeg'),((x-X0)*512,(y-Y0)*512))
    A=np.asarray(M,dtype=np.uint8); W=40960; H=20480
    def f(lat,lon):
        x=(lon/(2*np.pi)+.5)*W-.5-X0*512; y=(.5-lat/np.pi)*H-.5-Y0*512; x0=np.floor(x).astype(np.int32); y0=np.floor(y).astype(np.int32); fx=(x-x0).astype(np.float32)[...,None]; fy=(y-y0).astype(np.float32)[...,None]
        g=lambda i,j:A[np.clip(j,0,A.shape[0]-1),np.clip(i,0,A.shape[1]-1)].astype(np.float32); return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
    return f
def sun(lo,la): a=np.radians(30); d=np.radians(lo-41); e=np.radians(la); return (np.cos(e)*np.sin(d),np.cos(a)*np.sin(e)-np.sin(a)*np.cos(e)*np.cos(d),np.sin(a)*np.sin(e)+np.cos(a)*np.cos(e)*np.cos(d))
w=sys.argv[1]
if w=='pd': T=Tex(['day','cloud']); disc(T,'day',1730,30,41,clear=[(39.5,59,22,.0)],win=(.2437,.1455,.285),patch=p6()).save('../r/P_day.png')
if w=='pl': T=Tex(['night']); lights(T,1200,30,41,win=(.2437,.1455,.285)).save('../r/P_li.png')
if w in 'ns': T=Tex(['day','cloud']); disc(T,'day',1240,30,41,L=sun(-60,-4) if w=='n' else sun(-24,-6),clear=CL).save(f'../r/B_day_{w}.png')
print(w)
