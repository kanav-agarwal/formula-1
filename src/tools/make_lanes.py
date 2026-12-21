# the real pit lane as driven, every team's box, the speed limit lines and the track's elevation, from measured car positions:
# python tools/make_lanes.py ids|all [plot]   (cache/gps from fetch_gps.py) -> cache/lanes/<id>.json and shots/lane_<id>.png
import json,math,os,sys,pickle
import numpy as np
from pit_shapes import T,S
from gps_fit import fit,near
os.makedirs(S+'/cache/lanes',exist_ok=True)
def arc(P):return np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
def project(p,C):# position along polyline C and signed distance (right of travel = +)
    A=C[:-1];D=np.diff(C,axis=0);L=np.hypot(*D.T);u0=arc(C);out=[]
    for q in p:
        w=q-A;t=np.clip((w*D).sum(1)/np.maximum(L**2,1e-9),0,1);e=w-D*t[:,None];d=(e**2).sum(1);k=d.argmin();out.append((u0[k]+t[k]*L[k],math.sqrt(d[k])*(-1 if D[k,0]*e[k,1]-D[k,1]*e[k,0]>0 else 1)))
    return np.array(out)
def smooth(u,p,g,bw):
    o=np.empty((len(g),p.shape[1]))
    for i,x in enumerate(g):
        b=bw
        while True:
            w=np.exp(-.5*((u-x)/b)**2);
            if (w>.1).sum()>=4 or b>60:break
            b*=1.4
        X=np.c_[np.ones(len(u)),u-x];W=w[:,None]*X;o[i]=np.linalg.solve(X.T@W+np.eye(2)*1e-6,W.T@p)[0]
    return o
