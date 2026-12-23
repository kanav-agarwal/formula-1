# how smooth the road is: python tbump.py ids|all
# wob: rms and worst height error (mm) against the same road smoothed over a few metres; g: vertical load (in g) of a car at racing speed, 99% and worst
import sys;from h import *
JS=r"""()=>__t.ev(`(()=>{const st=.5,M=Math.floor(N*DS/st),out={};if(!ELV)return JSON.stringify({flat:1});let GW=[0],R=[],W=0,S=0,n=0,at=0;
 for(const off of[-3.5,0,3.5]){const h=new Float64Array(M),V=new Float64Array(M);for(let k=0;k<M;k++){const s=k*st/DS,i=Math.floor(s)%N,j=(i+1)%N,f=s-Math.floor(s);const p=q=>[PX[q]-Math.sin(HD[q])*off,PZ[q]+Math.cos(HD[q])*off],a=p(i),b=p(j);h[k]=BRG&&BRGU[i]&&BRGU[j]?BRG.h:Hs(a[0]*(1-f)+b[0]*f,a[1]*(1-f)+b[1]*f);V[k]=VP[i]}
  const sm=(a,sg)=>{const K=Math.ceil(sg*3/st),w=[];let t=0;for(let k=-K;k<=K;k++){w.push(Math.exp(-.5*(k*st/sg)**2));t+=w[w.length-1]}return a.map((_,i)=>{let s=0;for(let k=-K;k<=K;k++)s+=a[(i+k+M)%M]*w[k+K];return s/t})};
  const b=sm(h,6);for(let k=0;k<M;k++){const e=Math.abs(h[k]-b[k])*1000;S+=e*e;n++;if(e>W){W=e;at=k*st}}
  const c=sm(h,1.5),D=6;/* felt over about 3 m, a car's wheelbase */for(let k=0;k<M;k++){const g=Math.abs(V[k]**2*(c[(k+D)%M]-2*c[k]+c[(k-D+M)%M])/(D*st)**2/9.81);R.push(g);if(g>GW[0])GW=[g,Math.round(k*st),off]}}
 R.sort((a,b)=>a-b);const lo=Math.min(...ELV),hi=Math.max(...ELV);return JSON.stringify({rms:+Math.sqrt(S/n).toFixed(1),worst:Math.round(W),at:Math.round(at),g99:+R[Math.floor(R.length*.99)].toFixed(2),gmax:+R[R.length-1].toFixed(2),gat:GW.slice(1),climb:Math.round(hi-lo)})})()`)"""
async def main(b):
    ids=IDS if sys.argv[1]=='all' else sys.argv[1].split(',')
    for t in ids:
        try:
            pg=await load(b,t);print(t,await pg.evaluate(JS),pg.errs[:1] or '',flush=True);await pg.close()
        except Exception as e:print(t,'FAIL',str(e)[:200],flush=True)
run(main)
