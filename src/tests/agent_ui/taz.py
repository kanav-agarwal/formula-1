import asyncio,sys,time
from playwright.async_api import async_playwright
from common import *
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for t in sys.argv[1].split(','):
            pg=await newpage(b)
            await pg.evaluate("t=>localStorage.setItem('lvf1set',JSON.stringify({track:t,gfx:'perf',steer:'touch',assist:'full',voice:false,eng:false}))",t)
            t0=time.time()
            try:
                await pg.reload(wait_until='commit',timeout=30000)
                await pg.wait_for_function("()=>window.__t",timeout=120000)
                print(t,'loaded in',round(time.time()-t0,1),'s',pg.errs[:3],flush=True)
            except Exception as e:
                print(t,'FAIL after',round(time.time()-t0,1),str(e)[:150],pg.errs[:5],flush=True)
            await pg.context.close()
        await b.close()
asyncio.run(main())
