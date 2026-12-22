import json, math, numpy as np
T=json.load(open('../../v4/npm/wa/package/countries-50m.json')); sc,tr=T['transform']['scale'],T['transform']['translate']; arcs=[]
for a in T['arcs']:
    x=y=0; o=[]
    for d in a: x+=d[0]; y+=d[1]; o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(o)
def ring(r):
    o=[]
    for i in r: a=arcs[i] if i>=0 else arcs[~i][::-1]; o+=a if not o else a[1:]
    return o
def simp(P,eps):
    if len(P)<3: return P
    a,b=np.array(P[0]),np.array(P[-1]); Q=np.array(P); ab=b-a; L=np.hypot(*ab)
    d=np.abs(ab[0]*(Q-a)[:,1]-ab[1]*(Q-a)[:,0])/L if L>1e-6 else np.hypot(*(Q-a).T); i=int(d.argmax())
    return simp(P[:i+1],eps)[:-1]+simp(P[i:],eps) if d[i]>eps else [P[0],P[-1]]
ID={'tm':'795','de':'276','tr':'792'}
LL={'tm':(59.2,39.2),'dw':(58.4396,40.2525),'de':(10.4,51.1),'nl':(5.3,52.2),'fi':(26.0,62.5),'fr':(2.4,46.7),'tr':(34.0,39.2),'pl':(19.3,52.1),'se':(15.6,60.0)}
out={}
for nm,la0,lo0 in(('A',20,36),('B',30,41)):
    A0,O0=math.radians(la0),math.radians(lo0); R=499.2
    def pj(lon,lat):
        l,p=math.radians(lon)-O0,math.radians(lat); return 500+R*math.cos(p)*math.sin(l),500-R*(math.cos(A0)*math.sin(p)-math.sin(A0)*math.cos(p)*math.cos(l)),math.sin(A0)*math.sin(p)+math.cos(A0)*math.cos(p)*math.cos(l)
    P={}
    for g in T['objects']['countries']['geometries']:
        for k,v in ID.items():
            if str(g.get('id')).zfill(3)==v:
                d=''
                for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
                    q=[pj(*c)[:2] for c in ring(p[0])]; xs,ys=zip(*q)
                    if (max(xs)-min(xs))*(max(ys)-min(ys))<50: continue
                    h=len(q)//2; s=simp(q[:h+1],.7)[:-1]+simp(q[h:],.7); d+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in s[:-1])+'Z'
                P[k]=d
    out[nm]={'p':P,'c':{k:[round(v,1) for v in pj(*c)[:2]] for k,c in LL.items()}}
json.dump(out,open('../r/geo5.json','w'),separators=(',',':')); print({n:{k:len(v) for k,v in o['p'].items()} for n,o in out.items()}); print(out['A']['c']); print(out['B']['c'])
