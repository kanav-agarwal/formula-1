# Frames per second on the real graphics chip, uncapped, at fixed places: tperf.py ids [gfx] [page,page] (env WX=storm weather, TRAF=busy other cars). Run it with nothing else going on.
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
G=sys.argv[2] if len(sys.argv)>2 else 'bal';PG=(sys.argv[3] if len(sys.argv)>3 else 'dbg_ui.html').split(',')
A=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--disable-frame-rate-limit','--disable-gpu-vsync']
async def main():
    async with async_playwright() as p:
        for T in sys.argv[1].split(','):
            for P in PG:
                b=await p.chromium.launch(args=A,channel='chromium');pg=await newpage(b,1280,720,page=P);await setup(pg,1500,track=T,gfx=G,tod='day',wx=os.environ.get('WX','clear'),traffic=os.environ.get('TRAF','off'),sound=False);await start(pg,'practice');o=[]
                for f in (0,.2,.4,.6,.8):
                    await pg.evaluate(f"()=>__ev(`putCar(car,Math.round(N*{f}),0,0);camInit=false`)");await pg.wait_for_timeout(700)
                    o.append(await pg.evaluate("()=>new Promise(r=>{let n=0;const t=performance.now(),k=()=>{n++;performance.now()-t>1800?r(Math.round(n/(performance.now()-t)*1000)):requestAnimationFrame(k)};requestAnimationFrame(k)})"))
                g=await pg.evaluate("()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER)}")
                print(T,G,P,o,g[:70],flush=True);await b.close()
asyncio.run(main())
