# podium ceremony frames: python tests/tcere.py track tod times [driver] [w h] [finishing place]  ->  shots/cere_<track>_<t>.png, then the results page
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'agent_drive'));from h import *
A=sys.argv[1:]+[None]*8
async def main(b):
    t,tod,ts,d=A[0],A[1],A[2],A[3] or 'HAM';w,h,pl=int(A[4] or 960),int(A[5] or 540),int(A[6] or 3)
    pg=await load(b,t,'race',{'gridN':21,'laps':3,'slot':'real','driver':d,'tod':tod,'form':False,'fails':False,'gfx':os.environ.get('GFX','perf'),'sound':False})
    pg.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and print('console:',m.text[:300]))
    await pg.set_viewport_size({'width':w,'height':h});await pg.evaluate("()=>{window.__FREEZE=false}")
    await pg.evaluate("p=>__t.ev(`raceState='race';{const o=ai.slice().sort(()=>Math.random()-.5);o.splice(${p}-1,0,car);o.forEach((c,k)=>{c.finish=270+k*2.7;c.lapsAt=RL;c.lap=RL;c.stops=1;c.pen=0;c.used=new Set(['M','H']);c.best=90+Math.random()*3})}finishRace()`)",pl)
    for k in range(80):
        await pg.wait_for_timeout(500)
        if await pg.evaluate("()=>__t.ev('state')")=='ceremony':break
    print('state',await pg.evaluate("()=>__t.ev('state')"))
    for x in [x for x in ts.split(',') if x]:
        await pg.evaluate("x=>__t.ev(`window.TSC=.04;while(CER&&CER.t<${x}-.1)cereTick(1/30)`)",float(x))
        await pg.wait_for_timeout(1500 if float(x)<20 else 3600);await pg.screenshot(path=f'{R}/shots/cere_{t}_{x}.png')
    await pg.evaluate("()=>__t.ev('endCeremony()')");await pg.wait_for_timeout(2500);await pg.screenshot(path=f'{R}/shots/cere_{t}_res.png')
    print(await pg.evaluate("()=>__t.ev('[state,carM.visible,!!CER]')"),pg.errs[:4])
run(main)
