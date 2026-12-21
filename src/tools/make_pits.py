# builds pits.js: every circuit's real pit lane as a path of its own, the teams' boxes, the speed limit lines, and the track's elevation.
# python tools/make_pits.py [plot]   needs cache/<id>.race.json (fetch_pits.py) and cache/gps + cache/lanes (fetch_gps.py, make_lanes.py)
# Shape: OpenStreetMap ways W (in driving order), or the measured car positions where the map is missing or poor (W = None). Boxes, limit lines and elevation are measured.
import json,math,os,sys
import numpy as np
from pit_shapes import T,S
from make_lanes import arc,project
W={'cn-2004':None,'jp-1962':[120917578],'us-2022':[1017340352],'ca-1978':[413000959],'mc-1929':None,'es-1991':[33742214,178416729,178416733],'at-1969':[289111668],'gb-1948':[227902927],'be-1925':[323851541],'hu-1986':[231417580],
 'nl-1948':[38144527],'it-1922':[38168747],'es-2026':None,'az-2016':[1513267145],'sg-2008':[100484287],'us-2012':[514836373],'mx-1962':[638504647,772763791],'br-1940':[33779109],'us-2023':[1223479152],'qa-2004':[1037707300,196193732],
 'ae-2009':[176695254,176695255,176695253],'bh-2002':[187123422],'sa-2021':[1121870473,1257884704,1257884703],'au-1953':None}
TRIM={'cn-2004':(45,0),'mc-1929':(14,0),'es-2026':(12,0),'au-1953':(14,12)}# metres cut off the ragged ends of measured lanes
TUN={'ae-2009':176695255}
ORD=['McLaren','Mercedes','Red Bull Racing','Ferrari','Williams','Racing Bulls','Aston Martin','Haas F1 Team','Audi','Alpine','Cadillac']
OLD=['McLaren','Ferrari','Red Bull Racing','Mercedes','Aston Martin','Alpine','Haas F1 Team','Racing Bulls','Williams','Kick Sauber']
def resample(P,st):u=arc(P);n=max(2,int(round(u[-1]/st))+1);g=np.linspace(0,u[-1],n);return np.c_[np.interp(g,u,P[:,0]),np.interp(g,u,P[:,1])]
def sm(P,k):# running mean that keeps both ends
    Q=P.copy()
    for i in range(len(P)):r=min(k,i,len(P)-1-i);Q[i]=P[i-r:i+r+1].mean(0)
    return Q
