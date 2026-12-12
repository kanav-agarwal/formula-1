import asyncio,sys,re
from playwright.async_api import async_playwright
from common import *
ids=re.findall(r'"id":"([a-z0-9-]+)"',open(R+'/tracks.js').read())
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        pg=await newpage(b)
        for t in ids:
          for tod in (sys.argv[1].split(',') if len(sys.argv)>1 else ['day','sunset','night']):
            pg.errs.clear()
            await setup(pg,2000,track=t,tod=tod)
            await start(pg,'practice')
            r=await pg.evaluate("()=>{const b=__t.play(4);return [__t.state,__t.car.v.toFixed(1),b]}")
            print(t,tod,r[0],r[1],[x for x in pg.errs if 'GPU stall' not in x and 'WebGL' not in x][:4],r[2][:3],flush=True)
        await b.close()
asyncio.run(main())
