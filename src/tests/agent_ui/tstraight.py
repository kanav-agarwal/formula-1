import asyncio,sys,json
from playwright.async_api import async_playwright
from common import *
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        pg=await newpage(b)
        await setup(pg,2000,track='ca-1978',tod='day')
        print(await pg.evaluate("""()=>__ev(`(()=>{const o={N,DS,START_I,HD0:HD[0],k:[]};for(let i=START_I;i<START_I+300;i+=15){const j=i%N;o.k.push([j,+(HD[j]*57.3).toFixed(1),+(1/Math.max(1e-6,Math.abs(KA[j]))).toFixed(0)])}
          // straight line from START_I
          let x=PX[START_I],z=PZ[START_I],h=HD[START_I];for(let d=0;d<600;d+=2){x+=Math.cos(h)*2;z+=Math.sin(h)*2;let bi=0,bd=1e18;for(let i=0;i<N;i++){const q=(PX[i]-x)**2+(PZ[i]-z)**2;if(q<bd){bd=q;bi=i}}const lat=(x-PX[bi])*-Math.sin(HD[bi])+(z-PZ[bi])*Math.cos(HD[bi]);if(Math.abs(lat)>8.2){o.offAt=[d,bi,lat];break}}
          return o})()`)"""))
        # practice with no steering
        await start(pg,'practice')
        r=await pg.evaluate("""()=>{window.__AP=false;__t.SET.steer='touch';const out=[];let lo=false,v0=true;for(let s=0;s<120;s++){__t.play(0.05);const c=__t.car,o=__ev('lapOn'),v=__ev('lapValid');if(o&&!lo)out.push(['lapstart',s*0.05,c.idx]);if(v0&&!v)out.push(['inv',s*.05,c.idx,c.lat.toFixed(2),__ev('B&&B.a+" "+B.b')]);lo=o;v0=v}return out}""")
        print(r)
        await b.close()
asyncio.run(main())