R=[];EL=[]
for t in T:
    i=t['id'];J=json.load(open(f'{S}/cache/lanes/{i}.json'));O=np.array(t['pts'],float);Oc=resample(np.vstack([O,O[:1]]),4);L=arc(Oc)[-1];f=f'{S}/cache/{i}.race.json';ways={w['id']:w for w in json.load(open(f,encoding='utf-8'))} if os.path.exists(f) else {}
    if W[i]:
        P=[]
        for k in W[i]:
            q=ways[k]['pts'];
            if P and math.dist(P[-1],q[0])>math.dist(P[-1],q[-1]):q=q[::-1]
            P+=q if not P else q[1:]
        P=resample(np.array(P,float),4)
        if 'tun' in J:pass
        # the outline against the mapped track: shift the lane by the same amount, so that its distance from the track is the mapped one
        tr=[resample(np.array(w['pts'],float),4) for k,w in ways.items() if k not in W[i] and w['tags'].get('sport')!='karting' and 'pit' not in json.dumps(w['tags']).lower() and len(w['pts'])>1]
        H=np.arctan2(*(np.roll(Oc,-1,0)-np.roll(Oc,1,0)).T[::-1]);off=np.full((len(Oc),2),np.nan)
        if tr:
            C=np.vstack(tr);hC=np.concatenate([np.arctan2(*np.gradient(q,axis=0).T[::-1]) for q in tr])
            for k in range(len(Oc)):
                d=np.hypot(*(C-Oc[k]).T)+30*(np.abs(np.sin(hC-H[k]))>.35);m=d.argmin()
                if d[m]<11:off[k]=Oc[k]-C[m]
        w=~np.isnan(off[:,0]);idx=np.arange(len(Oc))
        if w.mean()>.5:
            for c in(0,1):off[:,c]=np.interp(idx,idx[w],off[w,c]);off[:,c]=np.convolve(np.r_[off[-8:,c],off[:,c],off[:8,c]],np.ones(17)/17,'valid')
        else:off[:]=0
        j=((P[:,None]-Oc[None])**2).sum(2).argmin(1);P=P+sm(off[j],10)
        # a lane mapped the wrong way round
        bx=project(np.array([J['path'][0],J['path'][-1]]),P)[:,0]
        if bx[0]>bx[1]:P=P[::-1]
    else:
        P=np.array(J['path'],float);u=arc(P);a,b=TRIM.get(i,(0,0));P=P[(u>=a)&(u<=u[-1]-b)];P=resample(P,4)
    P=sm(P,3);u=arc(P);jp=np.array(J['path'],float);ju=arc(jp);at=lambda v:project(np.array([[np.interp(v,ju,jp[:,0]),np.interp(v,ju,jp[:,1])]]),P)[0,0]
    old='Kick Sauber' in J['box'];seq=OLD if old else ORD;k=[(seq.index(n),at(v)) for n,v in J['box'].items()];A=np.polyfit([a for a,b in k],[b for a,b in k],1);have=dict(k)
    b=[have.get(q,A[0]*q+A[1]) for q in range(11)];lim=[at(J['lim'][0]),at(J['lim'][1])];b=np.array(b);o=np.argsort(b);s=b[o]# garages at least 13 m apart
    for _ in range(20):
        for q in range(10):
            g=13-(s[q+1]-s[q])
            if g>0:s[q]-=g/2;s[q+1]+=g/2
    b[o]=s;b=b.tolist();lim[0]=min(lim[0],min(b)-22);lim[1]=max(lim[1],max(b)+18)
    e=project(P[[0,-1]],np.vstack([Oc]))[:,0];s0,s1=[v if v<L/2 else v-L for v in e];kb=int(np.argmin(np.abs(u-b[5])));side=1 if project(P[kb][None],Oc)[0,1]>0 else -1
    d=dict(s=side,p=[[round(float(x),1),round(float(y),1)] for x,y in P[::2]]+([[round(float(P[-1][0]),1),round(float(P[-1][1]),1)]] if len(P)%2==0 else []),b=[round(x,1) for x in b],l=[round(lim[0],1),round(lim[1],1)])
    if i in TUN:q=np.array(ways[TUN[i]]['pts'],float);z=project(q[[0,-1]],P)[:,0];d['t']=[round(float(min(z)),1),round(float(max(z)),1)]
    R.append(f'"{i}":'+json.dumps(d,separators=(',',':')))
    z=np.array(J['z']);m=z.min();EL.append(f'"{i}":'+json.dumps([int(round((v-m)*10)) for v in z],separators=(',',':')))
    print(i,'R' if side>0 else 'L',f'lap {s0:.0f}..{s1:.0f} len {u[-1]:.0f} limit {lim[0]:.0f}..{lim[1]:.0f} boxes',[round(x) for x in b],'z range',round(z.max()-m,1),d.get('t',''))
open(S+'/pits.js','w',encoding='utf-8',newline='\n').write('// Real pit lanes: shapes from OpenStreetMap (ODbL, © OpenStreetMap contributors) or measured car positions; boxes, speed limit lines and elevation from measured car positions (OpenF1). Made by tools/make_pits.py.\n// s: side (1 right); p: path [x east, y north] in the frame of tracks.js; in metres along it: b: box of each team in championship order, l: speed limit lines, t: tunnel. F1ELEV: height in dm at equal steps round the lap\nwindow.F1PIT={'+',\n'.join(R)+'};\nwindow.F1ELEV={'+',\n'.join(EL)+'};\n')
