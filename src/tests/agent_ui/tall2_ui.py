import asyncio,sys,re
from playwright.async_api import async_playwright
from common import *
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for t in sys.argv[1].split(','):
          for tod in ['day','sunset','night']:
            pg=await newpage(b)
            await setup(pg,1500,track=t,tod=tod)
            await start(pg,'practice')
            r=await pg.evaluate("()=>{__t.play(4);return [__t.state,__t.car.v.toFixed(1),__t.SET.tod]}")
            print(t,tod,r,[x for x in pg.errs if 'GPU stall' not in x],flush=True)
            await pg.context.close()
        await b.close()
asyncio.run(main())
