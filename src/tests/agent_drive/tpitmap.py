# The game's pit lane drawn over the real map (OpenStreetMap raceway lines and buildings): python tpitmap.py ids|all  -> shots/pitmap_<id>.png
# grey: real buildings; blue: real raceway lines; black: game track edges; red: game pit road edges (purple below ground); green: pit wall; orange: outer wall and boxes; teal: speed limit lines and the ends of the pit wall; light grey: track walls; metres along the lap every 50 m
import sys,json,math,os;from h import *
from PIL import Image,ImageDraw
SRC=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JS=r"""()=>__t.ev(`(()=>{const o=[],r=v=>[+v[0].toFixed(1),+v[1].toFixed(1)];const at=(i,l)=>r([PX[i]-Math.sin(HD[i])*l*PS,PZ[i]+Math.cos(HD[i])*l*PS]);
 const A=-Math.round(760/DS),B=Math.round(1060/DS);for(let k=A;k<=B;k++){const i=(k+N)%N;o.push([k*DS,at(i,0),at(i,HWI[i]),at(i,-HWI[i]),PRC[i]>0&&PWI[i]>0?at(i,PWI[i]):0,at(i,PS>0?WR_[i]:WL_[i]),at(i,-(PS>0?WL_[i]:WR_[i]))])}
 const q=[];for(let k=0;k<QN;k++){const f=QS[k]===PS?1:-1;q.push([k*DS,r(qAt(k,0)),r(qAt(k,-HWP)),r(qAt(k,HWP)),PIT.own(k)?r(qAt(k,-f*(HWP+.35))):0,r(qAt(k,f*QO[k])),QV[k]<-.4?1:0])}
 return{ps:PS,o,q,box:QB.map(k=>r(qAt(k,BOXO))),marks:[QL0,QL1,PIT.EM,PIT.XM].map(k=>[r(qAt(k,-4)),r(qAt(k,6))])}})()`)"""
async def main(b):
    for t in (IDS if sys.argv[1]=='all' else sys.argv[1].split(',')):
        pg=await load(b,t);r=await pg.evaluate(JS);await pg.close()
        O=r['o'];Q=r['q'];c=[o[1] for o in Q]
        x0=min(p[0] for p in c)-70;x1=max(p[0] for p in c)+70;y0=min(p[1] for p in c)-70;y1=max(p[1] for p in c)+70
        # rotate so that the pit straight runs left to right
        a=[c[-1],c[0]];h=math.atan2(a[0][1]-a[1][1],a[0][0]-a[1][0]);ca,sa=math.cos(-h),math.sin(-h);R=lambda p:(p[0]*ca-p[1]*sa,p[0]*sa+p[1]*ca)
        q=[R(p) for p in c];x0=min(p[0] for p in q)-60;x1=max(p[0] for p in q)+60;y0=min(p[1] for p in q)-75;y1=max(p[1] for p in q)+75
        k=min(1900/(x1-x0),1400/(y1-y0));W=int((x1-x0)*k);H=int((y1-y0)*k);im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);T=lambda p:((R(p)[0]-x0)*k,(R(p)[1]-y0)*k)
        e=SRC+f'/env/{t}.js'
        if os.path.exists(e):
            s=open(e,encoding='utf-8').read();s=s[s.index(']=')+2:].strip().rstrip(';');E=json.loads(s)
            for B_ in E['b']:
                f=B_[3];P=[T((f[i],-f[i+1])) for i in range(0,len(f)-1,2)]
                if any(-50<x<W+50 and -50<y<H+50 for x,y in P) and len(P)>2:d.polygon(P,fill={6:(200,220,200)}.get(B_[0],(205,205,205)),outline=(150,150,150));d.text((sum(x for x,y in P)/len(P),sum(y for x,y in P)/len(P)),f'{B_[0]}/{B_[1]:.0f}',fill=(120,120,120))
        f=SRC+f'/cache/{t}.race.json'
        if os.path.exists(f):
            for w in json.load(open(f,encoding='utf-8')):
                if w['tags'].get('sport')=='karting':continue
                P=[T((x,-y)) for x,y in w['pts']]
                if len(P)>1:d.line(P,fill=(40,90,255) if 'tunnel' not in w['tags'] else (200,0,255),width=3)
        for A_,cols in((O,((2,'black'),(3,'black'),(4,(0,150,0)),(5,(170,170,170)),(6,(170,170,170)))),(Q,((2,'red'),(3,'red'),(4,(0,150,0)),(5,(230,150,0))))):
            for j,col in cols:
                for a_,b_ in zip(A_,A_[1:]):
                    if a_[j] and b_[j]:d.line([T(a_[j]),T(b_[j])],fill=(200,0,255) if A_ is Q and a_[6] else col,width=2)
        for p in r['box']:x,y=T(p);d.ellipse((x-4,y-4,x+4,y+4),fill=(255,120,0))
        for p in r['marks']:d.line([T(p[0]),T(p[1])],fill=(0,180,180),width=3)
        for o in O:
            m=round(o[0]/2)*2
            if m%50==0 and abs(o[0]-m)<1.1:x,y=T(o[1]);d.text((x,y),str(int(m)),fill=(0,0,0))
        im.save(SRC+f'/shots/pitmap_{t}.png');print(t,W,H,f'{k:.2f} px/m',pg.errs[:1],flush=True)
run(main)
