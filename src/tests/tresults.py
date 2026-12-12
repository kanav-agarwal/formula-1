# results screen: python tests/tresults.py [pos]  -> shots/res_<w>x<h>.png  (pos forces the player's finishing place)
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
POS=int(sys.argv[1]) if len(sys.argv)>1 else 0
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for w,h,t in[(960,540,False),(844,390,True)]:
            pg=await newpage(b,w,h,t);await setup(pg,track='gb-1948',laps=5,gridN=21,form=False)
            await start(pg,'race');await pg.wait_for_timeout(1500)
            await pg.evaluate("""p=>__ev(`raceState='race';const all=[car,...ai];all.forEach((c,k)=>{c.finish=100+k;c.lapsAt=RL;c.stops=1;c.used=new Set(['M','H'])});if(${p}>0){const o=all.slice(1);o.splice(${p}-1,0,car);o.forEach((c,k)=>c.finish=100+k*1.7)}finishRace()`)""",POS)
            for k,ms in enumerate([700,1800,4500]):
                await pg.wait_for_timeout(ms);await pg.screenshot(path=f'{R}/shots/res_{w}x{h}_{k}.png')
            print(w,h,pg.errs[:3]);await pg.context.close()
        await b.close()
asyncio.run(main())
