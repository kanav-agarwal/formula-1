# Safety Car lifecycle: python tsc.py ids  -> scMode timeline after a crash SC is called mid-race
import sys,json;from h import *
async def main(b):
    for t in sys.argv[1].split(','):
        pg=await load(b,t,'race',{'gridN':21,'laps':12,'form':False,'vsc':True,'fails':False,'dmg':'light'})
        await pg.evaluate("()=>__t.drive(20)")
        log=await pg.evaluate("""()=>{const T=__t,L=[];T.ev("raceState='race';{const c=ai[5];c.lap=Math.max(1,c.lap);putCar(c,c.idx,(WR_[c.idx]-1.4),30);c.lap=Math.max(1,c.lap);c.wallV=45;breakPart(c,'FWP');breakPart(c,'NOSE');hitDamage(c,5)}");let last='';
          for(let s=0;s<420;s++){T.drive(1);const r=T.ev("[scMode,scT|0,INCS.length,vscT>0,SCC?SCC.idx:-1,SCC?+SCC.lat.toFixed(1):0,SCC&&SCC.m.visible,PIT_IN,N,scLeader()?scLeader().idx:-1,raceState]");
            const k=r[0]+'';if(k!==last||s%15==0){L.push([s,...r]);last=k}if(!r[0]&&!r[3]&&s>5)break}L.push(T.ev('rcAll.slice(0,12)'));return L}""")
        print('=====',t);[print(' ',x) for x in log];print('  errs',pg.errs[:3]);await pg.close()
run(main)
