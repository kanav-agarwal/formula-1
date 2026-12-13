# delta-to-best and ghost during a player pit stop: python tests/tpitdelta.py [track]
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
T=sys.argv[1] if len(sys.argv)>1 else 'gb-1948'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b,640,360,page='dbg_ui.html');await setup(pg,track=T,laps=5,gridN=3,form=False,eng=False,cam='chase')
        await start(pg,'race');await pg.wait_for_timeout(1500)
        # fake best lap: split from the speed profile; ghost frames along the centre line
        await pg.evaluate("()=>__ev(`raceState='race';{let t=0;const s=new Float32Array(N);for(let i=0;i<N;i++){s[i]=t;t+=DS/Math.max(20,VP[i]*.9)}const g=[];let k=0;for(let q=0;q<t;q+=.05){while(k<N-1&&s[k+1]<q)k++;g.push([PX[k],PZ[k],HD[k]])}best={t,split:s,ghost:g,sec:[Infinity,Infinity,Infinity]}}car.lap=1;car.box=true;car.next='S';putCar(car,(PIT_IN-10+N)%N,0,50);car.prev=car.idx;lapOn=true;lapT=best.split[car.idx];ai.forEach(c=>putCar(c,(N/2|0)+ai.indexOf(c)*20,0,0))`)")
        for _ in range(200):
            await pg.wait_for_timeout(200)
            st=await pg.evaluate("()=>__ev(`[car.pit,car.idx,+lapT.toFixed(2),pitLap,ghostM.visible,lapOn,lapValid,+car.v.toFixed(1)]`)")
            print(st)
        print(pg.errs[:4]);await b.close()
asyncio.run(main())
