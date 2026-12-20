# quick start-up check: tboot.py [track] [gfx] -> page errors and time until the game is ready
import asyncio,sys,os,time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import newpage,ARGS
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);t=time.time();pg=await newpage(b,480,270)
        await pg.evaluate("s=>localStorage.setItem('lvf1set',JSON.stringify(s))",dict(track=sys.argv[1] if len(sys.argv)>1 else 'gb-1948',gfx=sys.argv[2] if len(sys.argv)>2 else 'perf',tod='day',sound=False))
        pg.errs.clear();await pg.reload(wait_until='domcontentloaded')
        try:await pg.wait_for_function('()=>window.__t',timeout=45000);print('ready',round(time.time()-t,1))
        except Exception:print('NOT READY')
        await pg.wait_for_timeout(3000);print('\n'.join(e for e in pg.errs if 'GPU stall' not in e)[:3000]);await b.close()
asyncio.run(main())
