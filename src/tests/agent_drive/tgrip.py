# lateral grip scale per circuit that makes a simulated flying lap (racing line, full power and braking limits) equal the real 2026 pole: python tgrip.py ids|all
import sys;from h import *
from tids import ALL
JS=r"""(()=>{const X=[],Z=[],H=[],ds=[],k=[];for(let i=0;i<N;i++){X[i]=PX[i]-Math.sin(HD[i])*RLO[i];Z[i]=PZ[i]+Math.cos(HD[i])*RLO[i]}
for(let i=0;i<N;i++){const a=(i+1)%N,b=(i-1+N)%N;H[i]=Math.atan2(Z[a]-Z[b],X[a]-X[b]);ds[i]=Math.hypot(X[a]-X[i],Z[a]-Z[i])}
const raw=[];for(let i=0;i<N;i++){const a=(i+1)%N,b=(i-1+N)%N;raw[i]=angDiff(H[a],H[b])/Math.max(.5,Math.hypot(X[a]-X[b],Z[a]-Z[b]))}
for(let i=0;i<N;i++){let t=0;for(let q=-3;q<=3;q++)t+=raw[(i+q+N)%N];k[i]=Math.abs(t/7)}
const lap=g=>{const V=[];for(let i=0;i<N;i++){const d=k[i]-.0047088*g;V[i]=d>1e-5?Math.min(VMAX,Math.sqrt((20.601*g+BKA*Math.abs(BNK[i]))/d)):VMAX}
 for(let r=0;r<2;r++)for(let i=N-1;i>=0;i--){const n=V[(i+1)%N];V[i]=Math.min(V[i],Math.sqrt(n*n+2*aBrkF(n)*.85*ds[i]))}
 for(let r=0;r<2;r++)for(let i=0;i<N;i++){const p=V[(i-1+N)%N];V[i]=Math.min(V[i],Math.sqrt(p*p+2*Math.max(.1,aEngF(p))*ds[i]))}
 let t=0,m=0;for(let i=0;i<N;i++){t+=ds[i]/V[i];m=Math.max(m,V[i])}return [t,m*3.6]};
const P=FIA.pole?+FIA.pole.split(':')[0]*60+ +FIA.pole.split(':')[1]:0;let a=.6,b=2.5;if(P)for(let q=0;q<40;q++){const c=(a+b)/2;if(lap(c)[0]>P)a=c;else b=c}return [P,+lap(1)[0].toFixed(1),+a.toFixed(3),Math.round(lap(P?a:1)[1]),+SMD.toFixed(1)]})()"""
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1]).split(','):
        pg=await load(b,t,'practice',{'traffic':'off'});print(t,'pole %s lap@1 %s grip %s vmax %s dev %s'%tuple(await pg.evaluate("s=>__t.ev(s)",JS)),flush=True);await pg.close()
run(main)
