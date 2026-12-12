import asyncio,sys
from playwright.async_api import async_playwright
from common import *
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        pg=await newpage(b)
        for t in sys.argv[1].split(','):
            await setup(pg,2000,track=t,tod='day')
            await start(pg,sys.argv[2] if len(sys.argv)>2 else 'practice')
            r=await pg.evaluate("""()=>{const out=[];window.__AP=true;let wasValid=true,lo=false;
              for(let s=0;s<1500;s++){__t.play(0.1);const v=__ev('lapValid'),o=__ev('lapOn'),c=__t.car;
                if(o&&!lo)out.push(['lapstart',+__ev('time').toFixed(1),c.idx]);lo=o;
                if(wasValid&&!v)out.push(['INVALID',+__ev('time').toFixed(1),'idx',c.idx,'lat',+c.lat.toFixed(2),'HW',__ev('HW'),'pit',c.pit,'wall',c.wall,'lapT',+__ev('lapT').toFixed(2),__ev('turnName(car.idx)')]);wasValid=v;
                if(__ev('laps.length')>=2)break}
              return {out,laps:__ev('laps'),N:__ev('N'),best:__ev('best.t'),sec:__ev('best.sec')}}""")
            print(t,r,flush=True)
        await b.close()
asyncio.run(main())
