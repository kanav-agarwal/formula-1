# cockpit shot just before a named corner: python tests/tspot.py az-2016:8,mc-1929:5 [tod]  -> shots/spot_<id>_<corner>.png
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
TOD=sys.argv[2] if len(sys.argv)>2 else 'day'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS)
        for spec in sys.argv[1].split(','):
            t,lab,*rv=spec.split(':');pg=await newpage(b,960,540,page='dbg_ui.html');await setup(pg,track=t,tod=TOD,traffic=False,ai=False)
            await pg.evaluate("""l=>__ev(`{const k=TLAB.indexOf('${l}'),i='${l}'[0]==='@'?(N+Math.round(+'${l}'.slice(1)/DS))%N:(turnIdx[k]-Math.round(90/DS)+N)%N;putCar(car,i,0,30);if(RVX)car.h+=Math.PI;if(LITX){raceState='lights';lightsT=3.5;car.v=0}state='play';$('start').classList.remove('on')}`)""".replace('RVX','1' if rv and rv[0]=='r' else '0').replace('LITX','1' if 'lit' in rv else '0'),lab)
            await pg.wait_for_timeout(2500);await pg.screenshot(path=f'{R}/shots/spot_{t}_{lab}.png')
            print(spec,'' if lab[0]=='@' else await pg.evaluate("""l=>__ev(`{const k=TLAB.indexOf('${l}');[HWI[turnIdx[k]]*2,WR_[turnIdx[k]],WHI[turnIdx[k]],FHI[turnIdx[k]]].map(v=>+v.toFixed(1))}`)""",lab),pg.errs[:2]);await pg.context.close()
        await b.close()
asyncio.run(main())
