import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b,320,180,page='dbg_ui.html');await setup(pg,track=sys.argv[1],laps=5,gridN=8,form=False,eng=False,cam='chase',gfx='perf')
        await start(pg,'race');await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>__ev(`raceState='race';const had=ai.find(c=>c.code==='HAD');[[car,40],[had,62]].forEach(([c,d])=>{c.lap=1;c.box=true;putCar(c,(c.boxAt-Math.round(d/DS)+N)%N,PS*(WALL+2.2),18);c.pit='in';c.prev=c.idx});window.TSC=5`)")
        for _ in range(10):
            await pg.wait_for_timeout(3000)
            print(await pg.evaluate("()=>__ev(`raceState+' '+state+' SIMT '+SIMT.toFixed(1)+' :: '+[car,ai.find(c=>c.code==='HAD')].map(c=>(c.code||'VER')+':'+(c.pit||'-')+' b'+c.boxAt+' i'+c.idx+' v'+c.v.toFixed(1)+' t'+(c.pitT||0).toFixed(1)+(c.held?'H':'')+' lat'+c.lat.toFixed(1)).join(' | ')`)"))
        await pg.screenshot(path=R+'/shots/probe.png');print([x for x in pg.errs if 'GL' not in x][:5]);await b.close()
asyncio.run(main())
