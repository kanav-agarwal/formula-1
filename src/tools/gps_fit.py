# lines the measured car positions (cache/gps) up with the outlines in tracks.js: python tools/gps_fit.py ids|all
import json,math,os,sys
import numpy as np
from pit_shapes import T,S
def dense(P,st=2.0):
    P=np.asarray(P,float);Q=np.vstack([P,P[:1]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];n=int(d[-1]/st);u=np.linspace(0,d[-1],n,endpoint=False)
    return np.c_[np.interp(u,d,Q[:,0]),np.interp(u,d,Q[:,1])],d[-1]
def near(A,B):# index of the nearest B point for every A point
    out=np.empty(len(A),int)
    for k in range(0,len(A),400):a=A[k:k+400];out[k:k+400]=((a[:,None,:]-B[None])**2).sum(2).argmin(1)
    return out
def rigid(A,B):# scale, rotation, shift taking A onto B
    ma,mb=A.mean(0),B.mean(0);a,b=A-ma,B-mb;s=(a[:,0]*b[:,0]+a[:,1]*b[:,1]).sum();t=(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum();th=math.atan2(t,s);sc=math.hypot(s,t)/(a**2).sum()
    R=sc*np.array([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]]);return R,mb-R@ma,sc,th
def fit(t,G):
    O,L=dense(t['pts'],4);g=np.array([q[1:3] for l in G['laps'] for q in l['q']],float)*.1;gz=np.array([q[3] for l in G['laps'] for q in l['q']])*.1
    best=None
    for th0 in np.arange(0,2*math.pi,math.pi/18):
        c,s=math.cos(th0),math.sin(th0);R=np.array([[c,-s],[s,c]]);g0=g[::6];b=O.mean(0)-R@((g.min(0)+g.max(0))/2);b+= (O.min(0)+O.max(0))/2-O.mean(0)
        for k in range(25):
            p=g0@R.T+b;j=near(p,O);R,b,sc,th=rigid(g0,O[j])
        e=np.sqrt(((g0@R.T+b-O[near(g0@R.T+b,O)])**2).sum(1)).mean()
        if best is None or e<best[0]-.01:best=(e,R,b,sc,th)
    e,R,b,sc,th=best
    for k in range(20):p=g@R.T+b;d=np.hypot(*(p-O[near(p,O)]).T);w=d<np.percentile(d,90);R,b,sc,th=rigid(g[w],O[near(p[w],O)])
    p=g@R.T+b;j=near(p,O);d=np.hypot(*(p-O[j]).T)
    # direction of travel has to agree
    dj=np.diff(j);fw=((dj>0)&(dj<200)).mean();return dict(R=R,b=b,sc=sc,th=th,err=(d.mean(),np.percentile(d,95),d.max()),p=p,j=j,z=gz,L=L,O=O,fw=fw)
if __name__=='__main__':
    for t in T:
        f=f"{S}/cache/gps/{t['id']}.json"
        if sys.argv[1]!='all' and t['id'] not in sys.argv[1].split(',') or not os.path.exists(f):continue
        G=json.load(open(f));
        if not G['laps']:print(t['id'],'no laps');continue
        r=fit(t,G);print(t['id'],'scale %.4f'%r['sc'],'err mean %.1f p95 %.1f max %.1f'%r['err'],'forward %.2f'%r['fw'],'z %.1f..%.1f'%(r['z'].min(),r['z'].max()),[s['team'][:8] for s in G['stops']][:3])