def run(t,plot):
    i=t['id'];G=json.load(open(f'{S}/cache/gps/{i}.json'));ck=f'{S}/cache/lanes/{i}.fit';src=os.path.getmtime(f'{S}/cache/gps/{i}.json')
    if os.path.exists(ck) and os.path.getmtime(ck)>src:r=pickle.load(open(ck,'rb'))
    else:r=fit(t,G);pickle.dump(r,open(ck,'wb'))
    O=r['O'];n=len(O);ds=r['L']/n
    # the outline's own error along the lap: moves measured points so that they keep their distance from the game's track
    off=O[r['j']]-r['p'];s=r['j']*ds;warp=np.zeros((n,2));zp=np.zeros(n);good=np.hypot(*off.T)<15
    for k in range(n):
        d=np.abs(s-k*ds);d=np.minimum(d,r['L']-d);w=np.exp(-.5*(d/12)**2)*good;
        if w.sum()<.5:w=np.exp(-.5*(d/40)**2)
        warp[k]=(w[:,None]*off).sum(0)/w.sum();w=np.exp(-.5*(d/9)**2);w=w if w.sum()>.3 else np.exp(-.5*(d/40)**2);zp[k]=(w*r['z']).sum()/w.sum()
    line=O-warp# the measured racing line, by lap position
    tr=lambda q:(np.array([a[1:3] for a in q],float)*.1)@r['R'].T+r['b']
    runs=[]
    for st in G['stops']:
        p=tr(st['q']);tm=np.array([a[0] for a in st['q']]);d=np.r_[0,np.hypot(*np.diff(p,axis=0).T)]
        # where it stood still longest
        best=(0,0);a=None
        for k in range(1,len(p)):# the pit stop itself: the recording runs from 45 s before the lane to 45 s after it
            if tm[k]<43 or tm[k]>47+st['dur']:continue
            if a is None:a=k
            if math.hypot(*(p[k]-p[a]))>1.5:a=k
            elif tm[k]-tm[a]>best[0]:best=(tm[k]-tm[a],(a+k)//2)
        if best[0]<1.2:continue
        runs.append(dict(team=st['team'],p=p,t=tm,k=best[1],still=best[0]))
    if not runs:print(i,'no stops');return
    # pit part of each run: from the last time it was on the racing line before the stop to the first time after
    P=[];
    for q in runs:
        j=near(q['p'],line);dl=np.hypot(*(q['p']-line[j]).T);k=q['k'];a=k
        while a>0 and not(dl[a]<2.5 and dl[max(0,a-5)]<3.5 and dl[max(0,a-9)]<3.5 and math.hypot(*(q['p'][a]-q['p'][k]))>60):a-=1
        b=k
        while b<len(dl)-1 and not(dl[b]<2.5 and dl[min(len(dl)-1,b+5)]<3.5 and dl[min(len(dl)-1,b+9)]<3.5 and math.hypot(*(q['p'][b]-q['p'][k]))>60):b+=1
        q['a'],q['b']=a,b;q['dl']=dl;q['j']=j
    runs.sort(key=lambda q:arc(q['p'][q['a']:q['b']+1])[-1]);base=runs[len(runs)//2];C=base['p'][max(0,base['a']-6):base['b']+7];keep=np.r_[True,np.hypot(*np.diff(C,axis=0).T)>1];C=C[keep]
    for it in range(4):
        U=[];Q=[]
        for q in runs:
            pp=q['p'][max(0,q['a']-6):q['b']+7];pr=project(pp,C);m=np.abs(pr[:,1])<(25 if it==0 else 8);U.append(pr[m,0]);Q.append(pp[m])
        U=np.concatenate(U);Q=np.vstack(Q);g=np.arange(0,arc(C)[-1]+.1,3);C=smooth(U,Q,g,5 if it<3 else 3.5)
    u=arc(C);jc=near(C,line);dc=np.hypot(*(C-line[jc]).T)
    # monotone lap position along the lane: trust the nearest point only where the lane runs close beside the track
    sc=jc*ds;sc=np.where(sc>r['L']/2,sc-r['L'],sc)
    boxes={};
    for q in runs:boxes[q['team']]=float(project(q['p'][q['k']][None],C)[0,0])
    bm=np.median(list(boxes.values()));kb=int(np.argmin(np.abs(u-bm)))
    ang=lambda k:abs(math.sin(math.atan2(*(C[min(len(C)-1,k+1)]-C[max(0,k-1)])[::-1])-math.atan2(*(line[(jc[k]+1)%n]-line[jc[k]-1])[::-1])));on=lambda k:dc[k]<2.2 and ang(k)<.2# beside the racing line and parallel to it, not crossing it
    a=kb
    while a>0 and not on(a):a-=1
    b=kb
    while b<len(dc)-1 and not on(b):b+=1
    # speed against position along the lane
    V=[]
    for q in runs:
        pr=project(q['p'],C);du=np.diff(pr[:,0]);dt=np.diff(q['t']);ok=(dt>.05)&(np.abs(pr[1:,1])<6);V+=[((pr[k,0]+pr[k+1,0])/2,du[k]/dt[k],q['team']) for k in np.where(ok)[0]]
    vu=np.array([v[0] for v in V]);vv=np.array([v[1] for v in V]);lim=60 if i=='mc-1929' else 80;lv=lim/3.6
    med=lambda x:np.median(vv[np.abs(vu-x)<9]) if (np.abs(vu-x)<9).sum()>2 else np.nan
    pm=np.array([med(x) for x in u]);k=kb
    bl=min(boxes.values());bh=max(boxes.values())
    k=int(np.argmin(np.abs(u-(bl-20))))
    while k>0 and not(pm[k]>lv*1.12):k-=1
    l0=u[k];k=int(np.argmin(np.abs(u-(bh+20))))
    while k<len(u)-1 and not(pm[k]>lv*1.12):k+=1
    l1=u[k]
    # into the game's frame
    W=warp[jc].copy()
    far=dc>25
    if far.any():
        idx=np.arange(len(u));W=np.c_[np.interp(idx,idx[~far],W[~far,0]),np.interp(idx,idx[~far],W[~far,1])]
    W=np.c_[np.convolve(np.pad(W[:,0],8,'edge'),np.ones(17)/17,'valid'),np.convolve(np.pad(W[:,1],8,'edge'),np.ones(17)/17,'valid')];G2=C+W
    side=project(C[kb][None],line)[0,1]
    out=dict(id=i,side=1 if side>0 else -1,path=[[round(float(x),1),round(float(y),1)] for x,y in G2[a:b+1]],s0=float(sc[a]),s1=float(sc[b]),box={k:round(v-u[a],1) for k,v in sorted(boxes.items(),key=lambda e:e[1])},lim=[round(float(l0-u[a]),1),round(float(l1-u[a]),1)],len=float(u[b]-u[a]),off=float(abs(side)),z=[round(float(v),2) for v in zp[::max(1,round(16/ds))]],zd=max(1,round(16/ds))*ds)
    json.dump(out,open(f'{S}/cache/lanes/{i}.json','w'))
    print(i,f"fit {r['err'][0]:.1f} side {'R' if side>0 else 'L'} offset {abs(side):.1f} lap {sc[a]:.0f}..{sc[b]:.0f} len {out['len']:.0f} limit {out['lim']} boxes {bl-u[a]:.0f}..{bh-u[a]:.0f} at lap {sc[int(np.argmin(np.abs(u-bl)))]:.0f}..{sc[int(np.argmin(np.abs(u-bh)))]:.0f}",{k[:8]:round(v-u[a]) for k,v in sorted(boxes.items(),key=lambda e:e[1])},flush=True)
    if plot:
        from PIL import Image,ImageDraw
        A=G2[a:b+1];c=A[int(len(A)*.35)]-A[int(len(A)*.65)];h=math.atan2(-c[1],-c[0]);R=np.array([[math.cos(h),math.sin(h)],[math.sin(h),-math.cos(h)]]);q=A@R.T;lo=q.min(0)-50;hi=q.max(0)+50;k=min(1900/(hi[0]-lo[0]),1000/(hi[1]-lo[1]));im=Image.new('RGB',(int((hi[0]-lo[0])*k),int((hi[1]-lo[1])*k)),'white');d=ImageDraw.Draw(im);M=lambda p:[tuple(x) for x in ((np.asarray(p,float)@R.T-lo)*k)]
        e=f'{S}/env/{i}.js'
        if os.path.exists(e):
            E=json.loads((lambda s:s[s.index(']=')+2:].strip().rstrip(';'))(open(e,encoding='utf-8').read()))
            for B in E['b']:
                f=B[3];z=M([[f[m],f[m+1]] for m in range(0,len(f)-1,2)])
                if len(z)>2 and any(-99<x<im.width+99 and -99<y<im.height+99 for x,y in z):d.polygon(z,fill=(215,215,215),outline=(150,150,150))
        f=f'{S}/cache/{i}.race.json'
        if os.path.exists(f):
            for w in json.load(open(f,encoding='utf-8')):
                if w['tags'].get('sport')!='karting' and len(w['pts'])>1:d.line(M(w['pts']),fill=(90,130,255) if 'tunnel' not in w['tags'] else (200,0,255),width=2)
        d.line(M(np.vstack([O,O[:1]])),fill='black',width=2);d.line(M(G2),fill=(255,170,170),width=2);d.line(M(A),fill='red',width=3);us=u-u[a]
        for nme,v in out['box'].items():
            m=M(G2[[int(np.argmin(np.abs(us-v)))]])[0];d.ellipse([m[0]-5,m[1]-5,m[0]+5,m[1]+5],fill=(255,120,0));d.text((m[0]-4,m[1]+9),nme[:2],fill='black')
        for v in out['lim']:m=M(G2[[int(np.argmin(np.abs(us-v)))]])[0];d.line([m[0],m[1]-18,m[0],m[1]+18],fill=(0,140,0),width=3)
        for v in range(-800,1200,100):m=M(O[[int(v/ds)%n]])[0];d.text(m,str(v),fill='black')
        im.save(f'{S}/shots/lane_{i}.png')
if __name__=='__main__':
    for t in T:
        f=f"{S}/cache/gps/{t['id']}.json"
        if (sys.argv[1]=='all' or t['id'] in sys.argv[1].split(',')) and os.path.exists(f) and json.load(open(f))['stops']:run(t,len(sys.argv)>2)
