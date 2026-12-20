# The car model under damage and repair, in a race: every part breaks, a tyre punctures, wheels come off and go back on. tcarparts.py [track]
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import newpage,setup,start,ARGS
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b);await setup(pg,800,track=sys.argv[1] if len(sys.argv)>1 else 'it-1922',gridN=21,tod='day',sound=False);await start(pg,'race');await pg.wait_for_timeout(800)
        print(await pg.evaluate("""()=>window.__ev(`(()=>{const o=[];for(const c of[car,ai[3]]){const n0=DEB.length;puncture(c,'WFP');const r=['FWP','FWN','NOSE','RW','MIRP','MIRN','WFP','WRN'].map(p=>breakPart(c,p,{x:0,z:0}));scrape(c,0,.7,6);bendPart(c,'RW',.2);wheelsShow(c,false);wheelsShow(c,true);const W=wheelGeo(c);o.push([r.every(Boolean),DEB.length-n0,Object.values(W).map(w=>w.grp.children.length)]);repairCar(c);const bad=meshOf(c).children.filter(m=>m.userData.kind&&[...m.geometry.attributes.position.array].some(v=>!isFinite(v))).length;o.push('bad geometry '+bad)}return JSON.stringify(o)})()`)"""))
        await pg.wait_for_timeout(1500);print('errors',[e for e in pg.errs if 'GPU' not in e and 'GL' not in e][:5]);await b.close()
asyncio.run(main())
