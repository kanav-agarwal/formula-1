# slipstream: speed gained behind another car on the main straight, by distance, and how long real races spend in a tow. python ttow.py id
import sys;from h import *
async def main(b):
    t=sys.argv[1];pg=await load(b,t,'race',{'gridN':21})
    print(t,await pg.evaluate("""()=>__t.ev(`(()=>{const out=[];const S=[...ai];const o=S[0];raceState='race';let best=0,bl=0,run=0;for(let i=0;i<2*N;i++){if(Math.abs(KA[i%N])<.0008){run++;if(run>bl){bl=run;best=i-run+1}}else run=0}best%=N;
      const L=Math.min(900,bl*DS-40);for(const gap of [0,10,20,40,70]){for(const c of S){c.out=c!==o||!gap;c.gone=c.out}
       const put=(c,i,v)=>{putCar(c,(i+N)%N,0,v);c.v=v;c.lat=0;c.h=HD[(i+N)%N];c.pit=null;c.sm=false;c.tow=0;c.wear=0;c.bat=0;c.sv=c.yaw=0};
       put(car,best+3,60);let x=0;const T=[];while(x<L){if(gap){const j=(car.idx+Math.round(gap/DS))%N;o.idx=j;o.lat=car.lat;o.v=car.v;o.pit=null}towTick(1/120);const j=(car.idx+8)%N;phys(car,1,0,clamp(angDiff(Math.atan2(PZ[j]-car.z,PX[j]-car.x),car.h)*6,-1,1),1/120,false);x+=car.v/120}
       out.push('gap '+gap+' m: '+(car.v*3.6).toFixed(1)+' km/h, tow '+car.tow.toFixed(2))}return [Math.round(L)+' m',...out].join(' | ')})()`)"""));await pg.close()
    pg=await load(b,t,'race',{'gridN':21,'laps':3})
    print(await pg.evaluate("""()=>{const T=__t;let n=0,w=0,p=0,k=new Set(),mx=0;T.drive(150,{ap:true,rec:c=>{for(const a of T.ai){n++;if((a.tow||0)>.25)w++}p+=(c.tow||0)>.25?1:0}});return 'race: AI in a tow '+(100*w/n).toFixed(0)+'% of the time, player '+(100*p/(150*120)).toFixed(0)+'%'}"""),await pg.evaluate("()=>__t.ev(`CLIP?(CLIP.a===car?'YOU':CLIP.a.code)+' passes '+(CLIP.b===car?'YOU':CLIP.b.code)+' for P'+CLIP.pos:'no clip'`)"),pg.errs[:2]);await pg.close()
run(main)
