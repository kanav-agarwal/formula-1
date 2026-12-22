# steering through the pit lane yourself: python tmanpit.py ids|all [modes]   modes: good (a person following the lane), hands (no steering at all in the lane),
# miss (stays in the fast lane), stay (box called, but drives past the entry), auto (the car does it). Also counts people of any crew run over by a moving car.
import sys;from h import *
from tids import ALL
JS=r"""m=>{const T=__t;T.ev("SET.pitdrv="+(m==='auto'?"'auto'":"'self'")+";raceState='race';car.lap=1;car.box=true;car.miss=false;car.next='S';car.pit=null;for(const b in CREWS)dropCrew(CREWS[b].car);{const i=(PE0-110+N)%N;putCar(car,i,0,Math.min(60,VP[i]));car.prev=i}ai.forEach((c,k)=>{c.pit=null;c.box=k<4;c.next='H';const i=(PE0-150-k*18+2*N)%N;putCar(c,i,0,30);c.prev=i;c.lap=1});lapOn=true;lapValid=true;car.stops=0");
 const L={ev:[],walls:0,sec:null,run:0,worst:0,who:''};let was=0,p0,n=0,wT=[];const X=T.ev(`(()=>{let lastw=0;return{wheel(m){const c=car;let w;
   if(c.pit&&!(m==='stay')){if(m==='hands'&&c.q>PIT.EM+4)return 0;const la=Math.round((5+c.v*.3)/DS),q=Math.min(QN-1,c.q+la);let o=m==='miss'&&c.pit==='in'&&c.q>PIT.EM?laneBase(q):pitWant(c,q,BOXO);const j=c.q+la;let a;if(j<QN)a=qAt(q,o);else{const i=(QI[QN-1]+j-QN+1)%N,l=QS[QN-1]*(HWI[i]-2);a=[PX[i]-Math.sin(HD[i])*l,PZ[i]+Math.cos(HD[i])*l]}w=angDiff(Math.atan2(a[1]-c.z,a[0]-c.x),c.h)*5}
   else{const la=Math.round((8+c.v*.5)/DS),j=(c.idx+la)%N,d=((PE0-c.idx+N)%N)*DS,o=m!=='stay'&&d<200?PS*(HWI[j]-1.6)*Math.min(1,(200-d)/120):0;w=angDiff(Math.atan2(PZ[j]+Math.cos(HD[j])*o-c.z,PX[j]-Math.sin(HD[j])*o-c.x),c.h)*6}
   w=clamp(w,-1,1);return Math.sign(w)*Math.pow(Math.abs(w),1/1.4)},
  crews(){camera.position.set(QX[car.boxAt],5,QZ[car.boxAt]);updateCrews(1/30);let worst=0,who='';for(const b in CREWS){const C=CREWS[b];if(!C.g.visible)continue;for(const k in C.figs){const f=C.figs[k],v=new THREE.Vector3();f.getWorldPosition(v);for(const c of [car,...ai]){if(!c.pit||c.pit==='stop'||c.v<.8)continue;const dx=v.x-c.x,dz=v.z-c.z,lo=dx*Math.cos(c.h)+dz*Math.sin(c.h),la=-dx*Math.sin(c.h)+dz*Math.cos(c.h),e=Math.min(2.7-Math.abs(lo),1.0-Math.abs(la));if(e>worst){worst=e;who=k+(C.car===c?' own ':' other ')+c.pit+' '+lo.toFixed(1)+'/'+la.toFixed(1)}}}}return[worst,who]}}})()`);
 const st=T.ev("()=>[car.pit,car.q,car.ql,car.v,car.wall,car.box,car.stops,car.miss]");
 T.drive(62,{ap:false,ctl:()=>{T.ev('P').wheel=X.wheel(m)},rec:(c,v0,h0,t)=>{const s=st();if(s[0]!==p0){L.ev.push(t.toFixed(1)+':'+(s[0]||'track')+'@q'+s[1]+' ql'+s[2].toFixed(1));p0=s[0]}if(s[4]&&!was)L.walls++;was=s[4];if(n++%4===0){const r=X.crews();if(r[0]>.05)L.run+=1/30;if(r[0]>L.worst){L.worst=r[0];L.who=r[1]}}}});
 L.run=+L.run.toFixed(2);L.worst=+L.worst.toFixed(2);L.box=T.ev('car.box');L.stops=T.ev('car.stops');L.last=T.ev('(car.lastStop||0).toFixed(1)');return L}"""
async def main(b):
    for t in (ALL if sys.argv[1]=='all' else sys.argv[1].split(',')):
        for m in (sys.argv[2] if len(sys.argv)>2 else 'good,hands,miss,stay').split(','):
            pg=await load(b,t,'race',{'gridN':8,'laps':10,'form':False,'vsc':False,'fails':False,'stewards':False,'slot':'pole','assist':'full'})
            await pg.evaluate("()=>__t.drive(1)");r=await pg.evaluate(JS,m)
            print(t,m,'stops',r['stops'],'box',r['box'],r['ev'],'walls',r['walls'],'on crew',r['run'],r['worst'],r['who'],pg.errs[:2],flush=True);await pg.close()
run(main)
