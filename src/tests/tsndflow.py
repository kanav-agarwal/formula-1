# Sound on through the whole flow: race, pause, resume, pit stop, finish, podium, menu, camera changes, circuit with a tunnel. Reports errors, context state and real-time cost.
import asyncio,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_ui'))
from common import newpage,setup,start,ARGS
from playwright.async_api import async_playwright
async def main(ids):
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']+['--autoplay-policy=no-user-gesture-required'])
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
            # the real finish: everyone classified, then the podium ceremony with its sound level, then the results and the menu
            await ev("window.__ev(`raceState='race';[...ai,car].forEach((c,k)=>{c.out=false;c.finish=270+k*2.7;c.lapsAt=RL;c.lap=RL;c.stops=1;c.pen=0;c.used=new Set(['M','H']);c.best=90+k*.1});finishRace()`)")
            await ev("window.__ev(`{const a=audio.ac.createAnalyser();a.fftSize=8192;audio.master.connect(a);window.__AN=a}`)")
            lv="(()=>{const a=window.__AN,d=new Float32Array(a.fftSize);a.getFloatTimeDomainData(d);let s=0,p=0;for(const x of d){s+=x*x;p=Math.max(p,Math.abs(x))}return [+Math.sqrt(s/d.length).toFixed(4),+p.toFixed(3)]})()"
            print('  finish',await st(),await ev(lv))
            await pg.wait_for_function("()=>window.__ev('state')==='ceremony'",timeout=60000)
            await ev("window.__ev('CER.snd&&CER.snd.out.connect(window.__AN)')")# the ceremony has its own way to the speakers
            for x in (2,6,11,15):
                await pg.wait_for_function(f"()=>window.__ev('!CER||CER.t>={x}')",timeout=90000);print('  podium',x,await st(),'level, peak',await ev(lv))
            await ev("window.__ev('endCeremony()')");await pg.wait_for_function("()=>window.__ev('state')==='results'",timeout=30000);await pg.wait_for_timeout(300);print('  results',await st())
            await ev("window.__ev('backToMenu()')");await pg.wait_for_timeout(800);print('  menu',await st(),'engine level',await ev("window.__ev('audio.master.gain.value')"),await ev(lv))
            print('  errors',[e for e in pg.errs if 'GL' not in e and 'GPU' not in e][:6]);await pg.close()
        await b.close()
asyncio.run(main((sys.argv[1] if len(sys.argv)>1 else 'mc-1929,gb-1948').split(',')))
