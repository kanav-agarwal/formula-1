# pit stop frames: python tests/tpit.py [track] -> shots/pit_<k>.png (player boxes from just before pit entry)
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
T=sys.argv[1] if len(sys.argv)>1 else 'gb-1948'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b,960,540,page='dbg_ui.html');await setup(pg,track=T,laps=5,gridN=3,form=False,eng=False,cam='chase')
        await start(pg,'race');await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>__ev(`raceState='race';car.lap=1;car.box=true;car.next='S';putCar(car,(PIT_IN-6+N)%N,0,22);car.prev=car.idx;ai.forEach(c=>putCar(c,(N/2|0)+ai.indexOf(c)*20,0,0))`)")
        k=0;seen=False
        for _ in range(90):
            await pg.wait_for_timeout(250);st=await pg.evaluate("()=>__ev(`[car.pit,+(car.pitE||0).toFixed(2),+(car.lift||0).toFixed(2),car.tyre]`)")
            if st[0]=='stop' or (seen and k<14):
                seen=True;await pg.screenshot(path=f'{R}/shots/pit_{k}.png');print(k,st);k+=1
            if seen and k>=14:break
        print(pg.errs[:4]);await b.close()
asyncio.run(main())
