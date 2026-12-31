# defending. Staged cases with the real physics: python tdefend.py stage [track]
# (expected misses: Interlagos and other straights under ~600 m are too short for the left-right-left script; at Hungary the opening-lap case crosses the line into lap 2)
# Whole races, player driven like an AI car (bot) or steered along the racing line (auto): python tdefend.py race ids laps bot|auto
# prints laps, contacts, penalties, how often AI cars covered the inside, whether they kept the place, and every call the stewards made for defending
import sys;from h import *
STAGE=r"""()=>__t.ev(`(()=>{const out={};
const z=DZN.reduce((a,b)=>b.L>a.L?b:a),len=((z.bp-z.a+N)%N)*DS;
const run=(name,exp,who,plan,o={})=>{raceState='race';scMode=null;vscT=0;redMode=false;yellows=[];pendDec.length=0;rcAll.length=0;time+=20;raceT=50;giveBack=null;RL=10;
 const A=ai[0],D=who==='car'?car:A,B=who==='car'?A:car;ai.forEach((c,k)=>{c.out=k>0;if(k)putCar(c,(z.a+N/2+k*8|0)%N,0,0)});
 const from=Math.max(20,len-(o.back||520)),e=HWI[z.bp],put=(c,m,lat,v)=>{c.out=false;c.pit=null;c.box=false;c.dmg=0;c.failing=0;c.blue=null;putCar(c,(z.a+Math.round((from+m)/DS))%N,lat,v);c.lap=o.lap??3;c.prev=c.idx};
 const R0=RLO[(z.a+Math.round((from+30)/DS))%N];put(D,30,R0,72);put(B,30-(o.gap||12),o.blat??R0,72);if(!o.keep)D.dfV=o.prior||0;
 let mx=0,gone=false;for(let k=0;k<1000;k++){const dt=1/120;time+=dt;raceT+=dt;const toB=((z.bp-D.idx+N)%N)*DS,past=toB>len+50;if(((z.i-D.idx+N)%N)*DS<25||((z.i-D.idx+N)%N)*DS>len+400)break;
  for(const c of[D,B]){const me=c===D,t=k/120,w=me?plan(t,past?0:toB,z.s,e,RLO[c.idx],c):o.blat??RLO[c.idx];const lat=w.lat??w,q=w.q||1.6,tb=((z.bp-c.idx+N)%N)*DS,pb=tb>len+50;let st=clamp((lat-c.lat)*.06*q-((c.latV||0)*.05*Math.sqrt(q))-angDiff(c.h,HD[(c.idx+2)%N])*1.8,-1,1);phys(c,pb?0:1,pb&&c.v>25?.75:0,st,dt,false)}
  if(B.v>D.v||dfGap(D,B)<10)B.v=Math.min(B.v,D.v);watchCars([car,...ai]);defTick(dt)}
 for(const p of pendDec.splice(0))p.fn();const got=rcAll.length?rcAll.map(x=>x.replace(/^Lap \\d+ · /,'')).join(' | '):'nothing';out[name]=[(exp===''?got==='nothing':got.includes(exp))?'ok  ':'WRONG',got]};
for(const w of['car','ai']){const T=w==='car'?'player: ':'AI: ';
run(T+'racing line only','',w,(t,b,s,e,r)=>r);
run(T+'one move to the inside, held','',w,(t,b,s,e,r)=>b?s*(e-3):{lat:s*(e-3)});
run(T+'one move, back to the line with room','',w,(t,b,s,e,r)=>t<2?s*(e-3):r*.4);
run(T+'left, right, left','More than one change',w,(t,b,s,e,r)=>({lat:t<1.6?s*(e-2):t<3.2?-s*(e-2):s*(e-2),q:2.5}));
run(T+'the same, second time','5 s time penalty',w,(t,b,s,e,r)=>({lat:t<1.6?s*(e-2):t<3.2?-s*(e-2):s*(e-2),q:2.5}),{prior:1});
run(T+'the same, opening lap','',w,(t,b,s,e,r)=>({lat:t<1.6?s*(e-2):t<3.2?-s*(e-2):s*(e-2),q:2.5}),{lap:0});
run(T+'the same, nobody within 60 m','',w,(t,b,s,e,r)=>({lat:t<1.6?s*(e-2):t<3.2?-s*(e-2):s*(e-2),q:2.5}),{gap:70});
run(T+'moves across once braking','Moving under braking',w,(t,b,s,e,r,c)=>b?r:{lat:s*(e-2),q:5},{blat:z.s*(HWI[z.bp]-2)});
run(T+'small corrections all the way','',w,(t,b,s,e,r)=>r+Math.sin(t*4)*.8);
}
return[Math.round(z.L)+' m straight to turn '+z.turn+', inside '+z.s,out]})()`)"""
RACE=r"""([secs,mode])=>{const T=__t;window.__BOT=mode==='bot';window.DFLOG=[];window.__Q={def:[],calls:[],pen:[],con:0,ov:0};
 T.ev(`(()=>{car.pref=car.pref||0;car.skill=.95;car.lane=car.lane||0;const Q=__Q,g0=givePen,j0=judge;givePen=function(c,k,s,w){Q.pen.push(nm(c)+' '+k+s+' '+w);return g0(c,k,s,w)};judge=function(a,b,J,t){if(J>=2.5&&!(a.incT>time||b.incT>time)){Q.con++;if([a,b].some(c=>c.df&&c.df.on||c.dfE>time))(Q.dcon=(Q.dcon||0)+1)}return j0(a,b,J,t)};
  if(typeof defTick==='function'){const r0=rc;rc=function(t,k){if(/Black and white/.test(t)&&!/limits/.test(t))Q.calls.push('L'+car.lap+' '+t);return r0(t,k)}}
  Q.open=new Map()})()`);
 const Q=__Q,RL=T.ev('RLO'),N=T.N;
 let nx=0,was=new Map();const passes=()=>{const L=[T.car,...T.ai].filter(c=>!c.out&&!c.pit&&c.lap>=1);let n=0;const now=new Map(L.map(c=>[c,[c.lap*N+c.idx,c.stops]]));
   for(const a of L)for(const b of L){const p=was.get(a),q=was.get(b),x=now.get(a),y=now.get(b);if(p&&q&&p[1]===x[1]&&q[1]===y[1]&&p[0]<q[0]&&x[0]>y[0])n++}was=now;return n};Q.pass=0;
 T.drive(secs,{line:(c,j)=>RL[j],rec:()=>{if(T.time>nx){nx=T.time+1;Q.pass+=passes()}for(const c of[T.car,...T.ai]){const D=c.df;if(D&&D.on&&!Q.open.has(D)){Q.open.set(D,1);D.w=T.time;Q.def.push(D);D.c=c}if(D&&D.on)c.dfE=T.time+4}
   for(const D of Q.def)if(D.r==null&&((!D.on||D.c.df!==D)&&!D.te&&(D.te=T.time),D.te&&T.time-D.te>4))D.r=(D.c.lap*N+D.c.idx)-(D.o.lap*N+D.o.idx)>0?1:0}});
 const all=[T.car,...T.ai],best=all.map(c=>c.best).filter(isFinite);
 return{def:Q.def.length,kept:Q.def.filter(d=>d.r===1).length,lost:Q.def.filter(d=>d.r===0).length,dec:T.ev("typeof DFN==='undefined'?0:DFN.n"),v:T.ev("typeof DFN==='undefined'?0:DFN.v"),pass:Q.pass,con:Q.con,dcon:Q.dcon||0,pen:Q.pen,calls:[...Q.calls,...(window.DFLOG||[])],out:all.filter(c=>c.out).length,laps:all.reduce((a,c)=>a+Math.max(0,c.lap),0),best:(best.reduce((a,b)=>a+b,0)/best.length).toFixed(2),me:[T.ev('nm(car)'),T.car.dfV||0]}}"""
