import asyncio,sys,json
from playwright.async_api import async_playwright
from common import *
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        pg=await newpage(b)
        for t in sys.argv[1].split(','):
          for rules in sys.argv[2].split(','):
            await setup(pg,2000,track=t,tod='day',rules=rules,laps=3,gridN=21,slot=sys.argv[3] if len(sys.argv)>3 else 'mid',aiLevel='mid')
            await start(pg,'race')
            r=await pg.evaluate("""()=>{const out=[];let wasValid=true,lo=false,strikes=0,st0=null;
              for(let s=0;s<600;s++){const bn=__t.play(0.1);for(const x of bn)if(/limit|invalid|Forced|Wall/i.test(x[1]))out.push(['BANNER',x[0],x[1],__ev('B')&&__ev('B.b')]);
                const v=__ev('lapValid'),o=__ev('lapOn'),c=__t.car;if(__t.rs!==st0){out.push(['rs',__t.rs,+__ev('time').toFixed(1)]);st0=__t.rs}
                if(o&&!lo)out.push(['lapstart',+__ev('time').toFixed(1),c.idx]);lo=o;
                if(wasValid&&!v)out.push(['INVALID',+__ev('time').toFixed(1),'idx',c.idx,'lat',+c.lat.toFixed(2),'pit',c.pit,'hitT',c.hitT,'lapT',+__ev('lapT').toFixed(2),'lap',c.lap]);wasValid=v;
                if(__t.rs==='done')break}
              return {out,strikes:__t.car.strikes,laps:__ev('laps'),rc:__ev('rcAll').slice(0,40)}}""")
            print(t,rules,json.dumps(r,indent=0)[:4000],flush=True)
        await b.close()
asyncio.run(main())
