# full AI race, logging the Safety Car state: python tsc2.py id laps
import sys,json;from h import *
async def main(b):
  for t in sys.argv[1].split(','):
      print('=====',t);laps=int(sys.argv[2]) if len(sys.argv)>2 else 8
      pg=await load(b,t,'race',{'gridN':21,'laps':laps,'rules':'standard','stewards':True,'dmg':'light','vsc':True,'fails':True,'slot':'mid','aiLevel':'mid','form':False})
      errs=[];await pg.evaluate("()=>{window.__E=[];const o=console.error;console.error=(...a)=>{__E.push(String(a[0]&&a[0].stack||a[0]).slice(0,300));o(...a)}}")
      log=await pg.evaluate("""(laps)=>{const T=__t,L=[],C={sc:0,vsc:0,red:0,t:0};let last='';for(let s=0;s<laps*140;s+=2){T.drive(2);if(T.state==='susp')T.ev('doRestart()');
          const r=T.ev("[scMode,+scT.toFixed(0),vscT>0,redMode,SCC?SCC.idx:-1,SCC?+SCC.v.toFixed(1):0,SCC?+SCC.lat.toFixed(1):0,SCC&&SCC.m.visible,raceState,scLeader()?scLeader().code||'VER':'',car.lap]");
          if(r[8]==='race'){C.t+=2;if(r[0])C.sc+=2;if(r[2])C.vsc+=2;if(r[3])C.red+=2}const k=JSON.stringify([r[0],r[2],r[3],r[8]]);if(k!==last||(r[0]&&s%20==0)){L.push([s,...r]);last=k}if(r[8]==='done')break}L.push(C);return L}""",laps)
      [print(' ',x) for x in log]

      rc=await pg.evaluate("()=>__t.rcAll.slice().reverse().filter(x=>/Safety|VSC|Virtual|Red|RED|Green flag · rac|restart/i.test(x)).slice(0,40)");[print('   ',x) for x in rc]
      print('  console.error',await pg.evaluate("()=>__E.slice(0,4)"),pg.errs[:3])
run(main)
