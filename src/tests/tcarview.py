# The car model from fixed angles in daylight: tcarview.py [driver] [track] [gfx] [tod] -> shots/car_<k>.png and shots/carsheet.png
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import newpage,setup,start,ARGS,R
from playwright.async_api import async_playwright
from PIL import Image
drv=sys.argv[1] if len(sys.argv)>1 else 'VER';trk=sys.argv[2] if len(sys.argv)>2 else 'gb-1948';gfx=sys.argv[3] if len(sys.argv)>3 else 'bal';tod=sys.argv[4] if len(sys.argv)>4 else 'day'
V=[(-5.2,1.7,2.6),(5.2,1.5,2.8),(.2,1.2,4.4),(-4.6,2.4,0),(4.4,2.6,-.6),(-1.2,1.1,-2.6)]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b,960,540);await setup(pg,1500,track=trk,tod=tod,traffic='off',driver=drv,gfx=gfx,sound=False);await start(pg,'practice');ims=[]
        for k,(f,u,s) in enumerate(V):
            await pg.evaluate(f"window.__ev(`(()=>{{car.v=0;const a=Math.cos(car.h),b=Math.sin(car.h);window.CAMFIX=[car.x+a*{f}-b*{s},{u},car.z+b*{f}+a*{s},car.x+a*{f}*.12,.5,car.z+b*{f}*.12]}})()`)")
            await pg.wait_for_timeout(1500);o=f'{R}/shots/car_{k}.png';await pg.screenshot(path=o);ims.append(Image.open(o).convert('RGB'))
        S=Image.new('RGB',(1920,1620));[S.paste(i,((k%2)*960,(k//2)*540)) for k,i in enumerate(ims)];S.save(f'{R}/shots/carsheet.png');print([e for e in pg.errs if 'GL' not in e and 'GPU' not in e][:5]);await b.close()
asyncio.run(main())
