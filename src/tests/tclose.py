# still frames near the car: python tests/tclose.py id:metres[:cam[:tod]],... [gfx] -> shots/close_<n>.png
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
G=sys.argv[2] if len(sys.argv)>2 else 'bal'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for n,spec in enumerate(sys.argv[1].split(',')):
            a=spec.split(':');T=a[0];m=float(a[1]);cam=a[2] if len(a)>2 else 'chase';tod=a[3] if len(a)>3 else 'day'
            pg=await newpage(b,960,540);await setup(pg,track=T,gfx=G,cam=cam,tod=tod,traffic='off',form=False)
            await start(pg,'practice');await pg.wait_for_timeout(500)
            await pg.evaluate(f"()=>__ev(`SET.cam='{cam}';{{const i=Math.round({m}/DS+N)%N;putCar(car,i,0,20);car.prev=i}};camInit=false`)")
            await pg.evaluate("()=>__t.play(.6)");await pg.evaluate("()=>__ev('camInit=false')");await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{R}/shots/close_{n}.png');print(spec,[e for e in pg.errs if 'GPU stall' not in e][:3],flush=True);await pg.close()
        await b.close()
asyncio.run(main())
