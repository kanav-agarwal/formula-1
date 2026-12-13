# several cars pit at once (player + AI) with the crews rendering: python tests/tpitai.py id [id...] -> errors, stops done, shots/pitai_<id>.png
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
async def one(b,T):
    pg=await newpage(b,800,450,page='dbg_ui.html');await setup(pg,track=T,laps=5,gridN=8,form=False,eng=False,cam='chase')
    await start(pg,'race');await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>__ev(`raceState='race';const all=[car,...ai];all.forEach((c,k)=>{c.lap=1;c.box=true;putCar(c,(c.boxAt-25-k*14+N)%N,PS*(WALL+2.2),18);c.pit='in';c.prev=c.idx})`)")
    await pg.wait_for_timeout(1000);await pg.screenshot(path=f'{R}/shots/pitai_{T}_a.png')
    for _ in range(70):
        await pg.wait_for_timeout(1000)
        st=await pg.evaluate("()=>__ev(`[car,...ai].map(c=>c.stops+(c.pit||'-')[0]).join(' ')+' | crews '+[car,...ai].filter(c=>c.crew).length+' PS '+PS`)")
        if all(x[0]!='0' for x in st.split('|')[0].split()):break
    await pg.screenshot(path=f'{R}/shots/pitai_{T}.png')
    e=[x for x in pg.errs if 'GPU stall' not in x and 'GL Driver' not in x]
    print(T,st,e[:4],flush=True);await pg.context.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for T in sys.argv[1:]:await one(b,T)
        await b.close()
asyncio.run(main())
