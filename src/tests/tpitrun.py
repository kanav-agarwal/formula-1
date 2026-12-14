# pit lane frames: python tests/tpitrun.py track [aerial]  -> shots/plr_<k>.png (chase cam through entry, lane and exit) or shots/pla_<k>.png (fixed views)
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import *
from playwright.async_api import async_playwright
T=sys.argv[1] if len(sys.argv)>1 else 'gb-1948';AER=len(sys.argv)>2
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS);pg=await newpage(b,960,540,page='dbg_ui.html');await setup(pg,track=T,laps=5,gridN=3,form=False,eng=False,cam='chase')
        await start(pg,'race');await pg.wait_for_timeout(1500)
        if AER:
            views=await pg.evaluate("""()=>__ev(`(()=>{const V=[],at=(i,back,lat,h,fl)=>{const f=[Math.cos(HD[i]),Math.sin(HD[i])],r=[-Math.sin(HD[i]),Math.cos(HD[i])];return[PX[i]-f[0]*back+r[0]*PS*lat,h,PZ[i]-f[1]*back+r[1]*PS*lat,PX[i]+r[0]*PS*fl,0,PZ[i]+r[1]*PS*fl]};
              V.push(at((PE0+10)%N,60,-14,30,WALL));V.push(at(PNOSE[0],25,-4,9,WALL));V.push(at((PIT_BOX-20+N)%N,30,-3,8,WALL+3));V.push(at(PX0,40,-8,14,WALL));V.push(at(PNOSE[1],-30,-6,10,WALL-2));V.push(at(PXa,70,-16,40,8));return V})()`)""")
            await pg.evaluate("()=>__ev(`ai.forEach(c=>putCar(c,(N/2|0)+ai.indexOf(c)*20,0,0))`)")
            for k,v in enumerate(views):
                await pg.evaluate("v=>{window.CAMFIX=v}",v);await pg.wait_for_timeout(1800);await pg.screenshot(path=f'{R}/shots/pla_{k}.png')
        else:
            await pg.evaluate("()=>__ev(`raceState='race';car.lap=1;car.box=true;car.next='S';{const i=(PE0-50+N)%N;putCar(car,i,PS*(HWI[i]-1.5),45);car.prev=i}ai.forEach(c=>putCar(c,(N/2|0)+ai.indexOf(c)*20,0,0));lapOn=true;lapValid=true`)")
            cps=[10,35,55,75,95,115,150,200,260,300,320,335,350,365];k=0;seen=False;after=0
            for _ in range(1500):
                await pg.wait_for_timeout(100);st=await pg.evaluate("()=>__ev(`[car.pit,pOff(car.idx),pOff(PX2),lapValid,+car.v.toFixed(1),+(car.lat*PS).toFixed(1)]`)")
                if st[0]:seen=True
                if seen and k<len(cps) and cps[k]<=st[1]<=st[2]+40:
                    await pg.screenshot(path=f'{R}/shots/plr_{k}.png');print(k,st,flush=True);k+=1
                if seen and not st[0]:after+=1
                if after>20 or k>=len(cps):break
        print(pg.errs[:6]);await b.close()
asyncio.run(main())
