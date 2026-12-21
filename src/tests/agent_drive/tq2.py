# around given pit-road metres (after the second limit line): python tq2.py id m1,m2,...
import sys;from h import *
async def main(b):
    pg=await load(b,sys.argv[1])
    r=await pg.evaluate("ms=>__t.ev(`(()=>{const o=['QN '+QN+' L1 '+QL1+' EM '+PIT.EM+' XM '+PIT.XM+' PS '+PS];for(const m of [${ms}]){const q=Math.round(QL1+m/DS);for(let k=q-3;k<=q+3;k+=1){if(k<0||k>=QN)continue;const i=QI[k],T=PIT.T[QS[k]===PS?0:1];o.push(m+' q'+k+' i'+i+' C '+(isNaN(QC[k])?'-':QC[k].toFixed(1))+' QS '+QS[k]+' h '+HWI[i].toFixed(1)+' QL '+QL[k].toFixed(1)+' QO '+QO[k].toFixed(1)+' own '+(+PIT.own(k))+' | Tc '+T.c[i].toFixed(1)+' Tw '+T.w[i].toFixed(1)+' To '+T.o[i].toFixed(1)+' WL '+WL_[i].toFixed(1)+' WR '+WR_[i].toFixed(1))}}return o.join('\\\\n')})()`)",sys.argv[2])
    print(r);await pg.close()
run(main)
