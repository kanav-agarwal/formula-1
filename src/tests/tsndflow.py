# Sound on through the whole flow: race, pause, resume, pit stop, finish, podium, menu, camera changes, circuit with a tunnel. Reports errors, context state and real-time cost.
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import newpage,setup,start,ARGS
from playwright.async_api import async_playwright
async def main(ids):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=ARGS+['--autoplay-policy=no-user-gesture-required'])
        for t in ids:
            pg=await newpage(b);await setup(pg,800,assist='full',voice=True,eng=True,sound=True,laps=3,gridN=19,track=t,cere=True);ev=pg.evaluate
            st=lambda:ev("window.__ev(\"[state,raceState,audio.ac.state,+audio.ac.currentTime.toFixed(1),audio.riv.filter(v=>v.c).length,Math.round(audio.rpm),car.gear]\")")
            await start(pg,'race');await pg.wait_for_timeout(1500);print(t,'grid',await st())
            for cam in('cockpit','tcam','chase'):await ev(f"window.__ev(\"SET.cam='{cam}'\")");await ev("window.__t.play(6)");await pg.wait_for_timeout(500);print(' ',cam,await st())
            await ev("window.__ev('pause()')");await pg.wait_for_timeout(400);print('  pause',await st());await ev("window.__ev('resume()')");await pg.wait_for_timeout(400);print('  resume',await st())
            await ev("window.__ev('toggleBox()')");
            for k in range(40):
                await ev("window.__t.play(5)")
                if await ev("window.__ev(\"car.pit==='stop'||raceState==='done'\")"):break
            await pg.wait_for_timeout(1500);print('  box',await st(),await ev("window.__ev('car.pit')"))
            await ev("window.__ev(\"car.lap=RL-1;car.lapsAt=RL-1;raceState='done'\")");await pg.wait_for_timeout(1500);print('  done',await st())
            await ev("window.__ev('startCeremony()')") if await ev("window.__ev('startCeremony.length')")==0 else None
            await pg.wait_for_timeout(2500);print('  cere',await st());await ev("window.__ev(\"try{endCeremony()}catch(e){};backToMenu()\")");await pg.wait_for_timeout(800);print('  menu',await st(),await ev("window.__ev('audio.master.gain.value')"))
            print('  errors',[e for e in pg.errs if 'GL' not in e and 'GPU' not in e][:6]);await pg.close()
        await b.close()
asyncio.run(main((sys.argv[1] if len(sys.argv)>1 else 'mc-1929,gb-1948').split(',')))
