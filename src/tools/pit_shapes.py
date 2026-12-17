# lists raceway lines near the start/finish of each circuit as (metres from the start line, metres right of the track centre): python tools/pit_shapes.py ids|all
import json,math,os,sys
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T=open(S+'/tracks.js',encoding='utf-8').read();T=json.loads(T[T.index('window.F1TRACKS=')+16:].strip().rstrip(';'))
def proj(P,cum,L,p):
    best=(1e9,0,0)
    for i in range(len(P)):
        a=P[i];b=P[(i+1)%len(P)];dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
        if l<.01:continue
        t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l/l));x=p[0]-a[0]-t*dx;y=p[1]-a[1]-t*dy;d=math.hypot(x,y)
        if d<best[0]:best=(d,cum[i]+t*l,(-1 if dx*y-dy*x>0 else 1)*d)
    s=best[1];return (s if s<L/2 else s-L),best[2]
def load(t):
    P=t['pts'];cum=[0]
    for i in range(len(P)):cum.append(cum[-1]+math.hypot(P[(i+1)%len(P)][0]-P[i][0],P[(i+1)%len(P)][1]-P[i][1]))
    return P,cum,cum[-1]
if __name__=='__main__':
    for t in T:
        if sys.argv[1]!='all' and t['id'] not in sys.argv[1].split(','):continue
        f=f"{S}/cache/{t['id']}.race.json"
        if not os.path.exists(f):print(t['id'],'no data');continue
        P,cum,L=load(t);print('==',t['id'],round(L))
        for w in json.load(open(f,encoding='utf-8')):
            q=[proj(P,cum,L,p) for p in w['pts']];near=[x for x in q if abs(x[0])<900]
            if not near or max(abs(x[1]) for x in near)<5 and len(sys.argv)<3:continue
            print(' ',w['id'],{k:v for k,v in w['tags'].items() if k in('name','raceway','service','highway','oneway','area','sport')},' '.join(f'{round(a)}:{b:.0f}' for a,b in q[::max(1,len(q)//30)]))
