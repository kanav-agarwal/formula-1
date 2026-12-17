# the game's pit lane against the real one, for every circuit: python tpitshape.py ids|all
import sys,json;from h import *
JS=r"""()=>__t.ev(`(()=>{const g=i=>{const s=i>N/2?i-N:i;return Math.round(s*DS)};let L=0,d=0,n=0,mx=0,fold=0,sl=0,t=0;const prof=[];
 for(let o=0;o<pOff(PX2);o++){const i=(PE0+o)%N,j=(i+1)%N,p=k=>[PX[k]-Math.sin(HD[k])*PRC[k]*PS,PZ[k]+Math.cos(HD[k])*PRC[k]*PS],a=p(i),b=p(j),l=Math.hypot(b[0]-a[0],b[1]-a[1]);L+=l;const f=(b[0]-a[0])*Math.cos(HD[i])+(b[1]-a[1])*Math.sin(HD[i]);if(f<=.15)fold++;sl=Math.max(sl,Math.abs(PRC[j]-PRC[i])/DS);
  if(RPIT){const e=Math.abs(PRC[i]-Math.max(HWI[i]-1.6,rOff(i>N/2?i-N:i)));d+=e;n++;mx=Math.max(mx,e)}if(o%40===0)prof.push(g(i)+':'+PRC[i].toFixed(0)+(PWI[i]>0?'w':'')+'/'+PWO[i].toFixed(0))}
 return{side:PS>0?'R':'L',real:!!RPIT,row:g((PB0-60+N)%N)+'..'+g((PB0+N)%N),in_:g(PE0),lim:g(PE1),end:g(PX0),merge:g(PX2),yield_:g(PXa),len:Math.round(L),avgDiff:n?+(d/n).toFixed(1):null,maxDiff:+mx.toFixed(0),fold,slope:+sl.toFixed(2),minV:Math.round(Math.min(...PVM.slice?[...PVM].filter((v,i)=>pRegion(i)):[0])*3.6),loss:PITLOSS,prof}})()`)"""
async def main(b):
    import time
    for t in (IDS if sys.argv[1]=='all' else sys.argv[1].split(',')):
        
        try:pg=await load(b,t)
        except Exception as e:print(t,'FAIL');continue
        r=await pg.evaluate(JS);pr=r.pop('prof');print(t,json.dumps(r),pg.errs[:2]);
        if len(sys.argv)>2:print('   ',' '.join(pr))
        await pg.close()
run(main)
