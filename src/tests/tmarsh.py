# marshals clearing a crash: python tests/tmarsh.py track [lap] [wallV] -> shots/marsh_<k>.png and the race-control log
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
T=sys.argv[1] if len(sys.argv)>1 else 'gb-1948';LAP=sys.argv[2] if len(sys.argv)>2 else '2';WV=sys.argv[3] if len(sys.argv)>3 else '30'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b,960,540,page='dbg_ui.html');await setup(pg,track=T,laps=8,gridN=4,form=False,eng=False,cam='chase')
        await start(pg,'race');await pg.wait_for_timeout(1500)
        # an AI car hits the barrier 400 m into the lap, losing its front wing and nose; you sit 32 m behind, looking at it
        await pg.evaluate("()=>__ev(`raceState='race';window.I0=(START_I+200)%N;const c=ai[2];ai.forEach((o,k)=>{if(o!==c)putCar(o,(I0+N/2+k*30|0)%N,0,40)});const sd=1;putCar(c,I0,sd*(WR_[I0]-1.4),30);c.lap=${LAP};c.wallV=${WV};breakPart(c,'FWP');breakPart(c,'FWN');breakPart(c,'NOSE');hitDamage(c,5);window.HOLD=()=>{putCar(car,(I0-16+N)%N,-1.5,0);car.lap=${LAP};car.prev=car.idx}`)".replace('${LAP}',LAP).replace('${WV}',WV))
        k=0
        for it in range(400):
            await pg.evaluate("()=>__ev('HOLD()')");await pg.wait_for_timeout(250)
            if it%12==0:
                st=await pg.evaluate("()=>__ev(`[+raceT.toFixed(1),scMode,vscT>0?+vscT.toFixed(0):0,INCS.length,INCS[0]?+((raceT-INCS[0].t0)/(INCS[0].end-INCS[0].t0)).toFixed(2):null,DEB.filter(d=>d.own).length,ai[2].gone]`)")
                await pg.screenshot(path=f'{R}/shots/marsh_{k}.png');print(k,st,flush=True);k+=1
                if not st[3] and it>20:break
        print(await pg.evaluate("()=>__ev('rcAll.slice(0,14)')"))
        print([x for x in pg.errs if 'GL' not in x][:5]);await b.close()
asyncio.run(main())
