# theoretical lap (speed profiles) against the real 2026 pole for every circuit: python tlap.py ids|all
import sys;from h import *
from tids import ALL
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1]).split(','):
        pg=await load(b,t,'practice',{'traffic':'off'})
        r=await pg.evaluate("""()=>__t.ev(`(()=>{const L=A=>{let s=0;for(let i=0;i<N;i++)s+=DS/A[i];return +s.toFixed(1)};const p=FIA.pole?+FIA.pole.split(':')[0]*60+ +FIA.pole.split(':')[1]:0;let mx=0;for(let i=0;i<N;i++)mx=Math.max(mx,VP[i]);return [L(VL),L(VP),L(VPR)+"(dev "+SMD.toFixed(1)+")",p,+(L(VPR)/(p||1)).toFixed(3),Math.round(mx*3.6),[...turnIdx].map((q,k)=>{let m=99;for(let d=-25;d<=25;d++)m=Math.min(m,VPR[(q+d+N)%N]);return TLAB[k]+':'+Math.round(m*3.6)}).join(' ')]})()`)""")
        print(t,'VL %s VP %s VPR %s pole %s ratio %s vmax %s'%tuple(r[:6]),r[6],flush=True);await pg.close()
run(main)
