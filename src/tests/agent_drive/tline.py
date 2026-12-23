# the AI's racing line against the middle of the road: corners where the line would be slower (should be none), and the lap each speed profile gives: python tline.py ids|all
import sys;from h import *
from tids import ALL
JS=r"""()=>__t.ev(`(()=>{const L=V=>{const F=Float32Array.from(V);for(let r=0;r<2;r++)for(let i=0;i<N;i++){const p=F[(i-1+N)%N];F[i]=Math.min(F[i],Math.sqrt(p*p+2*Math.max(.5,aEngF(p))*DS))}let t=0;for(const v of F)t+=DS/v;return t},bad=[];turnIdx.forEach((c,k)=>{let a=1e9,b=1e9;for(let q=-20;q<=20;q++){const i=(c+q+N)%N;a=Math.min(a,VPR[i]);b=Math.min(b,VP[i])}if(a<b*.97)bad.push('T'+TLAB[k]+' '+Math.round(a*3.6)+'<'+Math.round(b*3.6))});
 let st=0;for(let i=0;i<N;i++)st=Math.max(st,Math.abs(RLO[(i+1)%N]-RLO[i])/DS);return 'line '+L(VPR).toFixed(1)+' middle '+L(VP).toFixed(1)+' pole '+(FIA.pole||'-')+' GS '+GS+' steepest '+st.toFixed(2)+' AIK '+AIK.toFixed(3)+' slower: '+bad.join(', ')})()`)"""
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1]).split(','):
        pg=await load(b,t);print(t,await pg.evaluate(JS),pg.errs[:1] or '',flush=True);await pg.close()
run(main)
