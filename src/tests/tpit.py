# pit stop frames in slow motion: python tests/tpit.py [track] [frames] -> shots/pit_<k>.png (player boxes from just before pit entry)
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
T=sys.argv[1] if len(sys.argv)>1 else 'gb-1948'
KN=int(sys.argv[2]) if len(sys.argv)>2 else 34
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b,960,540,page='dbg_ui.html');await setup(pg,track=T,laps=5,gridN=3,form=False,eng=False,cam='chase')
        await start(pg,'race');await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>__ev(`raceState='race';car.lap=1;car.box=true;car.next='S';putCar(car,(car.boxAt-60+N)%N,PS*(WALL+2.2),22);car.pit='in';car.prev=car.idx;ai.forEach(c=>putCar(c,(N/2|0)+ai.indexOf(c)*20,0,0))`)")
        k=0
        for _ in range(700):
            await pg.wait_for_timeout(120);st=await pg.evaluate("()=>__ev(`[car.pit,+(car.pitE||0).toFixed(2),+(car.lift||0).toFixed(2),car.tyre,+((((car.boxAt??PIT_BOX)-car.idx+N)%N)*DS).toFixed(0),!!car.crew,PITCAM]`)")
            if st[0]=='in' and st[4]<80:await pg.evaluate("()=>{window.TSC=.07}")
            if (st[0]=='in' and st[4]<8) or st[0]=='stop' or (k>0 and k<KN):
                await pg.screenshot(path=f'{R}/shots/pit_{k}.png');print(k,st,flush=True);k+=1
            if k>=KN:break
        print(pg.errs[:6]);await b.close()
asyncio.run(main())
