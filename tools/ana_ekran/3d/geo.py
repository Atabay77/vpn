import json, math, numpy as np
T=json.load(open('../npm/wa/package/countries-50m.json')); sc,tr=T['transform']['scale'],T['transform']['translate']; arcs=[]
for a in T['arcs']:
    x=y=0; o=[]
    for d in a: x+=d[0]; y+=d[1]; o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(o)
def ring(r):
    o=[]
    for i in r: a=arcs[i] if i>=0 else arcs[~i][::-1]; o+=a if not o else a[1:]
    return o
LAT0,LON0,R,cx,cy=math.radians(20),math.radians(36),516.,540.,917.
def pj(lon,lat,R=R,cx=cx,cy=cy,LAT0=LAT0,LON0=LON0):
    l,p=math.radians(lon)-LON0,math.radians(lat); return cx+R*math.cos(p)*math.sin(l), cy-R*(math.cos(LAT0)*math.sin(p)-math.sin(LAT0)*math.cos(p)*math.cos(l)), math.sin(LAT0)*math.sin(p)+math.cos(LAT0)*math.cos(p)*math.cos(l)
def simp(P,eps):
    if len(P)<3: return P
    a,b=np.array(P[0]),np.array(P[-1]); Q=np.array(P); ab=b-a; L=np.hypot(*ab)
    d=np.abs(ab[0]*(Q-a)[:,1]-ab[1]*(Q-a)[:,0])/L if L>1e-6 else np.hypot(*(Q-a).T); i=int(d.argmax())
    return simp(P[:i+1],eps)[:-1]+simp(P[i:],eps) if d[i]>eps else [P[0],P[-1]]
ID={'tm':'795','de':'276','nl':'528','fi':'246','fr':'250','tr':'792','pl':'616','se':'752'}
CAP={'tm':(58.4,37.95),'de':(10.4,51.1),'nl':(5.3,52.2),'fi':(26.0,63.0),'fr':(2.4,46.7),'tr':(34.0,39.2),'pl':(19.3,52.1),'se':(15.6,61.0),'ru':(41.0,57.0)}
out={}
for g in T['objects']['countries']['geometries']:
    for k,v in ID.items():
        if str(g.get('id')).zfill(3)==v:
            polys=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]; d=''
            for p in polys:
                q=[pj(*c) for c in ring(p[0])]
                if min(z for *_,z in q)<.02: continue
                q=[(x,y) for x,y,_ in q]; xs,ys=zip(*q)
                if (max(xs)-min(xs))*(max(ys)-min(ys))<60: continue
                h=len(q)//2; s=simp(q[:h+1],.55)[:-1]+simp(q[h:],.55); d+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in s[:-1])+'Z'
            out[k]=d
C={k:[round(v,1) for v in pj(*c)[:2]] for k,c in CAP.items()}
M=lambda k: [round(v,1) for v in pj(*CAP[k],R=100,cx=112,cy=112,LAT0=math.radians(33),LON0=math.radians(36))[:2]]
json.dump({'path':out,'pt':C,'mini':{k:M(k) for k in CAP}},open('../r/geo.json','w')); print({k:len(v) for k,v in out.items()},C); print({k:M(k) for k in CAP})
