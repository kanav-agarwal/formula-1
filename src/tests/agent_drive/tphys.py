# how the car behaves: acceleration, braking, cornering at each help level, full laps with the throttle held down. python tphys.py id
import sys;from h import *
A=r"""()=>__t.ev(`(()=>{const out={};let best=0,bl=0,run=0;for(let i=0;i<2*N;i++){if(Math.abs(KA[i%N])<.0008){run++;if(run>bl){bl=run;best=i-run+1}}else run=0}best%=N;
 const st=()=>{const j=(car.idx+Math.round((8+car.v*.3)/DS))%N;return clamp(angDiff(Math.atan2(PZ[j]-car.z,PX[j]-car.x),car.h)*6,-1,1)};const put=(i,v)=>{putCar(car,(i+N)%N,0,v);car.temp=95;car.bt=450;car.wear=0;car.bat=1};
 for(const h of ['full','light','off']){SET.stab=h;SET.assist='off';put(best,0);let t=0,x=0;const m={};while(t<14&&x<bl*DS-30){phys(car,1,0,st(),1/120,true);t+=1/120;x+=car.v/120;for(const k of[100,200,300])if(car.v*3.6>=k&&!m[k])m[k]=+t.toFixed(2)}out['0-100/200/300 '+h]=JSON.stringify(m)}
 put(best,83.3);{let d=0,t=0,pk=0;while(car.v>1&&t<9){const v=car.v;phys(car,0,1,st(),1/120,false);SET.stab='full';d+=car.v/120;t+=1/120;pk=Math.max(pk,(v-car.v)*120/9.81)}out['300-0 full help']=d.toFixed(0)+' m, '+t.toFixed(2)+' s, peak '+pk.toFixed(1)+' g'}
 for(const V of[22,45,70])for(const h of ['full','light','off']){SET.stab=h;let i=best;put(i,V);let mo=0,sp=0,t=0;const x0=car.v;while(t<2.5){const s=t<.4?.8*t/.4:.8;SURF0=1;const v=phys(car,t<.8?.35:1,0,s,1/120,false);mo=Math.max(mo,Math.abs(car.os||0));if(Math.abs(car.yaw)>1.1)sp=1;t+=1/120;if(Math.abs(car.lat)>HWI[car.idx])break}out['corner '+V+' m/s then full throttle, '+h]='v '+car.v.toFixed(0)+' slide '+(mo*57.3).toFixed(1)+' deg'+(sp?' SPIN':'')+' after '+t.toFixed(1)+' s'}
 return out})()`)"""
async def main(b):
    t=sys.argv[1];pg=await load(b,t,'practice',{'traffic':'off'});r=await pg.evaluate(A)
    for k,v in r.items():print('  ',k,':',v)
    print(pg.errs[:2]);await pg.close()
    for a,s in(('brake','full'),('brake','light'),('brake','off')):
        pg=await load(b,t,'practice',{'traffic':'off','assist':a,'stab':s})
        print(t,'throttle held, auto brake, help',s,await pg.evaluate("""()=>{const T=__t;let mo=0,sp=0,w=0,off=0,os=0,n=0;T.drive(150,{rec:c=>{T.P.gas=1;n++;mo=Math.max(mo,Math.abs(c.os||0));if(Math.abs(c.os||0)>.03)os++;if(Math.abs(c.yaw)>1.1)sp++;if(c.wall)w++;if(T.surfAt(c))off++}});return JSON.stringify({lap:T.laps.map(l=>+l.t.toFixed(2)),slideMax:+(mo*57.3).toFixed(1),sliding:(100*os/n).toFixed(1)+'%',spin:sp,wall:w,off})}"""),pg.errs[:1],flush=True);await pg.close()
run(main)