async def main(b):
    if sys.argv[1]=='stage':
        pg=await load(b,sys.argv[2] if len(sys.argv)>2 else 'it-1922','race',{'gridN':21,'laps':10,'rules':'standard','stewards':True,'dmg':'light','vsc':False,'fails':False,'form':False})
        w,r=await pg.evaluate(STAGE);print(w)
        for k,v in r.items():print(v[0],k,'=>',v[1])
        print(pg.errs[:2]);return
    for t in (IDS if sys.argv[2]=='all' else sys.argv[2].split(',')):
        laps=int(sys.argv[3]);pg=await load(b,t,'race',{'gridN':21,'laps':laps,'rules':'standard','stewards':True,'dmg':'light','vsc':True,'fails':False,'slot':'mid','aiLevel':'mid','form':False})
        r=await pg.evaluate(RACE,[laps*95,sys.argv[4]]);print(f"{t:8} laps {r['laps']} best {r['best']} contacts {r['con']} ({r['dcon']} in a defence) passes {r['pass']} | chances {r['dec']} defended {r['def']} kept {r['kept']} lost {r['lost']} | flagged {r['v']} me {r['me']} | pens {len(r['pen'])} out {r['out']}",pg.errs[:1],flush=True)
        for x in r['pen']+r['calls']:print('     ',x)
        await pg.close()
run(main)
