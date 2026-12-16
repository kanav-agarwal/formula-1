# cars pushed into the wall or off the track, staged with the real physics: python tpush.py [track]
# prints the race control messages, the hardest wall hit of the victim and its damage
import sys;from h import *
JS=r"""()=>__t.ev(`(()=>{const out={};
const run=(name,lap,set,o={})=>{raceState='race';scMode=null;vscT=0;redMode=false;yellows=[];INCS.length=0;pendDec.length=0;rcAll.length=0;raceT=50;time+=20;giveBack=null;
 let i0=0,bl=0,cur=0;for(let i=0;i<2*N;i++){if(Math.abs(KA[i%N])<1/1500&&VP[i%N]>75&&!pRegion(i%N)){cur++;if(cur>bl){bl=cur;i0=(i-cur+1)%N}}else cur=0}
 if(o.bend){let b=-1,bv=0;for(let i=0;i<N;i++){if(pRegion(i)||VP[i]<40||VP[i]>66)continue;const k=Math.abs(KA[i]);if(k>bv){bv=k;b=i}}i0=(b-Math.round(30/DS)+N)%N}
 const A=ai[0],cs=[car,A];ai.forEach((c,k)=>{c.out=k>0;if(k>0)putCar(c,(i0+N/2+k*8|0)%N,0,0)});
 cs.forEach(c=>{c.out=false;c.crashed=false;c.dmg=0;c.pen=0;c.post=0;c.pdt=null;c.warn=0;c.incT=0;c.failing=0;c.failAt=0;c.cut=0;c.pit=null;c.box=false;c.hitT=-99});
 const put=(c,m,lat,v)=>{putCar(c,(i0+Math.round((20+m)/DS))%N,lat,v);c.lap=lap;c.vw=v;c.latV=0;c.prev=c.idx};
 const e=HWI[i0],W=WR_[i0],ctl=set(put,A,e,W),V=o.V==='car'?car:A;let mw=0,walls=0,off=0;
 for(let k=0;k<420;k++){const dt=1/120;if(Math.abs(KA[(V.idx+5)%N])>1/700)break;time+=dt;raceT+=dt;
  for(const c of cs){if(c.out)continue;const t=ctl(c,k/120)||{};const want=t.lat??c.lat;const st=clamp(((want-c.lat)*.06*(t.q||1)-(c.latV||0)*.03-angDiff(c.h,HD[c.idx])*1.5),-1,1);phys(c,c.v<(t.v||62)?1:0,0,st,dt,false);
   if(c===V){if(c.wall){walls++;mw=Math.max(mw,c.wallV)}if(Math.abs(c.lat)>HWI[c.idx]+1)off++}
   if(c===car&&c.wall&&c.wallV>20)hitDamage(c,(c.wallV-18)*.03);}
  collide();if(typeof pushTick==='function')pushTick(dt);
  for(let i=pendDec.length-1;i>=0;i--)if(raceT>=pendDec[i].t){const f=pendDec[i].fn;pendDec.splice(i,1);f()}}
 for(const p of pendDec.splice(0))p.fn();
 out[name]=['victim: '+(walls?'in the wall, hardest '+mw.toFixed(1)+' m/s':off?'off the track':'stayed on')+', damage '+(V.dmg||0).toFixed(2)+(V.out?' OUT':'')+' · end gap '+(car.lat-A.lat).toFixed(1),...[...rcAll].reverse().map(x=>x.replace(/^Lap \\d+ · /,''))]};
const L=3;
run('1 player leans an AI into the wall, slowly',L,(p,A,e,W)=>{p(car,0,e-5,60);p(A,0,e-2,60);return(c,t)=>c===car?{lat:W}:{lat:e-2}});
run('2 player swerves hard into an AI beside the wall',L,(p,A,e,W)=>{p(car,0,e-6,60);p(A,0,e-2,60);return(c,t)=>c===car?{lat:W+6,q:5}:{lat:e-2}});
run('3 AI leans the player into the wall',L,(p,A,e,W)=>{p(A,0,e-5,60);p(car,0,e-2,60);return(c,t)=>c===A?{lat:W}:{lat:e-2}},{V:'car'});
run('4 AI crowds the player off, player gives way, no touch',L,(p,A,e,W)=>{p(A,0,e-5.4,60);p(car,0,e-2,60);return(c,t)=>c===A?{lat:Math.min(W,e-5.4+t*2.2),q:2}:{lat:Math.max(e-2,A.lat+2.7),q:4}},{V:'car'});
run('5 player drifts into the wall, AI holds its line alongside',L,(p,A,e,W)=>{p(A,0,e-5,60);p(car,0,e-2,60);return(c,t)=>c===A?{lat:e-5}:{lat:W+3,q:2}},{V:'car'});
run('6 player turns into the AI, bounces into the wall',L,(p,A,e,W)=>{p(A,0,e-5,60);p(car,0,e-2,60);return(c,t)=>c===A?{lat:e-5}:t<.8?{lat:e-9,q:5}:{lat:W+3,q:3}},{V:'car'});
run('7 both leave room side by side',L,(p,A,e,W)=>{p(A,0,e-5,60);p(car,0,e-1.6,60);return(c,t)=>c===A?{lat:e-4.6}:{lat:e-1.6}},{V:'car'});
run('8 like 1, on the opening lap',0,(p,A,e,W)=>{p(car,0,e-5,60);p(A,0,e-2,60);return(c,t)=>c===car?{lat:W}:{lat:e-2}});
run('9 AI moves over with the player only half alongside its rear wheel',L,(p,A,e,W)=>{p(A,3,e-5,60);p(car,0,e-2,60);return(c,t)=>c===A?{lat:W}:{lat:e-2}},{V:'car'});
run('10 AI moves over, player a whole car behind',L,(p,A,e,W)=>{p(A,9,e-5,60);p(car,0,e-2,60);return(c,t)=>c===A?{lat:W}:{lat:e-2}},{V:'car'});
return out})()`)"""
async def main(b):
    pg=await load(b,sys.argv[1] if len(sys.argv)>1 else 'az-2016','race',{'gridN':21,'laps':10,'rules':'standard','stewards':True,'dmg':'light','vsc':True,'fails':False,'form':False})
    r=await pg.evaluate(JS)
    for k,v in r.items():print(k,'\n     ','\n      '.join(v))
    print(pg.errs[:2])
run(main)
