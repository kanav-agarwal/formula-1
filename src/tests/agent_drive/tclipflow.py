# finish flow with the replay: podium -> results with the clip playing -> pause -> Keep driving -> finish again -> Race again. python tclipflow.py id [gfx]
import sys;from h import *;import h
h.ARGS[:]=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']
async def main(b):
    pg=await load(b,sys.argv[1],'race',{'gridN':21,'laps':3,'form':False,'gfx':(sys.argv+['bal'])[2],'vsc':False,'fails':False,'slot':'mid','cere':True});await pg.set_viewport_size({'width':900,'height':500})
    st="()=>__t.ev(\"({state,rs:raceState,clip:!!CLIP,on:$('resClip').classList.contains('on'),t:CLIP&&+(CLIP.t-CLIP.x0).toFixed(1),car:[car.x,car.z,car.v].map(v=>+v.toFixed(1)),cam:Math.hypot(camera.position.x-car.x,camera.position.z-car.z).toFixed(1),vo:!!(camera.view&&camera.view.enabled)})\")"
    await pg.evaluate("()=>{const T=__t;window.__BOT=1;T.ev('car.pref=0;car.skill=.97;car.lane=0');T.drive(45,{ap:false});window.__DRAW=true;T.ev('[car,...ai].forEach((c,k)=>{c.finish=100+k;c.lapsAt=RL;c.used=new Set([\"M\",\"H\"])});finishRace()')}")
    await pg.wait_for_function("()=>__t.ev('state')==='ceremony'",timeout=15000);print('ceremony');await pg.wait_for_timeout(1500);await pg.click('#cGo');await pg.wait_for_function("()=>__t.ev('state')==='results'")
    for k in range(3):await pg.wait_for_timeout(1200);print(await pg.evaluate(st))
    print('cost of a clip frame ms',await pg.evaluate("()=>new Promise(r=>{let n=0,t=performance.now();const f=()=>++n<60?requestAnimationFrame(f):r(((performance.now()-t)/60).toFixed(1));f()})"))
    await pg.click('#resClip');await pg.wait_for_timeout(300);a=await pg.evaluate(st);await pg.wait_for_timeout(500);c=await pg.evaluate(st);print('paused',a['t']==c['t'])
    await pg.click('#freeDrive');await pg.wait_for_timeout(700);print('keep driving',await pg.evaluate(st));await pg.screenshot(path=R+'/shots/clipflow.png')
    await pg.evaluate("()=>__t.ev('restartRun()')");await pg.wait_for_timeout(500);print('race again',await pg.evaluate(st),pg.errs[:3])
run(main)
