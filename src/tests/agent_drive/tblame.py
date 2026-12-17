# who the stewards blame, in staged contacts on a straight: python tblame.py [track]
import sys,json;from h import *
JS=r"""()=>__t.ev(`(()=>{const out={};
const run=(name,set)=>{raceState='race';scMode=null;redMode=false;vscT=0;yellows=[];INCS.length=0;giveBack=null;pendDec.length=0;rcAll.length=0;raceT=50;time+=20;
 const st=Math.round(60/DS);let i0=0,bl=0,cur=0;for(let i=0;i<2*N;i++){if(Math.abs(KA[i%N])<1/900&&VP[i%N]>85&&!pRegion(i%N)){cur++;if(cur>bl){bl=cur;i0=(i-cur+1)%N}}else cur=0}
 ai.forEach((c,k)=>{c.out=k>1;if(k>1)putCar(c,(i0+N/2+k*8|0)%N,0,0)});const A=ai[0],B=ai[1],cs=[car,A,B];cs.forEach(c=>{c.lap=3;c.out=false;c.crashed=false;c.dmg=0;c.hitT=-99;c.pen=0;c.warn=0;c.incT=0;c.pre=null;c.struck=null;c.oddT=-9;c.touchT=-9;c.dec=0;c.failing=0;c.cut=0;c.pit=null;c.box=false});
 const put=(c,m,lat,v)=>{putCar(c,(i0+st+Math.round(m/DS))%N,lat,v);c.lap=3;c.vw=v;c.latV=0};const ctl=set(put,A,B)||(()=>{});
 for(let k=0;k<360;k++){const dt=1/120;time+=dt;for(const c of cs){if(c.out)continue;const a=ctl(c,k/120)||0;c.v=Math.max(0,c.v+a*dt);const hx=Math.cos(c.h),hz=Math.sin(c.h);c.x+=(hx*c.v-hz*c.sv)*dt;c.z+=(hz*c.v+hx*c.sv)*dt;c.sv*=Math.exp(-4*dt);
   let bi=c.idx,bd=1e9;for(let o=-5;o<=5;o++){const i=(c.idx+o+N)%N,d=(PX[i]-c.x)**2+(PZ[i]-c.z)**2;if(d<bd){bd=d;bi=i}}c.idx=bi;const pl=c.lat;c.lat=(c.x-PX[bi])*-Math.sin(HD[bi])+(c.z-PZ[bi])*Math.cos(HD[bi]);c.latV=c.latV*.85+.15*(c.lat-pl)/dt;c.h=HD[bi]}
  collide()}
 for(const p of pendDec)p.fn();out[name]=[...rcAll].reverse().map(x=>x.replace(/^Lap \\d+ · /,''))};
run('1 AI rear-ends a steady player',(put,A,B)=>{put(car,30,0,60);put(A,18,0,72);put(B,400,0,60)});
run('2 player rear-ended into the car ahead',(put,A,B)=>{put(car,30,0,60);put(A,18,0,78);put(B,37,0,60);});
run('3 AI ahead brakes for no reason, player hits it',(put,A,B)=>{put(car,14,0,70);put(A,30,0,70);put(B,400,0,60);return(c,t)=>c===A&&c.v>25?-42:0});
run('4 player simply drives into the back of a steady car',(put,A,B)=>{put(car,14,0,75);put(A,30,0,60);put(B,400,0,60)});
run('5 AI chops across the player',(put,A,B)=>{put(car,14,2.4,75);put(A,26,-2.4,62);put(B,400,0,60);return(c,t)=>{if(c===A&&t<.75)c.sv=6.5;return 0}});
run('6 player brakes for no reason, AI hits it',(put,A,B)=>{put(car,30,0,70);put(A,14,0,70);put(B,400,0,60);return(c,t)=>c===car&&c.v>25?-42:0});
run('7 concertina: AI brakes for a slow car, player hits it',(put,A,B)=>{put(car,14,0,70);put(A,30,0,70);put(B,52,0,28);return(c,t)=>c===A&&c.v>28?-42:0});
run('8 player swerves into a car alongside',(put,A,B)=>{put(car,30,-2,65);put(A,30,1.6,65);put(B,400,0,60);return(c,t)=>{if(c===car&&t<.6)c.sv=9;return 0}});
run('9 player behind turns into the AI rear wheel',(put,A,B)=>{put(car,26,-2.3,65);put(A,30,0.2,65);put(B,400,0,60);return(c,t)=>{if(c===car&&t<.6)c.sv=7;return 0}});
run('10 AI behind turns into the player rear wheel',(put,A,B)=>{put(A,26,-2.3,65);put(car,30,0.2,65);put(B,400,0,60);return(c,t)=>{if(c===A&&t<.6)c.sv=7;return 0}});
run('11 fast player clips the rear corner of a steady AI',(put,A,B)=>{put(car,14,1.5,80);put(A,30,0,62);put(B,400,0,60)});
run('12 AI sideswipes the player',(put,A,B)=>{put(car,30,-2,65);put(A,30,1.6,65);put(B,400,0,60);return(c,t)=>{if(c===A&&t<.6)c.sv=-9;return 0}});
return out})()`)"""
async def main(b):
    pg=await load(b,sys.argv[1] if len(sys.argv)>1 else 'it-1922','race',{'gridN':21,'laps':8,'rules':'standard','stewards':True,'dmg':'light','vsc':True,'fails':False,'form':False})
    r=await pg.evaluate(JS)
    for k,v in r.items():print(k,'\n     ','\n      '.join(v) or '(nothing)')
    print(pg.errs[:2])
run(main)
