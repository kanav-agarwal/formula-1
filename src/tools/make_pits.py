# builds pits.js (the real pit lane of each circuit) from cache/<id>.race.json: python tools/make_pits.py
# W: OpenStreetMap way ids in driving order, optional extra points (metres from the start line, metres right of the track centre), b: middle of the garages,
# l: pit speed limit lines (b and l are read off the shape; they are not published positions)
import json,math,os;from pit_shapes import T,load,proj,S
W={'cn-2004':dict(w=[107371138],pre=[(-262,2),(-245,10),(-200,30),(-160,42)],b=190,l=(-60,400),lo=-120),'jp-1962':dict(w=[120917578],b=130,l=(-40,480)),'us-2022':dict(w=[1017340352],b=100,l=(-70,290)),
'ca-1978':dict(w=[413000959],b=-130,l=(-300,90)),'mc-1929':dict(w=[850261588,1388331347],b=-150,l=(-340,120),lat=14),'es-1991':dict(w=[33742214,178416729,178416733],b=50,l=(-200,290)),
'at-1969':dict(w=[289111668],b=90,l=(-170,290)),'gb-1948':dict(mx=40,w=[227902927],b=140,l=(-40,320)),'be-1925':dict(w=[323851541],b=110,l=(-60,290)),'hu-1986':dict(w=[231417580],b=130,l=(-60,330)),
'nl-1948':dict(w=[38144527],b=60,l=(-90,235)),'it-1922':dict(w=[38168747],b=120,l=(-110,330)),'es-2026':dict(w=[1552567031],b=-120,l=(-380,140)),'az-2016':dict(w=[1513267145],b=120,l=(-60,270)),
'sg-2008':dict(w=[100484287],b=60,l=(-145,320)),'us-2012':dict(w=[514836373],b=130,l=(-100,380)),'mx-1962':dict(w=[638504647,772763791],b=80,l=(-140,290)),'br-1940':dict(w=[33779109],b=70,l=(-150,265)),
'us-2023':dict(w=[1223479152],b=90,l=(-60,225)),'qa-2004':dict(w=[1037707300,196193732],b=180,l=(-250,440)),'ae-2009':dict(w=[176695254,176695255],b=90,l=(-150,315),hi=392,post=[(430,2)]),'bh-2002':dict(w=[187123422],b=150,l=(-100,410)),'sa-2021':dict(w=[1121870473,1257884704,1257884703],b=130,l=(-40,350))}
R=[]
for t in T:
    i=t['id'];c=W.get(i);f=f"{S}/cache/{i}.race.json"
    if not c or not os.path.exists(f):print(i,'no data');continue
    P,cum,L=load(t);ways={w['id']:w for w in json.load(open(f,encoding='utf-8'))}
    ids=c['w'] or [k for k,w in ways.items() if w['tags'].get('name') in('Pit Lane','pitlane')]
    pts=[]
    for k in ids:
        q=ways[k]['pts'];d=[]
        for a,b in zip(q,q[1:]):
            n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/8));d+=[[a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n] for j in range(n)]
        pts+=[proj(P,cum,L,p) for p in d+[q[-1]]]
    pts=[p for p in pts if abs(p[1])<=c.get('mx',60) and p[0]>=c.get('lo',-9e9) and p[0]<=c.get('hi',9e9)];out=list(c.get('pre',[]))
    for p in pts:
        if not out or out[-1][0]+3<p[0]<out[-1][0]+420:out.append(p)
    out+=c.get('post',[])
    side=1 if sum(p[1] for p in out)>0 else -1
    o=[[round(a),round(max(0,b*side),1)] for a,b in out];k=[o[0]]
    for a,b,n in zip(o,o[1:],o[2:]):# drop points that a straight line already describes
        e=k[-1][1]+(n[1]-k[-1][1])*(b[0]-k[-1][0])/max(1,n[0]-k[-1][0])
        if abs(e-b[1])>.4 or b[0]-k[-1][0]>60:k.append(b)
    k.append(o[-1])
    if 'lat' in c:k=[[a,min(b,c['lat'])] for a,b in k]
    R.append(f'"{i}":'+json.dumps(dict(s=side,b=c['b'],l=c['l'],p=k),separators=(',',':')));print(i,'RIGHT' if side>0 else 'LEFT',len(k),k[:1],k[-1:],'max',max(b for a,b in k))
open(S+'/pits.js','w',encoding='utf-8',newline='\n').write('// Real pit lanes, from OpenStreetMap (ODbL, © OpenStreetMap contributors); made by tools/make_pits.py. s: side (1 right), p: [m from start line, m from track centre]\nwindow.F1PIT={'+',\n'.join(R)+'};\n')
